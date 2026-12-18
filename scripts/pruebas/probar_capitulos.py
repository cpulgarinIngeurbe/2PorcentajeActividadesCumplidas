"""Al programar solo salen actividades de construccion: PrePAC, filtros y vista
sencilla dejan fuera plan de contratacion y compras, tramites de servicios
publicos, etc. Usa un cronograma real convertido a JSON (local, no se sube):
    python scripts/extract.py <carpeta_con_mpp> <carpeta_salida>
    python scripts/pruebas/probar_capitulos.py <carpeta_salida>/<obra>.json [AAAA-MM-DD]"""
import os, sys, json
CRONO = open(sys.argv[1], encoding='utf-8').read()
FECHA = sys.argv[2] if len(sys.argv) > 2 else '2026-12-18'
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_ssta.py'), encoding='utf-8').read()
base = base[:base.index('    # --- formulario')]
base = base.replace("'actas/con/historial/a':acta,'actas/sin/historial/a':acta}", "'actas/con/historial/a':acta}")  # sin acta previa
base = base.replace("construirHtmlActa,funcionActiva", "construirHtmlActa,funcionActiva,selectProject,crearPrePac,esDeObra,R:()=>raw,Q:()=>quickTasksByTask,FR:()=>frentesPrePac()")
base = base.replace("            if u.startswith('http://app.test/') :",
                    "            if u.split('?')[0].endswith('/data/sin.json'): return route.fulfill(body=CRONO,content_type='application/json')\n            if u.startswith('http://app.test/') :")
prueba = r'''
    pg=pag('admin@x.co',seed); pg.goto('http://app.test/'); pg.wait_for_function("window.__t && __t.FP().con")
    pg.evaluate("__t.selectProject('sin','Sin SSTA'); 0"); pg.wait_for_function("__t.R().length>100",timeout=30000)
    pg.evaluate("document.querySelectorAll('#splash,#login-video-overlay').forEach(e=>e.remove()); document.querySelectorAll('[id$=overlay].active').forEach(e=>e.classList.remove('active'))")
    # Actividades bajo un capitulo raiz que no es de obra (compras, contratos, tramites, servicios publicos)
    JS_FUERA = """t=>{const n=s=>s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();
      for(let a=t.parent;a;a=a.parent) if((a.level||0)===0) return /\\b(compras?|contratac\\w*|contratos?|tramites?|servicios? publicos?)\\b/.test(n(a.name)); return false}"""
    r=pg.evaluate("()=>{const fuera="+JS_FUERA+";const h=__t.R().filter(t=>!t.children.length&&!t.summary);"
                  "return {hojas:h.length,fuera:h.filter(fuera).length,obra:h.filter(t=>__t.esDeObra(t)).length,mal:h.filter(t=>fuera(t)&&__t.esDeObra(t)).length}}")
    print(r)
    ok(r['fuera']>0 and r['mal']==0,'compras y tramites no cuentan como obra ('+str(r['fuera'])+' fuera)')
    ok(r['obra']>0,'hay actividades de obra ('+str(r['obra'])+')')
    # PrePAC: lo que agrega es solo de obra
    r=pg.evaluate("()=>{const fuera="+JS_FUERA+";__t.crearPrePac('pr','"+FECHA+"');const ids=[...__t.Q().keys()];const m=new Map(__t.R().map(t=>[t.id,t]));"
                  "return {n:ids.length,fuera:ids.filter(i=>fuera(m.get(i))).length}}")
    print('prepac',r); ok(r['n']>0 and r['fuera']==0,'PrePAC solo agrega obra ('+str(r['n'])+')')
    ok(all('compra' not in f['nombre'].lower() for f in pg.evaluate("__t.FR()")),'frentes de PrePAC sin compras')
    # Filtro por nombre: vista completa muestra todo; la sencilla, solo obra
    pg.fill('#name-filter','compra'); pg.wait_for_timeout(400)
    r=pg.evaluate("()=>{const fuera="+JS_FUERA+";const m=new Map(__t.R().map(t=>[t.id,t]));const ids=[...document.querySelectorAll('[data-row-id]')].map(e=>+e.getAttribute('data-row-id'));"
                  "return {n:ids.length,fuera:ids.filter(i=>m.get(i)&&!m.get(i).children.length&&fuera(m.get(i))).length}}")
    print('filtro completa',r); ok(r['fuera']>0,'vista completa: se ve toda la programacion, compras incluidas ('+str(r['fuera'])+')')
    pg.click('label.vs-switch'); pg.wait_for_timeout(500)
    r=pg.evaluate("()=>{const fuera="+JS_FUERA+";const m=new Map(__t.R().map(t=>[t.id,t]));const ids=[...document.querySelectorAll('[data-row-id]')].map(e=>+e.getAttribute('data-row-id'));"
                  "return {n:ids.length,fuera:ids.filter(i=>m.get(i)&&!m.get(i).children.length&&fuera(m.get(i))).length}}")
    print('filtro sencilla',r); ok(r['fuera']==0,'vista sencilla: "compra" no muestra actividades de compras')
    pg.click('label.vs-switch'); pg.wait_for_timeout(300)
    pg.fill('#name-filter',''); pg.wait_for_timeout(300)
    # Plan CyC: no se abre solo; se abre con el boton
    pg.wait_for_timeout(1500)
    ok('Resumen de reuni' not in (pg.evaluate("(document.querySelector('#admin-modal-overlay.active')||{}).innerText||''")),'al abrir el proyecto no sale la ventana de compras')
    ok(pg.is_visible('#btn-plan-cyc'),'boton Plan CyC visible')
    est=pg.evaluate("['btn-crear-prepac','btn-plan-cyc','btn-ver-restricciones','btn-ver-fotos','btn-change-project'].map(i=>{const c=getComputedStyle(document.getElementById(i));return c.borderRadius+'|'+c.backgroundImage.slice(0,40)+'|'+c.fontWeight})")
    ok(len(set(est))==1,'botones con la misma estetica que PrePAC '+str(set(est)))
    pg.locator('.hdr').screenshot(path=SP+'/botones.png'); print('captura:',SP+'/botones.png')
    pg.click('#btn-plan-cyc'); pg.wait_for_selector('#admin-modal-overlay.active')
    ok('Plan de contrataci' in pg.inner_text('#admin-modal-overlay'),'Plan CyC abre plan de contratacion y compras')
    pg.evaluate("document.querySelectorAll('[id$=overlay].active').forEach(e=>e.classList.remove('active'))")
    # Seleccion de proyectos: el encabezado queda por encima de las tarjetas al bajar
    z=pg.evaluate("getComputedStyle(document.querySelector('#project-select-modal .modal-hdr')).zIndex")
    ok(z not in ('auto','0'),'encabezado del selector de proyectos por encima de las tarjetas (z '+z+')')
    ok(not errs,'sin errores: '+str(errs))
    b.close()
'''
exec(compile(base + prueba, 'probar_capitulos', 'exec'))
