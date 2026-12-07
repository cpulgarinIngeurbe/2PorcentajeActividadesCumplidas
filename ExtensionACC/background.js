// Al oprimir la extension: abrir la lista de proyectos de ACC y validar la
// sesion. Si no hay, se dan SEGUNDOS_INGRESO para que el usuario ingrese; la
// extension nunca ve ni guarda credenciales.
//
// Como se sabe si hay sesion: al cargar, ACC consulta URL_SESION. Con sesion
// responde 200; sin ella, 401 y la pagina se va a signin.autodesk.com.
const URL_PROYECTOS = 'https://acc.autodesk.com/projects';
// Proyecto CENTRO DE PROYECTOS: ahi estan las programaciones de todas las obras
const URL_SCHEDULE = 'https://acc.autodesk.com/build/schedule/projects/da96fe43-1ceb-4541-b5c0-b08c367c9190';
const URL_SESION = 'https://login.acc.autodesk.com/api/v1/authentication/refresh*';
const SEGUNDOS_INGRESO = 30; // minimo que permite chrome.alarms
const enACC = (url) => (url || '').startsWith('https://acc.autodesk.com/');
const enCurso = (rev) => rev.fase === 'validando' || rev.fase === 'esperando';
const enSchedule = (url) => (url || '').startsWith(URL_SCHEDULE);
const enProyectos = (url) => /^https:\/\/acc\.autodesk\.com\/projects\/?([?#]|$)/.test(url || '');

// Revision en curso: { tab, fase, rechazada }. Fases:
// validando > (esperando > vencida) > abriendo > revisando > terminada.
// El avance del recorrido va aparte, en storage.local (recorrido): revisar.js
// recarga la pagina tras cada programacion y sigue con la siguiente.
// Va en storage porque Chrome apaga este script mientras espera. Los cambios
// pasan por una cola para que dos eventos seguidos no se pisen.
let cola = Promise.resolve();
function conRevision(fn) {
  const turno = cola.then(async () => {
    const { revision } = await chrome.storage.session.get('revision');
    const nueva = await fn(revision || null);
    if (nueva) await chrome.storage.session.set({ revision: nueva });
  });
  cola = turno.catch((e) => console.error(e));
  return cola;
}

function avisar(insignia, color, texto, notificar, titulo = 'Cronogramas ACC') {
  chrome.action.setBadgeText({ text: insignia });
  chrome.action.setBadgeBackgroundColor({ color: color });
  chrome.action.setTitle({ title: texto });
  if (notificar) {
    // Se borra la anterior para que Windows vuelva a avisar
    chrome.notifications.clear('pac-acc', () => chrome.notifications.create('pac-acc', {
      type: 'basic', iconUrl: 'icons/logo.png', title: titulo, message: texto, priority: 2, requireInteraction: true
    }));
  }
}

async function mostrar(tab) {
  await chrome.windows.update(tab.windowId, { focused: true });
  await chrome.tabs.update(tab.id, { active: true });
}

// Clic en el aviso: ir a la pestaña de la revision
chrome.notifications.onClicked.addListener((id) => conRevision(async (rev) => {
  chrome.notifications.clear(id);
  const tab = rev && await chrome.tabs.get(rev.tab).catch(() => null);
  if (tab) await mostrar(tab);
  return null;
}));

// Lo unico que trae la pestaña al frente: hay que ingresar
async function esperarIngreso(rev) {
  await mostrar(await chrome.tabs.get(rev.tab));
  avisar('!', '#e65100', 'Inicia sesión en ACC: tienes ' + SEGUNDOS_INGRESO + ' segundos. La revisión sigue sola cuando ingreses.', true);
  chrome.alarms.create('ingreso', { delayInMinutes: SEGUNDOS_INGRESO / 60 });
  return { ...rev, fase: 'esperando', rechazada: false };
}

// Si la pagina se cierra por memoria o se queda quieta 3 minutos, se abre de
// nuevo y el recorrido sigue donde iba
async function vigilar(rev) {
  if (!rev || !['abriendo', 'revisando'].includes(rev.fase)) { chrome.alarms.clear('vigia'); return null; }
  const { recorrido } = await chrome.storage.local.get('recorrido');
  if ((recorrido && (recorrido.pausado || recorrido.esperaVista)) || Date.now() - rev.latido < 180000) return null;
  await chrome.tabs.update(rev.tab, { url: URL_SCHEDULE });
  return { ...rev, fase: 'abriendo', latido: Date.now() };
}

chrome.alarms.onAlarm.addListener((alarma) => conRevision(async (rev) => {
  if (alarma.name === 'vigia') return vigilar(rev);
  if (!rev || rev.fase !== 'esperando') return null;
  avisar('X', '#c62828', 'No se inició sesión en ' + SEGUNDOS_INGRESO + ' segundos. Ingresa a ACC y vuelve a oprimir la extensión.', true);
  return { ...rev, fase: 'vencida' };
}));

chrome.action.onClicked.addListener((origen) => conRevision(async (rev) => {
  // Si la pestaña sigue en el ingreso, se muestra esa y se reinicia el tiempo
  if (rev && (rev.fase === 'esperando' || rev.fase === 'vencida')) {
    const tab = await chrome.tabs.get(rev.tab).catch(() => null);
    if (tab && !enACC(tab.url)) return esperarIngreso(rev);
  }
  // Si ya esta trabajando, el clic muestra su pestaña (avance y boton Pausar)
  if (rev && (rev.fase === 'abriendo' || rev.fase === 'revisando')) {
    const tab = await chrome.tabs.get(rev.tab).catch(() => null);
    if (tab) { await mostrar(tab); return null; }
  }
  // Un recorrido sin terminar se retoma: lo ya descargado no se repite
  const { recorrido: r } = await chrome.storage.local.get('recorrido');
  const sigue = r && !r.terminado && Date.now() - r.inicio < 12 * 3600000;
  await chrome.storage.local.set({ recorrido: {
    inicio: sigue ? r.inicio : Date.now(), intentos: {}, sinLista: 0, pausado: false, terminado: false,
    hechos: sigue ? Object.fromEntries(Object.entries(r.hechos).filter(([, x]) => x.estado === 'OK' && x.fecha)) : {}
  } });
  avisar('...', '#1565c0', 'Validando la sesión de ACC');
  // Trabaja en una pestaña de fondo, en la misma ventana donde se oprimio el icono
  // y al lado de la actual. Se reutiliza la suya, salvo que el usuario la este usando
  const previa = origen && origen.id ? origen : (await chrome.tabs.query({ active: true, lastFocusedWindow: true }))[0];
  const lugar = previa ? { windowId: previa.windowId, index: previa.index + 1 } : {};
  let tab = rev && await chrome.tabs.get(rev.tab).catch(() => null);
  if (tab && !tab.active && enACC(tab.url)) {
    if (previa && tab.windowId !== previa.windowId) await chrome.tabs.move(tab.id, { windowId: previa.windowId, index: -1 });
    await chrome.tabs.update(tab.id, { url: URL_PROYECTOS });
  } else {
    tab = await chrome.tabs.create({ url: URL_PROYECTOS, active: false, ...lugar });
  }
  await chrome.tabs.update(tab.id, { autoDiscardable: false }); // que Chrome no la suspenda
  return { tab: tab.id, previa: previa && previa.id, fase: 'validando', rechazada: false };
}));

async function revisar(rev) {
  await chrome.scripting.executeScript({ target: { tabId: rev.tab }, files: ['revisar.js'] });
  return { ...rev, fase: 'revisando', latido: Date.now() };
}

// Con sesion: ir al Schedule de CENTRO DE PROYECTOS; al cargar se revisa
async function sesionLista(rev) {
  chrome.alarms.clear('ingreso');
  chrome.alarms.create('vigia', { periodInMinutes: 1 });
  avisar('...', '#1565c0', 'Sesión iniciada. Abriendo las programaciones');
  const tab = await chrome.tabs.get(rev.tab);
  // Tras el ingreso, el usuario vuelve a la pestaña en la que estaba
  if (rev.fase === 'esperando' && rev.previa) await chrome.tabs.update(rev.previa, { active: true }).catch(() => {});
  if (!enSchedule(tab.url)) await chrome.tabs.update(rev.tab, { url: URL_SCHEDULE });
  else if (tab.status === 'complete') return revisar(rev);
  return { ...rev, fase: 'abriendo', latido: Date.now() };
}

// Guardador local (equipo/guardar.py): Chrome no deja que una extension
// escriba fuera de la carpeta de descargas
async function alEquipo(msg) {
  let r;
  try {
    r = await chrome.runtime.sendNativeMessage('com.ingeurbe.pac_acc', msg);
  } catch (e) {
    throw new Error('No responde el guardador local. Ejecuta ExtensionACC/equipo/instalar.bat (' + e.message + ')');
  }
  if (!r.ok) throw new Error(r.error);
  return r;
}

async function guardar({ url, nombre }) {
  const res = await fetch(url);
  if (!res.ok) throw new Error('ACC respondió HTTP ' + res.status + ' al descargar');
  const bytes = new Uint8Array(await res.arrayBuffer());
  const TRAMO = 24 * 1024 * 1024; // Chrome limita cada mensaje a 64 MB
  const partes = Math.max(1, Math.ceil(bytes.length / TRAMO));
  let r;
  for (let parte = 0; parte < partes; parte++) {
    const t = bytes.subarray(parte * TRAMO, (parte + 1) * TRAMO);
    const trozos = [];
    for (let i = 0; i < t.length; i += 0x8000) trozos.push(String.fromCharCode(...t.subarray(i, i + 0x8000)));
    r = await alEquipo({ accion: 'guardar', nombre, parte, partes, total: bytes.length, base64: btoa(trozos.join('')) });
  }
  return r;
}

chrome.runtime.onMessage.addListener((msg, origen, responder) => {
  // Las esperas de revisar.js se cuentan aqui: en una pestaña oculta Chrome las frena
  if (msg.tipo === 'pausa') { setTimeout(() => responder(true), msg.ms); return true; }
  if (msg.tipo !== 'guardar' && msg.tipo !== 'probar') return;
  (msg.tipo === 'guardar' ? guardar(msg) : alEquipo({ accion: 'probar' }))
    .then(responder, (e) => responder({ ok: false, error: e.message }));
  return true; // la respuesta llega despues
});

// Avance y resultado de revisar.js
chrome.runtime.onMessage.addListener((msg, origen) => {
  conRevision(async (rev) => {
    if (!rev || !origen.tab || rev.tab !== origen.tab.id || rev.fase !== 'revisando') return null;
    if (msg.tipo === 'avance') { avisar(msg.insignia, '#1565c0', msg.texto); return { ...rev, latido: Date.now() }; }
    if (msg.tipo === 'recargar') { // pagina nueva = memoria libre
      if (/schedules\/[0-9a-f-]{36}/.test(origen.tab.url)) await chrome.tabs.update(rev.tab, { url: URL_SCHEDULE });
      else await chrome.tabs.reload(rev.tab);
      return { ...rev, fase: 'abriendo', latido: Date.now() };
    }
    if (msg.tipo === 'vista') {
      avisar('!', '#e65100', msg.texto, true);
      return { ...rev, latido: Date.now() };
    }
    if (msg.tipo !== 'fin') return null;
    chrome.alarms.clear('vigia');
    const bien = msg.resultados.length > 0 && msg.resultados.every((r) => r.estado === 'OK');
    avisar(bien ? 'OK' : '!', bien ? '#2e7d32' : '#e65100', msg.texto, true, bien ? 'Terminó la descarga de cronogramas' : 'Terminó, con novedades');
    if (msg.resultados.length) {
      await chrome.storage.local.set({ programaciones: msg.resultados, revisado: new Date().toISOString() });
    }
    // Con algo descargado, se abre la ventana para subirlo a PAC (pide confirmar)
    if (msg.resultados.some((r) => r.estado === 'OK')) {
      await alEquipo({ accion: 'publicar' })
        .then(() => avisar(bien ? 'OK' : '!', bien ? '#2e7d32' : '#e65100', msg.texto + ' Se abrió la ventana para subirlos a PAC.', true, 'Terminó la descarga: revisa la subida a PAC'))
        .catch((e) => avisar('!', '#e65100', msg.texto + ' No se pudo abrir la subida a PAC: ' + e.message, true, 'Terminó, con novedades'));
    }
    return { ...rev, fase: 'terminada' };
  });
});

chrome.webRequest.onCompleted.addListener((r) => {
  if (r.method === 'OPTIONS') return;
  conRevision(async (rev) => {
    if (!rev || rev.tab !== r.tabId || !enCurso(rev)) return null;
    if (r.statusCode >= 200 && r.statusCode < 300) return sesionLista(rev);
    return r.statusCode === 401 ? { ...rev, rechazada: true } : null;
  });
}, { urls: [URL_SESION] });

chrome.tabs.onUpdated.addListener((tabId, cambio, tab) => {
  if (cambio.url && cambio.url.startsWith('https://signin.autodesk.com/')) {
    conRevision(async (rev) => {
      if (!rev || rev.tab !== tabId || !['validando', 'abriendo', 'revisando'].includes(rev.fase)) return null;
      return esperarIngreso(rev);
    });
  }
  // revisar.js se ignora si ya esta corriendo en esa pagina
  if ((cambio.url || cambio.status === 'complete') && tab.status === 'complete' && enSchedule(tab.url)) {
    conRevision(async (rev) => (rev && rev.tab === tabId && ['abriendo', 'revisando'].includes(rev.fase) ? revisar(rev) : null));
  }
  // Respaldo: ACC cargo y sigue ahi sin haber rechazado la sesion
  if (cambio.status === 'complete' && enACC(tab.url)) {
    setTimeout(() => conRevision(async (rev) => {
      if (!rev || rev.tab !== tabId || !enCurso(rev) || rev.rechazada) return null;
      const t = await chrome.tabs.get(tabId).catch(() => null);
      return t && t.status === 'complete' && enACC(t.url) ? sesionLista(rev) : null;
    }), 8000);
  }
});

chrome.tabs.onRemoved.addListener((tabId) => conRevision(async (rev) => {
  if (!rev || rev.tab !== tabId) return null;
  avisar('', '#1565c0', 'Revisar cronogramas en ACC');
  await chrome.storage.session.remove('revision');
  return null;
}));
