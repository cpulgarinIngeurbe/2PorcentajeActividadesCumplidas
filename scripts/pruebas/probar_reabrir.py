"""Prueba con la base simulada de probar_ssta.py: reabrir acta sin perder
contratistas (aunque ya no esten en la lista), eliminar tarea sin
confirmacion, fechas PAC/ACC al pasar por la tarjeta del proyecto y aviso de
registro pendiente. Uso: python scripts/pruebas/probar_reabrir.py"""
import os, json
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_ssta.py'), encoding='utf-8').read()
base = base[:base.index('    # --- formulario')]
base = base.replace("construirHtmlActa,funcionActiva", "construirHtmlActa,funcionActiva,reabrirActaDeProyecto,abrirAdminModal,crearFotografoBIM,cargarScriptThree,openQuickTask,aplicarSeleccionBIMALinea,crearPrePac,mostrarControlActividades,ctlCargarProyecto,ctlSeleccionar,ctl:()=>CTL,setModelo:(slug,els)=>{modeloBIMCache={slug,promesa:Promise.resolve({elements:els})}},tb:()=>taskById,qtEstado:()=>({rows:quickTaskDraftRows,idx:quickTaskBIMTargetIndex}),qtt:quickTasksByTask")
ACTA = "dict(acta,contractors=[{'name':'ALFA SAS','tasks':[{'activity':'Excavación','wbs':'1.1','text':'Eje A','qty':'5','unit':'m3'}]}," \
       "{'name':'GAMMA RETIRADO','tasks':[{'activity':'Excavación','wbs':'1.1','text':'Eje C','qty':'2','unit':'m3'}]}," \
       "{'name':'BETA SAS','tasks':[{'activity':'Excavación','wbs':'1.1','text':'Eje B','qty':'3','unit':'m3','contractor':'BETA SAS'}]}])"
base = base.replace("'actas/con/historial/a':acta,'actas/sin/historial/a':acta}",
    "'actas/sin/historial/a':" + ACTA + ",'config/contractors':{'sin':['ALFA SAS','BETA SAS']}}\n"
    "seed['cronogramasGenerales/sin'].update({'generatedAt':'2026-12-05T15:30:00Z','fechaAcc':'2026-12-04','versionAcc':'v7'})")
T = [{'id': 1, 'name': 'Estructura', 'level': 0, 'wbs': '1', 'summary': True, 'pct': 0},
     {'id': 2, 'name': 'Excavación', 'level': 1, 'wbs': '1.1', 'pct': 10, 'start': '2026-12-01', 'finish': '2026-12-20'},
     {'id': 3, 'name': 'Relleno', 'level': 1, 'wbs': '1.2', 'pct': 100, 'start': '2026-12-01', 'finish': '2026-12-20'}]
base = base.replace("            if u.startswith('http://app.test/') :",
    "            if 'cdn.jsdelivr.net/npm/three' in u: return route.continue_()\n            if 'api.github.com' in u: avisos.append(route.request.post_data or ''); return route.fulfill(status=204,body='')\n"
    "            if u.split('?')[0].endswith('/data/sin.json'): return route.fulfill(body=" + repr(json.dumps(T)) + ",content_type='application/json')\n"
    "            if u.startswith('http://app.test/') :")
base = base.replace("errs=[]", "errs=[]; avisos=[]", 1)
prueba = r'''
    pg=pag('admin@x.co',seed); pg.goto('http://app.test/'); pg.wait_for_function("window.__t && __t.FP().con")
    pg.wait_for_selector('.project-card[data-slug="sin"] .pc-cargues',state='attached')
    txt=pg.locator('.project-card[data-slug="sin"] .pc-cargues').text_content()
    ok('Fecha PAC' in txt and '04/12/2026 (v7)' in txt,'tarjeta: fecha PAC y sincronizacion ACC: '+txt)
    ok('Sin sincronizar' in pg.locator('.project-card[data-slug="con"] .pc-cargues').text_content(),'tarjeta sin ACC: Sin sincronizar')
    pg.evaluate("document.querySelectorAll('#splash,#login-video-overlay').forEach(e=>e.remove())")
    try: pg.hover('.project-card[data-slug="sin"]',timeout=3000); pg.wait_for_timeout(300); pg.locator('.project-card[data-slug="sin"]').screenshot(path=SP+'/tarjeta.png')
    except Exception as e: print('sin captura de tarjeta:',str(e)[:80])
    pg.evaluate("__t.reabrirActaDeProyecto('sin','Sin SSTA')"); pg.wait_for_selector('.manual-activities',state='attached'); pg.wait_for_timeout(800)
    pg.evaluate("document.querySelectorAll('#splash,#login-video-overlay').forEach(e=>e.remove()); document.querySelectorAll('[id$=overlay].active').forEach(e=>e.classList.remove('active'))")
    pg.check('#filter-programmed'); pg.wait_for_timeout(300)
    pg.click('.qt-summary-line >> nth=0', position={'x':40,'y':5}); pg.wait_for_timeout(400)
    ok(pg.locator('select.qt-contractor').count()>0,'clic sobre la tarea abre la edicion')
    v=pg.evaluate("[...document.querySelectorAll('select.qt-contractor')].map(s=>s.value)")
    ok(v[:3]==['ALFA SAS','GAMMA RETIRADO','BETA SAS'],'reabrir: conserva contratistas, incluso uno fuera de la lista: '+str(v))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    cnt="[...__t.qtt.values()].reduce((a,l)=>a+l.length,0)"; n0=pg.evaluate(cnt)
    pg.evaluate("__t.reabrirActaDeProyecto('sin','Sin SSTA')"); pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelectorAll('[id$=overlay].active').forEach(e=>e.classList.remove('active'))")
    n1=pg.evaluate(cnt); ok(n0==3 and n1==3,'reabrir dos veces: no duplica tareas ('+str(n0)+' -> '+str(n1)+')')
    pg.check('#filter-programmed'); pg.wait_for_timeout(300)
    n=pg.locator('.qt-summary-line').count(); pg.locator('[data-del-programmed-task]').first.click(); pg.wait_for_timeout(300)
    ok(pg.locator('.qt-summary-line').count()==n-1 and not any(e.startswith('alert') for e in errs),'eliminar: sin confirmacion')
    r=pg.evaluate("""()=>{const t=[...__t.tb().values()].find(x=>x.wbs==='1.1'); __t.qtt.clear(); __t.crearPrePac('pr','2026-12-10',null); const pre=JSON.stringify(__t.qtt.get(t.id));
      __t.openQuickTask(t.id); const e=__t.qtEstado(); const idx=e.idx;
      __t.aplicarSeleccionBIMALinea(t, idx, [{globalId:'g1',nivel:'Piso 5'},{globalId:'g2',nivel:'Piso 5'}]);
      const l=__t.qtEstado().rows; const l0={...l[0]}; __t.aplicarSeleccionBIMALinea(t, idx, []); const vacio={...__t.qtEstado().rows[0]}; return {pre, idx, n:l.filter(x=>x.text).length, l0, vacio};}""")
    print(r)
    pg.evaluate("__t.abrirAdminModal('<h2>Resumen de reunión</h2>')"); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok(not pg.evaluate("document.getElementById('admin-modal-overlay').classList.contains('active')"),'Esc cierra el resumen (aunque el foco este en un campo detras)')
    pg.evaluate("__t.abrirAdminModal('<h2>Resumen</h2><select id=sx><option>6 semanas</option></select>'); document.getElementById('sx').focus()"); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok(not pg.evaluate("document.getElementById('admin-modal-overlay').classList.contains('active')"),'Esc cierra el resumen con el foco en su lista de semanas')
    ok(pg.evaluate("!__t.qtt.has([...__t.tb().values()].find(x=>x.wbs==='1.2').id)"),'PrePAC no incluye actividades con % Avance al 100')
    l0=r['l0']; v=r['vacio']
    ok(r['idx']==0 and r['n']==1 and l0['text']=='Excavación' and l0['qty']=='50' and l0['unit']=='%' and l0['elementosBIM']==['g1','g2'] and l0['prepac']=='pr','PrePAC + BIM: misma tarea intacta (texto, % y unidad), solo se asocian los elementos')
    ok(v['text']=='Excavación' and v['qty']=='50' and v['unit']=='%' and not v['elementosBIM'],'PrePAC + BIM: quitar la seleccion deja la tarea igual')
    q=pag('nuevo@x.co',seed); q.add_init_script("window.GITHUB_TOKEN='t'"); q.goto('http://app.test/'); q.wait_for_timeout(2500)
    ok(len(avisos)==1 and 'aviso_registro' in avisos[0] and 'nuevo@x.co' in avisos[0],'registro sin acceso: avisa al administrador')
    q.reload(); q.wait_for_timeout(2500)
    ok(len(avisos)==1,'el aviso no se repite en el mismo navegador')
    IMG='data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=='
    h=pg.evaluate("""img=>__t.construirHtmlActa({currentProjectName:'P',totalTasks:3,actaDate:'x',closureDate:'y',priorPacSummary:[],priorCalificacion:null,priorRatings:[],priorContractorsSorted:[],priorGrouped:new Map(),
      contractors:['ALFA'],grouped:new Map([['ALFA',[{activity:'Muro Piso 5',text:'Eje A',qty:'1',unit:'un'},{activity:'Placa Piso 6',text:'Losa',qty:'1',unit:'un'},{activity:'Muro Piso 5',text:'Eje B',qty:'1',unit:'un'}]]]),
      fotosBIM:[{contratista:'ALFA',actividad:'Muro Piso 5',n:110,img:img},{contratista:'ALFA',actividad:'Placa Piso 6',n:5,img:img}]})""",IMG)
    import re as _re
    filas=_re.findall(r'<td>(?:<span[^>]*>C</span>)?(Muro Piso 5|Placa Piso 6)</td>|data-bim-idx="(\d)"',h)
    seq=[a or ('img'+b) for a,b in filas]
    ok(seq==['Muro Piso 5','Placa Piso 6','img1','Muro Piso 5','img0'] and 'bim-fotos' not in h.split('Subtotal')[1][:400],'acta: cada imagen debajo de su actividad: '+str(seq))
    q=b.new_page(); q.set_content(h); q.screenshot(path=SP+'/acta_bim.png',full_page=True)
    r=pg.evaluate("""async()=>{await __t.cargarScriptThree();
      const caja=(id,x,y,z,w,h,d)=>({globalId:id,vertices:[[x,y,z],[x+w,y,z],[x+w,y+d,z],[x,y+d,z],[x,y,z+h],[x+w,y,z+h],[x+w,y+d,z+h],[x,y+d,z+h]],
        faces:[[0,1,2],[0,2,3],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]]});
      const els=[]; for(let p=0;p<25;p++){ for(let i=0;i<30;i++) els.push(caja('m'+p+'_'+i,(i%10)*2.1,Math.floor(i/10)*6,p*3,0.2,2.8,5)); els.push(caja('l'+p,0,0,p*3+2.8,21,0.2,18)); }
      const f=__t.crearFotografoBIM(els,3840,2160); const out=[]; let total=0, quedan=6;
      for(let k=0;k<6;k++){ const cupo=Math.floor((850000-total)/quedan--); const ids=new Set(els.filter(e=>e.globalId.startsWith('m'+(5+k)+'_')).map(e=>e.globalId));
        const img=f.foto(ids,null,{cupo}); total+=img.length; const im=new Image(); await new Promise(r=>{im.onload=r; im.src=img;}); out.push([im.naturalWidth,img.length,img.slice(5,15)]); if(k===0) window.__img=img; }
      f.cerrar(); return {out,total};}""")
    print(r)
    ok(r['total']<=850000 and all(w>=1600 for w,_,_ in r['out']) and r['out'][0][2]=='image/webp','6 imagenes caben en el acta, en WebP y al menos 1600 px')
    q=b.new_page(viewport={'width':1600,'height':900}); q.set_content('<img style="width:1600px" src="'+pg.evaluate('window.__img')+'">'); q.screenshot(path=SP+'/foto_ajustada.png')
    f=pag('admin@x.co',seed); f.goto('http://app.test/'); f.wait_for_function('window.__t')
    f.evaluate("document.querySelectorAll('#splash,#login-video-overlay').forEach(e=>e.remove()); window.__fs=0; window.__fsEl=null; Object.defineProperty(document,'fullscreenEnabled',{get:()=>true}); Object.defineProperty(document,'fullscreenElement',{get:()=>__fsEl}); if(navigator.keyboard) navigator.keyboard.lock=()=>Promise.reject(Error('iframe')); document.documentElement.requestFullscreen=()=>{__fs++; __fsEl=document.documentElement; document.dispatchEvent(new Event('fullscreenchange')); return Promise.resolve();}; window.__salir=()=>{__fsEl=null; document.dispatchEvent(new Event('fullscreenchange'));}")
    f.mouse.click(5,5); f.wait_for_timeout(200)
    ok(f.evaluate('__fs')==1,'pantalla completa: se pide con el primer clic')
    f.evaluate("__t.abrirAdminModal('<h2>Resumen</h2>'); __salir()"); f.wait_for_timeout(100)
    ok(not f.evaluate("document.getElementById('admin-modal-overlay').classList.contains('active')"),'embebida: el Esc que saca de pantalla completa cierra la ventana')
    f.mouse.click(5,5); f.wait_for_timeout(200); ok(f.evaluate('__fs')==2,'embebida: el siguiente clic vuelve a pantalla completa')
    f.evaluate('__salir()'); f.keyboard.press('Escape'); f.wait_for_timeout(100); f.mouse.click(5,5); f.wait_for_timeout(200)
    ok(f.evaluate('__fs')==2 and 'desactivada' in f.inner_text('body'),'dos Esc seguidos: se queda sin pantalla completa')
    e=pag('admin@x.co',seed); e.goto('http://sharepoint.test/'); e.set_content('<div style="height:300px">SharePoint</div><iframe src="http://app.test/" style="width:1200px;height:500px"></iframe><div style="height:3000px"></div>')
    e.wait_for_timeout(4000); e.mouse.move(600,550); e.mouse.wheel(0,1500); e.wait_for_timeout(500); e.mouse.wheel(0,1500); e.wait_for_timeout(500)
    y1=e.evaluate('scrollY'); e.mouse.move(600,850); e.mouse.wheel(0,600); e.wait_for_timeout(500); y2=e.evaluate('scrollY')
    ok(y1==0 and y2>0,'embebida: con el cursor sobre la app no se desplaza la pagina de afuera (y='+str(y1)+'), fuera de ella si ('+str(y2)+')')
    # Control de actividades: el administrador vincula elementos desde "Detalle de actividad"
    def ctl(user):
        s2=dict(seed); s2['modelosBIM/sin']={}
        c=pag(user,s2); c.goto('http://app.test/'); c.wait_for_function('window.__t && __t.FP().sin'); c.wait_for_timeout(500)
        c.evaluate("""async()=>{document.querySelectorAll('#splash,#login-video-overlay').forEach(e=>e.remove()); await __t.cargarScriptThree();
          const caja=(id,x)=>({globalId:id,nivel:'Piso 1',name:'Muro '+id,vertices:[[x,0,0],[x+1,0,0],[x+1,1,0],[x,1,0],[x,0,3],[x+1,0,3],[x+1,1,3],[x,1,3]],faces:[[0,1,2],[0,2,3],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]]});
          __t.setModelo('sin',[caja('g1',0),caja('g2',2),caja('g3',4)]); await __t.mostrarControlActividades(); await __t.ctlCargarProyecto('sin'); document.querySelectorAll('[id$=overlay].active').forEach(e=>e.classList.remove('active')); __t.ctlSeleccionar(2);}""")
        c.wait_for_timeout(800); return c
    c=ctl('admin@x.co')
    ok(c.locator('#ctl-detalle').count()==1,'control: el administrador ve "Detalle de actividad"')
    c.click('#ctl-detalle'); c.wait_for_selector('.ctl-vincular #vp-bim-asignar-visibles-btn:not([disabled])',timeout=8000)
    c.click('#vp-bim-asignar-visibles-btn'); c.wait_for_timeout(800)
    v=c.evaluate("Object.entries(__D).filter(([k])=>k.startsWith('modelosBIM/sin/vinculos/')).map(([k,d])=>[d.wbs,d.globalIds.length])")
    c.keyboard.press('Escape'); c.wait_for_timeout(500)
    ok(v==[['1.1',3]] and not c.evaluate("document.getElementById('admin-modal-overlay').classList.contains('active')") and c.evaluate("__t.ctl().wbsBIM.has('1.1')"),'control: vincula los elementos a la actividad y al cerrar se actualiza el tablero '+str(v))
    ok(c.locator('#ctl-visor canvas').count()>=1,'control: el visor del tablero se vuelve a pintar')
    c.select_option('#ctl-asig-contr','ALFA SAS'); c.wait_for_timeout(800)
    it=c.evaluate("Object.entries(__D).filter(([k])=>k.startsWith('cantidadesPac/sin/items/')).map(([k,d])=>[d.wbs,d.contratista])")
    ok(it==[['1.1','ALFA SAS']] and 'ALFA' in c.inner_text('#ctl-contr') and c.evaluate("document.getElementById('ctl-asig-contr').value")=='ALFA SAS','control: asigna el contratista de la actividad '+str(it))
    c=ctl('ssta@x.co')
    ok(c.locator('#ctl-detalle').count()==0,'control: otro perfil no ve la opcion de vincular')
    ok(not errs,'sin errores: '+str(errs))
    b.close()
'''
exec(compile(base + prueba, 'probar_reabrir', 'exec'))
