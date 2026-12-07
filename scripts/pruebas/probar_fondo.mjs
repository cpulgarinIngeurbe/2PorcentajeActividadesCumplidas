// Prueba la extension en una pestaña OCULTA de verdad (Playwright las simula visibles):
// Chromium normal, con sus frenos a pestañas de fondo, y un ACC local.
// Uso: node scripts/pruebas/probar_fondo.mjs   (~2 min, en una ventana fuera de la pantalla)
import { spawn, execFileSync } from 'child_process';
import fs from 'fs'; import os from 'os'; import path from 'path'; import https from 'https';
const raiz = path.resolve(import.meta.dirname, '../..');
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pacfondo-'));
const pw = path.join(process.env.LOCALAPPDATA, 'ms-playwright');
const exe = path.join(pw, fs.readdirSync(pw).filter((d) => /^chromium-\d+$/.test(d)).sort().pop(), 'chrome-win64/chrome.exe');
execFileSync('openssl', ['req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '2', '-subj', '/CN=localhost', '-keyout', 'k.pem', '-out', 'c.pem'],
  { cwd: tmp, stdio: 'ignore', env: { ...process.env, MSYS_NO_PATHCONV: '1' } });
const NOMBRES = ['Construcción_Albura', 'Treze_Construcción', 'Construccion_Nativa', 'Construccion_Porto'];
const ocultas = [];
const pagina = `<!doctype html><meta charset=utf-8><div id=r></div><script>
const N=${JSON.stringify(NOMBRES)},base='/build/schedule/projects/da96fe43-1ceb-4541-b5c0-b08c367c9190';
const pinta=(f,n=20)=>requestAnimationFrame(()=>n?pinta(f,n-1):f()); // 20 cuadros, como una animacion
fetch('https://login.acc.autodesk.com/api/v1/authentication/refresh',{credentials:'include'});
fetch('/oculta?'+document.hidden);
function ver(){if(!location.pathname.startsWith(base))return;const m=location.pathname.includes('/schedules/');r.innerHTML='';pinta(()=>{r.innerHTML=m?
'<b data-testid="ScheduleHeaderCaption__version" onclick="menu()">v1</b><div id=m></div>':
N.map((n,i)=>'<div class="HomePageNameCell__inline-edit-wrapper" onclick="abrir('+i+')">'+n+'</div>').join('')})}
function menu(){pinta(()=>{m.innerHTML='<div data-testid=VersionCard-1><p>v1</p><p>Dec 4, 2026, 4:04 PM</p><i>Current</i><svg data-testid=download onclick=bajar()></svg></div>'})}
function bajar(){const a=document.createElement('a');a.href='https://cdn.us.oss.api.autodesk.com/x.mpp';document.body.append(a);a.click();a.remove()}
function abrir(i){history.pushState({},'',base+'/schedules/0000000'+i+'-1111-1111-1111-000000000000');ver()}
ver()</script>`;
const srv = https.createServer({ key: fs.readFileSync(tmp + '/k.pem'), cert: fs.readFileSync(tmp + '/c.pem') }, (q, s) => {
  if (q.url.startsWith('/oculta')) { ocultas.push(q.url.split('?')[1]); return s.end(); }
  if (q.headers.host.startsWith('login')) return s.writeHead(200, { 'Access-Control-Allow-Origin': 'https://acc.autodesk.com', 'Access-Control-Allow-Credentials': 'true' }).end('{}');
  if (q.headers.host.startsWith('cdn')) return s.end(Buffer.concat([Buffer.from('D0CF11E0A1B11AE1', 'hex'), Buffer.alloc(1e6)]));
  s.writeHead(200, { 'Content-Type': 'text/html' }).end(pagina);
});
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const ext = path.join(raiz, 'ExtensionACC');
const nav = spawn(exe, ['--user-data-dir=' + tmp + '/perfil', '--remote-debugging-port=0', '--no-first-run', '--window-position=-3000,0', '--no-default-browser-check', '--ignore-certificate-errors',
  '--load-extension=' + ext, '--disable-extensions-except=' + ext,
  '--host-resolver-rules=MAP *.autodesk.com 127.0.0.1:' + srv.address().port, 'data:text/html,<h1>Prueba: el usuario trabaja aqui</h1>'], { stdio: 'ignore' });
const dormir = (ms) => new Promise((r) => setTimeout(r, ms));
let ok = false;
try {
  const f = tmp + '/perfil/DevToolsActivePort';
  for (let i = 0; i < 60 && !fs.existsSync(f); i++) await dormir(500);
  const puerto = fs.readFileSync(f, 'utf8').split('\n')[0];
  let nuestra = null; // Chromium trae otras extensiones: la nuestra se reconoce por el nombre
  async function sw(expr) {
    const ts = (await (await fetch('http://127.0.0.1:' + puerto + '/json/list')).json()).filter((x) => x.type === 'service_worker' && x.url.endsWith('/background.js'));
    if (!nuestra) for (const t of ts) if (/Cronogramas/.test(await evaluar(t, 'chrome.runtime.getManifest().name'))) nuestra = t.url;
    const t = ts.find((x) => x.url === nuestra);
    return t ? evaluar(t, expr) : null;
  }
  async function evaluar(t, expr) {
    const ws = new WebSocket(t.webSocketDebuggerUrl);
    await new Promise((r, e) => { ws.onopen = r; ws.onerror = e; });
    const res = new Promise((r) => { ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id) r(d); }; });
    ws.send(JSON.stringify({ id: 1, method: 'Runtime.evaluate', params: { expression: expr, awaitPromise: true, returnByValue: true } }));
    const v = await res; ws.close();
    if (!v.result) { if (process.argv.includes('--ver')) console.log(JSON.stringify(v).slice(0, 200)); return null; }
    if (v.result.exceptionDetails) throw new Error(JSON.stringify(v.result.exceptionDetails).slice(0, 300));
    return v.result.result.value;
  }
  for (let i = 0; i < 30 && !(await sw('1')); i++) await dormir(500);
  await sw(`chrome.runtime.sendNativeMessage = async (h, m) => m.accion === 'probar' ? { ok: true, carpeta: 'X' } : { ok: true, archivo: m.nombre + '.mpp', bytes: m.total, igual: false };
    self.avisos = []; const crear = chrome.notifications.create.bind(chrome.notifications); chrome.notifications.create = (i, o) => { avisos.push(o.title + ': ' + o.message); return crear(i, o); };
    // Dos ventanas: el clic es en la primera, aunque la ultima abierta sea la otra
    (async () => { const [t] = await chrome.tabs.query({ active: true }); await chrome.windows.create({ url: 'about:blank', state: 'minimized' });
      self.origen = t; chrome.action.onClicked.dispatch(t); })()`);
  const t0 = Date.now();
  let e;
  do {
    await dormir(3000);
    e = await sw(`(async () => { const { revision: r } = await chrome.storage.session.get('revision'); const { recorrido: c } = await chrome.storage.local.get('recorrido');
      const t = r && await chrome.tabs.get(r.tab); return { fase: r && r.fase, activa: t && t.active, misma: t && t.windowId === self.origen.windowId && t.index === self.origen.index + 1, ventanas: (await chrome.windows.getAll()).length, vista: c && c.esperaVista, hechos: c && Object.values(c.hechos).map((x) => x.archivo || x.estado), avisos: self.avisos }; })()`);
    if (process.argv.includes('--ver')) console.log(Math.round((Date.now() - t0) / 1000), JSON.stringify(e));
  } while (e.fase !== 'terminada' && !e.vista && Date.now() - t0 < 240000);
  ok = e.fase === 'terminada' && !e.activa && e.misma && e.ventanas === 2 && e.hechos.length === 3 && e.hechos.every((h) => h.endsWith('_2026-12-04_v1.mpp')) && ocultas.length > 3 && ocultas.every((x) => x === 'true');
  console.log(ok ? 'OK' : 'FALLA', Math.round((Date.now() - t0) / 1000) + ' s', JSON.stringify(e), 'cargas ocultas:', ocultas.filter((x) => x === 'true').length + '/' + ocultas.length);
} finally {
  nav.kill(); srv.close(); srv.closeAllConnections(); await dormir(1500);
  try { fs.rmSync(tmp, { recursive: true, force: true }); } catch {}
}
process.exit(ok ? 0 : 1);
