"""Ventana para subir a PAC los cronogramas que descargo la extension ACC.

La abre la extension al terminar las descargas (via publicar_descargas.bat).
Por cada proyecto toma el .mpp mas reciente (<slug>_AAAA-MM-DD[_vN].mpp) y lo muestra
con una casilla, marcada si es otra programacion (otra fecha de ACC u otro
archivo) que la ultima subida desde ACC. Sube las marcadas con
procesar_cronograma.py. La fecha de corte es la del dia en que corre el ciclo.
Solo actualiza proyectos que ya existen en PAC; nunca crea uno.

Uso: pythonw publicar_descargas.py [--carpeta C] [--probar] [--auto "1 3"]
  --probar  lee PAC pero no escribe nada (simula la subida)
  --auto    para pruebas: marca esos numeros, sube y cierra sola
"""
import argparse, hashlib, json, os, queue, re, subprocess, sys, threading
import tkinter as tk
from tkinter import ttk
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(os.environ['LOCALAPPDATA'], 'PAC-ACC', 'config.json')
# <slug>_<fecha de cargue en ACC>[_v<version>].mpp
ARCHIVO = re.compile(r'^(?P<slug>[A-Za-z0-9]+)_(?P<fecha>\d{4}-\d{2}-\d{2})(?:_v(?P<v>\d+))?\.mpp$')
SUBIDO_POR = 'Extensión ACC'
SIN_VENTANA = getattr(subprocess, 'CREATE_NO_WINDOW', 0)


def sha(ruta):
    h = hashlib.sha256()
    with open(ruta, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def orden(nombre):
    """(fecha, version) para comparar: la mas reciente es la mayor"""
    m = nombre and ARCHIVO.match(nombre)
    return (m['fecha'], int(m['v'] or 0)) if m else ('', -1)


def recientes(carpeta):
    """slug -> nombre del archivo mas reciente"""
    mas = {}
    for n in os.listdir(carpeta):
        m = ARCHIVO.match(n)
        if m and orden(n) > orden(mas.get(m['slug'])):
            mas[m['slug']] = n
    return mas


def leer_filas(db, carpeta):
    """Lista de dict: slug, nombre (en PAC), ruta, sha, en_pac, nueva. Y avisos."""
    filas, avisos = [], []
    for slug, archivo in sorted(recientes(carpeta).items(), key=lambda x: x[0].lower()):
        doc = db.collection('cronogramasGenerales').document(slug).get()
        if not doc.exists:
            avisos.append(f'{archivo}: el proyecto {slug} no existe en PAC, se omite.')
            continue
        d = doc.to_dict()
        ruta = os.path.join(carpeta, archivo)
        h = sha(ruta)
        m = ARCHIVO.match(archivo)
        if d.get('fechaAcc'):
            en_pac = 'ACC ' + d['fechaAcc'] + (' ' + d['versionAcc'] if d.get('versionAcc') else '')
        else:
            en_pac = 'a mano ' + str(d.get('generatedAt', ''))[:10]
        filas.append({'slug': slug, 'nombre': d.get('nombreProyecto', slug), 'ruta': ruta, 'sha': h,
                      'acc': m['fecha'] + (' v' + m['v'] if m['v'] else ''), 'fecha_acc': m['fecha'],
                      'version_acc': 'v' + m['v'] if m['v'] else None, 'en_pac': en_pac,
                      'nueva': not (d.get('archivoOrigen') == archivo and d.get('archivoSha') == h),
                      'primera': not d.get('archivoOrigen')})
    return filas, avisos


class Ventana:
    def __init__(self, db, carpeta, corte, probar, auto):
        self.db, self.corte, self.probar = db, corte, probar
        self.cola = queue.Queue()
        self.subiendo = False
        self.r = r = tk.Tk()
        r.title('Subir cronogramas a PAC' + (' (PRUEBA: no escribe)' if probar else ''))
        r.geometry('900x560')
        r.minsize(760, 420)
        ttk.Style().configure('Treeview', rowheight=26)
        ttk.Label(r, text='Cronogramas descargados de ACC', font=('Segoe UI', 13, 'bold')).pack(anchor='w', padx=14, pady=(12, 0))
        ttk.Label(r, text=f'Compara con lo que hoy tiene PAC. Marca los que quieres actualizar. Fecha de corte: {corte}.   Carpeta: {carpeta}',
                  wraplength=860).pack(anchor='w', padx=14, pady=(2, 8))

        cols = ('sel', 'obra', 'acc', 'pac', 'estado')
        self.tabla = t = ttk.Treeview(r, columns=cols, show='headings', height=8, selectmode='none')
        for c, titulo, ancho in zip(cols, ('Subir', 'Proyecto en PAC', 'Versión ACC', 'Hoy en PAC', 'Estado'), (60, 300, 110, 150, 230)):
            t.heading(c, text=titulo)
            t.column(c, width=ancho, anchor='center' if c in ('sel', 'acc') else 'w')
        t.tag_configure('nueva', foreground='#1b5e20')
        t.tag_configure('igual', foreground='#777')
        t.pack(fill='x', padx=14)
        t.bind('<Button-1>', self.alternar)
        t.bind('<space>', lambda e: self.alternar(None, t.focus()))

        b = ttk.Frame(r)
        b.pack(fill='x', padx=14, pady=8)
        ttk.Button(b, text='Marcar todas', command=lambda: self.marcar_todas(True)).pack(side='left')
        ttk.Button(b, text='Desmarcar todas', command=lambda: self.marcar_todas(False)).pack(side='left', padx=6)
        self.cerrar = ttk.Button(b, text='Cancelar', command=r.destroy)
        self.cerrar.pack(side='right')
        self.boton = ttk.Button(b, text='Subir a PAC', command=self.subir)
        self.boton.pack(side='right', padx=6)

        self.registro = tk.Text(r, height=10, font=('Consolas', 9), state='disabled', bg='#f7f7f7')
        self.registro.pack(fill='both', expand=True, padx=14, pady=(0, 12))

        self.filas, avisos = leer_filas(db, carpeta)
        self.marca = {}
        for i, f in enumerate(self.filas):
            self.marca[str(i)] = f['nueva']
            t.insert('', 'end', iid=str(i), tags=('nueva' if f['nueva'] else 'igual',), values=(
                '☑' if f['nueva'] else '☐', f['nombre'], f['acc'], f['en_pac'], ('Nunca subida desde ACC' if f['primera'] else 'Nueva programación') if f['nueva'] else 'Ya está en PAC'))
        for a in avisos:
            self.log(a)
        if not self.filas:
            self.log('No hay cronogramas descargados de proyectos de PAC.')
        self.actualizar_boton()
        r.after(100, self.leer_cola)
        if auto is not None:
            r.after(500, lambda: self.automatico(auto))

    def log(self, texto):
        self.registro.configure(state='normal')
        self.registro.insert('end', texto + '\n')
        self.registro.see('end')
        self.registro.configure(state='disabled')
        if self.probar:
            print(texto, flush=True)

    def alternar(self, evento, fila=None):
        if self.subiendo:
            return
        fila = fila or self.tabla.identify_row(evento.y)
        if fila:
            self.marca[fila] = not self.marca[fila]
            self.tabla.set(fila, 'sel', '☑' if self.marca[fila] else '☐')
            self.actualizar_boton()

    def marcar_todas(self, valor):
        for fila in self.marca:
            if self.marca[fila] != valor:
                self.alternar(None, fila)

    def actualizar_boton(self):
        n = sum(self.marca.values())
        self.boton.configure(text=f'Subir a PAC ({n})', state='normal' if n else 'disabled')

    def automatico(self, numeros):
        self.marcar_todas(False)
        for n in numeros.split():
            self.alternar(None, str(int(n) - 1))
        self.subir()

    def subir(self):
        self.subiendo = True
        elegidas = [self.filas[int(i)] for i, v in self.marca.items() if v]
        self.boton.configure(state='disabled', text='Subiendo...')
        self.cerrar.configure(state='disabled')
        self.tabla.unbind('<Button-1>')
        self.log(f'Se subirán {len(elegidas)} con fecha de corte {self.corte}: ' + ', '.join(f['nombre'] for f in elegidas))
        threading.Thread(target=self.trabajar, args=(elegidas,), daemon=True).start()

    def trabajar(self, elegidas):
        fallas = 0
        for i, f in enumerate(elegidas, 1):
            fila = str(self.filas.index(f))
            self.cola.put(('estado', fila, 'Subiendo...'))
            self.cola.put(('log', f'[{i}/{len(elegidas)}] {f["nombre"]} ({f["slug"]})'))
            orden = [sys.executable.replace('pythonw.exe', 'python.exe'), '-u', os.path.join(AQUI, 'procesar_cronograma.py'),
                     f['ruta'], f['slug'], f['nombre'], SUBIDO_POR, '', self.corte]
            if self.probar:
                self.cola.put(('log', '   (prueba) no se escribe en PAC'))
                ok = True
            else:
                p = subprocess.Popen(orden, cwd=AQUI, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     creationflags=SIN_VENTANA, encoding='utf-8', errors='replace')
                for linea in p.stdout:
                    self.cola.put(('log', '   ' + linea.rstrip()))
                ok = p.wait() == 0
                if ok:  # para saber la proxima vez si es otra programacion
                    self.db.collection('cronogramasGenerales').document(f['slug']).set(
                        {'archivoSha': f['sha'], 'archivoOrigen': os.path.basename(f['ruta']),
                         'fechaAcc': f['fecha_acc'], 'versionAcc': f['version_acc']}, merge=True)
            fallas += not ok
            self.cola.put(('estado', fila, 'Subido ✔' if ok else 'FALLÓ: sigue la versión anterior'))
        self.cola.put(('fin', len(elegidas) - fallas, fallas))

    def leer_cola(self):
        try:
            while True:
                m = self.cola.get_nowait()
                if m[0] == 'log':
                    self.log(m[1])
                elif m[0] == 'estado':
                    self.tabla.set(m[1], 'estado', m[2])
                else:
                    self.log(f'\nListo: {m[1]} ' + ('simulado(s)' if self.probar else 'subido(s)') + f', {m[2]} con error.')
                    self.boton.configure(text='Terminado')
                    self.cerrar.configure(state='normal', text='Cerrar')
                    if self.auto_cerrar:
                        self.r.after(800, self.r.destroy)
        except queue.Empty:
            pass
        self.r.after(150, self.leer_cola)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--carpeta')
    ap.add_argument('--probar', action='store_true')
    ap.add_argument('--auto')
    a = ap.parse_args()
    if a.probar and sys.stdout:
        sys.stdout.reconfigure(encoding='utf-8')
    with open(CONFIG, encoding='utf-8') as f:
        carpeta = a.carpeta or json.load(f)['carpeta']
    import firebase_admin
    from firebase_admin import credentials, firestore
    firebase_admin.initialize_app(credentials.Certificate(os.environ['FIREBASE_SERVICE_ACCOUNT_JSON']))
    v = Ventana(firestore.client(), carpeta, date.today().isoformat(), a.probar, a.auto)
    v.auto_cerrar = a.auto is not None
    v.r.mainloop()


if __name__ == '__main__':
    try:
        main()
    except Exception as e:  # con pythonw no hay consola: el error se muestra en una ventana
        from tkinter import messagebox
        messagebox.showerror('Subir cronogramas a PAC', f'No se pudo abrir: {e}')
        raise
