# Hornea y codifica toda la luz: bash todo.sh <python con bpy>   (unos 50 min con 4 nucleos)
P=$1; shift; cd "$(dirname "$0")"
luz() { for g in "$@"; do $P hornear.py bake $g; set -f; a=($g); $P limpiar.py ${a[0]}${a[3]}; done; }
luz "shell0 2048 90" "furn0 2560 64" "shell1 2048 64" "furn1 2048 64"
$P hornear.py sondas 48; $P hornear.py fondo 32; $P hornear.py vista 96; $P hornear.py oeste 96; $P limpiar.py fondo vista $(ls bake | grep env_ | sed 's/.exr//'); echo VACIO LISTO
luz "shell0 2048 90 m" "shell1 2048 64 m" "mueb0 2048 64" "mueb1 2048 64"; echo FIN
