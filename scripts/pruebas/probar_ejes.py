"""Ejes del IFC (rejilla de Revit) en el visor del tablero. Convierte un IFC
local (no se sube a ningun lado), revisa que los ejes caigan sobre el modelo y
que el boton los muestre/oculte. Uso:
python scripts/pruebas/probar_ejes.py <archivo.ifc> [captura.png]"""
import os, sys, json
IFC = sys.argv[1]; FOTO = sys.argv[2] if len(sys.argv) > 2 else ''
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_ssta.py'), encoding='utf-8').read()
base = base[:base.index('    # --- formulario')]
base = base.replace("construirHtmlActa,funcionActiva", "construirHtmlActa,funcionActiva,cargarScriptThree,convertirIFCaJSON,mostrarControlActividades,ctlCargarProyecto,ctl:()=>CTL,bim:()=>BIM,setModelo:(slug,els,ejes)=>{modeloBIMCache={slug,promesa:Promise.resolve({elements:els,ejes})}}")
base = base.replace("            if u.startswith('http://app.test/') :",
    "            if 'cdn.jsdelivr.net/npm/three' in u or 'cdn.jsdelivr.net/npm/web-ifc' in u: return route.continue_()\n"
    "            if u.startswith('http://app.test/') :")
prueba = "    IFC=" + repr(IFC) + "; FOTO=" + repr(FOTO) + "\n" + r'''
    s2=dict(seed); s2['modelosBIM/sin']={}
    c=pag('admin@x.co',s2); c.goto('http://app.test/'); c.wait_for_function('window.__t && __t.FP().sin'); c.wait_for_timeout(500)
    c.evaluate("document.querySelectorAll('#splash,#login-video-overlay').forEach(e=>e.remove())")
    datos=list(open(IFC,'rb').read())
    c.evaluate("d=>{window.__ifc=new Uint8Array(d).buffer; window.__conv=__t.convertirIFCaJSON(window.__ifc,'m.ifc',()=>{});}", datos)
    c.wait_for_selector('#btn-confirmar-mapeo-ifc',timeout=120000); c.click('#btn-confirmar-mapeo-ifc')
    r=c.evaluate("""async()=>{const d=await window.__conv; window.__d=d; const bb=d.bbox; const xs=d.ejes.flatMap(e=>e.p);
      const dentro=xs.filter(p=>p[0]>=bb.min[0]-30&&p[0]<=bb.max[0]+30&&p[1]>=bb.min[1]-30&&p[1]<=bb.max[1]+30).length;
      return {n:d.ejes.length, tags:d.ejes.slice(0,6).map(e=>e.tag), dentro, puntos:xs.length, bb, conColor:d.elements.filter(e=>e.colorIFC).length, total:d.elements.length};}""")
    print('EJES', json.dumps(r))
    ok(r['n']>0 and r['dentro']==r['puntos'],'se leen los ejes del IFC y caen sobre el modelo ('+str(r['n'])+' ejes)')
    ok(r['conColor']>0,'se guarda el color del material ('+str(r['conColor'])+' de '+str(r['total'])+')')
    v=c.evaluate("""async()=>{const d=window.__d; d.elements.forEach((e,i)=>{e.wbsVinculado=i%2?'1.1':null;}); __t.setModelo('sin',d.elements,d.ejes);
      await __t.cargarScriptThree(); localStorage.removeItem('pac_bim_ejes'); await __t.mostrarControlActividades(); await __t.ctlCargarProyecto('sin');
      document.querySelectorAll('[id$=overlay].active').forEach(e=>e.classList.remove('active'));
      document.querySelector('[data-ctl-estado=""]').click();
      const b=document.querySelector('#ctl-visor .ctl-btn-ejes'), M=()=>document.querySelectorAll('.bim-ejes span.marcado').length;
      const vis=()=>document.querySelector('.bim-ejes').style.display!=='none';
      const r={visible:!b.hidden, ocultoInicial:!vis()};
      b.click(); r.todos=M(); r.activo=b.classList.contains('active'); r.marcas=document.querySelectorAll('.bim-ejes span').length;
      b.click(); r.nombres=vis(); r.antes=M();
      document.querySelector('.bim-ejes span[data-eje="0"]').click(); r.uno=M(); return r;}""")
    c.wait_for_timeout(800)
    ok(v['visible'] and v['ocultoInicial'] and v['nombres'] and v['antes']==0 and v['uno']==2 and v['activo'] and v['todos']==v['marcas']==2*r['n'],'ejes: ocultos -> marcados -> tenues; clic en un nombre marca ese eje '+str(v))
    l=c.evaluate("""(()=>{const B=__t.bim(), cv=B.renderer.domElement, r=cv.getBoundingClientRect(), p=B.geoEjes.attributes.position.array;
      const a=new THREE.Vector3(p[0],p[1],p[2]).project(B.camera), b=new THREE.Vector3(p[3],p[4],p[5]).project(B.camera);
      const x=r.left+((a.x+b.x)/4+0.5)*r.width, y=r.top+(0.5-(a.y+b.y)/4)*r.height; return [x,y];})()""")
    antes=c.evaluate("document.querySelectorAll('.bim-ejes span.marcado').length")
    c.mouse.click(l[0],l[1]); c.wait_for_timeout(200)
    despues=c.evaluate("document.querySelectorAll('.bim-ejes span.marcado').length")
    ok(despues!=antes,'clic sobre la linea de un eje lo marca/atenua ('+str(antes)+' -> '+str(despues)+')')
    if FOTO:
        c.evaluate("document.querySelector('.bim-ejes span[data-eje=\"3\"]').click()"); c.wait_for_timeout(500); c.screenshot(path=FOTO)
    x=c.evaluate("(()=>{const B=__t.bim(); const L=B.scene.children.find(o=>o.isLineSegments&&o.geometry===B.geoEjesM); const m=L.material.opacity; B.ejesApagados=true; B.ejes.aplicar(); const r=[m, L.visible, document.querySelector('.bim-ejes').style.display]; B.ejesApagados=false; B.ejes.aplicar(); return r;})()")
    ok(x[0]>0.5 and x[1]==False and x[2]=='none','marcados en gris oscuro y apagados al filtrar una unidad '+str(x))
    o=c.evaluate("(()=>{document.querySelector('#ctl-visor .ctl-btn-ejes').click(); const B=__t.bim(); const L=B.scene.children.find(o=>o.isLineSegments&&o.geometry===B.geoEjes); return [L.visible, document.querySelector('.bim-ejes').style.display, localStorage.getItem('pac_bim_ejes')];})()")
    ok(o==[False,'none','2'],'tercer clic: ejes invisibles '+str(o))
    n=c.evaluate("""(()=>{const B=__t.bim(), V=B.ctlVis, p=B.geoEjes.attributes.position.array, ys=[]; for(let k=1;k<p.length;k+=3) ys.push(p[k]);
      const bajo=Math.min(...ys), ctl=V.caja?V.caja[1]:B.geo.boundingBox.min.y;
      const alto=B.geo.boundingBox.max.y-3; B.ejes.nivel(alto); const ys2=[]; for(let k=1;k<p.length;k+=3) ys2.push(p[k]);
      B.ejes.nivel(ctl); return {bajo, ctl, subido:Math.min(...ys2), alto};})()""")
    ok(abs(n['bajo']-n['ctl'])<0.01 and abs(n['subido']-n['alto'])<0.01,'los ejes se dibujan en el nivel del elemento visible mas bajo '+str(n))
    ok(not errs,'sin errores: '+str(errs))
    b.close()
'''
exec(compile(base + prueba, 'probar_ejes', 'exec'))
