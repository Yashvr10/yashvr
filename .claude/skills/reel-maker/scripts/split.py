"""One recording for the whole script? This cuts it into one file per line.

  python split.py <reel folder> <recording>

Reads script.txt (one spoken line per row, in the order it was read) and writes voice/1.wav, voice/2.wav ...
plus words.js, so words.py is not needed after it.
"""
import sys, os, re, json, subprocess
import numpy as np
from scipy.io import wavfile
from pocketsphinx import Decoder
root, rec = sys.argv[1:3]; P = lambda *a: os.path.join(root, *a); here = os.path.dirname(os.path.abspath(__file__))
lines = [l.strip() for l in open(P('script.txt'), encoding='utf8') if l.strip()]
src = open(os.path.join(here, 'words.py'), encoding='utf8').read(); ns = {'re': re}   # same word cleaning as words.py
exec(src[src.index('ONES ='):src.index('# end of helpers')], ns)
texts = [ns['clean'](l) for l in lines]; R = 48000
raw = lambda r: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', rec, '-ac', '1', '-ar', str(r), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16)
quiet = np.random.default_rng(0).integers(-12, 13, 16000).astype(np.int16).tobytes()   # one second of soft noise, so the last word is found
d = Decoder(samprate=16000, loglevel='FATAL')
for q in dict.fromkeys(' '.join(texts).split()):
    if d.lookup_word(q) is None: d.add_word(q, ns['spell'](q), True)
d.set_align_text(' '.join(texts)); d.start_utt(); d.process_raw(raw(16000).tobytes() + quiet, full_utt=True); d.end_utt()
W = [(s.start_frame / 100, s.end_frame / 100) for s in d.seg() if s.word[0] not in '<['] if d.hyp() else []
need = sum(len(t.split()) for t in texts)
if W and len(W) == need - 1:                                           # only the very last word was too soft to find: it fills the end
    e = len(raw(16000)) / 16000; m = max(W[-1][0] + .15, (W[-1][0] + e) / 2 - .05); W[-1] = (W[-1][0], m); W.append((m, e))
if len(W) != need: sys.exit('The recording does not match the script word for word. Ask for the lines to be read once, in order, without extra words.')
x = raw(R); os.makedirs(P('voice'), exist_ok=True); k = 0; cuts = [0]
for t in texts[:-1]:
    k += len(t.split()); a, b = int((W[k - 1][1] - .15) * R), int((W[k][0] + .05) * R); n = R // 50        # quietest moment between the two lines
    if W[k][0] - W[k - 1][1] > .12: cuts.append(int((W[k][0] - .06) * R)); continue                       # a clear pause
    e = [np.abs(x[j:j + n].astype(float)).mean() for j in range(a, max(a + 1, b), n)]; cuts.append(a + int(np.argmin(e)) * n + n // 2)
cuts.append(len(x)); k = 0; out = {}
for i, t in enumerate(texts):
    n = len(t.split()); a = max(cuts[i], int((W[k][0] - .15) * R)); b = min(cuts[i + 1], int((W[k + n - 1][1] + .3) * R))
    out[i + 1] = {'d': round((b - a) / R, 3), 'w': [[q, round(max(0, W[k + j][0] - a / R), 2)] for j, q in enumerate(t.split())]}; k += n
    wavfile.write(P('voice', f'{i + 1}.wav'), R, x[a:b]); print(f'{i + 1}  {(b - a) / R:.2f}s  {lines[i]}')
open(P('words.js'), 'w').write('window.WORDS=' + json.dumps(out) + ';\n')
