# Renders "Think in Loops" with ffmpeg, in the look of the user's reference reel: fast cuts of archival film graded like
# faded 1970s colour stock (warm, soft, deep blacks, grain, vignette), and one short phrase of caption at a time in white
# condensed type on a black strip at the bottom.
#   python3 src/render.py plan      writes src/plan.json (timeline: shots, captions, chapters, music) and prints a summary
#   python3 src/render.py audio     mixes voice + music + chapter swells to .render/sound.wav (loudness set at the end)
#   python3 src/render.py shots     cuts every shot to its exact length into .render/shots/ (960x540, ungraded)
#   python3 src/render.py video OUT grades, adds captions and sound, writes OUT (1920x1080, -14 LUFS)
# Inputs: src/scenes.json, assets/vo/<id>.mp3 + .words.json, src/clips.json (assets/clips/), assets/music/, assets/sfx/.
import json, os, re, sys, random, subprocess, math
FPS = 30
R = ".render"; os.makedirs(R, exist_ok=True)
sh = lambda *a: subprocess.run(a, capture_output=True, text=True)
q = lambda t: round(t * FPS) / FPS
def dur(f): return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f).stdout)
TITLE = "Think in Loops"
CARD = 2.6                              # chapter card length (s)
SHOT = 1.9                              # aim for a new shot about every 1.9 s, cut on a word
ALIAS = {"flight": ["wright", "flight"], "water": ["water", "nature"], "bicycle": ["bicycle", "road"], "workshop": ["workshop", "loop"],
         "calendar": ["calendar", "nature", "town"], "writing": ["writing", "office"], "media": ["media", "attention"],
         "office": ["office", "writing", "phone"], "phone": ["phone", "office"], "money": ["money", "office"], "sport": ["sport", "nature"],
         "people": ["people", "town"], "learning": ["learning", "people"], "science": ["science", "workshop"], "clock": ["clock", "loop", "calendar"],
         "attention": ["attention", "media", "people"], "franklin": ["franklin", "writing"], "town": ["town", "people", "nature"],
         "road": ["road", "nature"], "loop": ["loop", "workshop", "nature", "people", "calendar"]}
MUSIC = ["dreamer.mp3", "interloper.mp3", "healing.mp3", "crypto.mp3", "lightless-dawn.mp3", "ossuary-air.mp3", "bittersweet.mp3"]
MV = 0.42                               # music level under the voice (tracks are pre-normalised to -19.5 LUFS)
NAMES = {"I", "I'm", "I've", "I'd", "I'll", "Wilbur", "Orville", "Wright", "Wrights", "Kitty", "Hawk", "Dayton", "Ohio", "North", "Carolina",
         "Samuel", "Langley", "Langley's", "Potomac", "River", "America", "United", "States", "January", "March", "December", "Scott", "Adams",
         "James", "Clear", "Atomic", "Habits", "Anne-Laure", "Le", "Cunff", "Jim", "Rohn", "Benjamin", "Franklin", "Franklin,", "New", "Year's",
         "Groundhog", "Day", "Pennsylvania", "Monday", "Friday", "Sunday", "Tuesday", "Olympic"}

def plan():
    cfg = json.load(open("src/scenes.json"))["scenes"]
    CL = json.load(open("src/clips.json")); CR = json.load(open("src/clip-credits.json"))
    bad = set(json.load(open("src/rejected-clips.json"))) if os.path.exists("src/rejected-clips.json") else set()
    CL = {k: [c for c in v if c not in bad] for k, v in CL.items()}
    uses = {c: 0 for v in CL.values() for c in v}; recent = []; rnd = random.Random(11)
    def pick(themes, need):
        for strict in (True, False):
            pool = [c for th in themes for a in ALIAS.get(th, [th]) for c in CL.get(a, []) if CR[c]["len"] >= need - 0.01 and c not in recent]
            if pool or not strict: break
        if not pool: pool = [c for c in uses if CR[c]["len"] >= need - 0.01 and c not in recent]
        best = min(pool, key=lambda c: (uses[c], rnd.random())); uses[best] += 1; recent.append(best); del recent[:-40]
        return best
    t = 0.4; shots, vo, caps, chaps, swells = [], [], [], [], []
    for s in cfg:
        if s.get("card"):
            chaps.append(dict(at=q(t), end=q(t + CARD), num=s["num"], title=s["title"])); swells.append(q(t))
            shots.append(dict(at=q(t), len=q(CARD), k=None)); t = q(t + CARD); continue
        vlen = dur(f"assets/vo/{s['id']}.mp3"); ws = json.load(open(f"assets/vo/{s['id']}.words.json"))
        start, end = q(t), q(t + vlen + s["gap"]); vo.append(dict(id=s["id"], at=start))
        # cuts on word starts, about every SHOT seconds
        n = max(1, round((end - start) / SHOT)); cuts = [start]
        for i in range(1, n):
            want = start + (end - start) * i / n
            cand = [q(start + w["start"]) for w in ws[1:] if cuts[-1] + 1.1 < start + w["start"] < end - 1.1]
            if cand: cuts.append(min(cand, key=lambda x: abs(x - want)))
        cuts.append(end)
        for a, b in zip(cuts, cuts[1:]):
            k = pick(s["th"], b - a); room = max(0, CR[k]["len"] - (b - a))
            shots.append(dict(at=a, len=q(b - a), k=k, off=round(rnd.uniform(0, room), 2)))
        # captions: short phrases (<= 6 words / 38 characters), broken at punctuation, lower case except names
        words = [w["word"] for w in ws]; groups, cur = [], []
        for i, w in enumerate(words):
            cur.append(i)
            if len(cur) >= 6 or len(" ".join(words[j] for j in cur)) > 34 or re.search(r"[.?!:;,]$", w): groups.append(cur); cur = []
        if cur: groups.append(cur)
        for gi, g in enumerate(groups):
            a = start + ws[g[0]]["start"]; b = start + ws[groups[gi + 1][0]]["start"] if gi + 1 < len(groups) else start + ws[g[-1]]["end"] + 0.15
            txt = []
            for j in g:
                w = re.sub(r"[^\w'’\-]", "", words[j])
                if w.capitalize() == w and w not in NAMES and not (j > 0 and words[j - 1] in ("Kitty", "North", "United", "Atomic", "Le", "Jim", "Groundhog", "New")): w = w.lower()
                txt.append(w)
            caps.append(dict(at=round(a, 3), end=round(b, 3), text=" ".join(x for x in txt if x)))
        t = end
    film = q(t + 0.3)
    shots.append(dict(at=q(t), len=q(4.0), k=None)); end_card = dict(at=q(t), end=q(t + 4.0)); film = q(t + 4.0)
    json.dump(dict(film=film, shots=shots, vo=vo, caps=caps, chaps=chaps, swells=swells, end=end_card), open("src/plan.json", "w"), indent=0)
    used = {s["k"] for s in shots if s["k"]}
    mm = lambda x: f"{int(x // 60)}:{int(x % 60):02d}"
    print(f"{mm(film)} ({film:.1f}s): {len(shots)} shots, {len(used)} different clips, {len(caps)} captions; max reuse {max(uses.values())}")
    print("chapters:", " | ".join(f"{mm(c['at'])} {c['num']} {c['title']}" for c in chaps))

def audio():
    import numpy as np
    P = json.load(open("src/plan.json")); SR = 48000; N = int((P["film"] + 1) * SR)
    def load(f):
        b = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        return np.frombuffer(b, dtype=np.float32)
    voice = np.zeros(N, np.float32)
    for v in P["vo"]:
        x = load(f"assets/vo/{v['id']}.mp3"); i = int(v["at"] * SR); voice[i:i + len(x)] += x[:N - i]
    music = np.zeros(N, np.float32); t = 0.0; X = 5.0
    for f in MUSIC:
        if t >= P["film"] - 10: break
        x = load(f"assets/music/{f}")[: int(min(dur(f"assets/music/{f}") - 1.5, P["film"] - t + 0.2) * SR)].copy()
        fi = int((1.5 if t == 0 else X) * SR); fo = int(X * SR)
        x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
        i = int(t * SR); music[i:i + len(x)] += x[:N - i]; t += len(x) / SR - X
    sfx = np.zeros(N, np.float32); sw = load("assets/sfx/swell.mp3") * 0.35
    for a in P["swells"]:
        i = max(0, int((a - 0.3) * SR)); sfx[i:i + len(sw)] += sw[:N - i]
    mix = voice + music * MV + sfx
    (np.clip(mix, -1, 1) * 32767).astype(np.int16).tofile(f"{R}/sound.raw")
    # two-pass loudness to -14 LUFS (YouTube's level), true peak -1.5 dB
    m = sh("ffmpeg", "-v", "info", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", f"{R}/sound.raw", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-").stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    sh("ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", f"{R}/sound.raw", "-af", ln, "-ar", str(SR), f"{R}/sound.wav"); os.remove(f"{R}/sound.raw")
    print("sound.wav", round(N / SR, 1), "s, measured", j["input_i"], "LUFS before")

def shots():
    P = json.load(open("src/plan.json")); os.makedirs(f"{R}/shots", exist_ok=True)
    black = f"{R}/shots/black.mp4"
    lst = []
    for i, s in enumerate(P["shots"]):
        f = f"{R}/shots/{i:05d}.mp4"; lst.append(f"file '{os.path.abspath(f)}'")
        if os.path.exists(f): continue
        n = round(s["len"] * FPS)
        if s["k"] is None:
            r = sh("ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s=960x540:r={FPS}", "-frames:v", str(n), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16", "-pix_fmt", "yuv420p", f)
        else:
            r = sh("ffmpeg", "-y", "-v", "error", "-ss", f"{s['off']:.2f}", "-i", f"assets/clips/{s['k']}.mp4", "-vf", f"fps={FPS},tpad=stop_mode=clone:stop_duration=1",
                   "-frames:v", str(n), "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16", "-pix_fmt", "yuv420p", f)
        if r.returncode: raise SystemExit(f"shot {i}: {r.stderr[-400:]}")
    open(f"{R}/shots.txt", "w").write("\n".join(lst) + "\n")
    print(len(lst), "shots cut")

def ass():
    P = json.load(open("src/plan.json"))
    ts = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    L = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
         "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         "Style: Cap,Oswald Caption,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0.5,0,3,9,0,2,40,40,46,1",
         "Style: Num,Oswald Caption,46,&H00D8E4F2,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,14,0,1,0,0,5,40,40,0,1",
         "Style: Title,Oswald Caption,96,&H00F2EDE4,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,3,0,1,0,0,5,40,40,0,1", "",
         "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for c in P["caps"]:
        L.append(f"Dialogue: 0,{ts(c['at'])},{ts(c['end'])},Cap,,0,0,0,,{c['text']}")
    for c in P["chaps"]:
        L.append(f"Dialogue: 1,{ts(c['at'] + 0.2)},{ts(c['end'] - 0.15)},Num,,0,0,0,,{{\\pos(960,468)\\fad(250,250)}}{c['num']}")
        L.append(f"Dialogue: 1,{ts(c['at'] + 0.2)},{ts(c['end'] - 0.15)},Title,,0,0,0,,{{\\pos(960,560)\\fad(250,250)}}{c['title'].upper()}")
    e = P["end"]; L.append(f"Dialogue: 1,{ts(e['at'] + 0.3)},{ts(e['end'] - 0.3)},Title,,0,0,0,,{{\\pos(960,540)\\fad(500,500)}}{TITLE.upper()}")
    open(f"{R}/captions.ass", "w").write("\n".join(L) + "\n")

LOOK = ("scale=1920:1080:flags=bicubic,gblur=sigma=1.0,eq=contrast=1.10:saturation=1.22,"
        "colorbalance=rs=0.06:bs=-0.08:rm=0.05:gm=0.01:bm=-0.06:rh=0.04:bh=-0.06,"
        "curves=all='0/0 0.1/0.045 0.5/0.5 1/0.95',vignette=angle=PI/4.6,noise=alls=9:allf=t+u")

def video(out):
    ass(); fonts = os.path.abspath("fonts")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-stats", "-f", "concat", "-safe", "0", "-i", f"{R}/shots.txt", "-i", f"{R}/sound.wav",
        "-filter_complex", f"[0:v]{LOOK},subtitles={R}/captions.ass:fontsdir={fonts}[v]",
        "-map", "[v]", "-map", "1:a", "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "6000k", "-bufsize", "12000k",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out])
    if r.returncode: raise SystemExit("video failed")

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "plan": plan()
    elif cmd == "audio": audio()
    elif cmd == "shots": shots()
    elif cmd == "video": video(sys.argv[2])
    elif cmd == "ass": ass()
