"""Mide la fluidez del tablero Control de actividades con un proyecto grande
simulado (6.600 actividades, 30.000 elementos BIM). Uso:
python scripts/pruebas/medir_control.py"""
import os, json, random
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_ssta.py'), encoding='utf-8').read()
base = base[:base.index('    # --- formulario')]
base = base.replace("construirHtmlActa,funcionActiva", "construirHtmlActa,funcionActiva,cargarScriptThree,mostrarControlActividades,ctlCargarProyecto,ctlSeleccionar,ctlPintarGantt,ctl:()=>CTL,bim:()=>BIM,setModelo:(slug,els)=>{modeloBIMCache={slug,promesa:Promise.resolve({elements:els})}}")
random.seed(1)
T, i = [], 1
for c in range(12):
    T.append({'id': i, 'name': ('CONSTRUCCION TORRE %d' % (c + 1)) if c < 3 else 'Capitulo %d' % c, 'level': 0, 'wbs': str(c), 'summary': True, 'pct': 0, 'start': '2026-01-01', 'finish': '2028-12-31'}); i += 1
    for s in range(25):
        T.append({'id': i, 'name': 'Sub %d.%d' % (c, s), 'level': 1, 'wbs': '%d.%d' % (c, s), 'summary': True, 'pct': 0, 'start': '2026-01-01', 'finish': '2028-12-31'}); i += 1
        for a in range(21):
            m = random.randint(1, 30)
            T.append({'id': i, 'name': 'Actividad %d.%d.%d piso %d' % (c, s, a, a), 'level': 2, 'wbs': '%d.%d.%d' % (c, s, a), 'pct': random.randint(0, 100),
                      'start': '2026-%02d-01' % (m % 12 + 1), 'finish': '2027-%02d-15' % (m % 12 + 1), 'baseline_start': '2026-%02d-01' % (m % 12 + 1), 'baseline_finish': '2027-%02d-20' % (m % 12 + 1)}); i += 1
HOJAS = [t['wbs'] for t in T if t['level'] == 2]
base = base.replace("            if u.startswith('http://app.test/') :",
    "            if 'cdn.jsdelivr.net/npm/three' in u: return route.continue_()\n"
    "            if u.split('?')[0].endswith('/data/sin.json'): return route.fulfill(body=" + repr(json.dumps(T)) + ",content_type='application/json')\n"
    "            if u.startswith('http://app.test/') :")
prueba = "    HOJAS=" + repr(HOJAS[:4000]) + "\n" + r'''
    s2=dict(seed); s2['modelosBIM/sin']={}
    c=pag('admin@x.co',s2); c.goto('http://app.test/'); c.wait_for_function('window.__t && __t.FP().sin'); c.wait_for_timeout(500)
    r=c.evaluate("""async(H)=>{document.querySelectorAll('#splash,#login-video-overlay').forEach(e=>e.remove()); await __t.cargarScriptThree();
      const F=[[0,1,2],[0,2,3],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]];
      const els=[]; for(let k=0;k<30000;k++){const x=(k%60)*1.2,y=Math.floor(k/60)%25*1.2,z=Math.floor(k/1500)*3;
        els.push({globalId:'g'+k,modelo:k%2?'Estructura':'Arquitectura',nivel:'Piso '+Math.floor(k/1500),name:'Muro '+k,wbsVinculado:k%3?H[k%H.length]:null,vertices:[[x,y,z],[x+1,y,z],[x+1,y+1,z],[x,y+1,z],[x,y,z+2.8],[x+1,y,z+2.8],[x+1,y+1,z+2.8],[x,y+1,z+2.8]],faces:F});}
      __t.setModelo('sin',els); await __t.mostrarControlActividades();
      let t0=performance.now(); await __t.ctlCargarProyecto('sin'); const carga=performance.now()-t0;
      document.querySelectorAll('[id$=overlay].active').forEach(e=>e.classList.remove('active'));
      const C=__t.ctl(); const porDefecto=[C.filtroEstado, document.querySelector('[data-ctl-estado].activo').getAttribute('data-ctl-estado')]; document.querySelector('[data-ctl-estado=""]').click(); const med=f=>{const t=performance.now(); f(); return Math.round(performance.now()-t);};
      const gantt=med(()=>__t.ctlPintarGantt());
      const hoja=C.tasks.find(t=>t.wbs===H[5]), cap=C.tasks.find(t=>t.wbs==='3');
      const selHoja=med(()=>__t.ctlSeleccionar(hoja.id)), selHoja2=med(()=>__t.ctlSeleccionar(C.tasks.find(t=>t.wbs===H[9]).id));
      const selCap=med(()=>__t.ctlSeleccionar(cap.id)), sinSel=med(()=>__t.ctlSeleccionar(null));
      const inp=document.getElementById('ctl-buscar'); const buscar=med(()=>{inp.value='piso 7'; inp.dispatchEvent(new Event('input'));});
      const limpiar=med(()=>{inp.value=''; inp.dispatchEvent(new Event('input'));});
      const P=window.__perf||{}; Object.keys(P).forEach(k=>P[k]=Math.round(P[k])); return {porDefecto,perf:P,carga:Math.round(carga),filas:document.querySelectorAll('#ctl-gantt .ctl-row').length,gantt,selHoja,selHoja2,selCap,sinSel,buscar,limpiar};}""", HOJAS)
    print('MEDIDA', json.dumps(r))
    ok(r['porDefecto']==['amarillo','amarillo'],'el filtro de estado arranca en Programados '+str(r['porDefecto']))
    ok(r['gantt']<400 and r['selHoja2']<600,'tablero fluido: Gantt '+str(r['gantt'])+' ms, seleccion '+str(r['selHoja2'])+' ms')
    g=c.locator('#ctl-gantt'); g.evaluate("e=>e.scrollTop=e.scrollHeight"); c.wait_for_timeout(300)
    ult=c.evaluate("(()=>{const C=__t.ctl(); return [C.vg.filas[C.vg.filas.length-1].id, !!document.querySelector('.ctl-row[data-ctl-id=\"'+C.vg.filas[C.vg.filas.length-1].id+'\"]')];})()")
    ok(ult[1],'al bajar hasta el final se dibujan las ultimas filas')
    g.evaluate("e=>e.scrollTop=0"); c.wait_for_timeout(300)
    fila=c.locator('#ctl-filas .ctl-row').nth(5); fid=fila.get_attribute('data-ctl-id'); fila.locator('.ctl-c-nom').first.click(); c.wait_for_timeout(300)
    ok(str(c.evaluate("__t.ctl().sel"))==fid and c.locator('.ctl-row.sel').count()==1,'clic en una fila la selecciona')
    g.evaluate("e=>e.scrollTop=0"); c.wait_for_timeout(300); n0=c.evaluate("__t.ctl().vg.filas.length")
    c.locator('[data-ctl-tg]').first.click(); c.wait_for_timeout(300); n1=c.evaluate("__t.ctl().vg.filas.length")
    ok(n1<n0,'contraer un capitulo oculta sus filas ('+str(n0)+' -> '+str(n1)+')')
    c.fill('#ctl-buscar','Actividad 7.3.4 '); c.wait_for_timeout(500)
    ok(c.evaluate("__t.ctl().vg.filas.length")==1,'buscar filtra al dejar de escribir')
    c.fill('#ctl-buscar',''); c.wait_for_timeout(500)
    lejos=c.evaluate("(()=>{const C=__t.ctl(); const t=C.tasks[C.tasks.length-3]; __t.ctlSeleccionar(t.id,true); return !!document.querySelector('.ctl-row.sel[data-ctl-id=\"'+t.id+'\"]');})()")
    ok(lejos,'seleccionar desde el modelo lleva a la fila aunque no estuviera dibujada')
    c.evaluate("(()=>{const C=__t.ctl(); __t.ctlSeleccionar(C.tasks.find(t=>t.wbs===HOJA).id);})()".replace('HOJA',repr(HOJAS[5])))
    b0=c.get_attribute('#ctl-visor .bim-btn-esqueleto','title'); c.click('#ctl-visor .bim-btn-esqueleto'); b1=c.get_attribute('#ctl-visor .bim-btn-esqueleto','title')
    c.evaluate("(()=>{const C=__t.ctl(); __t.ctlSeleccionar(C.tasks.find(t=>t.wbs===HOJA).id);})()".replace('HOJA',repr(HOJAS[9]))); b2=c.get_attribute('#ctl-visor .bim-btn-esqueleto','title')
    c.click('#ctl-visor .bim-btn-esqueleto'); b3=c.get_attribute('#ctl-visor .bim-btn-esqueleto','title')
    ok('Ocultar' in b0 and 'Encender' in b1 and 'Encender' in b2 and 'Ocultar' in b3,'esqueleto: ocultar/encender y se recuerda al cambiar de actividad ('+b0+' > '+b1+' > '+b2+' > '+b3+')')
    v=c.evaluate("(()=>{__t.ctlSeleccionar(null); const B=__t.bim(), C=__t.ctl(); return [B.elementos.length, C.modelo.filter(e=>e.wbsVinculado).length, C.modelo.length];})()")
    v2=c.evaluate("(()=>{const C=__t.ctl(); __t.ctlSeleccionar(C.tasks.find(t=>t.wbs===HOJA).id); const B=__t.bim(); return [(B.geo.drawRange.count+B.geoContexto.drawRange.count)/36];})()".replace('HOJA',repr(HOJAS[5])))
    ok(v[0]==v[1] and v[1]<v[2] and v2[0]==v[1],'el visor solo dibuja los elementos vinculados ('+str(v[0])+' de '+str(v[2])+'; con actividad '+str(v2[0])+')')
    f=c.evaluate("""(()=>{const B0=__t.bim(), R=B0.renderer; const med=f=>{const t=performance.now(); f(); return Math.round(performance.now()-t);};
      const chip=v=>document.querySelector('[data-ctl-estado="'+v+'"]').click();
      const ms=[med(()=>chip('azul')), med(()=>chip('')), med(()=>chip('amarillo')), med(()=>chip('azul'))];
      const B=__t.bim(); return {ms, mismo:B.renderer===R, dibujados:B.geo.drawRange.count/36, esq:B.geoContexto.drawRange.count/36,
        activo:document.querySelector('[data-ctl-estado].activo').getAttribute('data-ctl-estado')};})()""")
    print('FILTROS', f)
    ok(f['mismo'] and max(f['ms'])<300 and f['activo']=='azul' and f['dibujados']+f['esq']==20000,'filtros de estado sin rearmar el visor: '+str(f['ms'])+' ms')
    m=c.evaluate("""(()=>{document.querySelector('[data-ctl-tb="color"]').click(); const menu=document.querySelector('#ctl-visor .color-menu');
      const r={abierto:!menu.hidden, mat:menu.querySelector('[data-ctl-color="material"]').disabled};
      menu.querySelector('[data-ctl-color="actividad"]').click(); r.pill=document.querySelector('#ctl-visor .ctl-pill').textContent;
      document.querySelector('[data-ctl-tb="color"]').click(); menu.querySelector('[data-ctl-tema="claro"]').click();
      r.claro=document.getElementById('ctl-visor').classList.contains('claro') && __t.bim().renderer.getClearColor(new THREE.Color()).getHex()===0xffffff;
      menu.querySelector('[data-ctl-tema="oscuro"]').click(); menu.querySelector('[data-ctl-color="estado"]').click(); return r;})()""")
    ok(m['abierto'] and m['mat'] and 'actividad' in m['pill'] and m['claro'],'menu Color por: actividad, fondo claro y materialidad deshabilitada sin datos '+str(m))
    u=c.evaluate("""(()=>{__t.ctlSeleccionar(null); document.querySelector('[data-ctl-estado=""]').click();
      const sel=document.getElementById('ctl-unidad'); const ops=[...sel.options].map(o=>o.textContent);
      sel.value='torre1'; sel.dispatchEvent(new Event('change'));
      const C=__t.ctl(), B=__t.bim(); const filas=[...document.querySelectorAll('#ctl-gantt [data-ctl-id]')].map(e=>C.tasks.find(t=>String(t.id)===e.getAttribute('data-ctl-id')));
      const esperados=C.modelo.filter(e=>e.wbsVinculado && e.wbsVinculado.startsWith('0.')).length;
      const r={ops, filas:filas.length, fuera:filas.filter(t=>t && !String(t.wbs).startsWith('0')).length, dibujados:B.geo.drawRange.count/36, esperados};
      sel.value=''; sel.dispatchEvent(new Event('change')); return r;})()""")
    print('UNIDAD', {k:v for k,v in u.items() if k!='ops'}, u['ops'][:5])
    ok('Torre 1' in u['ops'] and u['filas']>0 and u['fuera']==0 and u['dibujados']==u['esperados'],'filtro de unidad estructural: Gantt y modelo solo de la Torre 1')
    fe=c.evaluate("""(()=>{const g=document.getElementById('ctl-gantt'); const r={oculto:g.classList.contains('sin-fechas'), chipRojo:!!document.querySelector('[data-ctl-estado="rojo"]')};
      document.getElementById('ctl-ver-fechas').click(); const cab=[...document.querySelectorAll('.ctl-head .ctl-c-f')].filter(e=>getComputedStyle(e).display!=='none').map(e=>e.textContent);
      r.cab=cab; r.activo=document.getElementById('ctl-ver-fechas').classList.contains('activo'); document.getElementById('ctl-ver-fechas').click(); r.ocultoOtraVez=g.classList.contains('sin-fechas'); return r;})()""")
    ok(fe['oculto'] and fe['activo'] and fe['cab']==['Inicio LB','Fin LB','Inicio proy.','Fin proy.'] and fe['ocultoOtraVez'],'boton Fechas: ocultas por defecto; muestra linea base y proyeccion '+str(fe['cab']))
    ok(not fe['chipRojo'],'sin el filtro "No ejecutados" (queda dentro de Programados)')
    nr=c.evaluate("""(()=>{__t.ctlSeleccionar(null); const C=__t.ctl(), B=__t.bim(); const chip=v=>document.querySelector('[data-ctl-estado="'+v+'"]').click();
      chip(''); chip('amarillo'); const antes=B.geo.drawRange.count/36;
      const nuevos=C.modelo.filter(e=>e.wbsVinculado && !C.idsUltimaActa.has(e.globalId) && (C.estados.get(e.globalId)||'Pendiente')==='Pendiente').slice(0,5);
      nuevos.forEach(e=>C.noEjec.set(e.globalId,'2026-12-01')); chip(''); chip('amarillo'); const despues=__t.bim().geo.drawRange.count/36;
      nuevos.forEach(e=>C.noEjec.delete(e.globalId)); return {antes, despues, n:nuevos.length};})()""")
    ok(nr['n']==5 and nr['despues']==nr['antes']+5,'Programados incluye en rojo lo no cumplido '+str(nr))
    mo=c.evaluate("""(()=>{__t.ctlSeleccionar(null); const C=__t.ctl(), B=__t.bim(); const chip=v=>document.querySelector('[data-ctl-estado="'+v+'"]').click(); chip('');
      const sel=document.getElementById('ctl-modelo'); const r={visible:getComputedStyle(document.getElementById('ctl-modelo-wrap')).display!=='none', ops:[...sel.options].map(o=>o.value)};
      const tot=()=>(B.geo.drawRange.count+B.geoContexto.drawRange.count)/36; r.todos=tot();
      sel.value='Estructura'; sel.dispatchEvent(new Event('change')); r.est=tot(); r.esperado=C.modelo.filter(e=>e.wbsVinculado&&e.modelo==='Estructura').length;
      sel.value=''; sel.dispatchEvent(new Event('change')); r.otraVez=tot(); return r;})()""")
    ok(mo['visible'] and mo['ops']==['','Arquitectura','Estructura'] and mo['est']==mo['esperado'] and mo['otraVez']==mo['todos'] and mo['est']<mo['todos'],'filtro de modelo (todos por defecto; uno solo) '+str(mo))
    ar=c.evaluate("(()=>{const B=__t.bim(); return {n:B.geoAristasProp?B.geoAristasProp.drawRange.count:0, menu:!!document.querySelector('[data-ctl-aristas]')};})()")
    ok(ar['n']>0 and not ar['menu'],'aristas marcadas siempre visibles, sin opcion para apagarlas '+str(ar))
    ok(not errs,'sin errores: '+str(errs))
    if os.environ.get('CTL_FOTO'):
        c.evaluate("(()=>{__t.ctlSeleccionar(null); document.querySelector('[data-ctl-estado=\"amarillo\"]').click(); document.querySelector('[data-ctl-tb=\"color\"]').click();})()"); c.wait_for_timeout(600); c.screenshot(path=os.environ['CTL_FOTO'])
    b.close()
'''
exec(compile(base + prueba, 'medir_control', 'exec'))
