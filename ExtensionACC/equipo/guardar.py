"""Guardador local: Chrome lo ejecuta cuando la extension le entrega un cronograma.
Guarda en la carpeta de config.json (la define instalar.bat). Solo escribe ahi."""
import base64, filecmp, json, os, re, shutil, struct, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
OLE = bytes.fromhex('D0CF11E0A1B11AE1')  # firma de un .mpp


def atender(msg):
    with open(os.path.join(AQUI, 'config.json'), encoding='utf-8') as f:
        cfg = json.load(f)
    carpeta = cfg['carpeta']
    if not os.path.isdir(carpeta):
        raise ValueError('No existe la carpeta ' + carpeta)
    if msg.get('accion') == 'probar':
        return {'carpeta': carpeta}
    if msg.get('accion') == 'publicar':
        # Abre la ventana de subida a PAC. Por explorer.exe: asi no se cierra
        # cuando Chrome termina este proceso
        bat = cfg.get('publicador', '')
        if not os.path.isfile(bat):
            raise ValueError('No se encontró publicar_descargas.bat. Ejecuta de nuevo instalar.bat.')
        subprocess.Popen(['explorer.exe', os.path.normpath(bat)])  # explorer exige barras de Windows
        return {}
    nombre = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', '-', msg['nombre']).strip(' .')[:120]
    if not nombre:
        raise ValueError('Nombre vacio')
    datos = base64.b64decode(msg['base64'], validate=True)
    # Chrome limita cada mensaje a 64 MB: el archivo llega por partes
    parte, partes = msg.get('parte', 0), msg.get('partes', 1)
    if parte == 0 and not datos.startswith(OLE):
        raise ValueError('Lo descargado no es un archivo de Project (.mpp)')
    destino = os.path.join(carpeta, nombre + '.mpp')
    temporal = os.path.join(AQUI, 'recibiendo.tmp')
    with open(temporal, 'wb' if parte == 0 else 'ab') as f:
        f.write(datos)
    if parte < partes - 1:
        return {}
    total = os.path.getsize(temporal)
    if total != msg.get('total', total):
        raise ValueError('El archivo llego incompleto')
    igual = os.path.exists(destino) and filecmp.cmp(temporal, destino, shallow=False)
    if not igual:
        # Se copia con otro nombre y se reemplaza al final: nunca queda a medias
        previo = destino + '.tmp'
        try:
            shutil.copyfile(temporal, previo)
            os.replace(previo, destino)
        except PermissionError:
            raise ValueError('No se pudo escribir ' + nombre + '.mpp. ¿Está abierto en Project?')
        finally:
            if os.path.exists(previo):
                os.remove(previo)
    os.remove(temporal)
    return {'archivo': nombre + '.mpp', 'bytes': total, 'igual': igual}


def main():
    largo = sys.stdin.buffer.read(4)
    if len(largo) < 4:
        return
    try:
        r = {'ok': True, **atender(json.loads(sys.stdin.buffer.read(struct.unpack('=I', largo)[0])))}
    except Exception as e:
        r = {'ok': False, 'error': str(e)}
    salida = json.dumps(r).encode()
    sys.stdout.buffer.write(struct.pack('=I', len(salida)) + salida)
    sys.stdout.buffer.flush()


if __name__ == '__main__':
    main()
