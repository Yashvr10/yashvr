# Transcribes every clip in clips/ that is not yet in src/index.json with openai-whisper (word timestamps) and adds an
# entry with its duration, transcript and word timings (src/words/<id>.json). Source, speaker, themes and notes are
# filled in by hand after watching the clip.  python3 src/index.py [model]   (default base.en, small on disk)
import json, os, sys, glob, subprocess
import whisper
M = sys.argv[1] if len(sys.argv) > 1 else "base.en"
I = json.load(open("src/index.json")); os.makedirs("src/words", exist_ok=True)
Q = dict(l.split() for l in open("src/queue.txt") if l.strip())
todo = [f for f in sorted(glob.glob("clips/S*.mp4")) if os.path.basename(f)[:-4] not in I]
if todo: model = whisper.load_model(M, device="cpu")
for f in todo:
    k = os.path.basename(f)[:-4]
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    r = model.transcribe(f, language="en", word_timestamps=True, fp16=False)
    words = [dict(w=w["word"].strip(), s=round(w["start"], 2), e=round(w["end"], 2)) for seg in r["segments"] for w in seg.get("words", [])]
    json.dump(words, open(f"src/words/{k}.json", "w"))
    I[k] = dict(url="https://www.instagram.com/" + Q.get(k, "") + "/", duration=round(d, 1), transcript=r["text"].strip(),
                source="", speaker="", themes=[], notes="", used_in=None)
    json.dump(I, open("src/index.json", "w"), indent=1, ensure_ascii=False); print(k, round(d, 1), r["text"][:80], flush=True)
