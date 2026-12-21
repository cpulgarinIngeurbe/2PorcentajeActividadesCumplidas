"""Dia de terminacion de una tarea (boton 📅 con los dias de la semana de
planeacion): se guarda en la linea, sale "(Finaliza ...)" en lo programado,
"Se terminara el ..." en el acta y viaja en la acta guardada y al calificar.
Uso: python scripts/pruebas/probar_findia.py [carpeta_capturas]"""
import os, sys, json
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_ssta.py'), encoding='utf-8').read()
base = base[:base.index('    # --- formulario')]
base = base.replace("'actas/con/historial/a':acta,'actas/sin/historial/a':acta}", "'actas/con/historial/a':acta}")
base = base.replace("construirHtmlActa,funcionActiva", "construirHtmlActa,funcionActiva,selectProject,openQuickTask,closeQuickTask,Q:()=>quickTasksByTask,semanaPlaneacion")
TAREAS = [{'id': 1, 'name': 'Estructura', 'level': 0, 'wbs': '1', 'summary': True, 'pct': 0},
          {'id': 2, 'name': 'Excavación', 'level': 1, 'wbs': '1.1', 'pct': 10, 'start': '2026-12-01', 'finish': '2026-12-30'}]
base = base.replace("            if u.startswith('http://app.test/') :",
                    "            if u.split('?')[0].endswith('/data/sin.json'): return route.fulfill(body=" + repr(json.dumps(TAREAS)) + ",content_type='application/json')\n            if u.startswith('http://app.test/') :")
SP_F = sys.argv[1] if len(sys.argv) > 1 else None
prueba = r'''
    pg=pag('admin@x.co',seed); pg.goto('http://app.test/'); pg.wait_for_function("window.__t && __t.FP().con")
    pg.evaluate("__t.selectProject('sin','Sin SSTA'); 0"); pg.wait_for_function("document.querySelectorAll('[data-row-id]').length>1",timeout=20000)
    pg.evaluate("document.querySelectorAll('#splash,#login-video-overlay').forEach(e=>e.remove()); document.querySelectorAll('[id$=overlay].active').forEach(e=>e.classList.remove('active'))")
    pg.evaluate("__t.openQuickTask(2)"); pg.wait_for_selector('.qt-row-inner .qt-fin-btn')
    linea='.qt-row-inner[data-qt-index="0"]'
    ok(pg.inner_text(linea+' .qt-fin-btn').strip()=='' and pg.locator(linea+' .qt-fin-btn svg').count()==1,'por defecto sin dia (solo el icono)')
    pg.fill(linea+' .qt-text','Excavacion eje A'); pg.fill(linea+' .qt-qty','5')
    pg.select_option(linea+' .qt-unit',index=1); pg.select_option(linea+' .qt-contractor','Administrativo')
    pg.click(linea+' .qt-fin-btn'); pg.wait_for_selector(linea+' .qt-fin-pop:not([hidden])')
    dias=pg.locator(linea+' .qt-fin-dias button')
    sp=pg.evaluate("(()=>{const s=__t.semanaPlaneacion(); return [s.iniISO, s.finISO];})()")
    ok(dias.count()==8 and dias.first.get_attribute('data-fin')==sp[0] and dias.last.get_attribute('data-fin')==sp[1],'mini calendario con los dias de la semana de planeacion '+str(sp))
    if SP_F: pg.screenshot(path=SP_F+'/findia_pop.png')
    VE="""()=>{const p=document.querySelector('.qt-fin-pop:not([hidden])'), r=p.getBoundingClientRect(), b=p.previousElementSibling.getBoundingClientRect();
      const pts=[[r.left+6,r.top+6],[r.right-6,r.top+6],[r.left+6,r.bottom-6],[r.right-6,r.bottom-6]];
      return {visible:pts.every(([x,y])=>{const e=document.elementFromPoint(x,y); return e&&p.contains(e);}), junto:Math.min(Math.abs(r.top-b.bottom),Math.abs(b.top-r.bottom))<12&&Math.abs(r.right-b.right)<200}}"""
    v=pg.evaluate(VE); ok(v['visible'] and v['junto'],'el cuadro de dias se ve completo, sin recortes, junto al boton '+str(v))
    pg.set_viewport_size({'width':390,'height':800}); pg.wait_for_timeout(300); ok(pg.locator('.qt-fin-pop:not([hidden])').count()==0,'al cambiar el tamaño se cierra')
    pg.click(linea+' .qt-fin-btn'); pg.wait_for_timeout(200); v=pg.evaluate(VE); ok(v['visible'],'en celular tambien se ve completo '+str(v))
    if SP_F: pg.screenshot(path=SP_F+'/findia_movil.png')
    pg.set_viewport_size({'width':1400,'height':850}); pg.wait_for_timeout(300); pg.click(linea+' .qt-fin-btn'); pg.wait_for_timeout(100)
    elegido=dias.nth(3).get_attribute('data-fin'); dias.nth(3).click()
    ok(pg.is_hidden(linea+' .qt-fin-pop') and pg.locator(linea+' .qt-fin-btn.activo').count()==1,'al elegir un dia se cierra y el boton queda marcado: '+pg.inner_text(linea+' .qt-fin-btn'))
    pg.click('#qt-guardar-btn'); pg.check('#filter-programmed')
    pg.wait_for_selector('.qt-summary')
    l=pg.evaluate("__t.Q().get(2)[0]")
    ok(l['finDia']==elegido,'la linea guarda el dia ('+str(l.get('finDia'))+')')
    resumen=pg.inner_text('.qt-summary'); print(resumen)
    ok('(Finaliza ' in resumen,'en lo programado sale "(Finaliza ...)"')
    if SP_F: pg.screenshot(path=SP_F+'/findia_resumen.png')
    acta_html=pg.evaluate("""()=>__t.construirHtmlActa({currentProjectName:'P',totalTasks:1,actaDate:'x',closureDate:'y',priorPacSummary:[],priorCalificacion:null,priorRatings:[],priorContractorsSorted:[],priorGrouped:new Map(),
      contractors:['ALFA'],grouped:new Map([['ALFA',[Object.assign({activity:'Excavación',wbs:'1.1'},__t.Q().get(2)[0])]]]),fotosBIM:[]})""")
    ok('Se terminará el' in acta_html,'en el acta: "Se terminara el ..."')
    # Sin dia: nada extra
    pg.uncheck('#filter-programmed'); pg.evaluate("__t.openQuickTask(2)"); pg.wait_for_selector(linea+' .qt-fin-btn')
    ok(pg.locator(linea+' .qt-fin-btn.activo').count()==1,'al editar conserva el dia elegido')
    pg.click(linea+' .qt-fin-btn'); pg.click(linea+' .qt-fin-quitar'); pg.click('#qt-guardar-btn'); pg.check('#filter-programmed'); pg.wait_for_selector('.qt-summary')
    ok(pg.evaluate("__t.Q().get(2)[0].finDia")==None and '(Finaliza' not in pg.inner_text('.qt-summary'),'"Sin dia especifico" lo quita')
    ok(not errs,'sin errores: '+str(errs))
    b.close()
'''
exec(compile(base + prueba, 'probar_findia', 'exec'))
