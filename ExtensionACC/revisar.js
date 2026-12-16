// Se inyecta en ACC Build > Schedule. Recorre la lista de programaciones, entra
// a las que dicen "construccion" y descarga su .mpp. No modifica nada en ACC.
//
// Hace una programacion por carga de pagina: ACC acumula en memoria cada una que
// se abre y con muchas seguidas Chrome cierra la pestaña ("Out of Memory").
void (async () => {
  if (window.pacActivo) return;
  window.pacActivo = true;
  const { recorrido, ritmo = 1 } = await chrome.storage.local.get(['recorrido', 'ritmo']);
  recorrido.esperaVista = false;
  const guardarAvance = () => chrome.storage.local.set({ recorrido });
  // Obras que se descargan y su identificador (slug) en PAC, que es el nombre del
  // archivo. Debe ser identico al de PAC, con sus mayusculas. Para agregar o quitar, editar esta lista. No importan
  // tildes, mayusculas ni letras dobles (Cortteza = Cortezza).
  const PAC = {
    Albura: 'proyectoalbura', Cortteza: 'proyectocortezza', Treze: 'Treze',
    Nativa: 'Nativa', Terra: 'Terra', Piazza: 'Piazza', Alcazar: 'Alcazar'
  };
  const OBRAS = Object.keys(PAC);
  const simple = (t) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/([a-z])\1+/g, '$1');
  // Sin otra letra despues: "Terra" no debe traer "Terrazas"
  const esDe = (nombre, obra) => new RegExp(simple(obra) + '(?![a-z])').test(simple(nombre));
  // Las copias de prueba (Construccion_Piazza_prueba) no se descargan
  const sirve = (n) => simple(n).includes(simple('construccion')) && !simple(n).includes('prueba') && OBRAS.some((o) => esDe(n, o));
  const ID = /schedules\/([0-9a-f-]{36})/;
  const reloj = (ms) => new Promise((r) => setTimeout(r, ms));
  const pausa = (ms) => (document.hidden ? chrome.runtime.sendMessage({ tipo: 'pausa', ms }).catch(() => reloj(ms)) : reloj(ms));
  // En segundo plano, marca los cuadros con que ACC dibuja (ver oculta.js)
  (async () => {
    for (; !recorrido.terminado; await pausa(document.hidden ? 50 : 1000)) {
      if (document.hidden) document.dispatchEvent(new Event('pac-cuadro'));
    }
  })();
  const calma = (seg) => pausa(seg * 1000 * ritmo); // ritmo de una persona
  // Espera a que se cumpla algo, en vez de un tiempo fijo
  async function hasta(fn, seg) {
    if (document.hidden) seg *= 2; // en segundo plano todo tarda mas
    for (const fin = Date.now() + seg * 1000; Date.now() < fin; await pausa(250)) {
      const v = fn();
      if (v) return v;
    }
    return null;
  }
  const celdas = () => [...document.querySelectorAll('div.HomePageNameCell__inline-edit-wrapper')];
  const nombreDe = (e) => e.textContent.trim().normalize('NFC');

  // El boton de descarga es un icono SVG, que no tiene .click()
  const oprimir = (el) => el.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, view: window }));
  const prueba = (id) => document.querySelector('[data-testid="' + id + '"]');

  // "Dec 4, 2026, 4:04 PM" (o "4 dic 2026") -> "2026-12-04". Es la primera fecha
  // de la tarjeta: cuando se subio la version.
  const MESES = { jan: 1, ene: 1, feb: 2, mar: 3, apr: 4, abr: 4, may: 5, jun: 6, jul: 7, aug: 8, ago: 8, sep: 9, oct: 10, nov: 11, dec: 12, dic: 12 };
  function fechaDe(texto) {
    const en = texto.match(/([A-Z][a-z]{2})[a-z]*\.? (\d{1,2}), (\d{4})/);
    const es = texto.match(/(\d{1,2}) (?:de )?([a-z]{3})[a-z]*\.?,? (?:de )?(\d{4})/i);
    const [mes, dia, anio] = en && !(es && es.index < en.index) ? [en[1], en[2], en[3]] : es ? [es[2], es[1], es[3]] : [];
    const m = mes && MESES[mes.toLowerCase()];
    return m ? anio + '-' + String(m).padStart(2, '0') + '-' + dia.padStart(2, '0') : null;
  }

  // Textos separados por espacio: textContent pegaria "v3" con "4 dic"
  function textoDe(el) {
    const partes = [];
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    while (w.nextNode()) partes.push(w.currentNode.data);
    return partes.join(' ');
  }

  // Algo no aparecio con la pestaña oculta: quiza ACC necesita estar a la vista.
  // Se avisa, se espera a que la abran y se reintenta, sin contarlo como fallo.
  async function pedirVista() {
    recorrido.esperaVista = true;
    await guardarAvance();
    const texto = 'ACC no respondió en segundo plano. Haz clic aquí para abrir su pestaña; seguirá sola.';
    titulo.textContent = texto;
    chrome.runtime.sendMessage({ tipo: 'vista', texto });
    while (document.hidden) await pausa(1000);
    recorrido.esperaVista = false;
    await guardarAvance();
    chrome.runtime.sendMessage({ tipo: 'recargar' });
  }
  const dePantalla = (texto) => Object.assign(new Error(texto), { pantalla: true });

  // Tarjeta de la version vigente ("Current") en el panel de versiones
  function versionVigente() {
    const tarjetas = [...document.querySelectorAll('[data-testid^="VersionCard-"]')].filter((t) => fechaDe(textoDe(t)));
    const vigente = tarjetas.length === 1 ? tarjetas[0] : tarjetas.find((t) => /Current|Actual|Vigente/.test(textoDe(t)));
    if (!vigente) return null;
    const botones = [...document.querySelectorAll('[data-testid="download"]')];
    const boton = vigente.querySelector('[data-testid="download"]') ||
      (botones.length === tarjetas.length ? botones[tarjetas.indexOf(vigente)] : null);
    return boton && { boton, fecha: fechaDe(textoDe(vigente)), version: (textoDe(vigente).match(/v\d+/i) || [''])[0] };
  }

  // Con la programacion abierta: version > descargar. ACC entrega el archivo con
  // un enlace que crea y oprime el mismo; se toma su direccion y se cancela ese
  // clic para que Chrome no pregunte donde guardar.
  async function descargar(slug) {
    const version = await hasta(() => prueba('ScheduleHeaderCaption__version'), 20);
    if (!version) throw dePantalla('no apareció la versión');
    let url = null;
    let vigente = null;
    const captar = (ev) => {
      const a = ev.target.closest?.('a[href]');
      if (!a || !(a.hasAttribute('download') || a.hostname.endsWith('.oss.api.autodesk.com'))) return;
      ev.preventDefault();
      url = a.href;
    };
    window.addEventListener('click', captar, true);
    await calma(4);
    try {
      oprimir(version);
      if (!await hasta(versionVigente, 15)) throw dePantalla('no se pudo leer la versión vigente y su fecha');
      await calma(2);
      vigente = versionVigente(); // se lee de nuevo: el panel pudo redibujarse
      if (!vigente) throw dePantalla('el panel de versiones se cerró');
      oprimir(vigente.boton);
      if (!await hasta(() => url, 60)) throw dePantalla('ACC no entregó el archivo');
    } finally {
      window.removeEventListener('click', captar, true);
    }
    const r = await chrome.runtime.sendMessage({ tipo: 'guardar', url, nombre: slug + '_' + vigente.fecha + (vigente.version ? '_' + vigente.version.toLowerCase() : '') });
    if (!r.ok) throw new Error(r.error);
    return { version: vigente.version, fecha: vigente.fecha, archivo: r.archivo, bytes: r.bytes, igual: r.igual };
  }

  document.getElementById('pac-acc-panel')?.remove();
  const panel = document.createElement('div');
  panel.id = 'pac-acc-panel';
  panel.style.cssText = 'position:fixed;right:16px;bottom:16px;z-index:2147483647;max-width:420px;max-height:60vh;overflow:auto;' +
    'background:#fff;color:#222;border:1px solid #bbb;border-radius:8px;box-shadow:0 4px 16px rgba(0,0,0,.25);padding:12px 14px;font:13px/1.5 Arial,sans-serif';
  const titulo = document.createElement('b');
  const lista = document.createElement('div');
  const cerrar = document.createElement('button');
  cerrar.textContent = 'Cerrar';
  cerrar.style.cssText = 'margin-top:8px;cursor:pointer';
  cerrar.onclick = () => panel.remove();
  cerrar.hidden = true; // solo al terminar: antes esconderia el boton de pausa
  // La pausa se aplica entre programaciones, para no cortar una descarga
  const botonPausa = document.createElement('button');
  botonPausa.style.cssText = cerrar.style.cssText;
  botonPausa.textContent = recorrido.pausado ? 'Continuar' : 'Pausar';
  botonPausa.hidden = true;
  botonPausa.onclick = () => {
    recorrido.pausado = !recorrido.pausado;
    guardarAvance();
    botonPausa.textContent = recorrido.pausado ? 'Continuar' : 'Pausar';
    if (recorrido.pausado) titulo.textContent += ' — se pausará al terminar esta';
    else titulo.textContent = titulo.textContent.replace(' — se pausará al terminar esta', '');
  };
  panel.append(titulo, lista, botonPausa, cerrar);
  document.body.append(panel);
  const linea = (t) => { const d = document.createElement('div'); d.textContent = t; lista.append(d); };
  const avance = (texto, insignia) => {
    titulo.textContent = texto;
    chrome.runtime.sendMessage({ tipo: 'avance', texto, insignia });
  };
  const fin = async (datos, texto) => {
    recorrido.terminado = true;
    await guardarAvance();
    botonPausa.hidden = true;
    cerrar.hidden = false;
    titulo.textContent = texto;
    chrome.runtime.sendMessage({ tipo: 'fin', texto, ...datos });
  };

  try {
    const equipo = await chrome.runtime.sendMessage({ tipo: 'probar' });
    if (!equipo.ok) return fin({ resultados: [] }, equipo.error);
    avance('Buscando la lista de programaciones...', '...');
    // Vista por lineas: si el boton no aparece, se sigue con la vista que haya
    const boton = (id) => document.querySelector('[data-testid="TimelinesView__toolbar-' + id + '"]');
    await hasta(() => boton('viewMode--list') || celdas().length, 40);
    (await hasta(() => boton('viewMode--list'), 5))?.click();
    let hay = await hasta(() => celdas().length, 15);
    if (!hay && boton('groups--schedules')) { // quedo en otra pestaña de Schedule
      boton('groups--schedules').click();
      hay = await hasta(() => celdas().length, 15);
    }
    if (!hay) {
      if (document.hidden && recorrido.sinLista) return pedirVista();
      recorrido.sinLista++;
      await guardarAvance();
      if (recorrido.sinLista < 3) return chrome.runtime.sendMessage({ tipo: 'recargar' });
      return fin({ resultados: Object.values(recorrido.hechos) }, 'No apareció la lista de programaciones en esta página.');
    }
    recorrido.sinLista = 0;
    // La lista puede llegar por partes: se sigue cuando deja de crecer
    for (let antes = -1; antes !== celdas().length; await pausa(1500)) antes = celdas().length;

    const urlLista = location.href;
    const total = celdas().length;
    // "orden" distingue programaciones con el mismo nombre
    const vistos = {};
    const objetivos = celdas().map(nombreDe).filter(sirve)
      .map((nombre) => {
        const slug = PAC[OBRAS.find((b) => esDe(nombre, b))];
        const orden = (vistos['n:' + nombre] = (vistos['n:' + nombre] ?? -1) + 1);
        const n = (vistos['s:' + slug] = (vistos['s:' + slug] || 0) + 1);
        // Si una obra tiene varias programaciones, la segunda es "slug (2)"
        return { nombre, orden, archivo: n > 1 ? slug + ' (' + n + ')' : slug };
      });
    if (!objetivos.length) return fin({ resultados: [] }, 'Ninguna de las ' + total + ' programaciones de esta página es de construcción de ' + OBRAS.join(', ') + '.');
    const faltan = OBRAS.filter((b) => !objetivos.some((o) => esDe(o.nombre, b)));
    if (faltan.length) linea('⚠ Sin programación de construcción en la lista: ' + faltan.join(', '));

    const { hechos, intentos } = recorrido;
    const clave = (o) => o.archivo;
    const mostrar = (r) => linea(r.estado === 'OK'
      ? '✔ ' + r.nombre + ' → ' + r.archivo + ' · ' + r.version + ' · ' + Math.ceil(r.bytes / 1024) + ' KB' + (r.igual ? ' · igual a la ya descargada' : '')
      : '✖ ' + r.nombre + ' (' + r.estado + ')');
    for (const o of objetivos) {
      // Si ACC ya se cerro dos veces al abrirla, se salta
      if (!hechos[clave(o)] && intentos[clave(o)] >= 2) hechos[clave(o)] = { nombre: o.nombre, id: null, url: null, estado: 'NO DESCARGÓ: ACC se cerró al abrirla' };
      if (hechos[clave(o)]) mostrar(hechos[clave(o)]);
    }
    const i = objetivos.findIndex((o) => !hechos[clave(o)]);
    if (i < 0) {
      const resultados = objetivos.map((o) => hechos[clave(o)]);
      const ok = resultados.filter((r) => r.estado === 'OK').length;
      return fin({ resultados }, ok + ' de ' + resultados.length + ' programaciones de construcción descargadas (' + total + ' en la lista).' + (faltan.length ? ' No encontradas: ' + faltan.join(', ') + '.' : '') + ' Carpeta: ' + equipo.carpeta);
    }

    const { nombre, orden, archivo } = objetivos[i];
    const listas = objetivos.filter((o) => hechos[clave(o)]).length;
    botonPausa.hidden = false;
    if (!recorrido.pausado) {
      avance('Descargando ' + (listas + 1) + ' de ' + objetivos.length + ': ' + nombre, (listas + 1) + '/' + objetivos.length);
      await calma(3);
    }
    if (recorrido.pausado) {
      avance('En pausa: ' + listas + ' de ' + objetivos.length + ' listas. Sigue: ' + nombre, 'II');
      while (recorrido.pausado) await pausa(250);
      // Pagina nueva: durante la pausa pudieron navegar o vencerse la sesion
      return chrome.runtime.sendMessage({ tipo: 'recargar' });
    }
    intentos[clave(objetivos[i])] = (intentos[clave(objetivos[i])] || 0) + 1;
    await guardarAvance();

    const el = celdas().filter((e) => nombreDe(e) === nombre)[orden];
    let r = { nombre, id: null, url: null, estado: 'NO ENCONTRADO' };
    let pantalla = false;
    if (el) {
      el.scrollIntoView({ block: 'center' });
      el.click();
      const entro = await hasta(() => location.href !== urlLista && ID.test(location.href), 15);
      r = entro ? { nombre, id: location.href.match(ID)[1], url: location.href, estado: 'OK' } : { ...r, estado: 'NO ABRIÓ' };
      pantalla = !entro;
      if (entro) {
        try {
          Object.assign(r, await descargar(archivo));
        } catch (e) {
          r.estado = 'NO DESCARGÓ: ' + e.message;
          pantalla = e.pantalla;
        }
      }
    }
    if (pantalla && document.hidden) {
      intentos[clave(objetivos[i])]--;
      return pedirVista();
    }
    hechos[clave(objetivos[i])] = r;
    await guardarAvance();
    mostrar(r);
    await calma(3);
    chrome.runtime.sendMessage({ tipo: 'recargar' });
  } catch (e) {
    fin({ resultados: [] }, 'La revisión falló: ' + e.message);
  }
})();
