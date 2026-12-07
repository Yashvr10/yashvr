# Builds video 13 "Is It Too Late to Start Over?" in invideo from src/plan.json (python3 src/plan.py) and the media in the
# edit's bin: the clip stretches (<clip>-b.mp4 from _clips13/src/clips.py export), narration.wav (src/mix.py), music,
# sound effects and fonts. The edit's URL is in .render/edit-url.
#   python3 src/iv_build.py [step ...]   steps: clear tracks place text gfx trans audio (default: all but clear, in order)
# V1 pictures and full-frame cards; text and graphics above; audio tracks Voice, Music, Sfx, Speech, Sfx 2. Every shot
# gets a slow push-in (zoom lane) or, on a key line, a punch-in at 115%. Ids go to .render/iv-state.json.
import json, subprocess, sys, os, math
from PIL import ImageFont
E = open(".render/edit-url").read().strip(); STEPS = sys.argv[1:] or ["tracks", "place", "text", "gfx", "trans", "audio"]
P = json.load(open("src/plan.json")); USES = json.load(open("src/uses.json")); FPS = P["fps"]
F = lambda s: round(s * FPS)
ST = ".render/iv-state.json"; state = json.load(open(ST)) if os.path.exists(ST) else {}
def save(): json.dump(state, open(ST, "w"))
def run(*a):
    r = subprocess.run(["invideo", *a, "--json"], capture_output=True, text=True)
    try: return json.loads(r.stdout)
    except Exception: raise SystemExit("invideo: " + r.stdout[:800] + r.stderr[:800])
def change(ops, tag):
    json.dump(ops, open(".render/iv-ops.json", "w"))
    r = run("edit", "change", E, "--timeline", "T1", "--operations", "@.render/iv-ops.json")
    if r.get("status") not in ("applied", "no_change"): raise SystemExit(f"{tag}: " + json.dumps(r)[:1500])
    return r.get("created", [])
def chunks(ops, n=40):
    for i in range(0, len(ops), n): yield ops[i:i + n]
def batch(ops, tag, n=40):
    made = []
    for c in chunks(ops, n): made += change(c, tag)
    return made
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
def clips_only(made): return [m["id"] for m in made if m["kind"] == "clip"]
def lanes(specs):
    """specs: (clip, property, default, [(t, v), ...]) -> one lane per spec with its points"""
    made = [m["id"] for m in batch([dict(op="add_keyframe_lane", parent=c, parent_kind="video_clip", property=p, default_value=d)
                                    for c, p, d, _ in specs], "lanes") if m["kind"] == "keyframe_lane"]
    batch([dict(op="add_keyframes", lane=l, points=[dict(time_seconds=round(max(0, t), 3), value=v) for t, v in pts])
           for l, (_, _, _, pts) in zip(made, specs)], "keys")
# ---------------------------------------------------------------- clear and tracks
if "clear" in STEPS:
    for t in listing("track") + listing("audio_track"): change([dict(op="clear_track", track=t["id"])], "clear")
    state = {}; save(); print("cleared")
if "tracks" in STEPS:
    def names():                               # audio tracks are their own collection; the first track with a name wins
        out = {}
        for t in sorted(listing("track") + listing("audio_track"), key=lambda t: (t["id"][0], int(t["id"][1:]))):
            out.setdefault(t["properties"].get("name"), t["id"])
        return out
    have = names()
    want = ["Voice", "Music", "Sfx", "Speech", "Sfx 2"]
    add = [dict(op="add_track", kind="audio", name=n) for n in want if n not in have]
    if add: change(add, "tracks")
    have = names()
    state["tracks"] = {n: have[n] for n in want}; state["v1"] = have.get("A-roll") or "V1"; save(); print("tracks", state["tracks"], state["v1"])
TR = state.get("tracks", {})
# ---------------------------------------------------------------- pictures, cards, push-ins and punch-ins, sound
if "place" in STEPS:
    V1 = state["v1"]; place = []
    for s in P["shots"]:
        f0, f1 = F(s["at"]), F(s["at"] + s["dur"])
        if f1 <= f0: continue
        a = s["src"] - USES[s["clip"]][0]
        place.append(dict(op="place_media", asset=ids.get(s["clip"] + "-b3") or ids.get(s["clip"] + "-b2") or ids[s["clip"] + "-b"], track=V1, at_f=f0, source_start_seconds=round(a, 4),
                          source_end_seconds=round(a + (f1 - f0) / FPS, 4), mode="overwrite", linked_audio=bool(s.get("speech") and not s.get("mute")),
                          **({"audio_track": TR["Speech"]} if s.get("speech") and not s.get("mute") else {})))
    made = batch(place, "place"); print("placed", len(made), flush=True)
    vclips = clips_only(made); aclips = [m["id"] for m in made if m["kind"] == "audio_clip"]
    shots = [s for s in P["shots"] if F(s["at"] + s["dur"]) > F(s["at"])]
    state["v1clips"] = [dict(id=i, at_f=F(s["at"])) for i, s in zip(vclips, shots)]; state["speech_audio"] = aclips; save()
    zoom = [dict(op="set_zoom", clip=i, x=s["zoom"], y=s["zoom"]) for i, s in zip(vclips, shots) if s.get("zoom")]
    batch(zoom, "zoom")
    push = []                                       # a slow push-in over every other shot: 100% -> up to 106%
    for i, s in zip(vclips, shots):
        if s.get("zoom") or s.get("speech") or s["dur"] < 0.8: continue
        z = round(1 + min(0.06, 0.012 * s["dur"]), 4)
        push += [(i, "zoom_x", 1.0, [(0, 1.0), (s["dur"], z)]), (i, "zoom_y", 1.0, [(0, 1.0), (s["dur"], z)])]
    lanes(push); print("push-ins", len(push) // 2, "punch-ins", len(zoom), flush=True)
    cards = [dict(op="add_shape", track=V1, preset="rectangle", at_f=F(c["at"]), duration_f=F(c["end"]) - F(c["at"]),
                  width=1920, height=1080, x=0, y=0, fill=c["color"]) for c in P["cards"] if F(c["end"]) > F(c["at"])]
    state["cards"] = clips_only(batch(cards, "cards"))
    snd = [dict(op="place_media", asset=ids.get("narration-v2") or ids["narration"], track=TR["Voice"], at_f=0, source_start_seconds=0,
                source_end_seconds=round(P["end"], 3), mode="overwrite", linked_audio=False)]
    snd += [dict(op="place_media", asset=ids[m["name"]], track=TR["Music"], at_f=F(m["at"]), source_start_seconds=m["src"],
                 source_end_seconds=round(m["src"] + m["dur"], 3), mode="overwrite", linked_audio=False) for m in P["music"]]
    SFXLEN = {n: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"assets/sfx/{n}.mp3"]))
              for n in set(x["name"] for x in P["sfx"])}
    sfx = [dict(op="place_media", asset=ids[x["name"]], track=TR["Sfx"] if j % 2 == 0 else TR["Sfx 2"], at_f=F(x["at"]), source_start_seconds=0,
                source_end_seconds=round(min(SFXLEN[x["name"]] - 0.02, (x["end"] - x["at"]) if "end" in x else 99), 3), mode="overwrite", linked_audio=False)
           for j, x in enumerate(P["sfx"])]
    au = [m["id"] for m in batch(snd + sfx, "sound") if m["kind"] == "audio_clip"]
    state["narration"] = au[0]; state["music"] = au[1:1 + len(P["music"])]; state["sfx"] = au[1 + len(P["music"]):]
    save(); print("placed pictures, cards, sound", flush=True)
# ---------------------------------------------------------------- captions, PART labels, red-card words
FONTS = {"plain": ("Inter Display Black", "fonts/InterDisplay-Black.otf", 50),
         "serif": ("Instrument Serif Italic", "fonts/InstrumentSerif-Italic.ttf", 64),
         "accent": ("Inter Display Black Italic", "fonts/InterDisplay-BlackItalic.otf", 92),
         "part": ("Inter Display Black", "fonts/InterDisplay-Black.otf", 36),
         "card": ("Inter Display Black", "fonts/InterDisplay-Black.otf", 72),
         "clock": ("Inter Display Black", "fonts/InterDisplay-Black.otf", 150),
         "gfx": ("Inter Display Black", "fonts/InterDisplay-Black.otf", 84),
         "sub": ("Inter Bold", "fonts/Inter-Bold.otf", 36),
         "quote": ("Instrument Serif Italic", "fonts/InstrumentSerif-Italic.ttf", 78),
         "step": ("Inter Display Black", "fonts/InterDisplay-Black.otf", 60)}
def width(kind, s):
    _, path, size = FONTS[kind]; return ImageFont.truetype(path, size).getlength(s)
def style(kind, color="#FFFFFF", shadow=True):
    return dict(font=ids[FONTS[kind][0]], font_size=FONTS[kind][2], color=color, align="center", shadow=shadow, shadow_color="#000000a0", shadow_blur=14)
if "text" in STEPS:
    T = P["texts"]; groups, cur = [], []
    for x in T:                                    # a phrase grows word by word from a fixed left edge
        if cur and (x["text"].split()[:len(cur[-1]["text"].split())] != cur[-1]["text"].split() or x["kind"] != cur[-1]["kind"]):
            groups.append(cur); cur = []
        cur.append(x)
    if cur: groups.append(cur)
    adds, posn = [], []
    for g in groups:
        k = g[0]["style"]; full = width(k, g[-1]["text"])
        left = -full / 2 + (g[0]["x"] if k != "card" else 0) if k != "part" else g[0]["x"]
        for x in g:
            adds.append(dict(op="add_text", track="V2", start_f=F(x["at"]), end_f=max(F(x["end"]), F(x["at"]) + 2), text=x["text"],
                             style=style(k, x.get("color", "#FFFFFF"), k != "card")))
            posn.append((round(left + width(k, x["text"]) / 2), x["y"]))
    tid = state.get("texts", [])
    for i in range(len(tid), len(adds), 40):
        made = clips_only(change(adds[i:i + 40], "text"))
        change([dict(op="set_position", clip=c, x=px, y=py) for c, (px, py) in zip(made, posn[i:i + 40])], "pos")
        tid += made; state["texts"] = tid; save(); print("text", len(tid), "/", len(adds), flush=True)
# ---------------------------------------------------------------- motion graphics
if "gfx" in STEPS:
    G = P["gfx"]; made_all = []
    for g in G:
        f0, f1 = F(g["at"]), F(g["end"]); L = (f1 - f0) / FPS
        if g.get("kind") == "sun":                  # Jung: the sun's path, morning to afternoon
            ops = [dict(op="add_shape", track="V3", preset="rectangle", at_f=f0, duration_f=f1 - f0, width=1920, height=1080, x=0, y=0, fill="#00000070"),
                   dict(op="add_shape", track="V3", preset="path", at_f=f0, duration_f=f1 - f0, width=900, height=450, x=0, y=60,
                        paths=[dict(d="M 0 450 A 450 450 0 0 1 900 450", fill="#00000000", stroke=dict(color=g["color"], width=5, cap="round"))]),
                   dict(op="add_shape", track="V3", preset="ellipse", at_f=f0, duration_f=f1 - f0, width=54, height=54, x=-450, y=285, fill=g["color"]),
                   dict(op="add_text", track="V3", start_f=f0, end_f=f1, text=g["title"], style=style("quote")),
                   dict(op="add_text", track="V3", start_f=f0, end_f=f1, text=g["sub"], style=style("quote"))]
            dark, arc, sun, t1, t2 = clips_only(change(ops, "sun"))
            change([dict(op="set_position", clip=t1, x=-450, y=360), dict(op="set_position", clip=t2, x=450, y=360)], "sunpos")
            pts = [(0.4 + i / 12 * min(3.2, L - 0.8), math.pi * (1 - i / 12)) for i in range(13)]
            lanes([(dark, "opacity", 1, [(0, 0), (0.3, 1), (L - 0.3, 1), (L, 0)]), (arc, "opacity", 1, [(0, 0), (0.4, 1), (L - 0.3, 1), (L, 0)]),
                   (sun, "position_x", -450, [(t, round(450 * math.cos(a), 1)) for t, a in pts]),
                   (sun, "position_y", 285, [(t, round(285 - 450 * math.sin(a), 1)) for t, a in pts]),
                   (sun, "opacity", 1, [(0, 0), (0.4, 1), (L - 0.3, 1), (L, 0)]),
                   (t1, "opacity", 1, [(0, 0), (0.5, 1), (L - 0.3, 1), (L, 0)]), (t2, "opacity", 1, [(0, 0), (2.0, 0), (2.6, 1), (L - 0.3, 1), (L, 0)])])
            made_all += [dark, arc, sun, t1, t2]; continue
        size = g.get("size", "gfx"); x, y = g["x"], g["y"]
        ops = []
        if size in ("gfx", "quote", "clock") and not g.get("still"):   # darken the picture around the graphic (guide the eye)
            ops.append(dict(op="add_shape", track="V3", preset="rectangle", at_f=f0, duration_f=f1 - f0, width=1920, height=1080, x=0, y=0, fill="#00000099" if size == "quote" else "#00000066"))
        ops.append(dict(op="add_text", track="V3", start_f=f0, end_f=f1, text=g["title"], style=style(size, g["color"])))
        if g.get("sub"): ops.append(dict(op="add_text", track="V3", start_f=f0, end_f=f1, text=g["sub"], style=style("sub", "#E8E8E8")))
        tw = width(size, g["title"]); fs = FONTS[size][2]
        if g.get("line"):
            ops.append(dict(op="add_shape", track="V3", preset="rectangle", at_f=f0, duration_f=f1 - f0, width=round(min(tw, 900) * 0.7),
                            height=6, x=round(x), y=round(y + fs * 0.62), fill=g["line"]))
        made = clips_only(change(ops, "gfx")); made_all += made
        it = iter(made); dark = next(it) if ops[0]["op"] == "add_shape" else None; title = next(it)
        sub = next(it) if g.get("sub") else None; ln = next(it) if g.get("line") else None
        sy = y + fs * 0.62 + (30 if g.get("line") else 0) + 26
        pos = [dict(op="set_position", clip=title, x=round(x), y=round(y))] + ([dict(op="set_position", clip=sub, x=round(x), y=round(sy))] if sub else [])
        change(pos, "gfxpos")
        if g.get("still"): continue
        spec = [(title, "position_y", y, [(0, y + 50), (0.35, y)]), (title, "opacity", 1, [(0, 0), (0.25, 1), (L - 0.25, 1), (L, 0)])]
        if sub: spec += [(sub, "position_y", sy, [(0.15, sy + 40), (0.5, sy)]), (sub, "opacity", 1, [(0, 0), (0.15, 0), (0.4, 1), (L - 0.25, 1), (L, 0)])]
        if ln: spec += [(ln, "zoom_x", 1, [(0.45, 0.01), (1.0, 1.0)]), (ln, "opacity", 1, [(0, 0), (0.45, 0), (0.5, 1), (L - 0.25, 1), (L, 0)])]
        if dark: spec += [(dark, "opacity", 1, [(0, 0), (0.3, 1), (L - 0.3, 1), (L, 0)])]
        lanes(spec)
        print("gfx", g["title"], flush=True)
    state["gfx"] = made_all; save()
# ---------------------------------------------------------------- transitions
if "trans" in STEPS:
    v1 = state["v1clips"]; at = {c["at_f"]: k for k, c in enumerate(v1)}; n = 0
    for tr in P["trans"]:
        k = at.get(F(tr["at"]))
        if k is None or k == 0: continue
        try: change([dict(op="add_transition", left_clip=v1[k - 1]["id"], right_clip=v1[k]["id"], type=tr["type"], in_f=tr["in_f"], out_f=tr["out_f"])], "trans"); n += 1
        except SystemExit as e: print("skip", str(e)[:160])
    print("transitions", n, "/", len(P["trans"]))
# ---------------------------------------------------------------- levels, fades, ducking
if "audio" in STEPS:
    G = json.load(open(".render/levels.json"))
    ops = [dict(op="set_audio_gain", target=state["narration"], gain_db=G["narration_gain"])]
    for a, m in zip(state["music"], P["music"]):
        ops += [dict(op="set_audio_gain", target=a, gain_db=G["music"][m["name"]]),
                dict(op="set_audio_fades", clip=a, fade_in_f=F(m["fade_in"]), fade_out_f=F(m["fade_out"]))]
    for a, x in zip(state["sfx"], P["sfx"]): ops.append(dict(op="set_audio_gain", target=a, gain_db=x["gain"]))
    sp = [it["clip"] for it in P["items"] if it["kind"] == "speech" and not it.get("mute")]
    for a, c in zip(state["speech_audio"], sp): ops.append(dict(op="set_audio_gain", target=a, gain_db=G["speech"][c]))
    batch(ops, "audio", 60)
    change([dict(op="set_sidechain_source", timeline="T1", track=TR["Voice"]),
            dict(op="add_audio_effect", target=TR["Music"], target_kind="track", effect="ducker")], "ducker")
    print("levels:", len(ops), "ops; music ducks under the voice")
save(); print("done", STEPS)
