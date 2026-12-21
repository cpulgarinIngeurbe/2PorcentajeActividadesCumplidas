"""Dos cuentas en el mismo navegador: lo que programa una (PrePAC) no debe
aparecerle a la otra. Uso: python scripts/pruebas/probar_usuarios.py"""
import os, json
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_registradores.py'), encoding='utf-8').read()
base = base[:base.index('prueba = ')].replace("reconciliarPendiente,updateActaButton", "reconciliarPendiente,updateActaButton,crearPrePac,selectProject,semanaPlaneacion", 1)
exec(compile(base.replace('__file__', repr(os.path.abspath(__file__))), 'base', 'exec'))
base = base.replace("email:USER", "email:localStorage.__u||USER")
prueba = r'''
    R1,R2='reg1@x.co','reg2@x.co'
    K='pac_borrador_programacion_'
    CNT="[...__t.qtt.values()].reduce((a,l)=>a+l.length,0)"
    def abrir(pg,user,reabrir=False):
        if pg.url.startswith('http://app.test'): pg.evaluate("u=>{localStorage.__u=u}",user); pg.reload()
        else: pg.goto('http://app.test/')
        pg.wait_for_function("window.__t && __t.FP().sin"); pg.wait_for_timeout(300)
        pg.evaluate("document.querySelectorAll('#splash,#login-video-overlay').forEach(e=>e.remove())")
        pg.evaluate("r=>{(r?__t.reabrirActaDeProyecto:__t.selectProject)('sin','Sin SSTA');}",reabrir); pg.wait_for_timeout(1500)
        return pg.evaluate(CNT)
    def salir(pg):
        pg.evaluate("document.getElementById('btn-cerrar-sesion').click()"); pg.wait_for_timeout(500)
        if pg.locator('#confirm-modal-overlay.active').count(): pg.click('#confirm-modal-accept'); pg.wait_for_timeout(300)
    s=dict(seed); s.pop('actas/sin/historial/a')
    # 1. PrePAC con Ana, cierra sesion y entra Beto (y un administrador)
    pg=pag(R1,s); abrir(pg,R1); pg.evaluate("__t.crearPrePac('pr','2026-12-10')"); pg.wait_for_timeout(2500)
    n=pg.evaluate(CNT); ok(n==3,'Ana crea PrePAC ('+str(n)+')')
    pg.evaluate("document.getElementById('filter-programmed').click()"); pg.wait_for_timeout(300)
    t=pg.locator('.prepac-tag').first.get_attribute('title'); ok('proyección' in t and 'Registrador: Ana Uno (reg1@x.co)' in t and pg.locator('.qt-resp').first.get_attribute('title')=='Registrador: Ana Uno (reg1@x.co)','etiqueta PR/LB: al pasar el cursor dice el registrador '+repr(t)); salir(pg)
    VER="document.getElementById('filter-programmed').checked||document.getElementById('filter-programmed').click()"
    n=abrir(pg,R2); pg.evaluate(VER); pg.wait_for_timeout(300)
    ok(n==0 and pg.locator('.qt-summary-line').count()==0,'Beto no ve lo programado por Ana ('+str(n)+')')
    # El administrador ve lo de Ana y lo suyo, con su registrador; lo ajeno no se edita ni pasa a su borrador
    n=abrir(pg,'admin@x.co'); pg.evaluate("()=>{__t.qtt.set(2,[{text:'Mia',qty:'5',unit:'m2',contractor:'ALFA SAS',responsable:'admin@x.co',responsableNombre:'Admin'}]); __t.updateActaButton();}")
    pg.evaluate(VER); pg.wait_for_timeout(2600)
    t=[x.get_attribute('title') for x in pg.locator('.qt-resp').all()]
    ok(n==0 and sorted(t)==['Registrador: Admin (admin@x.co)']+['Registrador: Ana Uno (reg1@x.co)']*3,'administrador ve lo suyo y lo de Ana '+str(t))
    ok(pg.locator('.qt-del-btn').count()==1 and pg.locator('.qt-summary-edit-btn').count()==1,'solo puede editar o eliminar lo suyo')
    pe=pg.evaluate("__D['estadoEjecucion/sin'].programacionPendiente"); ok(len(pe['admin@x_co']['tareas'])==1 and len(pe['reg1@x_co']['tareas'])==3,'lo de Ana no se copia al borrador del administrador')
    pg.screenshot(path=SP+'/admin_ve.png')
    pg.locator('.qt-del-btn').click(); pg.wait_for_timeout(300); ok(pg.locator('.qt-summary-line').count()==3 and pg.evaluate(CNT)==0,'eliminar quita la suya y deja las de Ana')
    n=abrir(pg,R1); ok(n==3,'Ana recupera lo suyo ('+str(n)+')')
    # 2. Borrador de Beto que quedo con tareas de Ana (navegador o Firestore)
    for donde in ('navegador','Firestore'):
        pg=pag(R2,s); pg.goto('http://app.test/'); pg.wait_for_function("window.__t && __t.FP().sin")
        pg.evaluate("""d=>{const l=(t,r)=>[{text:t,qty:'1',unit:'%',contractor:'ALFA SAS',responsable:r,responsableNombre:r}];
          const o={guardadoEl:new Date().toISOString(),fecha:new Date().toISOString(),correo:'reg2@x.co',tareas:{2:l('De Ana','reg1@x.co'),3:l('De Beto','reg2@x.co')}};
          if(d==='navegador') localStorage.setItem('pac_borrador_programacion_reg2@x.co_sin',JSON.stringify(o));
          else { __D['estadoEjecucion/sin']={programacionPendiente:{'reg2@x_co':o}}; sessionStorage.__D=JSON.stringify(__D); }}""",donde)
        n=abrir(pg,R2); t=pg.evaluate("[...__t.qtt.values()].flat().map(l=>l.text)")
        ok(t==['De Beto'],'borrador mezclado en '+donde+': Beto solo ve lo suyo '+str(t))
    # 3. Acta ya finalizada: el registrador ve lo suyo; el administrador, todo
    pg=pag(R2,seed); n=abrir(pg,R2,True); ok(n==1,'reabrir: Beto ve solo su tarea ('+str(n)+')')
    pg=pag('admin@x.co',seed); n=abrir(pg,'admin@x.co',True); print('INFO  reabrir como administrador carga',n,'de 3')
    # 4. Caso real: acta vieja sin registradores. Nadie la ve como suya, no se
    # pierde al finalizar y las copias que quedaron en borradores no se duplican
    s4=json.loads(json.dumps(seed))
    for c in s4['actas/sin/historial/a']['contractors']:
        for t in c['tasks']: t.pop('responsable'); t.pop('responsableNombre')
    TS=s4['actas/sin/historial/a']['timestamp']
    copia=lambda r,t:{'correo':r,'nombre':r,'fecha':'2026-12-10T00:00:00Z','reabierta':TS,'tareas':t}
    vieja=[{'text':'Piso 1','qty':'10','unit':'m2','contractor':'ALFA SAS','aptos':[],'elementosBIM':[]}]
    s4['estadoEjecucion/sin']={'programacionPendiente':{'reg1@x_co':copia(R1,{'2':vieja}),'reg2@x_co':copia(R2,{'2':vieja})}}
    for u,re_,esp in [(R2,False,0),(R2,True,0),('admin@x.co',True,3)]:
        pg=pag(u,s4); n=abrir(pg,u,True) if re_ else (pg.goto('http://app.test/'),pg.wait_for_function("window.__t && __t.FP().sin"),pg.evaluate("async()=>{await __t.reabrirActaDeProyecto('sin','Sin SSTA')}"),pg.evaluate(CNT))[-1]
        ok(n==esp,'acta sin registradores: '+u+' ve '+str(n))
        if not re_: pg.evaluate("__t.crearPrePac('pr','2026-12-10')")
        pg.evaluate("async()=>{window.html2pdf=()=>({set(){return this},from(){return this},toPdf(){return this},get:async()=>({save(){}})}); await __t.generateActa();}"); pg.wait_for_timeout(400)
        ac=sorted(db(pg,'actas/sin/historial/'),key=lambda a:a['timestamp']); tx=sorted(t['text'] for c in ac[-1]['contractors'] for t in c['tasks'] if not t.get('responsable'))
        ok(len(ac)==2 and tx==['Apto 1','Piso 1','Piso 2'],'  al finalizar, las 3 quedan una sola vez en el acta '+str(tx)+' ('+str(len(ac))+' actas)')
    # 5. Pestaña "Actividades programadas": cada registrador lo suyo; el administrador, todo
    for u,esp in [(R1,2),(R2,1),('admin@x.co',3)]:
        pg=pag(u,seed); abrir(pg,u,True); n=pg.evaluate("document.querySelector('#vs-prog-acta').textContent"); ok('('+str(esp)+' tareas)' in n,'actas programadas, '+u+': '+n.strip()[-12:])
    # 6. Administrador reabre un acta que Ana tambien reabrio: no se repite al ver ni al finalizar
    s6=json.loads(json.dumps(seed)); l=lambda t,q,c:[{'text':t,'qty':q,'unit':'m2','contractor':c,'aptos':[],'elementosBIM':[],'responsable':R1,'responsableNombre':'Ana Uno'}]
    s6['estadoEjecucion/sin']={'programacionPendiente':{'reg1@x_co':copia(R1,{'2':l('Piso 1','10','ALFA SAS')})}}
    pg=pag('admin@x.co',s6); abrir(pg,'admin@x.co',True); pg.evaluate(VER); pg.wait_for_timeout(300); n=pg.locator('.qt-summary-line').count()
    pg.evaluate("async()=>{window.html2pdf=()=>({set(){return this},from(){return this},toPdf(){return this},get:async()=>({save(){}})}); await __t.generateActa();}"); pg.wait_for_timeout(400)
    ac=sorted(db(pg,'actas/sin/historial/'),key=lambda a:a['timestamp'])[-1]; m=sum(len(c['tasks']) for c in ac['contractors']); ok(n==3 and m==3,'sin repetidas: ve '+str(n)+', acta con '+str(m))
    # 7. Encabezado: nombre y correo de quien inicio sesion (sale al terminar el video)
    pg=pag('admin@x.co',seed); pg.goto('http://app.test/'); pg.wait_for_function("window.__t && __t.FP().sin && document.querySelector('#login-video-overlay.active')"); pg.evaluate("document.getElementById('login-video').dispatchEvent(new Event('ended'))")
    pg.wait_for_function("document.getElementById('ub-nombre').textContent",timeout=12000); pg.evaluate("()=>{__t.selectProject('sin','Sin SSTA')}"); pg.wait_for_timeout(1500)
    u=pg.locator('#user-badge').inner_text().split(chr(10))[0]; ok(u.startswith('Admin (admin@x.co)'),'encabezado: '+u); pg.screenshot(path=SP+'/encabezado.png')
    # 8. Semana de planeacion: nueva = desde hoy; acta reabierta = desde el dia en que se cerro (tambien al recargar)
    import datetime as DT
    SEM="(()=>{const s=__t.semanaPlaneacion(); return [s.iniISO, s.finISO];})()"; sem=lambda d:[str(d),str(d+DT.timedelta(days=7))]
    c=DT.datetime.fromisoformat(TS.replace('Z','+00:00')).astimezone().date()
    pg=pag(R1,seed); abrir(pg,R1); v=pg.evaluate(SEM); ok(v==sem(DT.date.today()),'semana de planeacion, programacion nueva: '+str(v))
    pg=pag(R1,seed); abrir(pg,R1,True); v=pg.evaluate(SEM); h=pg.locator('#mpp-semana').text_content()
    ok(c!=DT.date.today() and v==sem(c) and ' '+str(c.day)+' ' in h.split(' al ')[0],'semana de planeacion, acta reabierta: '+str(v)+' '+h)
    pg.wait_for_timeout(2600); abrir(pg,R1,True); v=pg.evaluate(SEM); ok(v==sem(c),'  igual al recargar y volver a reabrir: '+str(v))
    ok(not errs,'sin errores: '+str(errs))
    b.close()
'''
exec(compile(base + prueba, 'probar_usuarios', 'exec'))
