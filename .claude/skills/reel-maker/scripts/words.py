"""Find the second at which every word is spoken.

  python words.py <reel folder>

Reads script.txt (one spoken line per row) and voice/1.*, voice/2.* ... (one file per line, same order).
Writes words.js for the reel and prints the list.
"""
import sys, os, re, glob, json, subprocess
import numpy as np
from pocketsphinx import Decoder
root = sys.argv[1]; P = lambda *a: os.path.join(root, *a)
lines = [l.strip() for l in open(P('script.txt'), encoding='utf8') if l.strip()]
out = {}; bad = []
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def num(m):
    n = int(m.group())
    def say(n):
        if n < 20: return ONES[n]
        if n < 100: return TENS[n // 10] + (' ' + ONES[n % 10] if n % 10 else '')
        if n < 1000: return ONES[n // 100] + ' hundred' + (' ' + say(n % 100) if n % 100 else '')
        return say(n // 1000) + ' thousand' + (' ' + say(n % 1000) if n % 1000 else '')
    return say(n) if n < 10**6 else ' '.join(ONES[int(c)] for c in m.group())
SPELL = {'a': 'AE', 'b': 'B', 'c': 'K', 'd': 'D', 'e': 'EH', 'f': 'F', 'g': 'G', 'h': 'HH', 'i': 'IH', 'j': 'JH', 'k': 'K', 'l': 'L', 'm': 'M', 'n': 'N', 'o': 'OW', 'p': 'P', 'q': 'K', 'r': 'R', 's': 'S', 't': 'T', 'u': 'UH', 'v': 'V', 'w': 'W', 'x': 'K S', 'y': 'Y', 'z': 'Z'}
def spell(q): return ' '.join(SPELL.get(c, 'AH') for c in q)
def clean(line):
    t = re.sub(r"[^a-z' ]+", ' ', re.sub(r'\d+', num, line.lower().replace('’', "'"))); return ' '.join(q.strip("'") for q in t.split() if q.strip("'"))
# end of helpers
quiet = np.random.default_rng(0).integers(-12, 13, 16000).astype(np.int16).tobytes()   # one second of soft noise, so the last word is found
for i, line in enumerate(lines, 1):
    f = [x for x in glob.glob(P('voice', f'{i}.*')) if x.rsplit('.', 1)[1].lower() in ('mp3', 'wav', 'm4a', 'aac', 'ogg', 'flac')]
    if not f: sys.exit(f'Line {i} has no voice file. Save it as voice/{i}.mp3 (or .wav, .m4a).')
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', f[0], '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
    text = clean(line)
    d = Decoder(samprate=16000, loglevel='FATAL')
    for q in dict.fromkeys(text.split()):
        if d.lookup_word(q) is None:                                    # a name or a new word: spell it out roughly
            d.add_word(q, spell(q), True); bad.append((i, q))
    d.set_align_text(text); d.start_utt(); d.process_raw(pcm + quiet, full_utt=True); d.end_utt()
    W = [[re.sub(r'\(\d+\)$', '', s.word), s.start_frame / 100] for s in d.seg() if s.word[0] not in '<['] if d.hyp() else []
    if [q[0] for q in W] != text.split(): sys.exit(f'Line {i}: the recording does not match the text "{line}". Check that voice/{i} is this exact line.')
    out[i] = {'d': round(len(pcm) / 32000, 3), 'w': W}
    print(f'{i}  {out[i]["d"]:.2f}s  ' + '  '.join(f'{a} {t:.2f}' for a, t in W))
open(P('words.js'), 'w').write('window.WORDS=' + json.dumps(out) + ';\n')
if bad: print('Check these words by eye, they are not in the dictionary: ' + ', '.join(f'{q} (line {i})' for i, q in bad))
