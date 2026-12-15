'use strict';

const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const viewer = $('#viewer');
const query = $('input[type=search]');
const normalize = (value) =>
  value
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\s·\p{M}’'《》-]/gu, '');
const icon = (id) => '<svg aria-hidden="true"><use href="#' + id + '"/></svg>';
const storageKey = 'filmDNA.saved.v1';
const first = [
  'T025',
  'T002',
  'T010',
  'T068',
  'T049',
  'T046',
  '19',
  'T077',
  'T003',
  '11',
  'T022',
  'T088',
  'T016',
  'T034',
  'T001',
  'T070',
  'T017',
  'T028',
  'T055',
  'T004',
];
const featured = ['T001', 'T002', 'T003', 'T004'];
const tones = {
  黑白: 'T019 T057 T070 T080 08 13 14',
  冷暖对照:
    'T001 T009 T010 T020 T022 T024 T025 T027 T028 T029 T031 T034 T038 T039 T040 T045 T049 T055 T061 T062 T064 T066 T067 T071 T072 T074 T077 T079 T085 T090 T094 04 05 06 09 17 20',
  冷色: 'T002 T003 T005 T007 T008 T012 T013 T015 T016 T030 T032 T035 T041 T042 T043 T044 T046 T047 T050 T051 T052 T058 T060 T063 T065 T068 T073 T075 T078 T082 T084 T086 T095 T096 T098 T099 01 11 12 15 19',
};
const toneFor = (id) => Object.keys(tones).find((t) => tones[t].split(' ').includes(id)) || '暖色';
let saved = new Set();
try {
  saved = new Set(JSON.parse(localStorage.getItem(storageKey) || '[]'));
} catch {}
const { cards, thumbs } = JSON.parse($('#library').textContent);
thumbs.T001 = $('#cover').src;
let results = [],
  tab = 'all',
  onlySaved = false,
  slide = 0;
let current,
  sequence = [],
  english = false,
  toastTimer;
const byId = (id) => cards.find((c) => c.id === id);
const feature = () => byId(featured[slide]);
const asset = (folder, c) => 'images/' + folder + '/' + c.id + '.webp' + (c.width >= 1536 && !featured.includes(c.id) ? '?v=hd' : '');
const original = (c) => asset('originals', c);
const preview = (c) => asset(c.id.startsWith('T') ? 'top100' : 'stills', c);
const large = (c) => featured.includes(c.id) ? asset('featured', c) : c.width >= 1536 ? asset('hd', c) : original(c);

function notify(message) {
  const el = $('#toast');
  (viewer.open ? viewer : document.body).append(el);
  el.textContent = message;
  el.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    el.hidden = true;
  }, 2000);
}
async function copy(text) {
  try {
    await navigator.clipboard.writeText(text);
    notify('已复制');
  } catch {
    window.prompt('请复制以下内容', text);
  }
}
function mark(button, id) {
  const active = saved.has(id);
  button.setAttribute('aria-pressed', active);
  button.setAttribute('aria-label', (active ? '取消收藏' : '收藏') + ' ' + byId(id).film);
  button.dataset.id = id;
}
function updateFavorites() {
  $('#saveCount').textContent = saved.size ? ' ' + saved.size : '';
  $$('.fav[data-id]').forEach((el) => mark(el, el.dataset.id));
}
function toggleFavorite(id) {
  if (saved.has(id)) saved.delete(id);
  else saved.add(id);
  try {
    localStorage.setItem(storageKey, JSON.stringify([...saved]));
  } catch {
    notify('浏览器存储不可用，收藏只在本次浏览有效');
  }
  if (onlySaved) render();
  updateFavorites();
}
// Give the cover a head start, but don't block upgrades if it fails.
let releaseTiles;
const coverReady = new Promise((resolve) => {
  releaseTiles = resolve;
  setTimeout(resolve, 1800);
});

// Keep the current pixels on screen until the sharper image has loaded.
function upgrade(img, url, priority, done) {
  const next = new Image();
  next.fetchPriority = priority;
  next.onload = () => {
    if (!img.isConnected) return;
    if (done) done(next);
    else img.src = url;
  };
  next.src = url;
}
function showHero(index) {
  slide = (index + featured.length) % featured.length;
  const c = feature();
  const cover = $('#cover');
  const apply = (src) => {
    if (feature() !== c) return;
    cover.dataset.id = c.id;
    cover.alt = c.director + '《' + c.film + '》风格样片';
    cover.src = src;
  };
  if (thumbs[c.id]) apply(thumbs[c.id]);
  else {
    const small = 'images/top100/thumbs/' + c.id + '.webp';
    upgrade(cover, small, 'high', (next) => {
      if (cover.dataset.id !== c.id) apply(next.src);
    });
  }
  upgrade(cover, 'images/featured/' + c.id + '.webp', 'high', (next) => {
    apply(next.src);
    releaseTiles();
  });
  $('#featureTitle').textContent = c.film;
  $('#featureTitle').classList.toggle('long', c.film.length > 7);
  $('#featureFilm').textContent = c.film_en;
  $('#featureDirector').textContent = c.director;
  $('#featureID').textContent = c.id;
  $('#slideNum').textContent = String(slide + 1).padStart(2, '0');
  $('.meter i').style.width = ((slide + 1) / featured.length) * 100 + '%';
  mark($('#keep'), c.id);
}
function loadTile(img) {
  const c = byId(img.dataset.id);
  function sharpen() {
    if (navigator.connection?.saveData) return;
    coverReady.then(() => {
      if (!img.isConnected || img.clientWidth * devicePixelRatio <= img.naturalWidth) return;
      const box = img.getBoundingClientRect();
      if (box.bottom >= 0 && box.top < innerHeight) upgrade(img, preview(c), 'low');
    });
  }
  if (thumbs[c.id]) return sharpen();
  img.onload = () => {
    img.onload = null;
    sharpen();
  };
  img.onerror = () => {
    img.onerror = img.onload = null;
    img.src = preview(c);
  };
  img.src = asset(c.id.startsWith('T') ? 'top100/thumbs' : 'thumbs', c);
}
const nearby = 'IntersectionObserver' in window
  ? new IntersectionObserver((entries, observer) => {
      for (const { target, isIntersecting } of entries) {
        if (!isIntersecting || !target.isConnected) continue;
        observer.unobserve(target);
        loadTile(target);
      }
    }, { rootMargin: '60px 0px' })
  : null;

function tile(c) {
  const article = document.createElement('article');
  article.className = 'card';
  article.innerHTML =
    '<button class="shot"><span class="art"><img alt="" width="600" height="400"></span><strong></strong><span class="meta"><span></span></span></button><button class="fav">' +
    icon('heart') +
    '</button>';
  const img = article.querySelector('img');
  img.decoding = 'async';
  img.dataset.id = c.id;
  if (thumbs[c.id]) img.src = thumbs[c.id];
  if (nearby) nearby.observe(img);
  else loadTile(img);
  article.querySelector('strong').textContent = c.film;
  article.querySelector('.meta span').textContent = c.id;
  article.querySelector('.meta').append(c.director);
  const favorite = article.querySelector('.fav');
  mark(favorite, c.id);
  favorite.onclick = () => toggleFavorite(c.id);
  article.querySelector('.shot').onclick = () => openShot(c, results);
  return article;
}
function render() {
  const key = normalize(query.value);
  const tone = $('#tone').value;
  const order = $('#sort').value;
  const searching = key || tone;
  const top = tab === 'top';
  const all = tab === 'all';
  results = cards.filter((c) => {
    if (onlySaved && !saved.has(c.id)) return false;
    if (!all && c.id.startsWith('T') !== top) return false;
    if (tone && toneFor(c.id) !== tone) return false;
    if (!key) return true;
    if (/^t?\d+$/.test(key)) {
      if (key.startsWith('t') && !c.id.startsWith('T')) return false;
      return Number(key.replace('t', '')) === Number(c.id.replace('T', ''));
    }
    return [c.director, c.director_en, c.film, c.film_en, c.id, c.frame_zh, c.zh].some((s) =>
      normalize(s).includes(key),
    );
  });
  if (order === 'desc') results.reverse();
  if (order === 'mix' && all && !searching && !onlySaved) {
    const weight = (c) => (first.includes(c.id) ? first.indexOf(c.id) : first.length);
    results.sort((a, b) => weight(a) - weight(b));
  }
  nearby?.disconnect();
  $('#grid').replaceChildren(...results.map(tile));
  $('#feature').hidden = onlySaved;
  $('#saved').setAttribute('aria-pressed', onlySaved);
  $('#all').setAttribute('aria-pressed', !onlySaved);
  $$('.tabs button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.tab === tab));
  $('#filterBtn').classList.toggle('on', !!tone || order !== 'mix');
  const mix = $('#sort').querySelector('option[value="mix"]');
  mix.textContent = all && !searching && !onlySaved ? '编辑精选' : '默认排序';
  $('.feedback').hidden = !searching && !onlySaved;
  $('#clear').hidden = !searching && tab === 'all';
  $('#total').textContent = (onlySaved ? '本机收藏 · ' : '') + results.length + ' 个镜头';
  $('#empty').hidden = results.length !== 0;
  $('#empty').textContent =
    onlySaved && !saved.size
      ? '还没有收藏。回到镜头库，点击样片旁的爱心。'
      : '没有找到对应镜头，试试其他关键词或清除筛选。';
}
function reset() {
  query.value = '';
  $('#tone').value = '';
  $('#sort').value = 'mix';
  tab = 'all';
  render();
}
function panel(open) {
  $('#filterBox').hidden = !open;
  $('#filterBtn').setAttribute('aria-expanded', open);
}

// Use median-cut on a small sample. The original displayed image is untouched.
function palette(image) {
  const canvas = document.createElement('canvas');
  canvas.width = 90;
  canvas.height = 60;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(image, 0, 0, canvas.width, canvas.height);
  const pixels = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
  const groups = [[]];
  for (let i = 0; i < pixels.length; i += 4) groups[0].push([pixels[i], pixels[i + 1], pixels[i + 2]]);
  while (groups.length < 6) {
    let max = -1,
      axis,
      part;
    groups.forEach((group, j) => {
      for (let i = 0; i < 3; i++) {
        const values = group.map((p) => p[i]);
        const score = (Math.max(...values) - Math.min(...values)) * Math.sqrt(values.length);
        if (score > max) {
          axis = i;
          part = j;
          max = score;
        }
      }
    });
    const group = groups[part].sort((a, b) => a[axis] - b[axis]);
    groups.push(group.splice(Math.floor(group.length / 2)));
  }
  const luminance = (rgb) => rgb[0] * 0.21 + rgb[1] * 0.72 + rgb[2] * 0.07;
  return groups
    .map((g) => [0, 1, 2].map((i) => Math.round(g.reduce((sum, p) => sum + p[i], 0) / g.length)))
    .sort((a, b) => luminance(a) - luminance(b))
    .map(
      (rgb) =>
        '#' +
        rgb
          .map((v) => v.toString(16).padStart(2, '0'))
          .join('')
          .toUpperCase(),
    );
}
function showText() {
  const lang = english ? 'en' : 'zh';
  $('#language').textContent = english ? '切换中文' : 'English';
  $('#framing').textContent = current['frame_' + lang];
  $('#light').textContent = current[lang];
  $('#motion').textContent = current['motion_' + lang];
  $$('.notes dt').forEach(
    (dt, i) => (dt.textContent = (english ? ['Frame', 'Light', 'Motion'] : ['构图', '光色', '运镜'])[i]),
  );
}
// Retain one lookahead image. Promote the same element on navigation, even
// if its request is still running, and discard stale requests on close or skip.
let lookahead, loading;
function cancelImage(image) {
  if (!image) return;
  image.onload = image.onerror = null;
  if (!image.complete) image.removeAttribute('src');
}
function stopLoading() {
  cancelImage(lookahead);
  cancelImage(loading);
  lookahead = loading = null;
}
function adjacent(offset) {
  return sequence[(sequence.indexOf(current) + offset + sequence.length) % sequence.length];
}
function preloadNext() {
  if (!viewer.open || sequence.length < 2 || navigator.connection?.saveData) return;
  const image = new Image();
  image.fetchPriority = 'low';
  image.decoding = 'async';
  image.onerror = () => {
    if (lookahead === image) lookahead = null;
  };
  lookahead = image;
  image.src = large(adjacent(1));
}
function display(c) {
  current = c;
  $('#title').textContent = c.film;
  $('#byline').textContent = c.director + '　·　' + c.film_en;
  $('#code').textContent = c.id;
  $('#position').textContent = sequence.indexOf(c) + 1 + ' / ' + sequence.length;
  $('#before').disabled = $('#after').disabled = sequence.length < 2;
  $('#downloadBtn').href = $('#original').href = original(c);
  $('#downloadBtn').download = 'FilmDNA-' + c.id + '-' + c.film + '.webp';
  $('#resolution').textContent = c.width + ' × ' + c.height + ' · 高清加载中';
  $('#swatches').replaceChildren();
  const src = large(c);
  const image = lookahead?.getAttribute('src') === src ? lookahead : new Image();
  if (image === lookahead) lookahead = null;
  stopLoading();
  loading = image;
  const alt = c.director + '《' + c.film + '》风格样片';
  image.id = 'image';
  image.alt = alt;
  image.fetchPriority = 'high';
  image.onload = () => {
    if (loading !== image || !viewer.open) return;
    loading = null;
    image.onload = image.onerror = null;
    $('#photo').replaceChildren(image);
    $('#resolution').textContent = image.naturalWidth + ' × ' + image.naturalHeight + ' · 高清';
    preloadNext();
    $('#swatches').replaceChildren(
      ...palette(image).map((color) => {
        const button = document.createElement('button');
        button.style.backgroundColor = color;
        button.title = '复制 ' + color;
        button.setAttribute('aria-label', button.title);
        button.onclick = () => copy(color);
        return button;
      }),
    );
  };
  image.onerror = () => {
    if (loading !== image) return;
    loading = null;
    $('#resolution').textContent = '高清图加载失败，当前为预览';
    $('#image').src = preview(c);
  };
  if (image.complete && image.naturalWidth) {
    image.onload();
  } else {
    const draft = new Image();
    draft.id = 'image';
    draft.alt = alt;
    const tileImage = $('#grid img[data-id="' + c.id + '"]');
    draft.src = (tileImage?.naturalWidth && tileImage.src) || thumbs[c.id] || preview(c);
    $('#photo').replaceChildren(draft);
    if (!image.hasAttribute('src')) image.src = src;
  }
  mark($('#like'), c.id);
  showText();
  viewer.scrollTop = 0;
  history.replaceState(null, '', '#' + c.id);
}
function openShot(c, order) {
  sequence = order.slice();
  $('#toast').hidden = true;
  if (!viewer.open) viewer.showModal();
  display(c);
}
function next(offset) {
  if (sequence.length > 1) display(adjacent(offset));
}
function init() {
  saved = new Set([...saved].filter((id) => byId(id)));
  showHero(0);
  render();
  updateFavorites();
  $('#forward').onclick = () => showHero(slide + 1);
  $('#back').onclick = () => showHero(slide - 1);
  $('#look').onclick = () => openShot(feature(), featured.map(byId));
  $('#cover').onclick = $('#look').onclick;
  $('#keep').onclick = () => toggleFavorite(feature().id);
  $('#like').onclick = () => toggleFavorite(current.id);
  $('#all').onclick = () => {
    onlySaved = false;
    reset();
  };
  $('#saved').onclick = () => {
    onlySaved = true;
    reset();
  };
  $('#how').onclick = () => $('#guide').showModal();
  $('#clear').onclick = reset;
  $('#resetFilter').onclick = () => {
    $('#tone').value = '';
    $('#sort').value = 'mix';
    render();
    panel(false);
  };
  $$('.tabs button').forEach(
    (b) =>
      (b.onclick = () => {
        tab = b.dataset.tab;
        render();
      }),
  );
  query.oninput = render;
  $('#filterBtn').onclick = () => panel($('#filterBox').hidden);
  $('#tone').onchange = $('#sort').onchange = () => {
    render();
    panel(false);
  };
  document.addEventListener('click', (event) => {
    if (!event.target.closest('.filters')) panel(false);
  });
  $('#before').onclick = () => next(-1);
  $('#after').onclick = () => next(1);
  $('#language').onclick = () => {
    english = !english;
    showText();
  };
  $('#copyBtn').onclick = () => {
    const p = english
      ? ['She sits alone by a restaurant window, looking out.', current.frame_en, current.en]
      : ['她独自坐在餐馆窗边，望向窗外。', current.frame_zh, current.zh];
    copy(p.join(english ? ' ' : ''));
  };
  $$('dialog').forEach((d) => {
    d.querySelector('.exit').onclick = () => d.close();
    d.addEventListener('click', (e) => {
      if (e.target !== d) return;
      const r = d.getBoundingClientRect();
      if (e.clientY < r.top || e.clientY > r.bottom || e.clientX < r.left || e.clientX > r.right) d.close();
    });
  });
  function clearShotLink() {
    $('#toast').hidden = true;
    if (byId(location.hash.slice(1))) history.replaceState(null, '', location.pathname + location.search);
  }
  viewer.oncancel = clearShotLink;
  viewer.onclose = () => {
    if (!viewer.open) {
      stopLoading();
      clearShotLink();
    }
  };
  document.addEventListener('keydown', (e) => {
    if (viewer.open) {
      if (e.key === 'ArrowRight') next(1);
      if (e.key === 'ArrowLeft') next(-1);
    } else if (!$('#guide').open) {
      if (e.key === 'Escape') panel(false);
      if (e.key === '/' && !e.metaKey && !e.ctrlKey && e.target !== query) {
        e.preventDefault();
        query.focus();
      }
    }
  });
  function fromHash() {
    const c = byId(location.hash.slice(1).toUpperCase());
    if (c) openShot(c, cards);
  }
  window.addEventListener('hashchange', fromHash);
  fromHash();
}
init();
