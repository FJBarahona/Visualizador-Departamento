# Hornea y codifica toda la luz: bash todo.sh <python con bpy> [dentro]   (cerca de dos horas con 4 nucleos; con 'dentro', solo el departamento vacio: sirve si lo de afuera y los muebles no cambiaron)
P=$1; shift; cd "$(dirname "$0")"
luz() { for g in "$@"; do $P hornear.py bake $g; set -f; a=($g); r=${rep[${a[0]}${a[3]}]}; [ -n "$r" ] && $P hornear.py repaso $r; $P limpiar.py ${a[0]}${a[3]}; done; }
declare -A rep=([shell0]="shell0 512 256" [shell1]="shell1 768 256" [furn1]="furn1 512 0" [shell1m]="shell1 512 128 m")   # roperos y rincones oscuros, con muchas mas muestras
luz "shell0 2048 72" "shell1 2048 72" "furn0 2560 56" "furn1 2048 64"
$P hornear.py sondas 40; $P limpiar.py $(ls bake | grep env_ | sed 's/.exr//'); [ "$1" = dentro ] && { echo DENTRO LISTO; exit; }
$P hornear.py fondo 32; $P hornear.py vista 32; $P hornear.py oeste 32; luz "calle 2560 48"; $P limpiar.py fondo vista oeste; echo VACIO LISTO
luz "shell0 2048 80 m" "shell1 2048 64 m" "mueb0 2048 64" "mueb1 2048 64"; echo FIN
