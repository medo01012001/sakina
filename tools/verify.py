# -*- coding: utf-8 -*-
"""Independent checks on every Quran passage in js/data.js.
1. Hafs text  == quran.com (KFGQPC Hafs) text, letter by letter (marks ignored).
2. Warsh text == the full KFGQPC Warsh ayah it claims to be (or its tail, for a quote that starts mid-ayah),
   and is close to the Hafs passage (same words, narration differences only).
3. Audio timings: the reciter's ayah count per surah == the narration's ayah count.
Run: python tools/verify.py
"""
import json, io, os, re, difflib, urllib.request, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
s = io.open(os.path.join(ROOT, 'js', 'data.js'), encoding='utf-8').read()
D = json.loads(s[s.index('{'):s.rindex('}') + 1])
W = json.load(io.open(os.path.join(HERE, 'warsh', 'warshData_v10.json'), encoding='utf-8'))
WA = {(a['sura_no'], a['aya_no']): a['aya_text'] for a in W}
WCOUNT = {}
for a in W:
    WCOUNT[a['sura_no']] = max(WCOUNT.get(a['sura_no'], 0), a['aya_no'])
TIMING = json.load(io.open(os.path.join(HERE, 'timing.json'), encoding='utf-8'))
HAFS = json.load(io.open(os.path.join(HERE, 'hafs_full.json'), encoding='utf-8'))

MAP = str.maketrans({'ٱ': 'ا', 'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ى': 'ي', 'ے': 'ي', 'ئ': 'ي', 'ؤ': 'و', 'ة': 'ه'})
def L(t):
    return ''.join(re.findall(r'[ء-ي]', t.translate(MAP))).replace('ء', '').replace('\u0640', '')
def wclean(t):
    return re.sub(r'[\s ]*[٠-٩]+\s*$', '', t.replace('\xa0', ' ')).strip()

CACHE = os.path.join(HERE, 'qurancom_cache.json')
qc = json.load(io.open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}
def qcom(key):
    if key not in qc:
        u = f'https://api.quran.com/api/v4/verses/by_key/{key}?fields=text_uthmani'
        for _ in range(4):
            try:
                qc[key] = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60))['verse']['text_uthmani']
                break
            except Exception:
                time.sleep(2)
    return qc[key]

passages = {}
def add(v, where):
    passages.setdefault(v['ref'] + ('~' + v['text'][0][:12] if v['text'][0] != (HAFS[str(v['s'])][v['a'][0] - 1]) else ''), (v, where))
for e in D['emotions']:
    for v in e['verses']:
        add(v, 'شعور ' + e['name'])
for c in D['adhkar']:
    for x in c['items']:
        if x.get('quran'):
            add(x['quran'], c['name'])
        for p in x.get('parts', []):
            if 'q' in p:
                add(p['q'], c['name'] + ' / ' + x['id'])

bad = 0
for key, (v, where) in passages.items():
    s_ = v['s']
    # 1. Hafs vs quran.com
    for i, a in enumerate(v['a']):
        ours, ref = L(v['text'][i]), L(qcom(f'{s_}:{a}'))
        if a == 1 and s_ not in (1, 9) and ref.startswith(L('بسم الله الرحمن الرحيم')) and not ours.startswith('بسم'):
            ref = ref[len(L('بسم الله الرحمن الرحيم')):]
        if i == 0 and not ref == ours and ref.endswith(ours) and len(ours) > 10:
            pass   # quote starts mid-ayah (dua al-safar)
        elif ours != ref:
            bad += 1
            print(f'HAFS MISMATCH {s_}:{a} ({where})\n  ours: {v["text"][i]}\n  q.com: {qcom(f"{s_}:{a}")}')
    # 2. Warsh
    w = v['w']
    for i, a in enumerate(w['a']):
        full = wclean(WA[(s_, a)])
        if w['text'][i] != full and not (i == 0 and full.endswith(w['text'][i])):
            bad += 1
            print(f'WARSH NOT FULL AYAH {s_}:{a} ({where})')
    sim = difflib.SequenceMatcher(None, L(' '.join(v['text'])), L(' '.join(w['text'])), autojunk=False).ratio()
    if sim < 0.9:
        print(f'note {v["ref"]} -> warsh {w["a"]}: similarity {sim:.2f} (boundaries differ; check)')
    # 3. timings
    if len(v['th']) != len(v['a']) or len(w['t']) != len(w['a']):
        bad += 1
        print('TIMING COUNT', v['ref'])

for sur in sorted({v['s'] for v, _ in passages.values()}):
    nh, nw = len(TIMING['30'][str(sur)]), len(TIMING['80'][str(sur)])
    if nh != len(HAFS[str(sur)]) or nw != WCOUNT[sur]:
        bad += 1
        print(f'SURAH {sur}: Ghamdi {nh} vs Hafs {len(HAFS[str(sur)])}; Kazabri {nw} vs Warsh {WCOUNT[sur]}')

io.open(CACHE, 'w', encoding='utf-8').write(json.dumps(qc, ensure_ascii=False))
print(f'\n{len(passages)} passages checked, {bad} problems')
