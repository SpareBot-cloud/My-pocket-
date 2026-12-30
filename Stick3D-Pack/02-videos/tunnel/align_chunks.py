#!/usr/bin/env python3
"""Chunked forced alignment (pocketsphinx 5 fails on audio longer than ~15 s).
usage: align_chunks.py <voice.wav> <script.txt> <chunks.json> <out words.json>
chunks.json = [[t0, t1, "exact script text of that stretch"], ...] in seconds of <voice.wav>; the texts, joined, must equal script.txt (a closing stretch missing from the audio may be left out; it is reported).
spoken.json (next to script.txt) = spoken forms, e.g. {"mph":"m p h"}. Words the aligner drops get interpolated and are listed."""
import sys, os, re, json, wave, subprocess
from pocketsphinx import Decoder, get_model_path
wav, scr, chk, out = sys.argv[1:5]
mp = get_model_path()
over = json.load(open(os.path.join(os.path.dirname(scr), 'spoken.json')))
TOK = r"[A-Za-z0-9][A-Za-z0-9'’.-]*"
def words(t): return [w.rstrip('.-') for w in re.findall(TOK, t)]
chunks = json.load(open(chk))
cw, sw = words(' '.join(c[2] for c in chunks)), words(open(scr).read())
assert sw[:len(cw)] == cw, 'chunk texts do not match the start of the script'
if len(cw) < len(sw): print('NOTE: script has', len(sw)-len(cw), 'words after the last chunk (not in the audio):', ' '.join(sw[len(cw):]))
res = []
for t0, t1, text in chunks:
    d = Decoder(hmm=os.path.join(mp,'en-us/en-us'), lm=os.path.join(mp,'en-us/en-us.lm.bin'), dict=os.path.join(mp,'en-us/cmudict-en-us.dict'),
                samprate=16000, loglevel='FATAL', beam=1e-100, wbeam=1e-80, pbeam=1e-100)
    disp = words(text); toks = []; owner = []
    for i, w in enumerate(disp):
        for t in over.get(w, w).lower().replace('’', "'").split(): toks.append(t); owner.append(i)
    unk = [t for t in set(toks) if d.lookup_word(t) is None]
    if unk: sys.exit(f'UNKNOWN WORDS {unk} (add to spoken.json)')
    subprocess.run(['ffmpeg','-y','-v','error','-ss',str(t0),'-to',str(t1),'-i',wav,'-af','apad=pad_dur=0.3','-ar','16000','-ac','1','/tmp/_c16.wav'], check=True)
    d.set_align_text(' '.join(toks)); d.start_utt(); d.process_raw(wave.open('/tmp/_c16.wav').readframes(10**9), full_utt=True); d.end_utt()
    s = d.seg()
    if s is None: sys.exit(f'ALIGN FAILED on chunk {t0}-{t1}: {text[:40]}')
    segs = [(x.word.split('(')[0], x.start_frame/100 + t0, (x.end_frame+1)/100 + t0) for x in s if x.word not in ('<s>','</s>','<sil>','[NOISE]','[SPEECH]')]
    tt = [None]*len(toks); j = 0; miss = []
    for k, tk in enumerate(toks):
        if j < len(segs) and segs[j][0] == tk: tt[k] = (segs[j][1], segs[j][2]); j += 1
        else: miss.append(tk)
    for k in range(len(toks)):                       # interpolate dropped words from neighbours
        if tt[k] is None:
            p = next((tt[m][1] for m in range(k-1, -1, -1) if tt[m]), t0); n = next((tt[m][0] for m in range(k+1, len(toks)) if tt[m]), min(t1, p + 0.2))
            tt[k] = (p, max(p + 0.05, min(n, p + 0.25)))
    if miss: print(f'  dropped by aligner (interpolated): {miss} in "{text[:30]}..."')
    cur = {}
    for (a, b), o in zip(tt, owner):
        if o in cur: cur[o][2] = b
        else: cur[o] = [disp[o], a, b]
    res += [{'word': v[0], 'start': round(v[1], 3), 'end': round(v[2], 3)} for _, v in sorted(cur.items())]
json.dump(res, open(out, 'w'), indent=1)
print(f'{len(res)} words, last end {res[-1]["end"]}s')
