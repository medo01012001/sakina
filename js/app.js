/* سكينة — app */
(() => {
  'use strict';
  const D = window.SAKINA;
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const ar = n => String(n);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const icon = id => `<svg viewBox="0 0 24 24" aria-hidden="true"><use href="#${id}"/></svg>`;
  const today = () => new Date().toLocaleDateString('en-CA');
  const store = {
    get(k, d) { try { return JSON.parse(localStorage.getItem('sakina:' + k)) ?? d; } catch { return d; } },
    set(k, v) { try { localStorage.setItem('sakina:' + k, JSON.stringify(v)); } catch {} },
  };
  const vibrate = p => { try { navigator.vibrate && navigator.vibrate(p); } catch {} };

  /* ---------- indexes ---------- */
  const emoById = Object.fromEntries(D.emotions.map(e => [e.id, e]));
  const catById = Object.fromEntries(D.adhkar.map(c => [c.id, c]));
  const itemById = {};
  D.adhkar.forEach(c => c.items.forEach(x => { itemById[x.id] = { ...x, cat: c }; }));
  Object.entries(D.duaIndex).forEach(([id, x]) => { if (!itemById[id]) itemById[id] = { ...x, cat: catById.distress }; });
  const verseByRef = {};
  D.emotions.forEach(e => e.verses.forEach(v => { verseByRef[v.ref] = { ...v, emo: e }; }));
  D.adhkar.forEach(c => c.items.forEach(x => { if (x.quran) verseByRef[x.quran.ref] = verseByRef[x.quran.ref] || { ...x.quran, emo: { hue: c.hue } }; }));

  /* ---------- settings: theme & size ---------- */
  const root = document.documentElement;
  const THEMES = ['auto', 'dark', 'light'];
  function applyTheme(t) {
    root.dataset.theme = t;
    const dark = t === 'dark' || (t === 'auto' && !matchMedia('(prefers-color-scheme: light)').matches);
    $('#btn-theme use').setAttribute('href', dark ? '#i-sun' : '#i-moon');
    $$('meta[name="theme-color"]').forEach(m => m.setAttribute('content', dark ? '#0b1416' : '#f5efe3'));
  }
  let theme = store.get('theme', 'auto');
  applyTheme(theme);
  $('#btn-theme').addEventListener('click', () => {
    const dark = root.dataset.theme === 'dark' || (root.dataset.theme === 'auto' && !matchMedia('(prefers-color-scheme: light)').matches);
    theme = dark ? 'light' : 'dark';
    store.set('theme', theme); applyTheme(theme);
  });
  const SIZES = [0.86, 1, 1.16, 1.32];
  let size = store.get('size', 1);
  const applySize = () => root.style.setProperty('--scale', SIZES[size]);
  applySize();
  $('#btn-size').addEventListener('click', () => {
    size = (size + 1) % SIZES.length; store.set('size', size); applySize();
    toast(['خط صغير', 'خط عادي', 'خط كبير', 'خط أكبر'][size]);
  });

  /* ---------- header: hijri + greeting ---------- */
  const now = new Date();
  let hijriMonth = null;
  try {
    const f = new Intl.DateTimeFormat('ar-SA-u-ca-islamic-umalqura-nu-latn', { day: 'numeric', month: 'long', year: 'numeric' });
    $('#hijri').innerHTML = f.format(now).replace(/\s*هـ$/, '') + '<br>' +
      now.toLocaleDateString('ar-MA-u-nu-latn', { weekday: 'long' });
    hijriMonth = +new Intl.DateTimeFormat('en-u-ca-islamic-umalqura', { month: 'numeric' }).format(now);
  } catch {}
  const hr = now.getHours();
  $('#greet').textContent =
    hr < 4 ? 'ليلةٌ هادئة، وقلبٌ مطمئن' :
    hr < 12 ? 'صباحٌ مبارك' :
    hr < 16 ? 'نهارٌ طيّب' :
    hr < 20 ? 'مساءٌ هادئ' : 'ليلةٌ مطمئنة';

  /* ---------- rendering helpers ---------- */
  /* riwaya: حفص (Tanzil text) or ورش (KFGQPC text, Madani count) */
  let riwaya = store.get('riwaya', 'hafs') === 'warsh' ? 'warsh' : 'hafs';
  const qv = v => riwaya === 'warsh' && v.w ? { text: v.w.text, a: v.w.a, t: v.w.t } : { text: v.text, a: v.a, t: v.th };
  const ayahRange = a => a.length > 1 ? `الآيات ${ar(a[0])}–${ar(a[a.length - 1])}` : `الآية ${ar(a[0])}`;

  function verseHTML(v, opts = {}) {
    const hue = opts.hue ?? v.emo?.hue ?? 40;
    const saved = isSaved('v:' + v.ref);
    const q = qv(v);
    let wi = 0;
    const body = q.text.map((t, i) =>
      t.split(' ').filter(Boolean).map(w => `<span class="w" style="--wi:${wi++}">${w}</span>`).join(' ') +
      ` <span class="ayah-no w" style="--wi:${wi++}">${ar(q.a[i])}</span>`).join(' ');
    return `<article class="verse" style="--h:${hue};--i:${opts.i ?? 0}" data-ref="${v.ref}">
      <p class="verse__text ${riwaya === 'warsh' ? 'is-warsh' : ''}">${body}</p>
      <div class="verse__foot">
        <span class="verse__ref">سورة <b>${esc(v.surah)}</b> · ${ayahRange(q.a)}</span>
        <button class="act act--play" data-act="play" aria-label="استماع">${icon('i-play')}</button>
        <button class="act" data-act="copy" aria-label="نسخ">${icon('i-copy')}</button>
        <button class="act" data-act="share" aria-label="مشاركة">${icon('i-share')}</button>
        <button class="act ${saved ? 'on' : ''}" data-act="save" aria-label="حفظ">${icon(saved ? 'i-bookmark-f' : 'i-bookmark')}</button>
      </div>
    </article>`;
  }

  function quranPart(v, b) {
    const q = qv(v);
    const w = riwaya === 'warsh' ? ' is-warsh' : '';
    return (b ? `<span class="qpart basmala${w}">${esc(D.basmala[riwaya])}</span>` : '') +
      `<span class="qpart${w}"><span class="qb">﴿</span>${q.text.map((t, i) => `${esc(t)} <span class="ayah-no">${ar(q.a[i])}</span>`).join(' ')}<span class="qb">﴾</span></span>`;
  }
  const partsText = x => x.parts.map(p => p.t ? p.t
    : (p.b ? D.basmala[riwaya] + '\n' : '') + '﴿' + qv(p.q).text.join(' ') + '﴾').join('\n');

  function dhikrTextHTML(x) {
    if (x.parts) {
      return `<p class="dhikr__text has-parts">${x.parts.map(p => p.t ? `<span class="tpart">${esc(p.t)}</span>` : quranPart(p.q, p.b)).join('')}</p>`;
    }
    if (x.quran) {
      const q = qv(x.quran);
      return `<p class="dhikr__text is-quran ${riwaya === 'warsh' ? 'is-warsh' : ''}">${q.text.map((t, i) => `${esc(t)} <span class="ayah-no">${ar(q.a[i])}</span>`).join(' ')}</p>`;
    }
    let t = esc(x.text)
      .replace(/\*/g, '<span class="sep">۞</span>')
      .replace(/﴿/g, '<span class="qb">﴿</span>').replace(/﴾/g, '<span class="qb">﴾</span>');
    return `<p class="dhikr__text">${t}</p>`;
  }

  function dhikrHTML(x, i, hue, opts = {}) {
    const done = opts.counting ? (progress[x.id] || 0) : 0;
    const n = x.n || 1;
    const left = Math.max(0, n - done);
    const isDone = opts.counting && left === 0;
    const saved = isSaved('d:' + x.id);
    const title = x.title || (x.quran ? `سورة ${x.quran.surah}` : '');
    return `<div class="dhikr ${isDone ? 'done' : ''}" role="button" tabindex="0" data-id="${x.id}" style="--h:${hue};--i:${i};--p:${opts.counting ? done / n : 0}">
      <span class="dhikr__fill"></span>
      ${title || x.tag ? `<div class="dhikr__title">${esc(title)}${x.tag ? `<span class="tag">${esc(x.tag)}</span>` : ''}</div>` : ''}
      ${dhikrTextHTML(x)}
      ${x.note ? `<p class="dhikr__note">${esc(x.note)}</p>` : ''}
      ${x.fadl ? `<p class="dhikr__fadl">${esc(x.fadl)}</p>` : ''}
      <div class="dhikr__foot">
        ${opts.counting
          ? `<span class="counter"><b>${isDone ? icon('i-check') : ar(left)}</b>${n > 1 ? `<small>من ${ar(n)}</small>` : '<small>مرة</small>'}</span>`
          : `<span class="tap-hint" style="margin-inline-end:auto">${n > 1 ? `يُقال ${ar(n)} مرات` : ''}</span>`}
        <button class="act" data-act="copy" aria-label="نسخ">${icon('i-copy')}</button>
        <button class="act" data-act="share" aria-label="مشاركة">${icon('i-share')}</button>
        <button class="act ${saved ? 'on' : ''}" data-act="save" aria-label="حفظ">${icon(saved ? 'i-bookmark-f' : 'i-bookmark')}</button>
      </div>
    </div>`;
  }

  /* ---------- word reveal on scroll ---------- */
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { threshold: 0.25 });
  const observe = scope => $$('.verse:not(.in)', scope).forEach(el => io.observe(el));

  /* ---------- HOME ---------- */
  function renderHome() {
    $('#feel-grid').innerHTML = D.emotions.map((e, i) => `
      <a class="feel" href="#/feel/${e.id}" style="--h:${e.hue};--i:${i}">
        <span class="feel__glyph" aria-hidden="true">${e.glyph}\uFE0E</span>
        <span class="feel__name">${e.name}</span>
        <span class="feel__count">${ar(e.verses.length)} آيات تؤنسك</span>
      </a>`).join('');

    // contextual adhkar card
    let cat, sub;
    if (hr >= 3 && hr < 11) { cat = 'morning'; sub = 'حان وقت أذكار الصباح'; }
    else if (hr >= 15 && hr < 20) { cat = 'evening'; sub = 'حان وقت أذكار المساء'; }
    else if (hr >= 21 || hr < 3) { cat = 'sleep'; sub = 'قبل أن تغمض عينيك'; }
    else { cat = 'prayer'; sub = 'بعد صلاتك'; }
    if (hijriMonth === 9) { sub += ' · رمضان مبارك'; }
    const c = catById[cat];
    const prog = catProgress(c);
    const nc = $('#now-card');
    nc.href = '#/adhkar/' + cat;
    nc.style.setProperty('--h', c.hue);
    nc.innerHTML = `<span class="now-card__icon">${icon('i-' + c.icon)}</span>
      <span class="now-card__txt"><small>${sub}</small><strong>${c.name}</strong>
      ${prog.done ? `<small>أتممت ${ar(prog.done)} من ${ar(prog.total)}</small>` : ''}</span>
      <svg class="now-card__go" viewBox="0 0 24 24"><use href="#i-arrow"/></svg>`;

    // verse of the day (deterministic)
    const pool = D.emotions.flatMap(e => e.verses.map(v => ({ ...v, emo: e })));
    const seed = [...today()].reduce((a, ch) => (a * 31 + ch.charCodeAt(0)) >>> 0, 7);
    const v = pool[seed % pool.length];
    $('#daily').innerHTML = `<div class="label">آية لك اليوم</div>` + verseHTML(v);
    observe($('#daily'));
    document.documentElement.style.setProperty('--mood', v.emo.hue);
  }

  /* ---------- EMOTION SHEET ---------- */
  const sheet = $('#sheet'), panel = $('#sheet-panel');
  function openEmotion(id) {
    const e = emoById[id]; if (!e) return;
    panel.style.setProperty('--h', e.hue);
    root.style.setProperty('--mood', e.hue);
    $('#sheet-glyph').textContent = e.glyph + '\uFE0E';
    $('#sheet-title').textContent = e.name;
    $('#sheet-line').textContent = e.line;
    const duas = e.duas.map(d => itemById[d]).filter(Boolean);
    $('#sheet-body').innerHTML =
      e.verses.map((v, i) => verseHTML({ ...v, emo: e }, { i })).join('') +
      (duas.length ? `<div class="label">دعاءٌ يناسب حالك</div>` + duas.map((x, i) => dhikrHTML(x, i, e.hue)).join('') : '') +
      `<div class="label">تشعر بشيءٍ آخر؟</div><div class="others">` +
      D.emotions.filter(o => o.id !== id).map(o => `<a class="other" href="#/feel/${o.id}" style="--h:${o.hue}"><i>${o.glyph}\uFE0E</i>${o.name}</a>`).join('') +
      `</div>`;
    // re-trigger hero animations
    $$('.sheet__glyph, .sheet__title, .sheet__line').forEach(el => { el.style.animation = 'none'; el.offsetHeight; el.style.animation = ''; });
    panel.scrollTop = 0;
    sheet.classList.add('open'); sheet.setAttribute('aria-hidden', 'false');
    document.body.classList.add('lock');
    setTimeout(() => observe(panel), 300);
  }
  function closeSheet() {
    sheet.classList.remove('open'); sheet.setAttribute('aria-hidden', 'true');
    document.body.classList.remove('lock');
    stopAudio();
  }
  sheet.addEventListener('click', ev => {
    if (ev.target.closest('[data-close]')) { history.length > 1 && location.hash.startsWith('#/feel') ? history.back() : (location.hash = '#/'); }
  });
  // swipe down to close (from top of panel)
  let sy = null;
  panel.addEventListener('touchstart', e => { sy = panel.scrollTop <= 0 ? e.touches[0].clientY : null; }, { passive: true });
  panel.addEventListener('touchmove', e => {
    if (sy == null) return;
    const dy = e.touches[0].clientY - sy;
    if (dy > 0) { panel.style.transition = 'none'; panel.style.transform = `translateY(${dy * 0.6}px)`; }
  }, { passive: true });
  panel.addEventListener('touchend', e => {
    if (sy == null) return;
    const dy = e.changedTouches[0].clientY - sy; sy = null;
    panel.style.transition = ''; panel.style.transform = '';
    if (dy > 140) location.hash = '#/';
  });

  /* ---------- ADHKAR ---------- */
  let progress = store.get('prog:' + today(), {});
  let currentCat = 'morning';
  function catProgress(c) {
    const p = store.get('prog:' + today(), {});
    const total = c.items.length;
    const done = c.items.filter(x => (p[x.id] || 0) >= (x.n || 1)).length;
    return { total, done };
  }
  function renderTabs() {
    $('#adhkar-tabs').innerHTML = D.adhkar.map(c =>
      `<a class="chip ${c.id === currentCat ? 'is-active' : ''}" href="#/adhkar/${c.id}" style="--h:${c.hue}">${icon('i-' + c.icon)}${c.short}</a>`).join('');
    const tabs = $('#adhkar-tabs'), a = $('.is-active', tabs);
    if (a) {
      const tr = tabs.getBoundingClientRect(), r = a.getBoundingClientRect();
      tabs.scrollBy({ left: (r.left + r.width / 2) - (tr.left + tr.width / 2), behavior: 'smooth' });
    }
  }
  function renderCatHead() {
    const c = catById[currentCat];
    const { total, done } = catProgress(c);
    const C = 2 * Math.PI * 27;
    $('#cat-head').style.setProperty('--h', c.hue);
    $('#cat-head').innerHTML = `
      <div class="ring"><svg viewBox="0 0 64 64"><circle class="track" cx="32" cy="32" r="27"/>
        <circle class="bar" cx="32" cy="32" r="27" stroke-dasharray="${C}" stroke-dashoffset="${C * (1 - done / total)}"/></svg>
        <span>${ar(done)}/${ar(total)}</span></div>
      <div><h3>${c.name}</h3><p>${c.when}</p></div>
      <button class="icon-btn reset" id="btn-reset" aria-label="إعادة العدّ">${icon('i-reset')}</button>`;
  }
  function renderAdhkar(catId) {
    if (catId && catById[catId]) currentCat = catId;
    progress = store.get('prog:' + today(), {});
    const c = catById[currentCat];
    renderTabs(); renderCatHead();
    $('#dhikr-list').innerHTML = c.items.map((x, i) => dhikrHTML(x, i, c.hue, { counting: true })).join('');
    const head = $('#v-adhkar .sect-head');
    if (window.scrollY > head.offsetTop + head.offsetHeight) window.scrollTo({ top: head.offsetTop + head.offsetHeight - 20, behavior: 'smooth' });
  }

  function countTap(el, ev) {
    const id = el.dataset.id;
    const c = catById[currentCat];
    const x = c.items.find(i => i.id === id); if (!x) return;
    const n = x.n || 1;
    const cur = progress[id] || 0;
    if (cur >= n) return;
    progress[id] = cur + 1;
    store.set('prog:' + today(), progress);
    // ripple
    const r = el.getBoundingClientRect();
    const rp = document.createElement('span');
    rp.className = 'ripple';
    rp.style.left = ((ev.clientX ?? r.left + r.width / 2) - r.left) + 'px';
    rp.style.top = ((ev.clientY ?? r.top + r.height / 2) - r.top) + 'px';
    el.appendChild(rp); setTimeout(() => rp.remove(), 700);
    el.classList.add('tapped'); setTimeout(() => el.classList.remove('tapped'), 120);
    const left = n - progress[id];
    el.style.setProperty('--p', progress[id] / n);
    const b = $('.counter b', el);
    if (left > 0) {
      vibrate(8);
      b.textContent = ar(left); b.classList.remove('bump'); b.offsetWidth; b.classList.add('bump');
    } else {
      vibrate([12, 40, 18]);
      el.classList.add('done'); b.innerHTML = icon('i-check');
      renderCatHead();
      const { total, done } = catProgress(c);
      if (done === total) celebrate(c);
      else {
        // move to next unfinished
        const next = el.nextElementSibling && [...$$('.dhikr', $('#dhikr-list'))].find(d => !d.classList.contains('done') && d.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_PRECEDING);
        if (next) setTimeout(() => next.scrollIntoView({ behavior: 'smooth', block: 'center' }), 380);
      }
    }
  }

  $('#dhikr-list').addEventListener('click', ev => {
    const el = ev.target.closest('.dhikr'); if (!el) return;
    if (ev.target.closest('.act')) return;
    countTap(el, ev);
  });
  $('#dhikr-list').addEventListener('keydown', ev => {
    if ((ev.key === 'Enter' || ev.key === ' ') && ev.target.classList.contains('dhikr')) { ev.preventDefault(); countTap(ev.target, {}); }
  });
  $('#cat-head').addEventListener('click', ev => {
    if (!ev.target.closest('#btn-reset')) return;
    const c = catById[currentCat];
    c.items.forEach(x => delete progress[x.id]);
    store.set('prog:' + today(), progress);
    renderAdhkar(); toast('أُعيد العدّ من البداية');
  });

  function celebrate(c) {
    const box = $('#celebrate');
    box.innerHTML = `<div class="msg">تقبّل الله منك<small>أتممت ${c.name}</small></div>`;
    for (let i = 0; i < 18; i++) {
      const s = document.createElement('span');
      s.className = 'spark';
      const a = (i / 18) * Math.PI * 2, d = 120 + Math.random() * 90;
      s.style.setProperty('--x', Math.cos(a) * d + 'px');
      s.style.setProperty('--y', Math.sin(a) * d + 'px');
      s.style.animationDelay = Math.random() * 0.2 + 's';
      s.innerHTML = '<svg viewBox="0 0 48 48"><use href="#star8"/></svg>';
      box.appendChild(s);
    }
    setTimeout(() => { box.innerHTML = ''; }, 2700);
  }

  /* ---------- SAVED ---------- */
  let saved = store.get('saved', []);
  function isSaved(k) { return saved.includes(k); }
  function toggleSave(k) {
    saved = isSaved(k) ? saved.filter(s => s !== k) : [k, ...saved];
    store.set('saved', saved);
    return isSaved(k);
  }
  function renderSaved() {
    const list = $('#saved-list');
    if (!saved.length) {
      list.innerHTML = `<div class="empty">${icon('i-bookmark')}<h3>لا شيء هنا بعد</h3><p>اضغط على علامة الحفظ في أي آية أو ذكر ليظهر هنا.</p></div>`;
      return;
    }
    list.innerHTML = saved.map((k, i) => {
      const [t, id] = [k.slice(0, 1), k.slice(2)];
      if (t === 'v' && verseByRef[id]) return verseHTML(verseByRef[id], { i });
      if (t === 'd' && itemById[id]) return dhikrHTML(itemById[id], i, itemById[id].cat?.hue ?? 40);
      return '';
    }).join('');
    observe(list);
  }

  /* ---------- actions: copy / share / save / play ---------- */
  function textOf(card) {
    if (card.classList.contains('verse')) {
      const v = verseByRef[card.dataset.ref];
      const q = qv(v);
      return `﴿${q.text.join(' ')}﴾\n[سورة ${v.surah}: ${q.a.length > 1 ? q.a[0] + '-' + q.a[q.a.length - 1] : q.a[0]}${riwaya === 'warsh' ? ' · رواية ورش' : ''}]`;
    }
    const x = itemById[card.dataset.id];
    if (x.parts) return partsText(x) + (x.n > 1 ? `\n(${x.n} مرات)` : '') + (riwaya === 'warsh' ? '\n[الآيات برواية ورش]' : '');
    return x.quran ? `﴿${qv(x.quran).text.join(' ')}﴾\n[سورة ${x.quran.surah}]` : x.text + (x.n > 1 ? `\n(${x.n} مرات)` : '');
  }
  document.addEventListener('click', async ev => {
    const btn = ev.target.closest('.act'); if (!btn) return;
    ev.stopPropagation();
    const card = btn.closest('.verse, .dhikr');
    const act = btn.dataset.act;
    if (act === 'copy') {
      try { await navigator.clipboard.writeText(textOf(card) + '\n— سكينة'); toast('تم النسخ'); }
      catch { toast('تعذّر النسخ'); }
    } else if (act === 'share') {
      const text = textOf(card);
      if (navigator.share) { try { await navigator.share({ text: text + '\n— سكينة' }); } catch {} }
      else { try { await navigator.clipboard.writeText(text); toast('تم النسخ للمشاركة'); } catch {} }
    } else if (act === 'save') {
      const k = card.classList.contains('verse') ? 'v:' + card.dataset.ref : 'd:' + card.dataset.id;
      const on = toggleSave(k);
      $$(`.verse[data-ref="${card.dataset.ref}"] [data-act=save], .dhikr[data-id="${card.dataset.id}"] [data-act=save]`).forEach(b => {
        b.classList.toggle('on', on); b.innerHTML = icon(on ? 'i-bookmark-f' : 'i-bookmark');
      });
      vibrate(10);
      toast(on ? 'أُضيفت إلى محفوظاتي' : 'أُزيلت من محفوظاتي');
      if (route().view === 'saved' && !on) renderSaved();
    } else if (act === 'play') {
      playVerse(card, btn);
    }
  });

  /* ---------- audio: whole-surah files + verse timings (mp3quran.net) ---------- */
  const READERS = {
    hafs: { name: 'سعد الغامدي', label: 'حفص', url: 'https://cdn.mp3quran.net/audio/saad-ghamdi/r1/' },
    warsh: { name: 'العيون الكوشي', label: 'ورش', url: 'https://cdn.mp3quran.net/audio/laayoun-kouchi/r1/' },
  };
  const audio = new Audio();
  audio.preload = 'none';
  let segs = [], segEnd = 0, playingBtn = null, tick = null;
  const pad = (n, l = 3) => String(n).padStart(l, '0');
  function stopAudio() {
    audio.pause(); segs = []; clearInterval(tick); tick = null;
    if (playingBtn) { playingBtn.classList.remove('playing'); playingBtn.innerHTML = icon('i-play'); playingBtn = null; }
  }
  function seekTo(sec) {
    if (audio.readyState >= 1) audio.currentTime = sec;
    else audio.addEventListener('loadedmetadata', () => { audio.currentTime = sec; }, { once: true });
  }
  function nextSeg() {
    const sg = segs.shift();
    if (!sg) { stopAudio(); return; }
    segEnd = sg[1] - 120;
    seekTo(sg[0] / 1000);
  }
  function playVerse(card, btn) {
    if (playingBtn === btn) { stopAudio(); return; }
    stopAudio();
    const v = verseByRef[card.dataset.ref];
    const q = qv(v);
    if (!q.t || !q.t.length) return;
    // contiguous ayahs play as one segment
    segs = q.t.map(x => x.slice()).reduce((m, x) => {
      const last = m[m.length - 1];
      if (last && Math.abs(last[1] - x[0]) < 600) last[1] = x[1]; else m.push(x);
      return m;
    }, []);
    const R = READERS[riwaya];
    const src = R.url + pad(v.s) + '.mp3';
    playingBtn = btn; btn.classList.add('playing'); btn.innerHTML = icon('i-pause');
    toast('رواية ' + R.label + ' · ' + R.name);
    if (!audio.src.endsWith(src)) audio.src = src;
    nextSeg();
    audio.play().catch(() => { toast('تحتاج اتصالًا بالإنترنت للاستماع'); stopAudio(); });
    tick = setInterval(() => {
      if (!audio.paused && audio.currentTime * 1000 >= segEnd) nextSeg();
    }, 80);
  }
  audio.addEventListener('ended', () => stopAudio());
  audio.addEventListener('error', () => { if (playingBtn) { toast('تعذّر تشغيل التلاوة'); stopAudio(); } });

  /* ---------- riwaya toggle ---------- */
  const rbtn = $('#btn-riwaya');
  const paintRiwaya = () => {
    rbtn.textContent = READERS[riwaya].label;
    rbtn.setAttribute('aria-label', 'الرواية: ' + READERS[riwaya].label + '، اضغط للتبديل');
  };
  paintRiwaya();
  rbtn.addEventListener('click', () => {
    riwaya = riwaya === 'hafs' ? 'warsh' : 'hafs';
    store.set('riwaya', riwaya);
    stopAudio(); paintRiwaya();
    rbtn.classList.remove('flip'); void rbtn.offsetWidth; rbtn.classList.add('flip');
    vibrate(10);
    toast('رواية ' + READERS[riwaya].label + ' · القارئ ' + READERS[riwaya].name);
    // redraw every Quran passage on screen
    $$('.verse').forEach(el => {
      const v = verseByRef[el.dataset.ref]; if (!v) return;
      const tmp = document.createElement('div');
      tmp.innerHTML = verseHTML(v, { hue: el.style.getPropertyValue('--h'), i: 0 });
      const n = tmp.firstElementChild;
      n.style.animation = 'none';
      el.replaceWith(n);
      requestAnimationFrame(() => n.classList.add('in'));
    });
    $$('.dhikr').forEach(el => {
      const x = itemById[el.dataset.id];
      if (x && (x.quran || x.parts)) $('.dhikr__text', el).outerHTML = dhikrTextHTML(x);
    });
  });

  /* ---------- toast ---------- */
  let tt;
  function toast(msg) {
    const t = $('#toast'); t.textContent = msg; t.classList.add('show');
    clearTimeout(tt); tt = setTimeout(() => t.classList.remove('show'), 1800);
  }

  /* ---------- router ---------- */
  function route() {
    const p = location.hash.replace(/^#\/?/, '').split('/');
    if (p[0] === 'feel') return { view: 'home', emo: p[1] };
    if (p[0] === 'adhkar') return { view: 'adhkar', cat: p[1] };
    if (p[0] === 'saved') return { view: 'saved' };
    return { view: 'home' };
  }
  let lastView = null, homeDone = false;
  function go() {
    const r = route();
    const fromOther = r.view !== lastView;
    if (fromOther) {
      $$('.view').forEach(v => v.classList.toggle('is-active', v.dataset.view === r.view));
      const tabs = ['home', 'adhkar', 'saved'];
      $$('.dock__item').forEach(a => a.classList.toggle('is-active', a.dataset.tab === r.view));
      $('.dock').style.setProperty('--tab', tabs.indexOf(r.view));
      if (!r.emo) window.scrollTo({ top: 0 });
      lastView = r.view;
    }
    if (r.view === 'home' && (!homeDone || fromOther)) { renderHome(); homeDone = true; }
    if (r.view === 'adhkar') renderAdhkar(r.cat);
    if (r.view === 'saved') renderSaved();
    if (r.emo) openEmotion(r.emo); else if (sheet.classList.contains('open')) closeSheet();
  }
  window.addEventListener('hashchange', go);
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && sheet.classList.contains('open')) location.hash = '#/'; });

  // default adhkar category by time
  currentCat = hr >= 3 && hr < 12 ? 'morning' : hr >= 12 && hr < 20 ? 'evening' : 'sleep';
  go();

  /* ---------- PWA ---------- */
  if ('serviceWorker' in navigator && location.protocol.startsWith('http')) {
    window.addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
  }
})();
