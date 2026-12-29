fp(){ flatpak run --filesystem=/tmp --filesystem=/home/ruter:ro --command=python3 org.kicad.KiCad "$@"; }
CLI=/home/ruter/.local/share/kicad-flatpak-shim/bin/kicad-cli
LB="/home/ruter/dopał-odpał/dopal-odpal-pcb/dopal-odpal-pcb.kicad_pcb"
LD=/tmp/claude-1000/s/355935164456/scratchpad/layout
