"""IFC con la programacion: escribe el grupo de propiedades PAC_Programacion
en elementos de un IFC local (no se sube a ningun lado) y lo vuelve a abrir
para revisar que quedo. Uso: python scripts/pruebas/probar_ifc_pac.py <archivo.ifc>"""
import os, sys, json
IFC = sys.argv[1]
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_ssta.py'), encoding='utf-8').read()
base = base[:base.index('    # --- formulario')]
base = base.replace("construirHtmlActa,funcionActiva", "construirHtmlActa,funcionActiva,escribirPsetPacIFC,cargarScriptWebIFC,WB:()=>WEBIFC_BASE,TIPOS:()=>IFC_BUILDING_TYPES")
base = base.replace("            if u.startswith('http://app.test/') :",
    "            if 'cdn.jsdelivr.net/npm/web-ifc' in u: return route.continue_()\n"
    "            if u.startswith('http://app.test/') :")
prueba = "    IFC=" + repr(IFC) + "\n" + r'''
    c=pag('admin@x.co',seed); c.goto('http://app.test/'); c.wait_for_function('window.__t && __t.FP().sin'); c.wait_for_timeout(500)
    datos=list(open(IFC,'rb').read())
    r=c.evaluate("""async d=>{
      await __t.cargarScriptWebIFC(); const api=new WebIFC.IfcAPI(); api.SetWasmPath(__t.WB(),true); await api.Init();
      const abrir=b=>api.OpenModel(new Uint8Array(b));
      const guids=m=>{const g=[]; for(const tn of __t.TIPOS()){const v=api.GetLineIDsWithType(m,WebIFC[tn],false); for(let i=0;i<v.size();i++) g.push(api.GetLine(m,v.get(i),false).GlobalId.value);} return g;};
      const m0=abrir(new Uint8Array(d)); const todos=guids(m0); api.CloseModel(m0);
      const elegidos=todos.slice(0,40);
      const filas=elegidos.map((g,i)=>({guid:g, props:{PAC_WBS:'1.'+(i%3), PAC_Actividad:'Estructura Construcción '+(i%3), PAC_Estado:i%2?'Ejecutado':'Pendiente', PAC_Contratista:''}}));
      filas.push({guid:'NOEXISTE0000000000000x', props:{PAC_WBS:'9'}});
      const out=await __t.escribirPsetPacIFC(new Uint8Array(d).buffer, filas);
      const m1=abrir(out.bytes); const leido=new Map();
      const rels=api.GetLineIDsWithType(m1,WebIFC.IFCRELDEFINESBYPROPERTIES,false);
      for(let i=0;i<rels.size();i++){const rel=api.GetLine(m1,rels.get(i),false); const ps=api.GetLine(m1,rel.RelatingPropertyDefinition.value,false);
        if(!ps.Name||ps.Name.value!=='PAC_Programacion') continue;
        const props={}; ps.HasProperties.forEach(h=>{const p=api.GetLine(m1,h.value,false); props[p.Name.value]=p.NominalValue.value;});
        rel.RelatedObjects.forEach(h=>{const e=api.GetLine(m1,h.value,false); leido.set(e.GlobalId.value,props);});}
      const total=guids(m1).length; api.CloseModel(m1);
      const bien=filas.slice(0,elegidos.length).filter(f=>{const p=leido.get(f.guid); return p&&p.PAC_WBS===f.props.PAC_WBS&&p.PAC_Actividad===f.props.PAC_Actividad&&p.PAC_Estado===f.props.PAC_Estado&&!('PAC_Contratista' in p);}).length;
      return {n:elegidos.length, escritos:out.escritos, faltan:out.faltan, leidos:leido.size, bien, antes:todos.length, despues:total, ejemplo:leido.get(elegidos[0])};}""", datos)
    print('IFC', json.dumps(r, ensure_ascii=False))
    ok(r['escritos']==r['n'] and r['faltan']==1,'cuenta escritos y los que no estan en el archivo')
    ok(r['leidos']==r['n'] and r['bien']==r['n'],'al reabrir el IFC cada elemento trae su PAC_Programacion (con tildes, sin vacios)')
    ok(r['antes']==r['despues'],'el IFC conserva todos sus elementos ('+str(r['despues'])+')')
    ok(not errs,'sin errores: '+str(errs))
    b.close()
'''
exec(compile(base + prueba, 'probar_ifc_pac', 'exec'))
