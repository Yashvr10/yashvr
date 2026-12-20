"""Sound-effect layer for every video from video 21 on (owner, 2026-12-20, reel instagram.com/reel/Dg1JFLrqPym).

Usage inside a film's render.py audio step (after `vo`, `bed` and `N` exist):

    sys.path.insert(0, os.path.abspath("../_styles/sfx")); import sfx as SFX
    ev = SFX.events(P, flash_cuts, key_times, FPS)      # or build the list by hand
    fx, dips = SFX.render(ev, N, SR, decode, gain)
    bed *= dips[:, None]                                 # a short dip in the bed before booms (a beat at most)
    mix = vo + spc + bed + fx

Every event is (time_of_the_hit_in_seconds, kind). `time` is where the sound should HIT: the kit offsets
below place each file so its peak lands on that frame (the riser ends just before it, the whoosh peaks on the cut).
"""
import os
import numpy as np

KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit")

# file, where its hit/peak sits in the file (s), how much of the file to use (s), loudness (integrated LUFS of the
# sound alone; the narration sits at -17), fade-out (s)
SPEC = {
    "wind":      ("wind.mp3",       0.0,  6.0, -40.0, 2.0),   # under the first shots of the film
    "whoosh":    ("whoosh.mp3",     0.17, 0.57, -31.0, 0.1),  # fast cut / push / move
    "whoosh-big":("whoosh-big.mp3", 2.55, 3.40, -32.0, 0.5),  # bigger move, into a graphic
    "sparkle":   ("sparkle.mp3",    0.04, 1.80, -35.0, 0.6),  # a title or a key word appears
    "riser":     ("riser.mp3",      4.10, 4.10, -33.0, 0.05), # builds for ~1.7 s and cuts off right on the hit
    "impact":    ("impact.mp3",     0.08, 2.10, -27.0, 0.6),  # a hit: card, number, punchline
    "crunch":    ("crunch.mp3",     0.21, 0.55, -32.0, 0.15), # a stylised flash (the negative flash)
    "splash":    ("water.mp3",      0.27, 1.60, -32.0, 0.4),  # only on water on screen
    "boom":      ("boom.mp3",       0.30, 2.48, -26.0, 0.8),  # the big reveal, after a riser
}
RISER_LEN = 1.8          # the riser is trimmed to its last 1.8 s before the cut (the reel's risers are short)
GAP = 2.5                # never two effects closer than this (except the riser->hit pair and wind)


def events(P, flash_cuts, key_times, fps=30):
    """The reel's grammar applied to a plan:
    wind under the opening; whoosh on the negative-flash cuts (crunch on every third of them);
    riser + impact into each graphic / numbered card; sparkle on serif key words (sparingly);
    riser + boom on the film's two biggest moments (the first card or graphic after the cold open, and the last card)."""
    ev = [(0.0, "wind")]
    gfx = sorted(i["at"] for i in P["items"] if i["kind"] in ("graphic", "list"))
    for k, t in enumerate(gfx):
        big = k == 0 or k == len(gfx) - 1
        ev += [(t, "riser"), (t, "boom" if big else "impact")]
    for k, t in enumerate(sorted(flash_cuts)):
        ev.append((t, "crunch" if k % 3 == 2 else "whoosh"))
    last = -99
    for t in sorted(key_times):
        if t - last >= 25: ev.append((t, "sparkle")); last = t
    # thin out: keep the riser->hit pairs and the opening wind, drop anything else within GAP of a kept effect
    pri = {"boom": 0, "impact": 1, "riser": 1, "crunch": 2, "whoosh": 3, "sparkle": 4, "splash": 3, "wind": 0, "whoosh-big": 2}
    kept = []
    for t, k in sorted(ev, key=lambda e: (pri[e[1]], e[0])):
        if k in ("wind", "riser") or all(abs(t - u) >= GAP or j in ("wind", "riser") for u, j in kept):
            kept.append((t, k))
    return sorted(kept)


def render(ev, N, SR, decode, gain):
    fx = np.zeros((N, 2), np.float32)
    dips = np.ones(N, np.float32)
    cache = {}
    for t, k in ev:
        f, peak, use, lufs, fo = SPEC[k]
        if k not in cache:
            x = decode(os.path.join(KIT, f))[: int(use * SR)].copy()
            if k == "riser": x = x[max(0, len(x) - int(RISER_LEN * SR)):]; peak = RISER_LEN
            n = int(fo * SR)
            if n: x[-n:] *= np.linspace(1, 0, n)[:, None]
            n = int(0.01 * SR); x[:n] *= np.linspace(0, 1, n)[:, None]
            cache[k] = (gain(x, lufs), peak)
        x, peak = cache[k]
        i = int((t - peak) * SR)
        a, b = max(0, i), min(N, i + len(x))
        if b > a: fx[a:b] += x[a - i:b - i]
        if k == "boom":                                   # the reel's breath before the hit: the bed dips ~6 dB for 0.35 s
            d0, d1 = int((t - 0.40) * SR), int((t + 0.05) * SR)
            dips[max(0, d0):max(0, d1)] = 0.5
    sm = int(0.08 * SR); dips = np.convolve(dips, np.ones(sm) / sm, "same").astype(np.float32)
    return fx, dips
