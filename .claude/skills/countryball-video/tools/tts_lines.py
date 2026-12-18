import sys, os, soundfile as sf, importlib.util
from kokoro_onnx import Kokoro
d = sys.argv[1]; idx = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
spec = importlib.util.spec_from_file_location('lines', os.path.join(d, 'lines.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
k = Kokoro("/tmp/kokoro_models/kokoro-v1.0.int8.onnx", "/tmp/kokoro_models/voices-v1.0.bin")
os.makedirs(f"{d}/vo", exist_ok=True)
for i, t in enumerate(m.LINES):
    if idx is not None and i not in idx: continue
    s, sr = k.create(t, voice=os.environ.get("VOICE", "am_michael"), speed=float(os.environ.get("SPEED", "1.1")), lang="en-us")
    sf.write(f"{d}/vo/l{i}.wav", s, sr); print(i, round(len(s) / sr, 2))
