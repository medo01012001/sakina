# Fetch full Hafs surahs (for Hafs<->Warsh alignment) and verse timings
# (mp3quran: read 30 = سعد الغامدي حفص, read 16 = العيون الكوشي ورش).
# Also adds the EXTRA refs (Quran quoted inside adhkar) to ayat.json.
# Surahs already fetched are kept; delete hafs_full.json / timing.json to refetch all.
import json, io, os, urllib.request, time
HERE = os.path.dirname(os.path.abspath(__file__))
F_AYAT, F_HAFS, F_TIME = (os.path.join(HERE, f) for f in ('ayat.json', 'hafs_full.json', 'timing.json'))

EXTRA = ['2:255', '2:285-286', '112:1-4', '113:1-5', '114:1-6', '43:13-14', '1:1', '27:30']

ayat = json.load(io.open(F_AYAT, encoding='utf-8'))
load = lambda f, d: json.load(io.open(f, encoding='utf-8')) if os.path.exists(f) else d
hafs = load(F_HAFS, {})
timing = load(F_TIME, {'30': {}, '16': {}})
timing.setdefault('16', {}); timing.pop('80', None)


def get(u):
    for t in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60))
        except Exception:
            time.sleep(2)
    raise SystemExit('failed ' + u)


names = {}
surahs = sorted({int(k.split(':')[0]) for k in list(ayat) + EXTRA})
for s in surahs:
    if str(s) in hafs and str(s) in timing['30'] and str(s) in timing['16']:
        continue
    d = get(f'https://api.alquran.cloud/v1/surah/{s}/quran-uthmani')
    hafs[str(s)] = [a['text'] for a in d['data']['ayahs']]
    names[s] = d['data']['name']
    for r in timing:
        timing[r][str(s)] = [[x['ayah'], x['start_time'], x['end_time']] for x in get(f'https://www.mp3quran.net/api/v3/ayat_timing?surah={s}&read={r}')]
    print(s, len(hafs[str(s)]), len(timing['30'][str(s)]), len(timing['16'][str(s)]))

for ref in EXTRA:
    if ref in ayat:
        continue
    s, rng = ref.split(':')
    a1, a2 = (list(map(int, rng.split('-'))) + [None])[:2]
    a2 = a2 or a1
    name = names.get(int(s)) or get(f'https://api.alquran.cloud/v1/surah/{s}/quran-uthmani')['data']['name']
    ayat[ref] = {'surah': name, 'ayat': [[n, hafs[s][n - 1]] for n in range(a1, a2 + 1)]}
    print('added', ref)

io.open(F_AYAT, 'w', encoding='utf-8').write(json.dumps(ayat, ensure_ascii=False, indent=1))
io.open(F_HAFS, 'w', encoding='utf-8').write(json.dumps(hafs, ensure_ascii=False))
io.open(F_TIME, 'w', encoding='utf-8').write(json.dumps(timing))
