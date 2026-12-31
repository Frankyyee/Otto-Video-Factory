#!/usr/bin/env bash
# Prepara il computer per produrre video. Si può rilanciare senza danni.
#   bash scripts/setup.sh          installa ciò che manca
#   bash scripts/setup.sh --check  controlla soltanto
set -uo pipefail
cd "$(dirname "$0")/.."
HF=$(python3 -c "import json;print(json.load(open('config.json'))['hyperframes_version'])")
REQ=.claude/skills/otto-produce/assets/requirements.txt
ok=0; bad=0
yes_() { echo "  ok      $1"; ok=$((ok+1)); }
no_()  { echo "  MANCA   $1"; bad=$((bad+1)); }

if [ "${1:-}" != "--check" ]; then
  if ! command -v ffmpeg >/dev/null; then
    if command -v brew >/dev/null; then brew install ffmpeg
    elif command -v apt-get >/dev/null; then
      S=""; [ "$(id -u)" = 0 ] || S=sudo
      $S apt-get update -qq && $S apt-get install -y -qq ffmpeg
    else echo "Installa FFmpeg da https://ffmpeg.org/download.html"; fi
  fi
  python3 -m pip install -q -r "$REQ" || python3 -m pip install -q --break-system-packages -r "$REQ"
  # Dietro il proxy del cloud Node non scarica nulla senza questa variabile.
  [ -z "${HTTPS_PROXY:-}" ] || export NODE_USE_ENV_PROXY=1
  npx --yes "hyperframes@$HF" models install parakeet || true
fi

echo "Controllo:"
node -e 'const [a,b]=process.versions.node.split(".").map(Number);process.exit(a>22||(a==22&&b>=19)?0:1)' 2>/dev/null && yes_ "Node.js $(node -v)" || no_ "Node.js 22.19 o più recente"
python3 -c 'import sys;sys.exit(sys.version_info<(3,12))' && yes_ "Python $(python3 -V | cut -d' ' -f2)" || no_ "Python 3.12 o più recente"
command -v ffmpeg >/dev/null && yes_ "FFmpeg" || no_ "FFmpeg"
python3 -c 'import jsonschema,numpy,PIL,soundfile' 2>/dev/null && yes_ "librerie Python" || no_ "librerie Python"
python3 -c 'import kokoro_onnx' 2>/dev/null && yes_ "voce locale Kokoro" || no_ "voce locale Kokoro"
python3 -c 'import cv2,onnxruntime' 2>/dev/null && yes_ "ritaglio delle immagini" || no_ "ritaglio delle immagini (OpenCV, onnxruntime)"
[ -n "$(find "$HOME/.cache/hyperframes/parakeet" -name '*.onnx' -print -quit 2>/dev/null)" ] && yes_ "trascrizione Parakeet" || no_ "Parakeet, per i tempi delle parole (rilancia questo comando)"
code=$(curl -s -o /dev/null -m 15 -w '%{http_code}' https://huggingface.co/api/models?limit=1 || true)
[ "$code" = 200 ] && yes_ "accesso a huggingface.co" || no_ "accesso a huggingface.co (serve la prima volta, per voce e trascrizione)"
echo
if [ "$bad" = 0 ]; then echo "PRONTO"; else
  echo "Mancano $bad cose. Se non l'hai fatto: bash scripts/setup.sh. Se manca l'accesso a huggingface.co, nel cloud: impostazioni dell'ambiente, Network access, e aggiungi huggingface.co e us.aws.cdn.hf.co."; exit 1; fi
