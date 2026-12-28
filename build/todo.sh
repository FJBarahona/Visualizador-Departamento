# Hornea y codifica toda la luz: bash todo.sh <python con bpy>   (cerca de dos horas con 4 nucleos)
P=$1; shift; cd "$(dirname "$0")"
luz() { for g in "$@"; do $P hornear.py bake $g; set -f; a=($g); r=${rep[${a[0]}${a[3]}]}; [ -n "$r" ] && $P hornear.py repaso $r; $P limpiar.py ${a[0]}${a[3]}; done; }
declare -A rep=([shell0]="shell0 1024 384" [shell1]="shell1 2048 512" [furn1]="furn1 1024 0" [shell1m]="shell1 768 128 m")   # roperos y rincones oscuros, con muchas mas muestras
luz "shell0 2048 80" "furn0 2560 80" "shell1 2048 64" "furn1 2048 80"
$P hornear.py sondas 48; $P hornear.py fondo 24; $P hornear.py vista 24; $P hornear.py oeste 24; luz "calle 2560 48"; $P limpiar.py fondo vista oeste $(ls bake | grep env_ | sed 's/.exr//'); echo VACIO LISTO
luz "shell0 2048 80 m" "shell1 2048 64 m" "mueb0 2048 64" "mueb1 2048 64"; echo FIN
