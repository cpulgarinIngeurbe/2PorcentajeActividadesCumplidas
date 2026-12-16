"""Prueba en Chrome (Playwright) la calificacion SSTA, el avance semanal y el acta
con una base de datos simulada en memoria: no toca Firestore.
Uso: python scripts/pruebas/probar_ssta.py   (las capturas quedan en la carpeta temporal)"""
import sys,json,os,tempfile
sys.stdout.reconfigure(encoding='utf-8')
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
from playwright.sync_api import sync_playwright
SP=tempfile.gettempdir()
html=open('template/visualizador.html',encoding='utf-8').read()
k=html.rindex('})();\n</script>')
html=html[:k]+"window.__t={showComplianceModal,computePacSummary,construirHtmlActa,funcionActiva,FP:()=>FUNCIONES_PROYECTO};\n"+html[k:]
MOCK=r'''
(()=>{const D=window.__D=JSON.parse(sessionStorage.__D||'null')||SEED; const save=()=>sessionStorage.__D=JSON.stringify(D);
const clone=x=>JSON.parse(JSON.stringify(x)); const chk=o=>{const w=x=>{if(x===undefined)throw Error('undefined en Firestore');if(x&&typeof x==='object')Object.values(x).forEach(w)};w(o)};
const mg=(a,b)=>{for(const k in b){const v=b[k];if(v==='__DEL__')delete a[k];else if(v&&typeof v==='object'&&!Array.isArray(v)&&a[k]&&typeof a[k]==='object'&&!Array.isArray(a[k]))mg(a[k],v);else a[k]=v}return a};
const mf=(d,v,fs)=>{fs.forEach(f=>{const ps=f.split('.');let a=d,b=v;for(let i=0;i<ps.length-1;i++){a=a[ps[i]]=a[ps[i]]&&typeof a[ps[i]]==='object'?a[ps[i]]:{};b=b?b[ps[i]]:undefined}const k=ps[ps.length-1],x=b?b[k]:undefined;if(x===undefined||x==='__DEL__')delete a[k];else a[k]=x});return d};
const ds=(p)=>({id:p.split('/').pop(),exists:p in D,ref:doc(p),data:()=>p in D?clone(D[p]):undefined});
function doc(p){return{path:p,id:p.split('/').pop(),get:async()=>ds(p),set:async(v,o)=>{chk(v);D[p]=o&&o.merge?mg(D[p]||{},clone(v)):o&&o.mergeFields?mf(D[p]||{},clone(v),o.mergeFields):clone(v);save()},update:async v=>{Object.assign(D[p],v);save()},delete:async()=>{delete D[p];save()},onSnapshot:()=>()=>{},collection:c=>col(p+'/'+c)}}
function col(p){const q=(f,o,l)=>({orderBy:(k,d)=>q(f,[k,d],l),limit:n=>q(f,o,n),where:(k,_,v)=>q([...f,[k,v]],o,l),onSnapshot:()=>()=>{},doc:i=>doc(p+'/'+i),
 get:async()=>{if(window.__falla&&p.includes(window.__falla))throw Error('sin conexion');let ks=Object.keys(D).filter(x=>x.startsWith(p+'/')&&!x.slice(p.length+1).includes('/')&&f.every(([a,b])=>D[x][a]===b));if(o)ks.sort((a,b)=>String(D[a][o[0]]).localeCompare(String(D[b][o[0]]))*(o[1]==='desc'?-1:1));if(l)ks=ks.slice(0,l);const docs=ks.map(ds);return{docs,size:docs.length,empty:!docs.length,forEach:g=>docs.forEach(g)}},
 add:async v=>{chk(v);const i='x'+Math.random().toString(36).slice(2);D[p+'/'+i]=clone(v);save();return doc(p+'/'+i)}});return q([],null,null)}
const db={doc,collection:col,batch:()=>{const ops=[];return{set:(r,v,o)=>ops.push(()=>r.set(v,o)),delete:r=>ops.push(()=>r.delete()),update:(r,v)=>ops.push(()=>r.update(v)),commit:async()=>{for(const f of ops)await f()}}}};
const user={email:USER,emailVerified:true}; const auth={currentUser:user,setPersistence:async()=>{},signOut:async()=>{},onAuthStateChanged:f=>setTimeout(()=>f(user),0)};
const A=()=>auth;A.Auth={Persistence:{SESSION:'s'}};const F=()=>db;F.FieldValue={increment:n=>n,serverTimestamp:()=>0,delete:()=>'__DEL__'};
window.firebase={initializeApp(){},auth:A,firestore:F};})();'''
T='2026-12-01T10:00:00Z'
acta={'timestamp':T,'actaDate':'1 de diciembre de 2026','project':'Con SSTA','contractors':[
 {'name':'ALFA SAS','tasks':[{'activity':'Muros','wbs':'1','text':'Piso 1','qty':'10','unit':'m2'},{'activity':'Placa','wbs':'2','text':'Piso 2','qty':'5','unit':'m2'}]},
 {'name':'BETA SAS','tasks':[{'activity':'Redes','wbs':'3','text':'Apto 1','qty':'4','unit':'un'}]},
 {'name':'Administrativo','tasks':[{'activity':'Compra','wbs':'4','text':'OC','qty':'1','unit':'un'}]}]}
seed={'accesos/admin@x.co':{'rol':'admin','activo':True,'nombre':'Admin','entornos':['e']},'accesos/ssta@x.co':{'rol':'ssta','activo':True,'nombre':'Residente','entornos':['e']},
 'proyectos/con':{'entornos':['e'],'funciones':{'ssta':True}},'proyectos/sin':{'entornos':['e']},
 'cronogramasGenerales/con':{'estado':'listo','nombreProyecto':'Con SSTA'},'cronogramasGenerales/sin':{'estado':'listo','nombreProyecto':'Sin SSTA'},
 'actas/con/historial/a':acta,'actas/sin/historial/a':acta}
errs=[]; ok=lambda c,m:print(('OK   ' if c else 'FALLA'),m)
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome')
    def pag(user,seed):
        pg=b.new_context(viewport={'width':1400,'height':850}).new_page()
        def h(route):
            u=route.request.url
            if u.startswith('http://app.test/') :
                if u.split('?')[0]=='http://app.test/': return route.fulfill(body=html,content_type='text/html; charset=utf-8')
                f='template/'+u.split('?')[0][16:]
                return route.fulfill(path=f) if os.path.isfile(f) else route.fulfill(status=404,body='')
            if 'firebase-app-compat' in u: return route.fulfill(body=MOCK.replace('SEED',json.dumps(seed)).replace('USER',json.dumps(user)),content_type='text/javascript')
            route.fulfill(body='',content_type='text/javascript')
        pg.route('**/*',h); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:(errs.append('alert '+d.message),d.accept()))
        return pg
    key=lambda pg,k,n=1:[pg.keyboard.press(k) for _ in range(n)]
    db=lambda pg,pre:pg.evaluate("p=>Object.entries(__D).filter(([k])=>k.startsWith(p)).map(([k,v])=>v)",pre)
    # --- formulario
    pg=pag('ssta@x.co',seed); pg.goto('http://app.test/'); pg.wait_for_selector('.ssta-card')
    ok(pg.locator('#ssta-proyecto option').count()==2,'solo el proyecto activado aparece en SSTA')
    ok(pg.locator('.ssta-card').count()==2,'2 contratistas (sin Administrativo)')
    pg.click('.ssta-card >> nth=0'); pg.fill('#ssta-proceso','Proceso editado'); pg.click('[data-ssta-fila="0"] td:nth-child(2)')
    n=pg.locator('.ssta-fila').count(); key(pg,'ArrowDown',3)
    ok(pg.locator('.ssta-cumple.activo').count()==3,'3 bajadas = 3 Cumple')
    key(pg,'ArrowRight'); pg.keyboard.type('Sin casco c n'); 
    ok(pg.input_value('[data-ssta-obs="3"]')=='Sin casco c n' and pg.locator('.ssta-no.activo').count()==1,'derecha = No cumple; escribir llena la observacion')
    key(pg,'ArrowDown')
    v=lambda: pg.evaluate("(document.querySelector('[data-ssta-fila=\"4\"] .activo')||{dataset:{}}).dataset.sstaV")
    rec=[]
    for t in ['ArrowRight','ArrowRight','ArrowRight','ArrowLeft','ArrowLeft','ArrowLeft']: key(pg,t); rec.append(v())
    ok(rec==['no','na','na','no','cumple','cumple'],'flechas recorren columnas: '+str(rec))
    key(pg,'ArrowDown'); key(pg,'ArrowRight',2); key(pg,'ArrowUp',3); key(pg,'ArrowDown',3); ok(pg.locator('.ssta-no.activo').count()==1 and pg.locator('.ssta-na.activo').count()==1,'bajar no pisa lo marcado')
    key(pg,'Enter',2); ok(not db(pg,'evaluacionesSSTA/'),'doble Enter incompleto no guarda')
    pg.screenshot(path=SP+'/form.png')
    key(pg,'ArrowDown',n); ok(pg.locator('.ssta-fila .activo').count()==n,f'todos marcados ({n})')
    key(pg,'Enter'); pg.wait_for_timeout(700); ok(not db(pg,'evaluacionesSSTA/'),'un Enter no guarda')
    key(pg,'Enter',4); pg.wait_for_selector('.ssta-card.hecho'); e=db(pg,'evaluacionesSSTA/')
    ok(len(e)==1 and e[0]['items'][3]['observacion']=='Sin casco c n' and e[0]['proceso']=='Proceso editado',f"doble Enter guarda una sola vez, total {e[0]['total']:.2f}")
    pg.click('.ssta-card.hecho'); ok(pg.locator('#ssta-guardar').count()==0,'ya calificado: solo lectura')
    # --- avance
    s2=dict(seed); s2['evaluacionesSSTA/con/historial/1']=e[0]
    pg=pag('admin@x.co',s2); pg.goto('http://app.test/'); pg.wait_for_function("window.__t && __t.FP().con")
    pg.evaluate("()=>{window.__r=null;__t.showComplianceModal(__D['actas/con/historial/a'],'con').then(r=>window.__r=r)}")
    pg.wait_for_selector('[data-ssta-act="ir"]'); t=pg.inner_text('#rating-ssta'); ok('BETA' in t and 'ALFA' not in t and 'Administrativo' not in t,'aviso: '+t.split('\n')[0])
    pg.click('#rating-tabla-wrap tbody tr >> nth=0'); key(pg,'ArrowDown',4); pg.screenshot(path=SP+'/modal.png')
    key(pg,'Enter',2); pg.wait_for_timeout(600); ok(not db(pg,'calificaciones/') and not db(pg,'pac/'),'avance bloqueado con SSTA pendiente')
    ok(pg.is_enabled('#rating-final-btn'),'boton de avance sigue disponible para reintentar')
    pg.evaluate("window.__falla='evaluacionesSSTA'"); pg.click('#rating-final-btn'); pg.wait_for_timeout(400); ok('No se pudo leer' in pg.inner_text('#rating-ssta') and not db(pg,'calificaciones/'),'sin lectura de SSTA no deja cerrar')
    pg.evaluate("window.__falla=null;__D['evaluacionesSSTA/con/historial/2']=Object.assign({},__D['evaluacionesSSTA/con/historial/1'],{contratista:'BETA SAS',total:3})")
    pg.click('#rating-final-btn'); pg.wait_for_selector('#pac-modal-overlay.active'); pg.screenshot(path=SP+'/pac.png')
    print(pg.inner_text('#pac-summary-content')); c=db(pg,'calificaciones/'); ok(len(c)==1 and len(c[0]['ssta'])==2,'calificacion guardada con SSTA'); ok('ssta' in db(pg,'pac/')[0]['contractors'][0],'PAC guardado con SSTA')
    acta_html=pg.evaluate("""()=>{const c=Object.entries(__D).find(([k])=>k.startsWith('calificaciones/'))[1];const f=c=>{const g=new Map();c.ratings.forEach(r=>{g.set(r.contractor,[...(g.get(r.contractor)||[]),r])});return __t.construirHtmlActa({currentProjectName:'P',totalTasks:0,actaDate:'x',closureDate:'y',priorPacSummary:__t.computePacSummary(c.ratings,c.ssta),priorCalificacion:c,priorRatings:c.ratings,priorContractorsSorted:[...g.keys()],priorGrouped:g,contractors:[],grouped:new Map(),fotosBIM:[]})};const s=Object.assign({},c);delete s.ssta;return [f(c),f(s)]}""")
    ok('Cumplimiento SSTA' in acta_html[0] and 'Cumplimiento SSTA' not in acta_html[1],'acta: columna SSTA solo con la funcion')
    q=b.new_page(); q.set_content(acta_html[0]); q.screenshot(path=SP+'/acta.png')
    # --- ir a calificar, y proyecto sin SSTA
    pg=pag('admin@x.co',seed); pg.goto('http://app.test/'); pg.wait_for_function("window.__t && __t.FP().con")
    pg.evaluate("()=>{__t.showComplianceModal(__D['actas/con/historial/a'],'con')}"); pg.click('[data-ssta-act="ir"]'); pg.wait_for_selector('.ssta-card'); ok(len(db(pg,'preregistros/'))==1 and 'vista=ssta' in pg.url,'admin: guarda preregistro y abre SSTA del proyecto')
    pg.goto('http://app.test/'); pg.wait_for_function("window.__t && __t.FP().sin")
    pg.evaluate("()=>{__t.showComplianceModal(__D['actas/sin/historial/a'],'sin')}"); pg.wait_for_selector('#rating-modal-overlay.active'); ok(pg.locator('#rating-ssta').count()==0,'proyecto sin la funcion: sin aviso')
    pg.click('#rating-tabla-wrap tbody tr >> nth=0'); key(pg,'ArrowDown',4); key(pg,'Enter',2); pg.wait_for_selector('#pac-modal-overlay.active'); ok('SSTA' not in pg.inner_text('#pac-summary-content') and 'ssta' not in db(pg,'calificaciones/sin')[0],'proyecto sin la funcion: cierra igual que antes')
    b.close()
print('errores JS:',errs)
