"""Prueba el Calendario de reuniones (tablero por dia) con la base simulada de
probar_ssta.py: no toca Firestore. Uso: python scripts/pruebas/probar_reuniones.py"""
import os
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probar_ssta.py'), encoding='utf-8').read()
base = base[:base.index('    # --- formulario')]
base = base.replace("'actas/sin/historial/a':acta}", "'actas/sin/historial/a':acta,'config/reuniones':{'sin':{'dia':5,'hora':'07:30'}}}")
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
    pg.locator('#admin-modal-overlay .admin-box').screenshot(path=SP+'/reuniones.png'); print('captura:',SP+'/reuniones.png')
    ok(not errs,'sin errores: '+str(errs))
    b.close()
'''
exec(compile(base + prueba, 'probar_reuniones', 'exec'))
