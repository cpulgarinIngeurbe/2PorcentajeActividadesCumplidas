"""Carga ExtensionACC en un navegador limpio y simula el clic en su icono.
1) ACC real sin sesion: debe quedar esperando el ingreso.
2) ACC simulado: ingreso, sesion ya iniciada, sesion vencida y respaldo.
3) Schedule simulado: recorrido de las programaciones de construccion.
Uso: python scripts/pruebas/probar_extension.py [--rapido]   (--rapido omite el ACC real)"""
import base64, json, os, struct, subprocess, sys, shutil, tempfile, time
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
EXT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ExtensionACC'))
CLIC = "() => chrome.action.onClicked.dispatch({})"
FASE = "async () => ((await chrome.storage.session.get('revision')).revision || {}).fase || null"
sim = {'sesion': False, 'consulta': True, 'obras': True}
ACC = '''<h1>ACC</h1><script>if(%s)fetch("https://login.acc.autodesk.com/api/v1/authentication/refresh",{credentials:"include"})
.then(r=>{if(r.status==401)setTimeout(()=>location="https://signin.autodesk.com/?flowId=x",500)})</script>'''

LISTA = 'https://acc.autodesk.com/build/schedule/projects/' + 'da96fe43-1ceb-4541-b5c0-b08c367c9190'
NOMBRES = ['Treze - Construcción', 'Compras', 'TERRA CONSTRUCCION', 'Treze - Construcción', 'Diseños', 'Construcción_Cortezza bloqueada', 'Construccion_Porto', 'Construccion_Terrazas', 'Compras Piazza', 'Construccion_Piazza_prueba']
# Aplicacion de una pagina: al volver, la lista tarda en aparecer, como en ACC
SCHED = """<button data-testid="TimelinesView__toolbar-viewMode--list" onclick="L=1;ver()">lineas</button><div id=r></div><script>let L=0;const N=%s,base=location.pathname;
function ver(){const m=location.pathname.match(/schedules\\/(.+)/);r.innerHTML='';setTimeout(()=>{r.innerHTML=m?'<b data-testid="ScheduleHeaderCaption__version" onclick="menu()">v1</b><div id=m></div>':!L?'tarjetas':
N.map((n,i)=>'<div class="HomePageNameCell__inline-edit-wrapper" onclick="abrir('+i+')"> '+n+' </div>').join('')},700)}
function menu(){const c=(v,f,x,k)=>'<div data-testid=VersionCard-'+v+'><p>v'+v+'</p><p>'+f+'</p>'+x+'<p>Created by Control on Jan 9, 2025</p><button onclick=bajar('+k+')><svg data-testid=download width=9 height=9></svg></button></div>';
setTimeout(()=>m.innerHTML='<div data-testid=VersionLogPanel__panel>'+c(1,'Nov 3, 2026, 9:15 AM','',0)+c(2,'Dec 4, 2026, 4:04 PM','<i>Current</i>',1)+'</div>',300)}
function bajar(ok){setTimeout(()=>{const a=document.createElement('a');a.href='https://cdn.us.oss.api.autodesk.com/'+(ok?location.pathname.slice(-36):'00000002-vieja');document.body.append(a);a.click();a.remove()},400)}
function abrir(i){if(N[i].includes('bloqueada'))return;history.pushState({},'',base+'/schedules/0000000'+i+'-1111-1111-1111-000000000000');ver()}
onpopstate=ver;ver()</script>"""

def responder(r):
    u = r.request.url
    if '--ver' in sys.argv: print('   ', round(time.time() % 1000, 1), sim, u[:90])
    if 'authentication/refresh' in u:
        r.fulfill(status=200 if sim['sesion'] else 401, body='{}', headers={
            'Access-Control-Allow-Origin': 'https://acc.autodesk.com', 'Access-Control-Allow-Credentials': 'true'})
    elif 'signin.' in u: r.fulfill(body='<h1>Ingreso</h1>', content_type='text/html')
    elif '/build/schedule/' in u: r.fulfill(body=ACC % ('true' if sim['consulta'] else 'false') + SCHED % json.dumps(NOMBRES if sim['obras'] else ['Compras']), content_type='text/html; charset=utf-8')
    else: r.fulfill(body=ACC % ('true' if sim['consulta'] else 'false'), content_type='text/html')

with sync_playwright() as p, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as perfil:
    ctx = p.chromium.launch_persistent_context(perfil, channel='chromium', headless=True,
        ignore_default_args=['--disable-extensions'],
        args=['--disable-extensions-except=' + EXT, '--load-extension=' + EXT])
    ctx.on('close', lambda *_: print('navegador cerrado'))
    sw = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event('serviceworker', timeout=15000)
    base = ctx.pages[0]
    def pestanas(): return [x for x in ctx.pages if 'autodesk.com' in x.url]
    def espera(nombre, fase, seg=8):
        t = time.time()
        while time.time() - t < seg and sw.evaluate(FASE) != fase: base.wait_for_timeout(200)
        f = sw.evaluate(FASE); n = pestanas()
        print('OK   ' if f == fase and len(n) <= 1 else 'FALLA', nombre, '->', f, round(time.time() - t, 1), 's', [x.url[:45] for x in n],
              sw.evaluate("() => chrome.action.getBadgeText({})"))
    if '--rapido' not in sys.argv:
        sw.evaluate(CLIC); espera('ACC real sin sesion', 'esperando', 25)
        base.wait_for_timeout(9000); espera('ACC real: sigue esperando', 'esperando')
        espera('a los 30 s sin ingresar se detiene', 'vencida', 40)
        sw.evaluate(CLIC); espera('otro clic: misma pestaña, nuevo tiempo', 'esperando')
        pestanas()[0].close(); espera('cerrar la pestaña cancela', None)

    ctx.route('https://*.autodesk.com/**', responder)
    # Chrome real -> guardador: aqui se prueba guardar.py con los mismos mensajes, sin registrarlo en Windows
    equipo = perfil + '/equipo'; carpeta = perfil + '/Programación control'; os.makedirs(equipo); os.makedirs(carpeta)
    shutil.copy(EXT + '/equipo/guardar.py', equipo)
    json.dump({'carpeta': carpeta}, open(equipo + '/config.json', 'w', encoding='utf-8'))
    def nativo(m):
        b = json.dumps(m).encode()
        o = subprocess.run([sys.executable, '-I', '-u', equipo + '/guardar.py'], input=struct.pack('=I', len(b)) + b, capture_output=True).stdout
        return json.loads(o[4:])
    bajadas = []; ctx.on('page', lambda g: g.on('download', lambda d: bajadas.append(d.url)))
    sw.evaluate('''() => { self.pend = []; chrome.runtime.sendNativeMessage = (h, m) => new Promise(r => pend.push({ m, r }));
      self.fetch = async (u) => new Response(u.includes('00000002-') ? '<html>error' : new Uint8Array([0xD0,0xCF,0x11,0xE0,0xA1,0xB1,0x1A, 0xE1, ...new Array(90000).fill(+u.split('/').pop()[7])])); }''')
    evaluar = sw.evaluate
    def con_equipo(e, *a):
        for m in evaluar("() => self.pend.filter(p => !p.v).map(p => (p.v = 1, p.m))"):
            evaluar("(x) => pend.find(p => p.v === 1).r(x) || (pend.find(p => p.v === 1).v = 2)", nativo(m))
        return evaluar(e, *a)
    sw.evaluate = con_equipo
    sw.evaluate("() => chrome.storage.local.set({ ritmo: 0.2 })")
    LISTO = ['Treze - Construcción|0|OK', 'TERRA CONSTRUCCION|2|NO DESCARGÓ: Lo descargado no es un archivo de Project (.mpp)', 'Treze - Construcción|3|OK', 'Construcción_Cortezza bloqueada||NO ABRIÓ']
    R = "async () => ((await chrome.storage.local.get('programaciones')).programaciones || []).map(p => [p.nombre, p.id && p.id[7], p.estado].join('|'))"
    sw.evaluate(CLIC); espera('simulado sin sesion', 'esperando', 25)
    sim['sesion'] = True
    pestanas()[0].goto('https://acc.autodesk.com/otra')
    def hasta_texto(t, seg=20):
        fin = time.time() + seg
        while time.time() < fin:
            sw.evaluate(FASE)
            g = pestanas()[0]
            if g.locator('#pac-acc-panel').count() and t in g.inner_text('#pac-acc-panel'): return True
            base.wait_for_timeout(150)
        return False
    def en_detalle():
        fin = time.time() + 25
        while '/schedules/' not in pestanas()[0].url and time.time() < fin: sw.evaluate(FASE); base.wait_for_timeout(80)
    ok = hasta_texto('Descargando 1 de 4'); en_detalle(); pestanas()[0].click('#pac-acc-panel >> text=Pausar')
    ok = ok and hasta_texto('se pausará') and hasta_texto('En pausa: 1 de 4'); antes = pestanas()[0].inner_text('#pac-acc-panel')
    base.wait_for_timeout(4000); ok = ok and antes == pestanas()[0].inner_text('#pac-acc-panel') and sw.evaluate("() => chrome.action.getBadgeText({})") == 'II'
    pestanas()[0].click('#pac-acc-panel >> text=Continuar'); ok = ok and hasta_texto('Descargando 2 de 4', 15)
    print('OK   ' if ok else 'FALLA', 'pausa al terminar la actual y continua')
    # A mitad de una descarga la pagina muere: recargarla, o el vigia, retoman sin repetir
    g = pestanas()[0]; en_detalle(); g.reload()
    ok = hasta_texto('Descargando 2 de 4', 50)
    print('OK   ' if ok and '✔ Treze - Construcción → Treze_2026-12-04_v2.mpp · v2' in g.inner_text('#pac-acc-panel') else 'FALLA', 'recargar a mitad: retoma')
    g.goto('about:blank')
    sw.evaluate('''async () => { const { revision } = await chrome.storage.session.get('revision');
      await chrome.storage.session.set({ revision: { ...revision, latido: 0 } }); chrome.alarms.onAlarm.dispatch({ name: 'vigia' }); }''')
    base.wait_for_timeout(1500)
    espera('el usuario ingresa y recorre la lista', 'terminada', 90)
    res = sw.evaluate(R); print('OK   ' if res == LISTO else 'FALLA', res)
    print(pestanas()[0].inner_text('#pac-acc-panel').replace(chr(10), ' / '))
    t = pestanas()[0].inner_text('#pac-acc-panel'); print('OK   ' if 'No encontradas: Albura, Nativa, Piazza, Alcazar.' in t else 'FALLA', 'avisa las obras que no estan')
    f = sorted(os.listdir(carpeta)); print('OK   ' if f == ['Treze (2)_2026-12-04_v2.mpp', 'Treze_2026-12-04_v2.mpp'] and not bajadas else 'FALLA', 'carpeta:', f, 'ventanas de Chrome:', bajadas)
    sim['obras'] = False
    sw.evaluate(CLIC); base.wait_for_timeout(1500); espera('sin construccion: avisa y termina', 'terminada', 30)
    res = sw.evaluate(R); print('OK   ' if res == LISTO else 'FALLA', 'conserva el resultado anterior')
    sim['sesion'] = False
    sw.evaluate(CLIC); espera('sesion vencida', 'esperando')
    pestanas()[0].close(); sim.update(consulta=False, obras=True)
    sw.evaluate(CLIC); espera('respaldo si ACC no consulta la sesion', 'terminada', 90)
    t = pestanas()[0].inner_text('#pac-acc-panel'); print('OK   ' if t.count('igual a la ya descargada') == 2 else 'FALLA', 'segunda descarga: sin cambios')
    ctx.close()
