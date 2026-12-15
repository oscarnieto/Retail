"""Prepara la carpeta para el equipo de IT: la web publicable en web/, la
configuración del servidor y el LEEME (plantillas en .claude/herramientas/entrega/).

Uso: python3 -I .claude/herramientas/preparar_entrega.py [carpeta-destino]
Por defecto: ~/Desktop/Retail High Street - web para IT

Copia los archivos que sigue git (lo mismo que publica GitHub Pages) menos las
herramientas, las notas del proyecto y lo que solo usa GitHub Pages. Si la
carpeta ya existe, sustituye su contenido.
"""
import datetime
import os
import re
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
PLANTILLAS = os.path.join(AQUI, 'entrega')
DESTINO = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.expanduser(
    '~/Desktop/Retail High Street - web para IT')
GIT = '/usr/bin/git'

FUERA_CARPETAS = ('.claude/', 'Assets/')
FUERA_ARCHIVOS = {'.gitignore', '.nojekyll', 'CLAUDE.md', 'README.md'}
PERMISOS = ('accelerometer=(), camera=(), geolocation=(), gyroscope=(), '
            'magnetometer=(), microphone=(), payment=(), usb=()')
CONFIG = {
    'apache.htaccess': 'apache.htaccess',
    'nginx.conf': 'nginx.conf',
    'iis-web.config': 'iis-web.config',
}


def git(*args):
    return subprocess.run([GIT, '-C', RAIZ, *args], check=True,
                          capture_output=True, text=True).stdout


# Seguridad: el destino no puede ser el propio proyecto ni una carpeta del sistema
if DESTINO in (RAIZ, os.path.expanduser('~'), os.path.expanduser('~/Desktop'), '/') \
        or DESTINO.startswith(RAIZ + os.sep):
    sys.exit(f'Destino no válido: {DESTINO}')

if git('status', '--porcelain').strip():
    print('Aviso: hay cambios sin confirmar; se copian tal como están en la carpeta.')

archivos = [f for f in git('ls-files', '-z').split('\0') if f
            and not f.startswith(FUERA_CARPETAS) and f not in FUERA_ARCHIVOS]

# La política de seguridad tiene que ser la misma en todas las páginas
csps = set()
for f in archivos:
    if f.endswith('.html'):
        m = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)"',
                      open(os.path.join(RAIZ, f), encoding='utf-8').read())
        if not m:
            sys.exit(f'{f} no tiene política de seguridad')
        csps.add(m.group(1))
if len(csps) != 1:
    sys.exit('Las páginas no tienen todas la misma política de seguridad')
csp = csps.pop().rstrip('; ') + "; frame-ancestors 'none'"

# Carpeta nueva (si existe, solo se borran las partes que crea este script)
web = os.path.join(DESTINO, 'web')
conf = os.path.join(DESTINO, 'configuracion-servidor')
for d in (web, conf):
    if os.path.isdir(d):
        shutil.rmtree(d)
os.makedirs(web)
os.makedirs(conf)

total = 0
for f in archivos:
    origen = os.path.join(RAIZ, f)
    destino = os.path.join(web, f)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    shutil.copy2(origen, destino)
    total += os.path.getsize(origen)

for plantilla, nombre in CONFIG.items():
    t = open(os.path.join(PLANTILLAS, plantilla), encoding='utf-8').read()
    t = t.replace('@@CSP@@', csp).replace('@@PERMISOS@@', PERMISOS)
    assert '@@' not in t, plantilla
    open(os.path.join(conf, nombre), 'w', encoding='utf-8').write(t)

commit = git('log', '-1', '--format=%h').strip()
fecha = git('log', '-1', '--format=%cd', '--date=format:%d-%m-%Y').strip()
leeme = open(os.path.join(PLANTILLAS, 'LEEME.md'), encoding='utf-8').read()
leeme = (leeme.replace('@@COMMIT@@', commit).replace('@@FECHA@@', fecha)
         .replace('@@ARCHIVOS@@', str(len(archivos)))
         .replace('@@TAMANO@@', f'{total / 1e6:.0f} MB'.replace('.', ',')))
assert '@@' not in leeme
open(os.path.join(DESTINO, 'LEEME.md'), 'w', encoding='utf-8').write(leeme)

print(f'{DESTINO}\n  web/: {len(archivos)} archivos, {total / 1e6:.0f} MB · versión {commit}'
      f' · {datetime.date.today():%d-%m-%Y}')
