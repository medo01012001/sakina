# Fetch full Hafs surahs (for Hafs<->Warsh alignment) and verse timings
# (mp3quran: read 30 = سعد الغامدي حفص, read 80 = عمر القزابري ورش).
import json, io, os, urllib.request, time
HERE = os.path.dirname(os.path.abspath(__file__))
ayat = json.load(io.open(os.path.join(HERE, 'ayat.json'), encoding='utf-8'))
surahs = sorted({int(k.split(':')[0]) for k in ayat})
def get(u):
    for t in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60))
        except Exception as e:
            time.sleep(2)
    raise SystemExit('failed ' + u)
hafs, timing = {}, {'30': {}, '80': {}}
for s in surahs:
    d = get(f'https://api.alquran.cloud/v1/surah/{s}/quran-uthmani')
    hafs[s] = [a['text'] for a in d['data']['ayahs']]
    for r in timing:
        timing[r][s] = [[x['ayah'], x['start_time'], x['end_time']] for x in get(f'https://www.mp3quran.net/api/v3/ayat_timing?surah={s}&read={r}')]
    print(s, len(hafs[s]), len(timing['30'][s]), len(timing['80'][s]))
io.open(os.path.join(HERE, 'hafs_full.json'), 'w', encoding='utf-8').write(json.dumps(hafs, ensure_ascii=False))
io.open(os.path.join(HERE, 'timing.json'), 'w', encoding='utf-8').write(json.dumps(timing))
