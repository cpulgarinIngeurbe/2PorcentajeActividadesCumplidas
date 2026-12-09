"""Prueba con la base simulada de probar_ssta.py: reabrir acta sin perder
contratistas (aunque ya no esten en la lista), eliminar tarea sin
confirmacion, fechas PAC/ACC al pasar por la tarjeta del proyecto y aviso de
registro pendiente. Uso: python scripts/pruebas/probar_reabrir.py"""
import os, json
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_ssta.py'), encoding='utf-8').read()
base = base[:base.index('    # --- formulario')]
base = base.replace("construirHtmlActa,funcionActiva", "construirHtmlActa,funcionActiva,reabrirActaDeProyecto,guardarImagenesHD,leerImagenesHD,copiaLivianaFotos,crearFotografoBIM,cargarScriptThree")
ACTA = "dict(acta,contractors=[{'name':'ALFA SAS','tasks':[{'activity':'Excavación','wbs':'1.1','text':'Eje A','qty':'5','unit':'m3'}]}," \
       "{'name':'GAMMA RETIRADO','tasks':[{'activity':'Excavación','wbs':'1.1','text':'Eje C','qty':'2','unit':'m3'}]}," \
       "{'name':'BETA SAS','tasks':[{'activity':'Excavación','wbs':'1.1','text':'Eje B','qty':'3','unit':'m3','contractor':'BETA SAS'}]}])"
base = base.replace("'actas/con/historial/a':acta,'actas/sin/historial/a':acta}",
    "'actas/sin/historial/a':" + ACTA + ",'config/contractors':{'sin':['ALFA SAS','BETA SAS']}}\n"
    "seed['cronogramasGenerales/sin'].update({'generatedAt':'2026-12-05T15:30:00Z','fechaAcc':'2026-12-04','versionAcc':'v7'})")
T = [{'id': 1, 'name': 'Estructura', 'level': 0, 'wbs': '1', 'summary': True, 'pct': 0},
     {'id': 2, 'name': 'Excavación', 'level': 1, 'wbs': '1.1', 'pct': 10, 'start': '2026-12-01', 'finish': '2026-12-20'}]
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
    pg.click('[data-edit-programmed-task]'); pg.wait_for_timeout(400)
    v=pg.evaluate("[...document.querySelectorAll('select.qt-contractor')].map(s=>s.value)")
    ok(v[:3]==['ALFA SAS','GAMMA RETIRADO','BETA SAS'],'reabrir: conserva contratistas, incluso uno fuera de la lista: '+str(v))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    n=pg.locator('.qt-summary-line').count(); pg.locator('[data-del-programmed-task]').first.click(); pg.wait_for_timeout(300)
    ok(pg.locator('.qt-summary-line').count()==n-1 and not any(e.startswith('alert') for e in errs),'eliminar: sin confirmacion')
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
      const els=[]; for(let p=0;p<20;p++) for(let i=0;i<12;i++) els.push(caja('e'+p+'_'+i,i*2,0,p*3,0.3,2.8,8));
      const f=__t.crearFotografoBIM(els,3840,2160); const img=f.foto(new Set(els.filter(e=>e.globalId.startsWith('e5_')).map(e=>e.globalId)),null,0.92); f.cerrar();
      const grande=img+'A'.repeat(2000000-img.length%4);
      const fotos=[{contratista:'A',actividad:'Muro',n:3,img:img},{contratista:'A',actividad:'Placa',n:1,img:grande}];
      await __t.guardarImagenesHD('sin','acta1',fotos); const hd=await __t.leerImagenesHD('sin','acta1');
      const liv=await __t.copiaLivianaFotos(fotos);
      return {len4k:img.length, partes:Object.keys(__D).filter(k=>k.startsWith('actas/sin/historial/acta1/imagenes/')).length, ok0:hd.get(0)===img, ok1:hd.get(1)===grande, liv:liv.map(x=>x.img.length)};}""")
    print(r)
    ok(r['ok0'] and r['ok1'] and r['partes']>=4,'imagenes 4K: se guardan partidas y se leen completas')
    ok(0<r['liv'][0]<250000,'copia liviana para el acta (960 px)')
    ok(not errs,'sin errores: '+str(errs))
    b.close()
'''
exec(compile(base + prueba, 'probar_reabrir', 'exec'))
