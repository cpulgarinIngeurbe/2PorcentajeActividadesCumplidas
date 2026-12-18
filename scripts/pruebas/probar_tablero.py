"""Tablero PAC (?vista=dashboard) con datos simulados: pestañas Semana evaluada,
Semana programada y Evolucion; filtros por contratista, registrador, estado y
texto; paginacion. Uso: python scripts/pruebas/probar_tablero.py [carpeta_capturas]"""
import os, sys, json, random
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_ssta.py'), encoding='utf-8').read()
base = base[:base.index('    # --- formulario')]
random.seed(7)
CONTR = ['ARCA', 'TYT', 'SOLETANCHE', 'MAXIELECTRICOS', 'WC']
RESP = [('laura@x.co', 'Laura Torres'), ('luis@x.co', 'Luis Gomez')]
CAUSAS = ['Rendimiento MO', 'Falla equipos/herramientas', 'Mal tiempo', 'Proveedor']
datos = {}
esperado = {}
for w in range(8):  # 7 semanas calificadas + 1 programada sin calificar
    ts = '2026-%02d-%02dT15:00:00Z' % (10 + w // 4, 1 + (w % 4) * 7)
    tareas = []
    for i in range(24 + w):
        c = CONTR[i % len(CONTR)]; r = RESP[i % 2]
        tareas.append({'activity': 'Actividad %d' % i, 'contractor': c, 'wbs': str(i), 'text': 'Piso %d' % (i % 9), 'qty': '10', 'unit': 'm2',
                       'fecha': '2026-%02d-%02d' % (10 + w // 4, 2 + (w % 4) * 7), 'responsable': r[0], 'responsableNombre': r[1]})
    acta = {'timestamp': ts, 'actaDate': 'dia %d de la obra' % w, 'project': 'Sin SSTA', 'contractors': [{'name': c, 'tasks': [t for t in tareas if t['contractor'] == c]} for c in CONTR]}
    datos['actas/sin/historial/a%d' % w] = acta
    if w < 7:
        ratings = []
        for t in tareas:
            si = random.random() < 0.72
            ratings.append({'contractor': t['contractor'], 'activity': t['activity'], 'text': t['text'], 'qty': '10' if si else '4', 'unit': 'm2', 'wbs': t['wbs'],
                            'cumplio': si, 'reason': None if si else random.choice(CAUSAS), 'responsable': t['responsable'], 'responsableNombre': t['responsableNombre']})
        datos['calificaciones/sin/historial/c%d' % w] = {'timestamp': ts.replace('15:00', '20:00'), 'actaTimestamp': ts, 'actaDate': 'dia %d de la obra' % w, 'ratings': ratings}
        esperado[w] = (sum(r['cumplio'] for r in ratings), len(ratings), sum(r['cumplio'] for r in ratings if r['responsableNombre'] == 'Laura Torres'), sum(1 for r in ratings if r['responsableNombre'] == 'Laura Torres'))
# Una calificacion repetida de la ultima semana, mas vieja: no debe contar
datos['calificaciones/sin/historial/c6viejo'] = dict(datos['calificaciones/sin/historial/c6'], timestamp='2026-10-01T00:00:00Z', ratings=[])
base = base.replace("'actas/con/historial/a':acta,'actas/sin/historial/a':acta}", "'actas/con/historial/a':acta}\nseed.update(" + repr(datos) + ")")
SP_T = sys.argv[1] if len(sys.argv) > 1 else None
c, n, cl, nl = esperado[6]
import math
v = math.floor(c / n * 1000 + 0.5) / 10
PACTXT = (str(int(v)) if v.is_integer() else str(v)) + '%'
prueba = r'''
    pg=pag('admin@x.co',seed); pg.goto('http://app.test/?vista=dashboard&proyecto=sin')
    pg.wait_for_selector('.tp-kpi', timeout=20000)
    kv=lambda: pg.locator('.tp-kpi-v').all_inner_texts()
    k=kv(); print(k)
    ok(k[0]==PACTXT and k[1]==str(N) and k[2]==str(C) and k[3]==str(N-C),'semana evaluada: PAC y conteos de la ultima semana calificada')
    ok(pg.locator('.tp-det tbody tr').count()==20 and 'Página 1 de 2' in pg.inner_text('.tp-pag'),'detalle paginado (20 por pagina)')
    pg.click('[data-tp-pag="1"]'); ok(pg.locator('.tp-det tbody tr').count()==N-20,'pagina siguiente')
    pg.select_option('#tp-f-resp','Laura Torres'); k=kv()
    ok(k[1]==str(NL) and k[2]==str(CL),'filtro por registrador (Laura: '+k[1]+')')
    ok(all('LAURA' in t.upper() for t in pg.locator('.tp-det .tp-resp').all_inner_texts()),'detalle solo del registrador elegido')
    pg.select_option('#tp-f-estado','no')
    ok(pg.locator('.tp-det tbody tr').count()==NL-CL and pg.locator('.tp-det .tp-chip.verde').count()==0,'filtro estado: solo no cumplidas')
    pg.click('#tp-f-limpiar'); ok(kv()[1]==str(N),'limpiar quita los filtros')
    pg.fill('#tp-f-q','Actividad 1'); ok(all('Actividad 1' in t for t in pg.locator('.tp-det tbody td:nth-child(2)').all_inner_texts()),'buscar actividad')
    pg.click('#tp-f-limpiar')
    ok(pg.locator('.tp-barras').first.locator('.tp-barra').count()==5,'barras de PAC por contratista')
    ok(pg.locator('.tp-meta').count()==5,'linea de meta en cada barra')
    if SP_T: pg.screenshot(path=SP_T+'/tablero_evaluada.png',full_page=True)
    pg.select_option('#tp-f-sem','0'); ok('1–8 oct' in pg.inner_text('.tp-kpi'),'elegir otra semana (planeacion 1–8 oct): '+pg.inner_text('.tp-kpi .tp-kpi-s'))
    ok(all(not o.startswith('S') for o in pg.locator('#tp-f-sem option').all_inner_texts()),'semanas por fecha de planeacion, no S1, S2...')
    pg.click('[data-tp-tab="programada"]'); k=kv()
    ok(k[0]=='31' and 'Pendiente de calificar' in pg.inner_text('.tp-kpis'),'semana programada: ultima acta, pendiente de calificar')
    pg.select_option('#tp-f-contr','ARCA'); ok(kv()[0]==str(len([i for i in range(31) if i%5==0])),'programada filtrada por contratista')
    ok(not pg.is_visible('#tp-f-estado'),'estado solo en semana evaluada')
    if SP_T: pg.screenshot(path=SP_T+'/tablero_programada.png',full_page=True)
    pg.click('#tp-f-limpiar'); pg.click('[data-tp-tab="evolucion"]')
    ok(pg.locator('.tp-graf circle').count()==6,'evolucion: por defecto las ultimas 6 semanas')
    ejex=pg.locator('.tp-graf text').all_text_contents()
    ok('15 nov' in ejex,'eje con la fecha de corte (dia en que se califico) '+str(ejex[-3:]))
    pg.click('[data-tp-rango="0"]')
    ok(pg.locator('.tp-graf circle').count()==7,'rango Todo: un punto por semana calificada (repetida no cuenta)')
    ok(pg.is_visible('#tp-f-rango-w') and not pg.is_visible('#tp-f-sem'),'rango solo en evolucion')
    if SP_T: pg.screenshot(path=SP_T+'/tablero_evolucion.png',full_page=True)
    # Cambio de pestaña sin recargar: la pagina sigue siendo la misma; el contratista pasa a Control
    pg.select_option('#tp-f-contr','TYT')
    pg.evaluate("window.__misma=1"); pg.click('#dash-ir-control'); pg.wait_for_selector('#ctl-root.active #ctl-proyecto')
    pg.wait_for_function("document.getElementById('ctl-proyecto').value==='sin'", timeout=15000); pg.wait_for_timeout(800)
    ok(pg.eval_on_selector('#ctl-contratista','e=>e.value')=='TYT','proyecto y contratista del Tablero pasan a Control')
    ok(pg.locator('#ctl-gantt.sin-barras').count()==1 and not pg.is_visible('#ctl-escala'),'Gantt apagado por defecto (solo la tabla)')
    pg.click('#ctl-ver-gantt'); ok(pg.locator('#ctl-gantt.sin-barras').count()==0 and pg.is_visible('#ctl-escala'),'boton Gantt muestra las barras (y la escala)')
    pg.click('#ctl-ver-gantt'); ok(pg.locator('#ctl-gantt.sin-barras').count()==1,'boton Gantt las vuelve a ocultar')
    pg.select_option('#ctl-contratista','')
    ok(pg.evaluate("window.__misma===1") and 'vista=control' in pg.url and not pg.is_visible('#dash-root'),'Tablero -> Control sin recargar')
    pg.click('#ctl-ir-pac'); pg.wait_for_selector('#dash-root.active')
    ok(pg.evaluate("window.__misma===1") and 'vista=dashboard' in pg.url and pg.locator('[data-tp-tab="evolucion"].activo').count()==1,'Control -> Tablero sin recargar y conserva la pestaña')
    ok(pg.eval_on_selector('#tp-f-contr','e=>e.value')=='','el contratista quitado en Control se quita en el Tablero')
    pg.go_back(); pg.wait_for_selector('#ctl-root.active')
    ok(pg.evaluate("window.__misma===1"),'atras del navegador vuelve a Control sin recargar')
    ok('Invalid' not in pg.inner_text('body'),'sin fechas invalidas')
    ok(not errs,'sin errores: '+str(errs))
    b.close()
'''.replace('C/N', str(c) + '/' + str(n)).replace('str(N)', "'" + str(n) + "'").replace('str(C)', "'" + str(c) + "'").replace('str(N-C)', "'" + str(n - c) + "'") \
   .replace('N-20', str(n - 20)).replace('str(NL)', "'" + str(nl) + "'").replace('str(CL)', "'" + str(cl) + "'").replace('NL-CL', str(nl - cl))
exec(compile(base + prueba, 'probar_tablero', 'exec'))
