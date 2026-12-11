# -*- coding: utf-8 -*-
"""Builds js/data.js from verified sources:
- Quran text: api.alquran.cloud (quran-uthmani)  -> tools/ayat.json
- Adhkar: hisnmuslim.com API (حصن المسلم)          -> tools/hisn/c*.json
Run:  python tools/build.py
"""
import json, io, os, re, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

ayat = json.load(io.open(os.path.join(HERE, 'ayat.json'), encoding='utf-8'))
hisn = {}
for f in glob.glob(os.path.join(HERE, 'hisn', 'c*.json')):
    d = json.load(io.open(f, encoding='utf-8-sig'))
    for x in list(d.values())[0]:
        hisn[x['ID']] = x


def clean_ayah(n, t):
    t = t.replace('﻿', '').strip()
    if n == 1 and t.startswith('بِسْمِ'):
        t = ' '.join(t.split(' ')[4:])
    return t


def surah_name(s):
    return re.sub(r'^سُورَةُ\s*', '', s)


WARSH = json.load(io.open(os.path.join(HERE, 'warsh_map.json'), encoding='utf-8'))   # tools/warsh_map.py
TIMING = json.load(io.open(os.path.join(HERE, 'timing.json'), encoding='utf-8'))      # tools/fetch_extra.py


def times(read, s, nums):
    t = {a: (st, en) for a, st, en in TIMING[read][str(s)]}
    return [list(t[n]) for n in nums]


def verse(ref):
    v = ayat[ref]
    s = ref.split(':')[0]
    nums = [n for n, _ in v['ayat']]
    w = WARSH[ref]
    return {
        'ref': ref,
        's': int(s),
        'a': nums,
        'surah': surah_name(v['surah']),
        'text': [clean_ayah(n, t) for n, t in v['ayat']],
        'th': times('30', s, nums),          # سعد الغامدي — حفص
        'w': {'a': w['a'], 'text': w['text'], 't': times('16', s, w['a'])},   # ورش + العيون الكوشي
    }


def clean_dhikr(t):
    t = t.replace('ـ', '')
    t = re.sub(r'\[[^\]]*\]', '', t)          # bracket notes
    t = t.replace('((', '').replace('))', '')
    t = re.sub(r'\s+', ' ', t).strip().strip(' .')
    if t.startswith('(') and t.endswith(')'):
        t = t[1:-1].strip()
    for _ in range(3):   # trailing repeat/when notes: (ثلاث مرات) ، أو (...)
        t = re.sub(r'\s*(?:،\s*أَوْ\s*)?\([^()]*\)\s*[.،,]?\s*$', '', t).strip()
        t = re.sub(r'\s*،\s*أَوْ\s*$', '', t).strip()
    t = t.strip(' .،,')
    return t


def h(i, **kw):
    x = hisn[i]
    d = {'id': 'h%d' % i, 'text': kw.pop('text', None) or clean_dhikr(x['ARABIC_TEXT']),
         'n': kw.pop('n', x['REPEAT'] or 1)}
    d.update(kw)
    return d


def q(ref, **kw):
    v = verse(ref)
    d = {'id': 'q' + ref.replace(':', '_').replace('-', '_'), 'quran': v, 'n': 1}
    d.update(kw)
    return d


# ---------------------------------------------------------------- emotions
EMOTIONS = [
    dict(id='huzn', name='الحزن', hue=220, glyph='❖',
         line='حين يثقل القلب، تذكّر أن الله يعلم ما فيه قبل أن تشكوه.',
         verses=['12:86', '93:3-5', '3:139', '9:40', '94:5-6'], duas=[120, 121]),
    dict(id='qalaq', name='القلق والخوف', hue=190, glyph='◌',
         line='ما يقلقك اليوم مكتوبٌ في علم الله، وهو أرحم بك من نفسك.',
         verses=['13:28', '65:2-3', '9:51', '3:173', '20:46'], duas=[123, 88]),
    dict(id='ghadab', name='الغضب', hue=8, glyph='✺',
         line='خذ نفسًا عميقًا… فكظم الغيظ عند الله إحسان.',
         verses=['3:134', '41:34', '42:37', '7:199-200', '42:43'], duas=[193]),
    dict(id='farah', name='الفرح والامتنان', hue=42, glyph='✦',
         line='الفرح نعمة، والشكر يحفظها ويزيدها.',
         verses=['14:7', '10:58', '93:11', '2:152', '16:18', '57:23'], duas=[81]),
    dict(id='sabr', name='الصبر والابتلاء', hue=160, glyph='◈',
         line='كل ابتلاءٍ له أجل، وأجر الصابرين بغير حساب.',
         verses=['2:153', '2:155-157', '39:10', '12:83', '16:127', '3:200'], duas=[154]),
    dict(id='wahda', name='الوحدة', hue=265, glyph='☾',
         line='لستَ وحدك أبدًا؛ هو أقرب إليك من حبل الوريد.',
         verses=['50:16', '2:186', '26:62', '57:4', '58:7'], duas=[88]),
    dict(id='yaas', name='اليأس وانقطاع الأمل', hue=28, glyph='❂',
         line='الباب الذي تظنه مغلقًا، مفتاحه عند من لا يُغلق بابه.',
         verses=['39:53', '12:87', '15:56', '65:7', '2:214', '30:4'], duas=[122, 124]),
    dict(id='dhanb', name='الذنب والندم', hue=300, glyph='❀',
         line='ندمك علامة حياة قلبك… والله يحب التوابين.',
         verses=['4:110', '3:135', '25:70', '11:114', '20:82'], duas=[79, 250]),
    dict(id='hira', name='الحيرة والتردد', hue=200, glyph='✧',
         line='استخر الله، ثم امضِ مطمئنًا؛ فاختياره خيرٌ من اختيارك.',
         verses=['2:216', '3:159', '29:69', '93:7', '3:26'], duas=[74, 139]),
    dict(id='taab', name='التعب والضعف', hue=140, glyph='❦',
         line='ما حمّلك الله إلا ما تطيق، وعونه أقرب مما تظن.',
         verses=['2:286', '94:1-4', '4:28', '2:45', '11:115'], duas=[139, 123]),
    dict(id='dhulm', name='الظلم والقهر', hue=350, glyph='⚖',
         line='لا يضيع عند الله حق، ولا يغيب عنه ظلم.',
         verses=['14:42', '40:44', '22:38', '99:7-8', '6:59'], duas=[124, 122]),
    dict(id='raja', name='الحاجة والرجاء', hue=50, glyph='✿',
         line='ارفع يديك؛ فإن ربك حييٌّ كريم يستحي أن يردهما صفرًا.',
         verses=['27:62', '40:60', '21:87-88', '28:24', '40:55'], duas=[124, 120]),
]

emotions = []
for e in EMOTIONS:
    e = dict(e)
    e['verses'] = [verse(r) for r in e['verses']]
    e['duas'] = ['h%d' % i for i in e['duas']]
    emotions.append(e)

# ---------------------------------------------------------------- adhkar
FADL = {
    75: 'من قالها حين يصبح أُجير من الجن حتى يمسي، ومن قالها حين يمسي أُجير منهم حتى يصبح.',
    76: 'تكفيك من كل شيء.',
    79: 'سيد الاستغفار: من قاله موقنًا به فمات من يومه أو ليلته دخل الجنة.',
    86: 'لم يضرّه شيء.',
    91: 'لم يأتِ أحدٌ يوم القيامة بأفضل مما جاء به، إلا أحدٌ قال مثل ما قال أو زاد عليه.',
    100: 'لا يزال عليك من الله حافظ، ولا يقربك شيطان حتى تصبح.',
    101: 'من قرأهما في ليلة كفتاه.',
}

morning = [
    h(75, fadl=FADL[75]), h(76, n=3, fadl=FADL[76]),
    h(77), h(78), h(79, fadl=FADL[79]), h(80, n=4), h(81), h(82, n=3),
    h(84), h(85), h(86, n=3, fadl=FADL[86]), h(88), h(90),
    h(91, n=100, fadl=FADL[91]), h(92, n=10), h(93, n=100), h(94, n=3), h(95),
    h(96, n=100),
]

EVE = {
    77: 'أَمْسَيْنَا وَأَمْسَى الْمُلْكُ لِلَّهِ، وَالْحَمْدُ لِلَّهِ، لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ، رَبِّ أَسْأَلُكَ خَيْرَ مَا فِي هَذِهِ اللَّيْلَةِ وَخَيْرَ مَا بَعْدَهَا، وَأَعُوذُ بِكَ مِنْ شَرِّ مَا فِي هَذِهِ اللَّيْلَةِ وَشَرِّ مَا بَعْدَهَا، رَبِّ أَعُوذُ بِكَ مِنَ الْكَسَلِ وَسُوءِ الْكِبَرِ، رَبِّ أَعُوذُ بِكَ مِنْ عَذَابٍ فِي النَّارِ وَعَذَابٍ فِي الْقَبْرِ',
    78: 'اللَّهُمَّ بِكَ أَمْسَيْنَا، وَبِكَ أَصْبَحْنَا، وَبِكَ نَحْيَا، وَبِكَ نَمُوتُ، وَإِلَيْكَ الْمَصِيرُ',
    80: 'اللَّهُمَّ إِنِّي أَمْسَيْتُ أُشْهِدُكَ، وَأُشْهِدُ حَمَلَةَ عَرْشِكَ، وَمَلَائِكَتَكَ، وَجَمِيعَ خَلْقِكَ، أَنَّكَ أَنْتَ اللَّهُ لَا إِلَهَ إِلَّا أَنْتَ وَحْدَكَ لَا شَرِيكَ لَكَ، وَأَنَّ مُحَمَّدًا عَبْدُكَ وَرَسُولُكَ',
    81: 'اللَّهُمَّ مَا أَمْسَى بِي مِنْ نِعْمَةٍ أَوْ بِأَحَدٍ مِنْ خَلْقِكَ فَمِنْكَ وَحْدَكَ لَا شَرِيكَ لَكَ، فَلَكَ الْحَمْدُ وَلَكَ الشُّكْرُ',
    89: 'أَمْسَيْنَا وَأَمْسَى الْمُلْكُ لِلَّهِ رَبِّ الْعَالَمِينَ، اللَّهُمَّ إِنِّي أَسْأَلُكَ خَيْرَ هَذِهِ اللَّيْلَةِ: فَتْحَهَا، وَنَصْرَهَا، وَنُورَهَا، وَبَرَكَتَهَا، وَهُدَاهَا، وَأَعُوذُ بِكَ مِنْ شَرِّ مَا فِيهَا وَشَرِّ مَا بَعْدَهَا',
    90: 'أَمْسَيْنَا عَلَى فِطْرَةِ الْإِسْلَامِ، وَعَلَى كَلِمَةِ الْإِخْلَاصِ، وَعَلَى دِينِ نَبِيِّنَا مُحَمَّدٍ صلى الله عليه وسلم، وَعَلَى مِلَّةِ أَبِينَا إِبْرَاهِيمَ، حَنِيفًا مُسْلِمًا وَمَا كَانَ مِنَ الْمُشْرِكِينَ',
}
evening = [
    h(75, fadl=FADL[75]), h(76, n=3, fadl=FADL[76]),
    h(77, text=EVE[77]), h(78, text=EVE[78]), h(79, fadl=FADL[79]), h(80, text=EVE[80], n=4),
    h(81, text=EVE[81]), h(82, n=3), h(84), h(85), h(86, n=3, fadl=FADL[86]),
    h(88), h(90, text=EVE[90]),
    h(91, n=100, fadl=FADL[91]), h(92, n=10), h(97, n=3), h(96, n=100),
]
for x in evening:
    x['id'] = x['id'] + 'e'

sleep = [
    h(99, n=3, text='يجمع كفّيه ثم ينفث فيهما ويقرأ: سورة الإخلاص، وسورة الفلق، وسورة الناس، ثم يمسح بهما ما استطاع من جسده، يبدأ برأسه ووجهه وما أقبل من جسده', note='ثلاث مرات'),
    h(100, fadl=FADL[100]), h(101, fadl=FADL[101]),
    h(102), h(103), h(104, n=3), h(105),
    {'id': 'h106a', 'text': 'سُبْحَانَ اللَّهِ', 'n': 33},
    {'id': 'h106b', 'text': 'الْحَمْدُ لِلَّهِ', 'n': 33},
    {'id': 'h106c', 'text': 'اللَّهُ أَكْبَرُ', 'n': 34},
    h(107), h(108), h(109), h(111, note='واجعلهنّ آخر ما تتكلم به'),
]

wake = [h(1), h(2), h(3)]

prayer = [
    {'id': 'h66a', 'text': 'أَسْتَغْفِرُ اللَّهَ', 'n': 3},
    {'id': 'h66b', 'text': 'اللَّهُمَّ أَنْتَ السَّلَامُ، وَمِنْكَ السَّلَامُ، تَبَارَكْتَ يَا ذَا الْجَلَالِ وَالْإِكْرَامِ', 'n': 1},
    h(67, text='لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ، اللَّهُمَّ لَا مَانِعَ لِمَا أَعْطَيْتَ، وَلَا مُعْطِيَ لِمَا مَنَعْتَ، وَلَا يَنْفَعُ ذَا الْجَدِّ مِنْكَ الْجَدُّ', n=1),
    h(68),
    {'id': 'h69a', 'text': 'سُبْحَانَ اللَّهِ', 'n': 33},
    {'id': 'h69b', 'text': 'الْحَمْدُ لِلَّهِ', 'n': 33},
    {'id': 'h69c', 'text': 'اللَّهُ أَكْبَرُ', 'n': 33},
    {'id': 'h69d', 'text': 'لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ', 'n': 1, 'note': 'تمام المائة'},
    h(71, text=clean_dhikr(hisn[71]['ARABIC_TEXT']).replace(' عَقِبَ كلِّ صَلاَةٍ', ''), note='آية الكرسي دبر كل صلاة'),
    h(70, text='قراءة سورة الإخلاص، والفلق، والناس', note='بعد كل صلاة، وتُكرّر ثلاثًا بعد الفجر والمغرب'),
    h(72, n=10, text='لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ يُحْيِي وَيُمِيتُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ', note='بعد صلاتي الصبح والمغرب'),
    h(73, text='اللَّهُمَّ إِنِّي أَسْأَلُكَ عِلْمًا نَافِعًا، وَرِزْقًا طَيِّبًا، وَعَمَلًا مُتَقَبَّلًا', note='بعد السلام من صلاة الفجر'),
]

quranic = [
    q('2:201'), q('3:8'), q('20:25-28'), q('21:87-88'), q('25:74'), q('17:24'), q('28:24'),
]

distress = [h(120), h(121), h(122), h(123), h(124), h(125), h(154), h(139), h(193, note='عند الغضب')]

occasions = [
    h(175, title='رؤية الهلال', note='عند رؤية هلال كل شهر هجري', tag='كل شهر',
      text='اللَّهُمَّ أَهْلِلْهُ عَلَيْنَا بِالْيُمْنِ وَالْإِيمَانِ، وَالسَّلَامَةِ وَالْإِسْلَامِ، رَبِّي وَرَبُّكَ اللَّهُ'),
    h(176, title='عند الإفطار', tag='رمضان'),
    {'id': 'qadr', 'title': 'ليلة القدر', 'tag': 'رمضان', 'n': 1,
     'text': 'اللَّهُمَّ إِنَّكَ عَفُوٌّ تُحِبُّ الْعَفْوَ فَاعْفُ عَنِّي',
     'note': 'علّمه النبي ﷺ لعائشة رضي الله عنها لليلة القدر'},
    {'id': 'takbir', 'title': 'تكبيرات العيد والعشر', 'tag': 'ذو الحجة · العيدين', 'n': 1,
     'note': 'صيغة مأثورة عن الصحابة رضي الله عنهم',
     'text': 'اللَّهُ أَكْبَرُ، اللَّهُ أَكْبَرُ، لَا إِلَهَ إِلَّا اللَّهُ، وَاللَّهُ أَكْبَرُ، اللَّهُ أَكْبَرُ، وَلِلَّهِ الْحَمْدُ'},
    h(237, title='يوم عرفة', tag='9 ذو الحجة',
      text='لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ',
      note='خير الدعاء دعاء يوم عرفة'),
    h(207, title='دعاء السفر', tag='مناسبات',
      text=re.sub(r'،?\s*وإذا رَجَعَ.*$', '', clean_dhikr(hisn[207]['ARABIC_TEXT'])).replace('﴿', '﴿').strip(' ،'),
      note='وإذا رجع زاد: آيِبُونَ، تَائِبُونَ، عَابِدُونَ، لِرَبِّنَا حَامِدُونَ'),
    h(172, title='عند نزول المطر', tag='مناسبات'),
    h(74, title='دعاء الاستخارة', tag='مناسبات',
      text='اللَّهُمَّ إِنِّي أَسْتَخِيرُكَ بِعِلْمِكَ، وَأَسْتَقْدِرُكَ بِقُدْرَتِكَ، وَأَسْأَلُكَ مِنْ فَضْلِكَ الْعَظِيمِ؛ فَإِنَّكَ تَقْدِرُ وَلَا أَقْدِرُ، وَتَعْلَمُ وَلَا أَعْلَمُ، وَأَنْتَ عَلَّامُ الْغُيُوبِ، اللَّهُمَّ إِنْ كُنْتَ تَعْلَمُ أَنَّ هَذَا الْأَمْرَ (وَيُسَمِّي حَاجَتَهُ) خَيْرٌ لِي فِي دِينِي وَمَعَاشِي وَعَاقِبَةِ أَمْرِي فَاقْدُرْهُ لِي وَيَسِّرْهُ لِي ثُمَّ بَارِكْ لِي فِيهِ، وَإِنْ كُنْتَ تَعْلَمُ أَنَّ هَذَا الْأَمْرَ شَرٌّ لِي فِي دِينِي وَمَعَاشِي وَعَاقِبَةِ أَمْرِي فَاصْرِفْهُ عَنِّي وَاصْرِفْنِي عَنْهُ، وَاقْدُرْ لِيَ الْخَيْرَ حَيْثُ كَانَ، ثُمَّ أَرْضِنِي بِهِ',
      note='بعد ركعتين من غير الفريضة'),
]

ADHKAR = [
    dict(id='morning', name='أذكار الصباح', short='الصباح', icon='sun', hue=40, items=morning, when='بعد الفجر حتى الضحى'),
    dict(id='evening', name='أذكار المساء', short='المساء', icon='sunset', hue=18, items=evening, when='بعد العصر حتى الليل'),
    dict(id='sleep', name='أذكار النوم', short='النوم', icon='moon', hue=250, items=sleep, when='قبل أن تنام'),
    dict(id='wake', name='أذكار الاستيقاظ', short='الاستيقاظ', icon='dawn', hue=200, items=wake, when='حين تستيقظ'),
    dict(id='prayer', name='أذكار بعد الصلاة', short='بعد الصلاة', icon='mosque', hue=160, items=prayer, when='بعد السلام من الفريضة'),
    dict(id='quranic', name='أدعية من القرآن', short='من القرآن', icon='book', hue=140, items=quranic, when='في كل وقت'),
    dict(id='distress', name='أدعية الهمّ والكرب', short='الهمّ والكرب', icon='heart', hue=280, items=distress, when='حين يضيق الصدر'),
    dict(id='occasions', name='الشهور والمناسبات', short='المناسبات', icon='crescent', hue=48, items=occasions, when='الهلال، رمضان، العيد، عرفة…'),
]

# ------------------------------------------- Quran quoted inside adhkar -> parts
# A dhikr with 'parts' is shown as plain text pieces {'t'} and Quran pieces {'q'},
# so the Quran pieces follow the Hafs/Warsh switch. {'b': 1} = basmala before it.
_MAPL = str.maketrans({'ٱ': 'ا', 'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ى': 'ي', 'ے': 'ي'})


def _letters(w):
    return ''.join(re.findall(r'[ء-ي]', w.translate(_MAPL)))


def _from_word(t, start):
    ws = t.split(' ')
    i = next(k for k, w in enumerate(ws) if _letters(w) == start)
    return ' '.join(ws[i:])


def T(t):
    return {'t': t}


def Q(ref, b=0, start=None):
    v = verse(ref)
    if start:   # quote starts mid-ayah
        v['text'][0] = _from_word(v['text'][0], start)
        v['w']['text'][0] = _from_word(v['w']['text'][0], start)
    d = {'q': v}
    if b:
        d['b'] = 1
    return d


_w = json.load(io.open(os.path.join(HERE, 'warsh', 'warshData_v10.json'), encoding='utf-8'))
_w2730 = next(a['aya_text'] for a in _w if a['sura_no'] == 27 and a['aya_no'] == 30)
BASMALA = {
    'hafs': ayat['1:1']['ayat'][0][1].replace('﻿', '').strip(),
    'warsh': ' '.join(re.sub(r'[\s ]*[٠-٩]+\s*$', '', _w2730).split(' ')[-4:]),
}
_t207 = re.sub(r'،?\s*وإذا رَجَعَ.*$', '', clean_dhikr(hisn[207]['ARABIC_TEXT']))
PARTS = {
    75: [T('أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ'), Q('2:255')],
    76: [Q('112:1-4', b=1), Q('113:1-5', b=1), Q('114:1-6', b=1)],
    100: [Q('2:255')],
    101: [Q('2:285-286')],
    71: [Q('2:255')],
    207: [T('اللَّهُ أَكْبَرُ، اللَّهُ أَكْبَرُ، اللَّهُ أَكْبَرُ'), Q('43:13-14', start='سبحن'),
          T(_t207.split('﴾', 1)[1].strip(' ،'))],
}
for c in ADHKAR:
    for x in c['items']:
        m = re.fullmatch(r'h(\d+)e?', x['id'])
        if m and int(m.group(1)) in PARTS:
            x['parts'] = PARTS[int(m.group(1))]
            x.pop('text', None)

DUA_OVERRIDE = {
    250: {'text': 'أَسْتَغْفِرُ اللَّهَ الْعَظِيمَ الَّذِي لَا إِلَهَ إِلَّا هُوَ الْحَيُّ الْقَيُّومُ وَأَتُوبُ إِلَيْهِ',
          'fadl': 'غفر الله له وإن كان فرّ من الزحف.'},
}

# typo fixes in the source text (spelling and case endings), applied to every dhikr
FIXES = [
    (r'وَمَلاَئِكَتِكَ', 'وَمَلَائِكَتَكَ'),          # منصوب: وأُشهد ... ملائكتَك
    (r'(?<!\S)لل(?=[\u064B-\u0652]*ه)', 'لِل'),     # الحمد للَّه -> لِلَّه
    (r'\s+([،,])', r'\1'),                       # no space before comma
    (r',', '،'),
    (r':(?=\S)', ': '),
    (r'\s{2,}', ' '),
]
def _fix(t):
    for a, b in FIXES:
        t = re.sub(a, b, t)
    return t
for c in ADHKAR:
    for x in c['items']:
        if x.get('text'):
            x['text'] = _fix(x['text'])
        for part in x.get('parts', []):
            if 't' in part:
                part['t'] = _fix(part['t'])

# index of every dhikr for linking emotion -> dua
allh = {}
for c in ADHKAR:
    for x in c['items']:
        allh.setdefault(x['id'], x)
dua_index = {}
for e in emotions:
    for did in e['duas']:
        i = int(did[1:])
        if did not in allh:
            allh[did] = h(i, **DUA_OVERRIDE.get(i, {}))
        dua_index[did] = allh[did]

# daily verses pool = all emotion verses
data = {'emotions': emotions, 'adhkar': ADHKAR, 'duaIndex': dua_index, 'basmala': BASMALA,
        'sources': {'quran': 'نص المصحف برسم العثماني (Tanzil عبر alquran.cloud)', 'adhkar': 'حصن المسلم — سعيد بن علي بن وهف القحطاني'}}

js = 'window.SAKINA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
io.open(os.path.join(ROOT, 'js', 'data.js'), 'w', encoding='utf-8').write(js)
print('ok', len(js), 'bytes;', sum(len(c['items']) for c in ADHKAR), 'adhkar;', sum(len(e['verses']) for e in emotions), 'verse groups')
# sanity print of cleaned texts
for c in ADHKAR:
    for x in c['items']:
        if 'text' in x and x['text'] and re.search(r'[()\[\]]', x['text'].replace('(وَيُسَمِّي حَاجَتَهُ)', '')):
            print('CHECK', x['id'], x['text'][:120])
