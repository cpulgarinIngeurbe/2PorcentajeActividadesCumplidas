#!/usr/bin/env bash
# Publica a produccion: revisa sintaxis, commit en desarrollo, main y verifica el sitio.
#   publicar.sh "mensaje"   publica los archivos ya versionados que cambiaron
#                           (los nuevos: antes "git add archivo")
#   publicar.sh --revisar   solo revisa el JavaScript
#   publicar.sh --tag       tag con fecha y hora sobre lo que esta en produccion
set -euo pipefail
cd "$(dirname "$0")/.."
URL="https://cpulgariningeurbe.github.io/2PorcentajeActividadesCumplidas/"
HTML=template/visualizador.html
[ $# -eq 1 ] || { sed -n 2,6p "$0"; exit 1; }

if [ "$1" = "--tag" ]; then
  git fetch -q origin
  T="produccion-$(date +%Y-%m-%d_%H%M)"
  git tag -a "$T" origin/main -m "Version estable en produccion"
  git push -q origin "$T"
  echo "Tag $T -> $(git log -1 --format='%h %s' origin/main)"; exit 0
fi

node -e '
const vm=require("vm"),h=require("fs").readFileSync(process.argv[1],"utf8");
for(const m of h.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g))
  new vm.Script(m[1],{filename:"visualizador.html",lineOffset:h.slice(0,m.index).split("\n").length-1});
console.log("Sintaxis OK")' "$HTML"
[ "$1" = "--revisar" ] && exit 0

[ "$(git branch --show-current)" = desarrollo ] || { echo "Cambia a la rama desarrollo"; exit 1; }
git add -u
if git diff --cached --name-only | grep -iE '\.(mpp|xlsx?|ifc|pem)$|adminsdk|respaldo'; then
  echo "ALTO: el repositorio es publico y esos archivos no deben subirse"; exit 1
fi
# La linea nueva mas larga del HTML sirve para saber cuando quedo publicado
MARCA=$(git diff --cached -U0 -- "$HTML" | tr -d '\r' | grep -E '^\+[^+]' | cut -c2- | awk 'length>length(m){m=$0} END{print m}')
git commit -q -m "$1" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push -q origin desarrollo
git fetch -q origin
git merge-base --is-ancestor origin/main desarrollo || { echo "main tiene cambios que no estan en desarrollo"; exit 1; }
git push -q origin desarrollo:main
echo "En main: $(git log -1 --format='%h %s')"
[ -n "$MARCA" ] || { echo "El HTML no cambio: no hay sitio que verificar"; exit 0; }
for i in $(seq 1 36); do
  if curl -s "$URL?x=$RANDOM" | tr -d '\r' | grep -F -- "$MARCA" >/dev/null; then echo "Publicado y verificado"; exit 0; fi
  sleep 15
done
echo "Aun no aparece publicado: revisar Actions en GitHub"; exit 1
