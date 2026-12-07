// Corre dentro de ACC Schedule. Con la pestaña oculta Chrome no ejecuta
// requestAnimationFrame y ACC dejaria de dibujar. Ahi los cuadros los marca
// revisar.js con el evento "pac-cuadro" (y, si no esta, un temporizador, que
// Chrome frena a uno por segundo). Con la pestaña a la vista no cambia nada.
(() => {
  const raf = window.requestAnimationFrame.bind(window);
  const caf = window.cancelAnimationFrame.bind(window);
  const pendientes = new Map();
  let ultimo = 0;
  function cuadro() {
    const turno = [...pendientes];
    for (const [id, fn] of turno) {
      if (!pendientes.delete(id)) continue; // cancelado por otro de este cuadro
      try { fn(performance.now()); } catch (e) { reportError(e); }
    }
  }
  document.addEventListener('pac-cuadro', cuadro);
  const canal = new MessageChannel(); // por mensaje: no encadena temporizadores
  canal.port1.onmessage = cuadro;
  window.requestAnimationFrame = (fn) => {
    if (!document.hidden) return raf(fn);
    const id = --ultimo;
    if (!pendientes.size) setTimeout(() => canal.port2.postMessage(0), 1000);
    pendientes.set(id, fn);
    return id;
  };
  window.cancelAnimationFrame = (id) => { if (id < 0) pendientes.delete(id); else caf(id); };
})();
