# Builds "Why Do We Fall?" in invideo from src/plan.json (python3 src/plan.py) and the media already in the edit's bin:
# the clip stretches (<clip>.mp4 from _clips12/src/clips.py export), narration.wav, the music, the sound effects and fonts.
#   python3 src/iv_build.py <edit-url> [step ...]      steps: clear place text trans audio (default: all but clear, in that order)
# V1 pictures, red cards (shapes) in their gaps; V2 and up text; A1 narration; A2 music; A3 sound effects; the speech
# clips keep their own sound (linked audio). Ids of what each step made go to .render/iv-state.json for the next.
import json, subprocess, sys, os
from PIL import ImageFont
E = sys.argv[1]; STEPS = sys.argv[2:] or ["place", "text", "trans", "audio"]
P = json.load(open("src/plan.json")); USES = json.load(open("src/uses.json")); FPS = P["fps"]
F = lambda s: round(s * FPS)
ST = ".render/iv-state.json"; state = json.load(open(ST)) if os.path.exists(ST) else {}
def run(*a):
    r = subprocess.run(["invideo", *a, "--json"], capture_output=True, text=True)
    try: return json.loads(r.stdout)
    except Exception: raise SystemExit("invideo: " + r.stdout[:800] + r.stderr[:800])
tok = None                                                 # the CLI no longer takes state tokens (2026-12-06)
def change(ops, tag):
    global tok
    json.dump(ops, open(".render/iv-ops.json", "w"))
    r = run("edit", "change", E, "--timeline", "T1", "--operations", "@.render/iv-ops.json")
    if r.get("status") not in ("applied", "no_change"): raise SystemExit(f"{tag}: " + json.dumps(r)[:1500])
    tok = r.get("state_token"); return r.get("created", [])
def listing(coll):
    out, off, snap = [], 0, None
    while True:
        a = ["edit", "show", E, "--mode", "collection", "--collection", coll, "--limit", "100", "--offset", str(off)] + (["--snapshot", snap] if snap else [])
        d = run(*a); snap = d.get("snapshot"); out += d["objects"]; pg = d.get("page") or {}
        if pg.get("complete") or not pg.get("next_offset"): return out
        off = pg["next_offset"]
ids = {}
for coll in ("asset", "font"):
    for o in listing(coll):
        n = os.path.splitext(o["properties"].get("name") or "")[0]
        if n: ids[n] = o["id"]
print(len(ids), "bin items")
def chunks(ops, n=40):
    for i in range(0, len(ops), n): yield ops[i:i + n]
# ---------------------------------------------------------------- clear: empty the picture and sound tracks for a rebuild (text stays)
if "clear" in STEPS:
    change([dict(op="clear_track", track=t) for t in ("V1", "A1", "A2", "A3", "A4", "A5")], "clear"); print("cleared", flush=True)
# the 2026-12-06 rebuild (each clip once) uploaded its stretches as <clip>-b
asset = lambda c: ids.get(c + "-b") or ids[c]
# ---------------------------------------------------------------- pictures, red cards, narration, music, sound effects
if "place" in STEPS:
    shots = P["shots"]; place = []
    for s in shots:
        f0, f1 = F(s["at"]), F(s["at"] + s["dur"])
        if f1 <= f0: continue
        a = s["src"] - USES[s["clip"]][0]
        place.append(dict(op="place_media", asset=asset(s["clip"]), track="V1", at_f=f0, source_start_seconds=round(a, 4),
                          source_end_seconds=round(a + (f1 - f0) / FPS, 4), mode="overwrite", linked_audio=bool(s.get("speech")), **({"audio_track": "A4"} if s.get("speech") else {})))
    made = []
    for c in chunks(place): made += change(c, "place"); print("placed", len(made), flush=True)
    vclips = [m["id"] for m in made if m["kind"] == "clip"]; aclips = [m["id"] for m in made if m["kind"] == "audio_clip"]
    state["v1"] = [dict(id=i, at_f=p["at_f"]) for i, p in zip(vclips, place)]; state["speech_audio"] = aclips
    cards = [dict(op="add_shape", track="V1", preset="rectangle", at_f=F(c["at"]), duration_f=F(c["end"]) - F(c["at"]),
                  width=1920, height=1080, x=0, y=0, fill="#E00000") for c in P["cards"]]
    state["cards"] = [m["id"] for m in change(cards, "cards")]
    snd = [dict(op="place_media", asset=ids["narration"], track="A1", at_f=0, source_start_seconds=0,
                source_end_seconds=round(P["end"], 3), mode="overwrite", linked_audio=False)]
    snd += [dict(op="place_media", asset=ids[m["name"]], track="A2", at_f=F(m["at"]), source_start_seconds=m["src"],
                 source_end_seconds=round(m["src"] + m["dur"], 3), mode="overwrite", linked_audio=False) for m in P["music"]]
    SFXLEN = {n: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"assets/sfx/{n}.mp3"])) for n in set(x["name"] for x in P["sfx"])}
    sfx = [dict(op="place_media", asset=ids[x["name"]], track="A3" if j % 2 == 0 else "A5", at_f=F(x["at"]), source_start_seconds=0,
                source_end_seconds=round(SFXLEN[x["name"]] - 0.02, 3), mode="overwrite", linked_audio=False)
           for j, x in enumerate(P["sfx"])]
    made = []
    for c in chunks(snd + sfx): made += change(c, "sound")
    au = [m["id"] for m in made if m["kind"] == "audio_clip"]
    state["narration"] = au[0]; state["music"] = au[1:1 + len(P["music"])]; state["sfx"] = au[1 + len(P["music"]):]
    json.dump(state, open(ST, "w")); print("placed pictures, cards, sound", flush=True)
# ---------------------------------------------------------------- text
FONTS = {"plain": ("Inter Display Black", "fonts/InterDisplay-Black.otf", 50),
         "serif": ("Instrument Serif Italic", "fonts/InstrumentSerif-Italic.ttf", 64),
         "accent": ("Inter Display Black Italic", "fonts/InterDisplay-BlackItalic.otf", 92),
         "part": ("Inter Display Black", "fonts/InterDisplay-Black.otf", 36),
         "card": ("Inter Display Black", "fonts/InterDisplay-Black.otf", 72)}
def width(kind, s):
    _, path, size = FONTS[kind]; return ImageFont.truetype(path, size).getlength(s)
if "text" in STEPS:
    T = P["texts"]
    # each phrase grows from a fixed left edge: its final text is placed where the plan put it, earlier states share its left
    groups, cur = [], []
    for x in T:
        if cur and (x["text"].split()[:len(cur[-1]["text"].split())] != cur[-1]["text"].split() or x["kind"] != cur[-1]["kind"]):
            groups.append(cur); cur = []
        cur.append(x)
    if cur: groups.append(cur)
    adds, posn = [], []
    for g in groups:
        k = g[0]["style"]; font_id = ids[FONTS[k][0]]; full = width(k, g[-1]["text"])
        left = (g[0]["x"] - full / 2) if k in ("card", "accent", "plain", "serif") else g[0]["x"]
        if k == "card": left = -full / 2
        for x in g:
            w = width(k, x["text"])
            style = dict(font=font_id, font_size=FONTS[k][2], color="#FFFFFF", align="center",
                         shadow=k != "card", shadow_color="#000000a0", shadow_blur=14)
            adds.append(dict(op="add_text", track="V2", start_f=F(x["at"]), end_f=max(F(x["end"]), F(x["at"]) + 2), text=x["text"], style=style))
            posn.append((round(left + w / 2), x["y"]))
    tid = state.get("texts", [])
    for i in range(len(tid), len(adds), 40):
        made = [m["id"] for m in change(adds[i:i + 40], "text") if m["kind"] == "clip"]
        change([dict(op="set_position", clip=c, x=px, y=py) for c, (px, py) in zip(made, posn[i:i + 40])], "pos")
        tid += made; state["texts"] = tid; json.dump(state, open(ST, "w")); print("text", len(tid), "/", len(adds), flush=True)
# ---------------------------------------------------------------- transitions
if "trans" in STEPS:
    v1 = state["v1"]; at = {c["at_f"]: k for k, c in enumerate(v1)}; ops = []
    for tr in P["trans"]:
        k = at.get(F(tr["at"]))
        if k is None or k == 0: continue
        ops.append(dict(op="add_transition", left_clip=v1[k - 1]["id"], right_clip=v1[k]["id"], type=tr["type"], in_f=tr["in_f"], out_f=tr["out_f"]))
    n = 0
    for op in ops:                                       # one at a time: a cut next to a gap or another transition is skipped
        try: change([op], "trans"); n += 1
        except SystemExit as e: print("skip", str(e)[:160])
    print("transitions", n, "/", len(ops))
    ops = [dict(op="add_edge_transition", clip=v1[0]["id"], edge="start", type="fade", duration_f=12)] if False else []
# ---------------------------------------------------------------- levels and fades
if "audio" in STEPS:
    G = json.load(open(".render/levels.json"))            # measured: music LUFS per track, speech clip LUFS
    ops = [dict(op="set_audio_gain", target=state["narration"], gain_db=G["narration_gain"])]
    for a, m in zip(state["music"], P["music"]):
        ops += [dict(op="set_audio_gain", target=a, gain_db=G["music"][m["name"]]),
                dict(op="set_audio_fades", clip=a, fade_in_f=8, fade_out_f=10)]
    for a, x in zip(state["sfx"], P["sfx"]): ops.append(dict(op="set_audio_gain", target=a, gain_db=x["gain"]))
    for a, g in zip(state["speech_audio"], G["speech"]): ops.append(dict(op="set_audio_gain", target=a, gain_db=g))
    for c in chunks(ops, 60): change(c, "audio")
    print("levels:", len(ops), "ops")
json.dump(state, open(ST, "w")); print("token", tok)
