#!/bin/sh
# One-time environment setup (idempotent). Needs network for pip only.
set -e
pip install -q pyshp opencv-python-headless pillow numpy soundfile kokoro-onnx 2>&1 | tail -1
# Natural Earth country polygons (shipped inside the old geopandas wheel)
if [ ! -f /tmp/ne_data/wheel/geopandas/datasets/naturalearth_lowres/naturalearth_lowres.shp ]; then
  mkdir -p /tmp/ne_data && cd /tmp/ne_data && pip download geopandas==0.14.4 --no-deps -d . -q && mkdir -p wheel && unzip -q -o geopandas-*.whl -d wheel
fi
# Kokoro TTS models -> /tmp/kokoro_models (kokoro-v1.0.int8.onnx, voices-v1.0.bin) from github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0)
mkdir -p /tmp/kokoro_models
[ -f /tmp/kokoro_models/kokoro-v1.0.int8.onnx ] || curl -sL -o /tmp/kokoro_models/kokoro-v1.0.int8.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx
[ -f /tmp/kokoro_models/voices-v1.0.bin ] || curl -sL -o /tmp/kokoro_models/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
# NASA Blue Marble texture (21600x10800 jpg) is NOT in the skill (21 MB). Put it at /tmp/sat/bmng.jpg.
[ -f /tmp/sat/bmng.jpg ] || echo "MISSING /tmp/sat/bmng.jpg (NASA Blue Marble Next Generation, 21600x10800). Copy from a previous scratchpad or download it."
echo setup done
