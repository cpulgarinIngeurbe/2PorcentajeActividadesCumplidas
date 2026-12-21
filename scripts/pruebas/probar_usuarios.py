"""Dos cuentas en el mismo navegador: lo que programa una (PrePAC) no debe
aparecerle a la otra. Uso: python scripts/pruebas/probar_usuarios.py"""
import os, json
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_registradores.py'), encoding='utf-8').read()
base = base[:base.index('prueba = ')].replace("reconciliarPendiente,updateActaButton", "reconciliarPendiente,updateActaButton,crearPrePac,selectProject", 1)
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
    n=pg.evaluate(CNT); ok(n==3,'Ana crea PrePAC ('+str(n)+')'); salir(pg)
    for u in (R2,'admin@x.co'):
        n=abrir(pg,u); ok(n==0 and pg.locator('.qt-summary-line').count()==0,u+' no ve lo programado por Ana ('+str(n)+')')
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
    ok(not errs,'sin errores: '+str(errs))
    b.close()
'''
exec(compile(base + prueba, 'probar_usuarios', 'exec'))
