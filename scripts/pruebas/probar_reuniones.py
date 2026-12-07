"""Prueba el Calendario de reuniones (tablero por dia) con la base simulada de
probar_ssta.py: no toca Firestore. Uso: python scripts/pruebas/probar_reuniones.py"""
import os
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_ssta.py'), encoding='utf-8').read()
base = base[:base.index('    # --- formulario')]
base = base.replace("'actas/sin/historial/a':acta}", "'config/reuniones':{'sin':{'dia':5,'hora':'07:30'}}}")
# Actas de 'sin' (reunion los viernes): semana -1 cerrada el jueves (verde), -2 el martes (amarillo),
# -3 sin acta (rojo), -4 el mismo viernes (verde). La primera acta fija el inicio de la medicion.
base = base.replace("errs=[]", """import datetime as _dt
_hoy=_dt.date.today(); _vie=_hoy-_dt.timedelta(days=(_hoy.weekday()-4)%7 or 7)
for _k,(_sem,_dd) in enumerate([(1,-1),(2,-3),(4,0)]):
    seed['actas/sin/historial/t%d'%_k]=dict(acta,timestamp=(_dt.datetime.combine(_vie-_dt.timedelta(weeks=_sem-1)+_dt.timedelta(days=_dd),_dt.time(17,0))).isoformat())
errs=[]""",1)
prueba = r'''
    pg=pag('admin@x.co',seed); pg.goto('http://app.test/'); pg.wait_for_function("window.__t && __t.FP().con")
    pg.evaluate("document.getElementById('btn-open-parametrizacion').click()"); pg.click('[data-open=reuniones]')
    pg.wait_for_selector('.reu-tablero')
    ok(pg.locator('.reu-col').count()==7,'7 columnas (sin programar + lunes a sabado)')
    ok(pg.locator('.reu-col[data-dia="5"] .reu-card').count()==1,'proyecto con reunion en viernes')
    ok(pg.locator('.reu-col[data-dia="0"] .reu-card').count()==1,'proyecto sin reunion en Sin programar')
    pg.drag_and_drop('.reu-card[data-slug="con"]','.reu-col[data-dia="2"]'); pg.wait_for_timeout(300)
    r=db(pg,'config/reuniones')[0]
    ok(r.get('con')=={'dia':2,'hora':'08:00'},'arrastrar a martes guarda dia 2 a las 08:00: '+str(r.get('con')))
    pg.fill('.reu-card[data-slug="con"] .reu-hora','14:15'); pg.dispatch_event('.reu-card[data-slug="con"] .reu-hora','change'); pg.wait_for_timeout(300)
    ok(db(pg,'config/reuniones')[0].get('con')=={'dia':2,'hora':'14:15'},'cambiar hora guarda 14:15')
    pg.drag_and_drop('.reu-card[data-slug="sin"]','.reu-col[data-dia="0"]'); pg.wait_for_timeout(300)
    ok('sin' not in db(pg,'config/reuniones')[0],'devolver a Sin programar borra la reunion')
    pg.drag_and_drop('.reu-card[data-slug="sin"]','.reu-col[data-dia="2"]'); pg.wait_for_timeout(300)
    ok([c.get_attribute('data-slug') for c in pg.locator('.reu-col[data-dia="2"] .reu-card').all()]==['sin','con'],'en el dia se ordenan por hora')
    pg.locator('#admin-modal-overlay .admin-box').screenshot(path=SP+'/reuniones.png')
    pg.drag_and_drop('.reu-card[data-slug="sin"]','.reu-col[data-dia="5"]'); pg.wait_for_timeout(300)
    pg.click('[data-reu-vista=cumplimiento]'); pg.wait_for_selector('.reu-puntos')
    pts=pg.evaluate("[...document.querySelectorAll('.reu-card.sem')].filter(c=>c.textContent.includes('Sin SSTA')).flatMap(c=>[...c.querySelectorAll('.reu-puntos i')].map(i=>i.className))")
    ok(pts[:4]==['v','r','a','v'] and set(pts[4:])<={'p'},'semaforo por semana: '+str(pts))
    print(pg.locator('.reu-kpi').first.inner_text().replace(chr(10),' '))
    pg.locator('#admin-modal-overlay .admin-box').screenshot(path=SP+'/reuniones2.png')
    pg.locator('.reu-card.sem',has_text='Sin SSTA').first.click(); pg.wait_for_selector('#admin-modal-body table')
    filas=pg.evaluate("[...document.querySelectorAll('#admin-modal-body table tr')].slice(1).map(t=>[...t.cells].map(c=>c.textContent))")
    ok([f[4] for f in filas][-4:]==['a tiempo','fuera del día','sin acta','a tiempo'] and filas[-1][3]=='El mismo día' and filas[-3][3]=='3 días antes','detalle por reunion: '+str([f[3:] for f in filas]))
    pg.locator('#admin-modal-overlay .admin-box').screenshot(path=SP+'/reuniones3.png')
    ok(pg.locator('.reu-curva svg circle').count()>=2,'curva de evolucion en el detalle')
    pg.click('[data-reu-detalle=""]'); ok(pg.locator('.reu-curva').count()==1,'curva en el tablero mensual'); pg.locator('#admin-modal-overlay .admin-box').screenshot(path=SP+'/reuniones4.png'); ok(pg.locator('.reu-card.sem').count()>0,'volver a todos los proyectos'); print('captura:',SP+'/reuniones.png')
    ok(not errs,'sin errores: '+str(errs))
    b.close()
'''
exec(compile(base + prueba, 'probar_reuniones', 'exec'))
