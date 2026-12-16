"""Prueba con la base simulada de probar_ssta.py: responsable por tarea, acta por
registrador, calificacion por partes (el avance lo da el ultimo) y la pregunta
reabrir/calificar. Uso: python scripts/pruebas/probar_registradores.py"""
import os, json
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_ssta.py'), encoding='utf-8').read()
base = base[:base.index('    # --- formulario')]
base = base.replace("construirHtmlActa,funcionActiva", "construirHtmlActa,funcionActiva,conResponsable,firmaLinea,registradoresConCambios,mostrarConfirmacion,reabrirActaDeProyecto,lineasAjenasDe,generateActa,subirPendiente,reconciliarPendiente,updateActaButton,qtt:quickTasksByTask")
R1, R2 = 'reg1@x.co', 'reg2@x.co'
ACTA = {'timestamp': '2026-12-01T10:00:00Z', 'actaDate': '1 de diciembre de 2026', 'project': 'Sin SSTA', 'contractors': [
    {'name': 'ALFA SAS', 'tasks': [
        {'activity': 'Muros', 'wbs': '1', 'text': 'Piso 1', 'qty': '10', 'unit': 'm2', 'contractor': 'ALFA SAS', 'responsable': R1, 'responsableNombre': 'Ana Uno'},
        {'activity': 'Placa', 'wbs': '2', 'text': 'Piso 2', 'qty': '5', 'unit': 'm2', 'contractor': 'ALFA SAS', 'responsable': R2, 'responsableNombre': 'Beto Dos'}]},
    {'name': 'BETA SAS', 'tasks': [
        {'activity': 'Redes', 'wbs': '3', 'text': 'Apto 1', 'qty': '4', 'unit': 'un', 'contractor': 'BETA SAS', 'responsable': R1, 'responsableNombre': 'Ana Uno'}]}]}
base = base.replace("'actas/con/historial/a':acta,'actas/sin/historial/a':acta}",
    "'actas/con/historial/a':acta,'actas/sin/historial/a':" + repr(ACTA) + ",'accesos/" + R1 + "':{'rol':'registrador','activo':True,'nombre':'Ana Uno','entornos':['e']},"
    "'accesos/" + R2 + "':{'rol':'registrador','activo':True,'nombre':'Beto Dos','entornos':['e']}}")
T = [{'id': 1, 'name': 'Obra', 'level': 0, 'wbs': '0', 'summary': True, 'pct': 0}] + [{'id': i + 1, 'name': n, 'level': 1, 'wbs': str(i), 'pct': 0, 'start': '2026-12-01', 'finish': '2026-12-20'} for i, n in [(1, 'Muros'), (2, 'Placa'), (3, 'Redes')]]
base = base.replace("            if u.startswith('http://app.test/') :",
    "            if u.split('?')[0].endswith('/data/sin.json'): return route.fulfill(body=" + repr(json.dumps(T)) + ",content_type='application/json')\n"
    "            if u.startswith('http://app.test/') :")
prueba = "    R1,R2='reg1@x.co','reg2@x.co'\n" + r'''
    def calificar(user, s):
        pg=pag(user,s); pg.goto('http://app.test/'); pg.wait_for_function("window.__t && __t.FP().sin")
        pg.evaluate("()=>{window.__r=null;__t.showComplianceModal(__D['actas/sin/historial/a'],'sin').then(r=>window.__r=r)}"); pg.wait_for_selector('#rating-modal-overlay.active')
        return pg
    # 1. Ana califica sus 2 tareas: queda guardada, falta Beto
    pg=calificar(R1,seed); n=pg.locator('#rating-tabla-wrap tbody tr').count()
    ok(n==2 and 'calificas tus 2 de 3' in pg.inner_text('#rating-content'),'registrador ve solo sus tareas ('+str(n)+')')
    pg.locator('.rating-btn[data-value="true"]').nth(0).click(); pg.locator('.rating-btn[data-value="true"]').nth(1).click()
    pg.click('#rating-final-btn'); pg.wait_for_function("window.__r"); pre=db(pg,'preregistros/')
    al=[e for e in errs if e.startswith('alert')]
    ok(al and 'Beto Dos' in al[-1] and not db(pg,'calificaciones/'),'avance bloqueado: falta Beto ('+(al[-1][:90] if al else '')+')')
    ok(len(pre)==1 and pre[0]['ratings'][0]['cumplio'] is True and pre[0]['ratings'][1]['cumplio'] is None and list(pre[0]['partes'].values())[0]['terminado'],'parte de Ana guardada y terminada')
    # 2. Beto (ultimo) califica la suya: avance con PAC total y por registrador
    s2=dict(seed); s2['preregistros/sin']=pre[0]; errs.clear()
    pg=calificar(R2,s2); ok(pg.locator('#rating-tabla-wrap tbody tr').count()==1,'Beto ve solo su tarea')
    pg.locator('.rating-btn[data-value="false"]').nth(0).click(); pg.click('#rating-final-btn'); pg.wait_for_selector('#pac-modal-overlay.active')
    c=db(pg,'calificaciones/'); p=db(pg,'pac/')
    ok(len(c)==1 and [r['cumplio'] for r in c[0]['ratings']]==[True,False,True] and c[0]['ratings'][1]['responsable']==R2,'ultimo une las partes y da el avance')
    pr={x['nombre']:x for x in p[0].get('porRegistrador',[])}; ok(set(pr)=={'Ana Uno','Beto Dos'} and 'PAC por registrador' in pg.inner_text('#pac-summary-content'),'PAC por registrador guardado y mostrado')
    ok(not db(pg,'preregistros/'),'preregistro borrado tras el avance')
    # 3. Responsable de linea, cambios y acta filtrada
    pg=pag(R1,seed); pg.goto('http://app.test/'); pg.wait_for_function("window.__t && __t.FP().sin")
    r=pg.evaluate("""()=>{const o={text:'A',qty:'1',unit:'m',contractor:'X',responsable:'reg2@x.co',responsableNombre:'Beto Dos'}; o._firma=__t.firmaLinea(o);
      const igual=__t.conResponsable(o,{text:'A',qty:'1',unit:'m',contractor:'X'}), cambio=__t.conResponsable(o,{text:'A',qty:'2',unit:'m',contractor:'X'}), nueva=__t.conResponsable({},{text:'B',qty:'1',unit:'m',contractor:'X'});
      const g=new Map([['ALFA SAS',[{activity:'Muros',text:'Piso 1',qty:'10',unit:'m2',responsable:'reg1@x.co',responsableNombre:'Ana Uno'},{activity:'Placa',text:'Piso 2',qty:'6',unit:'m2',responsable:'reg2@x.co',responsableNombre:'Beto Dos'}]],['BETA SAS',[{activity:'Redes',text:'Apto 1',qty:'4',unit:'un',responsable:'reg1@x.co',responsableNombre:'Ana Uno'}]]]);
      const cambios=__t.registradoresConCambios(g,__D['actas/sin/historial/a']).map(x=>x.nombre), todos=__t.registradoresConCambios(g,null).map(x=>x.nombre);
      const h=__t.construirHtmlActa({currentProjectName:'P',totalTasks:1,actaDate:'x',closureDate:'y',priorPacSummary:[],priorCalificacion:null,priorRatings:[],priorContractorsSorted:[],priorGrouped:new Map(),contractors:['ALFA SAS'],grouped:new Map([['ALFA SAS',[g.get('ALFA SAS')[1]]]]),fotosBIM:[null,{contratista:'ALFA SAS',actividad:'Placa',n:2,img:'data:x'}],registrador:'Beto Dos'});
      const hc=__t.construirHtmlActa({currentProjectName:'P',totalTasks:3,actaDate:'x',closureDate:'y',priorPacSummary:[],priorCalificacion:null,priorRatings:[],priorContractorsSorted:[],priorGrouped:new Map(),contractors:['ALFA SAS','BETA SAS'],grouped:g,fotosBIM:[]});
      return {igual:igual.responsable, cambio:cambio.responsable, nueva:nueva.responsable, cambios, todos, filtrada:h.includes('Acta de <b>Beto Dos</b>') && !h.includes('Piso 1') && h.includes('data-bim-idx="1"'), consolidado:hc.includes('Registró: Ana Uno') && hc.includes('Registró: Beto Dos')};}""")
    print(r)
    ok(r['igual']==R2 and r['cambio']==R1 and r['nueva']==R1,'responsable: sin cambios se conserva; al editar o crear pasa a quien esta en sesion')
    ok(r['cambios']==['Beto Dos'] and sorted(r['todos'])==['Ana Uno','Beto Dos'],'correo por registrador: tras reabrir, solo a quien cambio su parte')
    ok(r['filtrada'] and r['consolidado'],'acta del registrador filtrada (con su imagen BIM) y consolidado con quien registro')
    # 4. Entrar a un proyecto con acta sin calificar: pregunta reabrir o calificar
    pg.evaluate("document.querySelectorAll('#splash,#login-video-overlay').forEach(e=>e.remove())")
    pg.click('.project-card[data-slug="sin"]'); pg.wait_for_selector('#confirm-modal-overlay.active')
    ok('Reabrir la última acta' in pg.inner_text('#confirm-modal-accept') and 'Calificar' in pg.inner_text('#confirm-modal-cancel'),'pregunta reabrir o calificar')
    pg.click('#confirm-modal-cancel'); pg.wait_for_selector('#rating-modal-overlay.active'); ok(True,'Calificar abre la calificacion')
    ok(pg.inner_text('#confirm-modal-accept').strip()!='Reabrir la última acta','los rotulos del dialogo se restauran')
    q=pag(R1,seed); q.goto('http://app.test/'); q.wait_for_function("window.__t && __t.FP().sin")
    r=q.evaluate("""async()=>{let n=0; const a=firebase.auth(); const o=a.signOut.bind(a); a.signOut=()=>{n++; return o();};
      document.getElementById('btn-cerrar-sesion').click(); await new Promise(r=>setTimeout(r,300)); return [n, getComputedStyle(document.getElementById('btn-cerrar-sesion')).marginLeft];}""")
    ok(r[0]==1,'Cerrar sesion sin programacion: sale de una vez')
    for user,esperado in [(R2,1),('admin@x.co',3)]:
        q=pag(user,seed); q.goto('http://app.test/'); q.wait_for_function("window.__t && __t.FP().sin")
        q.evaluate("__t.reabrirActaDeProyecto('sin','Sin SSTA')"); q.wait_for_timeout(1500)
        n=q.evaluate("[...__t.qtt.values()].reduce((a,l)=>a+l.length,0)")
        aj=q.evaluate("__t.lineasAjenasDe(__D['actas/sin/historial/a'],true).map(t=>t.responsableNombre)")
        ok(n==esperado and len(aj)==3-esperado,user+': al reabrir ve '+str(n)+' tarea(s); se conservan para el acta '+str(aj))
    ok(q.evaluate("__t.lineasAjenasDe(__D['actas/sin/historial/a'],false).length")==3,'sin reabrir se conservan todas las de la acta sin calificar')
    # 5. Ana programa y cierra sesion sin finalizar; Beto finaliza: el acta une lo de Ana
    q=pag(R1,seed); q.goto('http://app.test/'); q.wait_for_function("window.__t && __t.FP().sin")
    q.evaluate("__t.reabrirActaDeProyecto('sin','Sin SSTA')"); q.wait_for_timeout(1500)
    q.evaluate("async()=>{__t.qtt.get(4).push({text:'Nueva Ana',qty:'1',unit:'un',contractor:'BETA SAS',responsable:'reg1@x.co',responsableNombre:'Ana Uno'}); await __t.subirPendiente('sin');}")
    pe=q.evaluate("__D['estadoEjecucion/sin'].programacionPendiente['reg1@x_co']")
    ok(pe and sum(len(v) for v in pe['tareas'].values())==3,'programacion de Ana compartida sin finalizar')
    s3=q.evaluate("JSON.parse(JSON.stringify(__D))")
    q=pag(R2,s3); q.goto('http://app.test/'); q.wait_for_function("window.__t && __t.FP().sin")
    q.evaluate("__t.reabrirActaDeProyecto('sin','Sin SSTA')"); q.wait_for_timeout(1500)
    q.evaluate("async()=>{window.html2pdf=()=>({set(){return this},from(){return this},toPdf(){return this},get:async()=>({save(){}})}); await __t.generateActa();}")
    q.wait_for_timeout(500)
    ac=sorted(db(q,'actas/sin/historial/'),key=lambda a:a.get('timestamp',''))[-1]
    ln=[(t['text'],t.get('responsable')) for c in ac['contractors'] for t in c['tasks']]
    ok(len(ln)==4 and ('Nueva Ana',R1) in ln and ('Piso 2',R2) in ln,'acta de Beto une lo de Ana sin duplicar: '+str(ln))
    pe=q.evaluate("__D['estadoEjecucion/sin'].programacionPendiente")
    ok('consumidaEl' in pe.get('reg1@x_co',{}) and 'reg2@x_co' not in pe,'pendiente de Ana marcado como unido')
    r=q.evaluate("""async()=>{__t.qtt.set(2,[{text:'vieja',qty:'1',unit:'m2'}]); localStorage.setItem('pac_borrador_programacion_reg1@x.co_sin',JSON.stringify({guardadoEl:'2000-01-01',tareas:{}}));
      const s=__D['estadoEjecucion/sin'].programacionPendiente; s['reg2@x_co']={consumidaEl:'2099-01-01'}; await __t.reconciliarPendiente('sin'); return __t.qtt.size;}""")
    ok(r==0,'al volver, el borrador ya unido no se recarga')
    # 6. Ana elimina todas sus tareas y sale: al volver no reaparecen
    q=pag(R1,seed); q.goto('http://app.test/'); q.wait_for_function("window.__t && __t.FP().sin")
    q.evaluate("__t.reabrirActaDeProyecto('sin','Sin SSTA')"); q.wait_for_timeout(2800)
    antes=q.evaluate("!!(__D['estadoEjecucion/sin']||{}).programacionPendiente?.['reg1@x_co']?.tareas")
    r=q.evaluate("""async()=>{__t.qtt.clear(); __t.updateActaButton(); const fs=!!__D['estadoEjecucion/sin'].programacionPendiente['reg1@x_co'];
      await __t.reconciliarPendiente('sin'); return [fs, __t.qtt.size];}""")
    ok(antes and r[0] and r[1]==0,'eliminar todo y salir enseguida: la copia vieja de Firestore no vuelve a cargarse '+str(r))
    q.evaluate("document.querySelectorAll('[id$=overlay].active').forEach(e=>e.classList.remove('active')); document.getElementById('btn-cerrar-sesion').click()"); q.wait_for_timeout(500)
    pe=(q.evaluate("__D['estadoEjecucion/sin'].programacionPendiente") or {}).get('reg1@x_co')
    ok(not pe or pe.get('tareas')=={},'Cerrar sesion deja Firestore al dia (sin tareas)')
    # 7. Ana reabre, elimina una tarea, cierra sesion y vuelve a reabrir: no reaparece
    for limpiar in [False, True]:
        q=pag(R1,seed); q.goto('http://app.test/'); q.wait_for_function("window.__t && __t.FP().sin")
        q.evaluate("__t.reabrirActaDeProyecto('sin','Sin SSTA')"); q.wait_for_timeout(1500)
        q.evaluate("()=>{__t.qtt.delete(2); __t.updateActaButton(); document.querySelectorAll('[id$=overlay].active').forEach(e=>e.classList.remove('active')); document.getElementById('btn-cerrar-sesion').click();}"); q.wait_for_timeout(800)
        if limpiar: q.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('pac_borrador')).forEach(k=>localStorage.removeItem(k))")
        q.reload(); q.wait_for_function("window.__t && __t.FP().sin")
        q.evaluate("__t.reabrirActaDeProyecto('sin','Sin SSTA')"); q.wait_for_timeout(1500)
        n=q.evaluate("[...__t.qtt.values()].reduce((a,l)=>a+l.length,0)")
        ok(n==1,'reabrir otra vez: la tarea eliminada no reaparece ('+('desde Firestore' if limpiar else 'mismo navegador')+', '+str(n)+' tarea)')
    ok(not [e for e in errs if not e.startswith('alert')],'sin errores: '+str(errs))
    b.close()
'''
exec(compile(base + prueba, 'probar_registradores', 'exec'), {'__file__': os.path.abspath(__file__)})
