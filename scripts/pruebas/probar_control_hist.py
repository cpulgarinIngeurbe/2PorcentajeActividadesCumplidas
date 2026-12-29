"""Control de actividades: cluster (entorno), columnas Tarea/Terminacion en
Programados, historico del PAC (semanas/meses, por contratista, varios a la
vez) y causas de incumplimiento (radial + detalle), por proyecto o clúster.
Uso: python scripts/pruebas/probar_control_hist.py [carpeta_capturas]"""
import os, sys, json, random, datetime
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_ssta.py'), encoding='utf-8').read()
base = base[:base.index('    # --- formulario')]
random.seed(11)
CONTR = ['ARCA', 'TYT', 'SOLETANCHE']
CAUSAS = ['Rendimiento MO', 'Falla equipos', 'Mal tiempo', 'Proveedor', 'Diseño']
FECHAS = ['2026-10-01', '2026-10-08', '2026-10-15', '2026-10-22', '2026-11-01', '2026-11-08', '2026-11-15']
datos = {'entornos/e': {'nombre': 'Norte', 'cluster': 'Antioquia'}, 'entornos/h': {'nombre': 'Centro', 'cluster': 'Antioquia'},
         'entornos/f': {'nombre': 'Sur', 'cluster': 'Bogotá'}, 'entornos/g': {'nombre': 'Suelto'}, 'proyectos/con': {'entornos': ['h'], 'funciones': {'ssta': True}},
         'proyectos/otro': {'entornos': ['f']}, 'cronogramasGenerales/otro': {'estado': 'listo', 'nombreProyecto': 'Otro'}}
pacs = {}   # (slug, semana, contratista|None) -> pac
fallas = {}  # slug -> [(contratista, causa)]
for slug in ('sin', 'con'):
    fallas[slug] = []
    for w in range(8):
        ts = FECHAS[w] + 'T15:00:00Z' if w < 7 else '2026-11-22T15:00:00Z'
        tareas = [{'activity': 'Actividad %d' % i, 'contractor': CONTR[i % 3], 'wbs': str(i), 'text': 'Piso %d' % i, 'qty': '10', 'unit': 'm2',
                   'responsable': 'laura@x.co', 'responsableNombre': 'Laura Torres', 'finDia': '2026-11-2%d' % (i % 6 + 3) if i % 2 else ''} for i in range(12)]
        datos['actas/%s/historial/a%d' % (slug, w)] = {'timestamp': ts, 'actaDate': 'd', 'project': slug, 'contractors': [{'name': c, 'tasks': [t for t in tareas if t['contractor'] == c]} for c in CONTR]}
        if w == 7: continue
        rs = []
        for t in tareas:
            si = random.random() < 0.7
            causa = None if si else random.choice(CAUSAS)
            rs.append({'contractor': t['contractor'], 'activity': t['activity'], 'text': t['text'], 'qty': '10', 'unit': 'm2', 'cumplio': si, 'reason': causa,
                       'observacion': None if si else 'obs %s %d %s' % (slug, w, t['wbs']), 'responsable': 'laura@x.co', 'responsableNombre': 'Laura Torres'})
            if not si: fallas[slug].append((t['contractor'], causa))
        datos['calificaciones/%s/historial/c%d' % (slug, w)] = {'timestamp': ts.replace('15:00', '20:00'), 'actaTimestamp': ts, 'ratings': rs}
        for c in [None] + CONTR:
            l = [r for r in rs if c is None or r['contractor'] == c]
            pacs[(slug, w, c)] = sum(r['cumplio'] for r in l) / len(l)
base = base.replace("'actas/con/historial/a':acta,'actas/sin/historial/a':acta}", "}\nseed.update(" + repr(datos) + ")")
TAREAS = [{'id': 1, 'name': 'Obra', 'level': 0, 'wbs': 'R', 'summary': True, 'pct': 0, 'start': '2026-09-01', 'finish': '2027-03-30'}] + \
    [{'id': i + 2, 'name': 'Actividad %d' % i, 'level': 1, 'wbs': str(i), 'pct': 20, 'start': '2026-10-01', 'finish': '2026-12-30'} for i in range(12)]
base = base.replace("            if u.startswith('http://app.test/') :",
    "            if u.split('?')[0].endswith('/data/sin.json') or u.split('?')[0].endswith('/data/con.json'): return route.fulfill(body=" + repr(json.dumps(TAREAS)) + ",content_type='application/json')\n            if u.startswith('http://app.test/') :")
SP_C = sys.argv[1] if len(sys.argv) > 1 else None
pct = lambda v: (lambda x: (str(int(x)) if x == int(x) else str(x)) + '%')(round(v * 1000) / 10)
prom = lambda xs: sum(xs) / len(xs)
E = {
  'sem6': pct(pacs[('sin', 6, None)]),
  'oct': pct(prom([pacs[('sin', w, None)] for w in range(4)])),
  'nov': pct(prom([pacs[('sin', w, None)] for w in range(4, 7)])),
  'fallasAT': sum(1 for c, _ in fallas['sin'] if c in ('ARCA', 'TYT')),
  'causasAT': len(set(k for c, k in fallas['sin'] if c in ('ARCA', 'TYT'))),
  'clusterAT': sum(1 for s in ('sin', 'con') for c, _ in fallas[s] if c in ('ARCA', 'TYT')),
  'cl6': pct(prom([pacs[('sin', 6, None)], pacs[('con', 6, None)]])),
}
prueba = "    E=" + repr(E) + "\n" + r'''
    pg=pag('admin@x.co',seed); pg.set_viewport_size({'width':1500,'height':900}); pg.goto('http://app.test/?vista=control&proyecto=sin')
    pg.wait_for_selector('#ctl-gantt .ctl-row[data-ctl-id]', timeout=20000); pg.wait_for_function("document.querySelector('[data-ctl-estado].activo')"); pg.wait_for_timeout(800)
    pg.evaluate("document.querySelectorAll('#splash,#login-video-overlay').forEach(e=>e.remove()); document.querySelectorAll('[id$=overlay].active').forEach(e=>e.classList.remove('active'))")
    txt=lambda s: pg.inner_text(s)
    ok(pg.locator('#ctl-cluster-wrap').is_visible() and pg.locator('#ctl-cluster option').count()==3,'selector de clúster agrupa entornos ('+str(pg.locator('#ctl-cluster option').all_inner_texts())+')')
    ok(txt('#ctl-tit')=='Actividades programadas' and pg.is_hidden('#ctl-hist'),'Programados: titulo y sin historico')
    ok('Tarea' in txt('.ctl-head') and 'Terminación' in txt('.ctl-head'),'Programados: columnas Tarea y Terminacion')
    f3=pg.locator('.ctl-row[data-ctl-id="5"]'); t3=f3.locator('.ctl-c-tar').inner_text(); d3=f3.locator('.ctl-c-ter').inner_text()
    ok(t3=='Piso 3' and d3=='26/11/2026','tarea y dia de terminacion de la ultima programacion: '+t3+' / '+d3)
    ok(pg.locator('.ctl-row[data-ctl-id="4"] .ctl-c-ter').inner_text()=='—','sin dia de terminacion: guion')
    ok(pg.locator('#ctl-hist-sw button:disabled').count()==2,'el interruptor se apaga en Programados')
    if SP_C: pg.screenshot(path=SP_C+'/ctl_programados.png')
    pg.click('[data-ctl-estado=""]'); pg.wait_for_selector('#ctl-hist .ctl-hist-graf svg', timeout=15000)
    ok(txt('#ctl-tit')=='Todas las actividades' and 'Tarea' not in txt('.ctl-head'),'Todos: sin columnas de programacion')
    ok(pg.locator('#ctl-hist-sw [data-ctl-hist="pac"].activo').count()==1,'por defecto: evolucion del PAC')
    pts=pg.locator('#ctl-hist circle'); tt=pts.last.locator('title').text_content()
    ok(pts.count()==7 and E['sem6'] in tt,'semanas: 7 puntos y el ultimo con su PAC '+E['sem6']+' ('+tt+')')
    ok('PAC general' in txt('.ctl-hist-ley'),'leyenda: PAC general')
    if SP_C: pg.screenshot(path=SP_C+'/ctl_hist_semanas.png')
    pg.click('[data-ctl-hmodo="mes"]'); pg.wait_for_timeout(200); tt=[t.text_content() for t in pg.locator('#ctl-hist circle title').all()]
    ok(len(tt)==2 and E['oct'] in tt[0] and E['nov'] in tt[1] and 'oct 2026' in tt[0],'meses: promedio de las semanas de oct '+E['oct']+' y nov '+E['nov']+' '+str(tt))
    pg.click('[data-ctl-hmodo="sem"]')
    pg.click('[data-ctl-contr="ARCA"]'); pg.wait_for_timeout(300); pg.click('[data-ctl-contr="TYT"]'); pg.wait_for_timeout(400)
    ley=txt('.ctl-hist-ley')
    ok(pg.locator('#ctl-hist polyline').count()==2 and 'ARCA' in ley and 'TYT' in ley and 'PAC general' not in ley,'dos contratistas: una linea y un identificador por cada uno ('+ley.replace(chr(10),' | ')+')')
    ok(pg.locator('#ctl-contratista option:checked').inner_text().strip()=='👷 2 contratistas' and pg.locator('#ctl-contr button.activo').count()==2,'filtro de varios contratistas')
    ok(all(pg.evaluate("t=>__t&&true",0) for _ in [0]) and pg.locator('#ctl-gantt .ctl-row[data-ctl-id]').count()>0,'el Gantt sigue filtrando con varios contratistas')
    pg.click('[data-ctl-hist="cnc"]'); pg.wait_for_selector('.ctl-cnc-det', timeout=5000)
    n=pg.locator('.ctl-cnc-det tbody tr').count(); ar=pg.locator('.ctl-cnc-graf path').count()
    ok(n==E['fallasAT'] and ar==E['causasAT'],'causas: '+str(ar)+' aristas y '+str(n)+' registros de ARCA y TYT (esperado '+str(E['causasAT'])+' / '+str(E['fallasAT'])+')')
    cab=pg.locator('.ctl-cnc-det thead').inner_text()
    ok(all(x in cab for x in ('Causa','Fecha','Observación','Actividad')) and 'obs sin' in txt('.ctl-cnc-det tbody'),'detalle con causa, fecha, observacion y actividad')
    v=[int(t.text_content().split(':')[-1].split('(')[0]) for t in pg.locator('.ctl-cnc-graf path title').all()]
    ok(v==sorted(v,reverse=True),'aristas de mayor a menor '+str(v))
    if SP_C: pg.screenshot(path=SP_C+'/ctl_causas.png')
    pg.click('[data-ctl-hist="pac"]')
    # Clúster: Norte = sin + con; sin proyecto elegido, el historico a lo ancho
    pg.select_option('#ctl-cluster','Antioquia'); pg.wait_for_timeout(300)
    ok(pg.locator('#ctl-proyecto').input_value()=='sin' and pg.locator('#ctl-proyecto option').count()==3,'clúster Antioquia: conserva el proyecto y lista sus proyectos')
    pg.select_option('#ctl-proyecto',''); pg.wait_for_selector('#ctl-split.sin-proyecto'); pg.wait_for_timeout(1200)
    ok(pg.is_hidden('#ctl-gantt') and pg.is_visible('#ctl-hist') and 'Clúster Antioquia · 2 proyectos' in txt('.ctl-hist-sub'),'todo el clúster: solo el historico ('+txt('.ctl-hist-sub')+')')
    ok(pg.locator('#ctl-contr button.activo').count()==2 and pg.locator('#ctl-hist polyline').count()==2,'clúster: siguen los dos contratistas elegidos')
    pg.evaluate("document.querySelectorAll('#ctl-contr button.activo').forEach(b=>b.click())"); pg.wait_for_timeout(500)
    tt=pg.locator('#ctl-hist circle title').last.text_content(); ok(E['cl6'] in tt and 'promedio de 2 reportes' in tt,'clúster: promedio de los dos proyectos '+E['cl6']+' ('+tt+')')
    pg.click('[data-ctl-contr="ARCA"]'); pg.wait_for_timeout(300); pg.click('[data-ctl-contr="TYT"]'); pg.wait_for_timeout(300)
    pg.click('[data-ctl-hist="cnc"]'); pg.wait_for_selector('.ctl-cnc-det'); n=pg.locator('.ctl-cnc-det tbody tr').count()
    ok(n==E['clusterAT'] and 'Proyecto' in pg.locator('.ctl-cnc-det thead').inner_text(),'clúster: causas de los dos proyectos ('+str(n)+' de '+str(E['clusterAT'])+') con columna Proyecto')
    if SP_C: pg.screenshot(path=SP_C+'/ctl_cluster.png')
    pg.select_option('#ctl-cluster','Bogotá'); pg.wait_for_timeout(1000)
    ok(pg.locator('#ctl-proyecto option').count()==2 and 'No hay causas' in txt('#ctl-hist'),'clúster Bogotá: su proyecto y sin datos')
    pg.select_option('#ctl-cluster',''); pg.select_option('#ctl-proyecto','sin'); pg.wait_for_selector('#ctl-split:not(.sin-proyecto) .ctl-row[data-ctl-id]', timeout=20000)
    ok(pg.is_hidden('#ctl-hist') and txt('#ctl-tit')=='Actividades programadas','volver a un proyecto: Programados por defecto')
    pg.reload(); pg.wait_for_selector('#ctl-gantt .ctl-row[data-ctl-id]', timeout=20000); pg.click('[data-ctl-estado="verde"]'); pg.wait_for_selector('#ctl-hist .ctl-hist-hdr')
    ok(pg.locator('#ctl-hist-sw [data-ctl-hist="pac"].activo').count()==1,'al recargar vuelve a la evolucion del PAC')
    pg.evaluate("document.getElementById('user-menu-btn').click()"); pg.click('[data-op=entornos]'); pg.wait_for_selector('[data-cluster=g]')
    pg.fill('[data-cluster=g]','Bogotá'); pg.click('[data-renombrar=g]'); pg.wait_for_timeout(500)
    ok(pg.evaluate("window.__D['entornos/g'].cluster")=='Bogotá' and pg.input_value('[data-cluster=e]')=='Antioquia','Gestionar entornos: guarda el clúster de cada entorno')
    pg.fill('#ent-nombre','Oriente'); pg.fill('#ent-cluster','Antioquia'); pg.click('#ent-crear'); pg.wait_for_timeout(500)
    ok(any(v.get('nombre')=='Oriente' and v.get('cluster')=='Antioquia' for k,v in pg.evaluate('window.__D').items() if k.startswith('entornos/')),'nuevo entorno con su clúster')
    ok(not errs,'sin errores: '+str(errs))
    b.close()
'''
exec(compile(base + prueba, 'probar_control_hist', 'exec'))
