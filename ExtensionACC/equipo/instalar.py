"""Instala el guardador local (una vez por equipo): lo copia a %LOCALAPPDATA%\\PAC-ACC
y lo registra en Chrome, solo para esta extension y este usuario de Windows."""
import glob, hashlib, json, os, shutil, sys, winreg

NOMBRE = 'com.ingeurbe.pac_acc'
AQUI = os.path.dirname(os.path.abspath(__file__))
EXT = os.path.dirname(AQUI)
BASE = os.path.join(os.environ['LOCALAPPDATA'], 'PAC-ACC')
CONFIG = os.path.join(BASE, 'config.json')


def leer(f):
    try:
        with open(f, encoding='utf-8') as h:
            return json.load(h)
    except (OSError, ValueError):
        return {}


def ids_extension():
    # Id que Chrome calcula para una extension descomprimida, segun su ruta
    h = hashlib.sha256(EXT.encode('utf-16-le')).hexdigest()[:32]
    ids = {''.join(chr(ord('a') + int(c, 16)) for c in h)}
    # y el que ya tenga instalada
    for f in glob.glob(os.path.join(os.environ['LOCALAPPDATA'], 'Google', 'Chrome', 'User Data', '*', '*Preferences')):
        for i, v in leer(f).get('extensions', {}).get('settings', {}).items():
            if os.path.normcase(str(v.get('path', ''))) == os.path.normcase(EXT):
                ids.add(i)
    return sorted(ids)


def main():
    actual = leer(CONFIG).get('carpeta', '')
    print('Carpeta donde se guardaran los cronogramas' + (f'\n  Enter para usar: {actual}' if actual else ''))
    carpeta = input('> ').strip().strip('"') or actual
    if not os.path.isdir(carpeta):
        sys.exit('Esa carpeta no existe.')
    os.makedirs(BASE, exist_ok=True)
    shutil.copy(os.path.join(AQUI, 'guardar.py'), BASE)
    with open(CONFIG, 'w', encoding='utf-8') as f:
        # publicador: ventana que sube a PAC lo descargado (scripts/ del repo)
        json.dump({'carpeta': carpeta, 'publicador': os.path.join(os.path.dirname(EXT), 'scripts', 'publicar_descargas.bat')}, f, ensure_ascii=False)
    with open(os.path.join(BASE, 'guardar.bat'), 'w', encoding='mbcs') as f:
        f.write(f'@"{sys.executable}" -I -u "%~dp0guardar.py"\n')
    manifiesto = os.path.join(BASE, NOMBRE + '.json')
    ids = ids_extension()
    with open(manifiesto, 'w', encoding='utf-8') as f:
        json.dump({'name': NOMBRE, 'description': 'Guarda cronogramas de ACC', 'type': 'stdio',
                   'path': os.path.join(BASE, 'guardar.bat'),
                   'allowed_origins': [f'chrome-extension://{i}/' for i in ids]}, f, indent=1)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r'Software\Google\Chrome\NativeMessagingHosts' + '\\' + NOMBRE) as k:
        winreg.SetValueEx(k, '', 0, winreg.REG_SZ, manifiesto)
    print('\nListo. Extension:', ', '.join(ids), '\nCarpeta:', carpeta)


if __name__ == '__main__':
    main()
