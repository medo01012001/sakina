# -*- coding: utf-8 -*-
"""Maps each Hafs verse ref used in the app to the matching Warsh ayahs
(KFGQPC Warsh v10 text, Madani count) by aligning the letters of the whole
surah in both narrations. Output: tools/warsh_map.json
Run: python tools/warsh_map.py   (prints every mapping for review)
"""
import json, io, os, re, difflib

HERE = os.path.dirname(os.path.abspath(__file__))
ayat = json.load(io.open(os.path.join(HERE, 'ayat.json'), encoding='utf-8'))
hafs = {int(k): v for k, v in json.load(io.open(os.path.join(HERE, 'hafs_full.json'), encoding='utf-8')).items()}
wdata = json.load(io.open(os.path.join(HERE, 'warsh', 'warshData_v10.json'), encoding='utf-8'))
warsh = {}
for a in wdata:
    warsh.setdefault(a['sura_no'], {})[a['aya_no']] = a['aya_text']

MAP = str.maketrans({'ٱ': 'ا', 'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ى': 'ي', 'ے': 'ي', 'ۨ': '', 'ئ': 'ي', 'ؤ': 'و', 'ة': 'ه'})
LET = re.compile(r'[ء-ي]')


def letters(t):
    return ''.join(LET.findall(t.translate(MAP))).replace('ء', '')


def warsh_clean(t):
    t = t.replace('\xa0', ' ').strip()
    t = re.sub(r'\s*[٠-٩]+$', '', t)          # trailing ayah number
    return t.strip()


def strip_basmala(n, t):
    if n == 1 and t.startswith('بِسْمِ'):
        return ' '.join(t.split(' ')[4:])
    return t


def align(s):
    """Return (owner_w) list: for each Hafs letter index, the Warsh ayah owning the matched letter."""
    H = [letters(strip_basmala(i + 1, t)) for i, t in enumerate(hafs[s])]
    W = [letters(warsh[s][n]) for n in sorted(warsh[s])]
    hs, ws = ''.join(H), ''.join(W)
    hown = [i + 1 for i, x in enumerate(H) for _ in x]
    wown = [i + 1 for i, x in enumerate(W) for _ in x]
    sm = difflib.SequenceMatcher(None, hs, ws, autojunk=False)
    h2w = [None] * len(hs)
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            h2w[a + k] = wown[b + k]
    return hown, h2w, sm.ratio()


out = {}
cache = {}
SKIP = {'1:1', '27:30'}   # only used to take the basmala text (see build.py)
for ref in ayat:
    if ref in SKIP:
        continue
    s, rng = ref.split(':')
    s = int(s)
    a1, a2 = (list(map(int, rng.split('-'))) + [None])[:2]
    a2 = a2 or a1
    if s not in cache:
        cache[s] = align(s)
    hown, h2w, ratio = cache[s]
    counts = {}
    for i, h in enumerate(hown):
        if a1 <= h <= a2 and h2w[i]:
            counts[h2w[i]] = counts.get(h2w[i], 0) + 1
    # keep Warsh ayahs that carry a real share of this passage (>= 6 letters or >= 25% of that ayah)
    keep = sorted(w for w, c in counts.items() if c >= 6 or c >= 0.25 * len(letters(warsh[s][w])))
    keep = list(range(keep[0], keep[-1] + 1))
    out[ref] = {'a': keep, 'text': [warsh_clean(warsh[s][w]) for w in keep]}
    flag = '' if (keep == list(range(a1, a2 + 1))) else '   <-- numbering differs'
    print(f'{ref:>9} -> warsh {s}:{keep[0]}' + (f'-{keep[-1]}' if len(keep) > 1 else '') + f'  (surah ratio {ratio:.3f}){flag}')

io.open(os.path.join(HERE, 'warsh_map.json'), 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
