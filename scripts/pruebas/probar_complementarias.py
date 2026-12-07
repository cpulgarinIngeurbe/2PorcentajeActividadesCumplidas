"""Prueba las actividades complementarias (actividadesManuales) con la base
simulada de probar_ssta.py: unidad fija, tope del total, barra de avance,
"Solo programadas" y marca en el acta. Uso: python scripts/pruebas/probar_complementarias.py"""
import os, json
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_ssta.py'), encoding='utf-8').read()
base = base[:base.index('    # --- formulario')]
base = base.replace("construirHtmlActa,funcionActiva", "construirHtmlActa,funcionActiva,selectProject")
base = base.replace("'actas/con/historial/a':acta,'actas/sin/historial/a':acta}",
                    "'actividadesManuales/sin/items/m1':{'nombre':'Limpieza general','unidad':'m2','cantidadTotal':500,'cantidadEjecutada':125}}")
TAREAS = [{'id': 1, 'name': 'Estructura', 'level': 0, 'wbs': '1', 'summary': True, 'pct': 0},
          {'id': 2, 'name': 'Excavación', 'level': 1, 'wbs': '1.1', 'pct': 10, 'start': '2026-12-01', 'finish': '2026-12-20'}]
base = base.replace("            if u.startswith('http://app.test/') :",
                    "            if u.split('?')[0].endswith('/data/sin.json'): return route.fulfill(body=" + repr(json.dumps(TAREAS)) + ",content_type='application/json')\n            if u.startswith('http://app.test/') :")
prueba = r'''
    pg=pag('admin@x.co',seed); pg.goto('http://app.test/'); pg.wait_for_function("window.__t && __t.FP().con")
    pg.evaluate("__t.selectProject('sin','Sin SSTA')"); pg.wait_for_selector('.manual-activity-card')
    card='.manual-activity-card'
    pg.evaluate("document.querySelectorAll('#splash,#login-video-overlay').forEach(e=>e.remove()); document.querySelectorAll('[id$=overlay].active').forEach(e=>e.classList.remove('active'))")  # capas de inicio y el resumen de apertura (no aplican a esta prueba)
    ok('25%' in pg.inner_text(card+' .manual-activity-avance'),'barra de avance 125/500 = 25%')
    ok('actividades complementarias' in pg.inner_text('#manual-activities').lower(),'seccion se llama Actividades complementarias')
    pg.click(card+' .manual-act-programar')
    ok(pg.locator(card+' .manual-act-line-unit').count()==0 and pg.inner_text(card+' .manual-act-unidad-fija')=='m2','no pide unidad: usa la de la actividad (m2)')
    ok('pendiente 375 m2' in pg.inner_text(card+' .manual-act-meta'),'muestra lo pendiente del total')
    pg.select_option(card+' .manual-act-line-contractor','Administrativo')
    pg.fill(card+' .manual-act-line-qty','400'); pg.click(card+' .manual-act-guardar')
    ok(pg.locator(card+' .manual-activity-editor').count()==1,'no deja programar mas de lo pendiente (400 > 375)')
    pg.fill(card+' .manual-act-line-qty','100'); pg.click(card+' .manual-act-guardar')
    ok('100 m2' in pg.inner_text(card+' .manual-activity-programado'),'programa 100 m2')
    pg.check('#filter-programmed'); pg.wait_for_timeout(300)
    fila=pg.locator('tr',has=pg.locator('.compl-tag'))
    ok(fila.count()==1 and 'Limpieza general' in fila.inner_text(),'Solo programadas muestra la complementaria')
    ok('100' in pg.inner_text('.qt-summary') and 'Administrativo' in pg.inner_text('.qt-summary'),'con su detalle (tarea, cantidad, contratista)')
    acta_html=pg.evaluate("""()=>__t.construirHtmlActa({currentProjectName:'P',totalTasks:1,actaDate:'x',closureDate:'y',priorPacSummary:[],priorCalificacion:null,priorRatings:[],priorContractorsSorted:[],priorGrouped:new Map(),
      contractors:['Administrativo'],grouped:new Map([['Administrativo',[{activity:'Limpieza general',text:'Zona',qty:'100',unit:'m2',manualId:'m1'},{activity:'Excavación',text:'Eje A',qty:'5',unit:'m3',wbs:'1.1'}]]]),fotosBIM:[]})""")
    ok(acta_html.count('COMPLEMENTARIA')==1,'el acta marca solo la complementaria')
    pg.screenshot(path=SP+'/complementarias.png',full_page=True); print('captura:',SP+'/complementarias.png')
    ok(not errs,'sin errores: '+str(errs))
    b.close()
'''
exec(compile(base + prueba, 'probar_complementarias', 'exec'))
