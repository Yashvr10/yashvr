# Lays the narration lines at their plan times into .render/narration.wav (48 kHz mono) and measures the levels the build
# sets: narration to -17 LUFS, each music track to -34 LUFS (about 18-20 dB under the voice; owner, 2026-12-07), each speech clip to -17 LUFS.
#   python3 src/mix.py RAW_DIR      (RAW_DIR holds the speech clips S0xx.mp4)
import json, subprocess, sys, re
import numpy as np
SR = 48000; RAW = sys.argv[1]
P = json.load(open("src/plan.json"))
def decode(f, a=None, b=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(a), "-to", str(b)] if a is not None else []) + ["-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32)
def lufs(f, a=None, b=None):
    cmd = ["ffmpeg"] + (["-ss", str(a), "-to", str(b)] if a is not None else []) + ["-i", f, "-af", "ebur128", "-f", "null", "-"]
    e = subprocess.run(cmd, capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
out = np.zeros(int((P["end"] + 1) * SR), dtype=np.float32)
for it in P["items"]:
    if it["kind"] != "line" and not it.get("vo"): continue
    x = decode(f"assets/vo/{it.get('vo') or it['id']}.mp3"); i = int(it["at"] * SR); out[i:i + len(x)] += x[:len(out) - i]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", ".render/narration.wav"], input=out.tobytes(), check=True)
nl = lufs(".render/narration.wav")
G = dict(narration_gain=round(-17 - nl, 1), music={}, speech={})
for name in sorted(set(m["name"] for m in P["music"])): G["music"][name] = round(-34 - lufs(f"assets/music/{name}.mp3", 20, 140), 1)
for it in P["items"]:
    if it["kind"] == "speech" and not it.get("mute"): G["speech"][it["clip"]] = round(-17 - lufs(f"{RAW}/{it['clip']}.mp4", it["a"], it["b"]), 1)
json.dump(G, open(".render/levels.json", "w"), indent=1); print(round(len(out) / SR, 1), "s narration at", nl, "LUFS;", G)
