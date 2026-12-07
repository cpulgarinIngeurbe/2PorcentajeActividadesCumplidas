"""Informe mensual de cumplimiento de reuniones (cierre de actas) por correo.

Lo ejecuta .github/workflows/informe-reuniones.yml los dias 28-31 a las 6 p. m.
(Colombia); solo envia si hoy es el ultimo dia del mes. Mismas reglas que la
pestana Cumplimiento de la app (evaluarReuniones):
  v = acta cerrada el dia de la reunion o el anterior; a = hasta 3 dias antes
  o despues; r = sin acta; p = la reunion es hoy y aun no hay acta (no cuenta).
Proyectos: los que tienen dia de reunion en config/reuniones, sin los de
prueba. Destinatarios: config/informeReuniones.destinos o, si esta vacio, los
administradores activos.

Uso: python scripts/informe_reuniones.py [--mes AAAA-MM] [--forzar] [--probar salida.html] [--destino correo]
Requiere FIREBASE_SERVICE_ACCOUNT_JSON y, para enviar, TENANT_ID, CLIENT_ID,
CLIENT_SECRET y MAIL_FROM (Microsoft Graph)."""
import argparse, calendar, html, json, os, re, sys, unicodedata
from datetime import date, datetime, timedelta, timezone

COT = timezone(timedelta(hours=-5))  # Colombia, sin horario de verano
DIAS = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
PRUEBA = {'pruebas', 'demoparkview'}
COLOR = {'v': ('#2b7a27', '#e3f3df'), 'a': ('#8a6500', '#fbf0cc'), 'r': ('#a32d24', '#f9dedb'), '': ('#6b6b5c', '#eceee2'), 'p': ('#6b6b5c', '#eceee2')}
ETIQ = {'v': 'a tiempo', 'a': 'fuera del día', 'r': 'sin acta', 'p': 'pendiente (hoy)'}


def simple(t):
    return unicodedata.normalize('NFD', str(t or '')).encode('ascii', 'ignore').decode().lower()


def es_prueba(slug, nombre):
    return slug.lower() in PRUEBA or any(k in simple(slug) + ' ' + simple(nombre) for k in ('prueba', 'demo'))


def evaluar(r, cierres, desde, hoy):
    """r = {dia 1-6, hora}; cierres = datetimes en hora de Colombia; desde/hoy = date."""
    res = []
    m = desde - timedelta(days=desde.weekday()) + timedelta(days=r['dia'] - 1)
    while m <= hoy:
        if m >= desde:
            cand = sorted(((c, (c.date() - m).days) for c in cierres if -3 <= (c.date() - m).days <= 3), key=lambda x: abs(x[1] + 0.5))
            if cand:
                estado = 'v' if cand[0][1] in (0, -1) else 'a'
            else:
                estado = 'p' if m == hoy else 'r'
            res.append({'fecha': m, 'estado': estado, 'cierre': cand[0][0] if cand else None})
        m += timedelta(days=7)
    return res


def cuenta(lista):
    t = [x for x in lista if x['estado'] != 'p']
    c = {k: sum(1 for x in t if x['estado'] == k) for k in 'var'}
    c['n'] = len(t)
    return c


def semaforo(n, d):
    return '' if not d else 'v' if n / d >= 0.9 else 'a' if n / d >= 0.7 else 'r'


def pct(n, d):
    return f'{round(100 * n / d)} %' if d else '—'


def hora12(hhmm):
    h, m = map(int, hhmm.split(':'))
    return f"{(h % 12) or 12}:{m:02d} {'a. m.' if h < 12 else 'p. m.'}"


def chip(cls, txt):
    fg, bg = COLOR[cls]
    return f'<span style="display:inline-block;padding:2px 9px;border-radius:20px;background:{bg};color:{fg};font-weight:700;font-size:12px;">{txt}</span>'


def construir_html(proyectos, anio, mes, meses_tend=6):
    """proyectos = [{slug, nombre, reunion, ev (todas las reuniones evaluadas)}]."""
    enmes = lambda x, a, m: x['fecha'].year == a and x['fecha'].month == m
    tend = []
    for i in range(meses_tend - 1, -1, -1):
        a, m = anio, mes - i
        while m < 1:
            a, m = a - 1, m + 12
        tend.append((a, m))
    tot = cuenta([x for p in proyectos for x in p['ev'] if enmes(x, anio, mes)])
    hechas = tot['v'] + tot['a']
    th = 'style="text-align:left;padding:7px 8px;font-size:11px;color:#8e8d85;border-bottom:1px solid #e3e6d8;"'
    td = 'style="padding:7px 8px;font-size:12.5px;border-bottom:1px solid #eceee2;vertical-align:top;"'
    kpi = lambda cls, val, txt: (f'<td style="padding:10px 14px;background:#f6f7f2;border-left:4px solid {COLOR[cls][0] if cls else "#c9c8bd"};border-radius:8px;">'
                                 f'<div style="font-size:18px;font-weight:700;color:#1c1d18;">{val}</div><div style="font-size:11px;color:#6b6b5c;">{txt}</div></td><td style="width:8px;"></td>')
    filas, detalle = [], []
    for p in sorted(proyectos, key=lambda p: simple(p['nombre'])):
        ev = [x for x in p['ev'] if enmes(x, anio, mes)]
        c = cuenta(ev)
        h = c['v'] + c['a']
        cls = semaforo(h, c['n'])
        celdas = []
        for a, m in tend:
            cm = cuenta([x for x in p['ev'] if enmes(x, a, m)])
            s = semaforo(cm['v'] + cm['a'], cm['n'])
            fg, bg = COLOR[s]
            celdas.append(f'<td title="{MESES[m-1]} {a}" style="padding:3px 6px;text-align:center;font-size:11px;background:{bg};color:{fg};border:2px solid #fff;">'
                          f'{MESES[m-1][:3]}<br><b>{pct(cm["v"] + cm["a"], cm["n"])}</b></td>')
        filas.append(f'<tr><td {td}><b>{html.escape(p["nombre"])}</b><br><span style="color:#8e8d85;font-size:11px;">{DIAS[p["reunion"]["dia"]-1]} {hora12(p["reunion"]["hora"])}</span></td>'
                     f'<td {td}>{h} / {c["n"]}</td><td {td}>{chip(cls, pct(h, c["n"]))}</td><td {td}>{c["v"]}</td><td {td}>{c["a"]}</td><td {td}>{c["r"]}</td>'
                     f'<td {td}><table cellspacing="0" cellpadding="0"><tr>{"".join(celdas)}</tr></table></td></tr>')
        lineas = ''.join(
            f'<tr><td {td}>{DIAS[x["fecha"].weekday()][:3]} {x["fecha"].day} {MESES[x["fecha"].month-1][:3]}</td>'
            f'<td {td}>{(x["fecha"] - timedelta(days=1)).day} o {x["fecha"].day} {MESES[x["fecha"].month-1][:3]}</td>'
            f'<td {td}>{x["cierre"].strftime("%d/%m/%Y %I:%M %p").lower() if x["cierre"] else "—"}</td><td {td}>{chip(x["estado"], ETIQ[x["estado"]])}</td></tr>'
            for x in ev)
        detalle.append(f'<h3 style="font-size:13px;margin:18px 0 4px;color:#1c1d18;">{html.escape(p["nombre"])}</h3>' +
                       (f'<table cellspacing="0" style="border-collapse:collapse;width:100%;"><tr><th {th}>Reunión</th><th {th}>Debía cerrarse</th><th {th}>Acta cerrada</th><th {th}>Estado</th></tr>{lineas}</table>'
                        if ev else '<p style="font-size:12px;color:#8e8d85;margin:0;">Sin reuniones medidas este mes.</p>'))
    titulo = f'Cumplimiento de reuniones · {MESES[mes-1]} {anio}'
    return titulo, (
        '<div style="font-family:Segoe UI,Arial,sans-serif;color:#1c1d18;max-width:900px;">'
        f'<h2 style="font-size:18px;margin:0 0 4px;">📅 {titulo}</h2>'
        '<p style="font-size:12px;color:#6b6b5c;margin:0 0 14px;">Cada reunión programada exige el acta cerrada ese día o el anterior. '
        'Verde: a tiempo · Amarillo: cerrada hasta 3 días antes o después · Rojo: sin acta. Indicador = reuniones realizadas / reuniones teóricas.</p>'
        '<table cellspacing="0" cellpadding="0" style="margin-bottom:16px;"><tr>' +
        kpi(semaforo(hechas, tot['n']), f'{hechas} / {tot["n"]} · {pct(hechas, tot["n"])}', 'reuniones realizadas / teóricas') +
        kpi(semaforo(tot['v'], tot['n']), f'{tot["v"]} · {pct(tot["v"], tot["n"])}', 'actas cerradas a tiempo') +
        kpi('a' if tot['a'] else '', str(tot['a']), 'cerradas fuera del día') +
        kpi('r' if tot['r'] else 'v', str(tot['r']), 'reuniones sin acta') + '</tr></table>'
        f'<table cellspacing="0" style="border-collapse:collapse;width:100%;"><tr><th {th}>Proyecto</th><th {th}>Realizadas / teóricas</th><th {th}>Cumplimiento</th>'
        f'<th {th}>A tiempo</th><th {th}>Fuera del día</th><th {th}>Sin acta</th><th {th}>Evolución ({meses_tend} meses)</th></tr>{"".join(filas)}</table>'
        '<h3 style="font-size:14px;margin:22px 0 0;">Detalle por proyecto</h3>' + ''.join(detalle) +
        '<p style="font-size:11px;color:#8e8d85;margin-top:20px;">Cumplimiento: verde ≥ 90 %, amarillo ≥ 70 %, rojo &lt; 70 %. '
        'Se mide con el horario actual de cada proyecto, desde su primera acta. Informe automático del PAC Ingeurbe.</p></div>')


def leer_firestore(hoy):
    import firebase_admin
    from firebase_admin import credentials, firestore
    cred = os.environ['FIREBASE_SERVICE_ACCOUNT_JSON']  # contenido JSON (GitHub) o ruta al archivo (equipo)
    firebase_admin.initialize_app(credentials.Certificate(cred if os.path.isfile(cred) else json.loads(cred)))
    db = firestore.client()
    reuniones = (db.document('config/reuniones').get().to_dict() or {})
    conf = (db.document('config/informeReuniones').get().to_dict() or {})
    nombres = {d.id: (d.to_dict() or {}).get('nombreProyecto') or d.id for d in db.collection('cronogramasGenerales').select(['nombreProyecto']).stream()}
    proyectos = []
    for slug, r in reuniones.items():
        nombre = nombres.get(slug, slug)
        if not isinstance(r, dict) or not r.get('dia') or es_prueba(slug, nombre):
            continue
        docs = db.collection(f'actas/{slug}/historial').order_by('timestamp', direction=firestore.Query.DESCENDING).limit(70).select(['timestamp']).stream()
        cierres = []
        for d in docs:
            try:
                cierres.append(datetime.fromisoformat(str(d.to_dict().get('timestamp')).replace('Z', '+00:00')).astimezone(COT).replace(tzinfo=None))
            except ValueError:
                pass
        if not cierres:
            continue  # aun no usa el PAC: no se mide
        desde = (min(cierres) - timedelta(days=3)).date() if len(cierres) < 70 else date(hoy.year - 1, hoy.month, 1)
        proyectos.append({'slug': slug, 'nombre': nombre, 'reunion': r, 'ev': evaluar(r, cierres, desde, hoy)})
    destinos = [c.strip() for c in re.split(r'[,;\s]+', conf.get('destinos') or '') if '@' in c]
    if not destinos:
        destinos = [d.id for d in db.collection('accesos').stream() if (d.to_dict() or {}).get('rol') == 'admin' and (d.to_dict() or {}).get('activo') is not False]
    return proyectos, destinos


def enviar(asunto, cuerpo, destinos):
    import requests
    tok = requests.post(f"https://login.microsoftonline.com/{os.environ['TENANT_ID']}/oauth2/v2.0/token", data={
        'grant_type': 'client_credentials', 'client_id': os.environ['CLIENT_ID'], 'client_secret': os.environ['CLIENT_SECRET'],
        'scope': 'https://graph.microsoft.com/.default'})
    tok.raise_for_status()
    r = requests.post(f"https://graph.microsoft.com/v1.0/users/{os.environ['MAIL_FROM']}/sendMail",
                      headers={'Authorization': 'Bearer ' + tok.json()['access_token']},
                      json={'message': {'subject': asunto, 'body': {'contentType': 'HTML', 'content': cuerpo},
                                        'toRecipients': [{'emailAddress': {'address': c}} for c in destinos]}, 'saveToSentItems': True})
    if r.status_code not in (200, 202):
        sys.exit(f'[!] Error al enviar: {r.status_code} {r.text}')
    print(f'[+] Informe enviado a {len(destinos)} destinatario(s)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mes', help='AAAA-MM (por defecto, el mes actual en Colombia)')
    ap.add_argument('--forzar', action='store_true', help='enviar aunque hoy no sea el ultimo dia del mes')
    ap.add_argument('--probar', metavar='HTML', help='no envia: guarda el correo en este archivo')
    ap.add_argument('--destino', help='enviar solo a este correo')
    a = ap.parse_args()
    ahora = datetime.now(COT)
    hoy = ahora.date()
    ultimo = calendar.monthrange(hoy.year, hoy.month)[1]
    if not (a.forzar or a.probar or a.mes) and hoy.day != ultimo:
        print(f'[=] Hoy {hoy} no es el ultimo dia del mes ({ultimo}): no se envia.')
        return
    anio, mes = map(int, a.mes.split('-')) if a.mes else (hoy.year, hoy.month)
    corte = min(hoy, date(anio, mes, calendar.monthrange(anio, mes)[1]))
    proyectos, destinos = leer_firestore(corte)
    asunto, cuerpo = construir_html(proyectos, anio, mes)
    print(f'[*] {asunto}: {len(proyectos)} proyecto(s)')
    if a.probar:
        open(a.probar, 'w', encoding='utf-8').write(cuerpo)
        print('[+] Guardado en', a.probar, '| destinatarios:', len(destinos))
        return
    enviar(asunto, cuerpo, [a.destino] if a.destino else destinos)


if __name__ == '__main__':
    main()
