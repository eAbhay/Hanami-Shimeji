const state = { packs: [], cap: 'all', sprites: null, roamer: null, loose: false, heroSlug: null };

const els = {
  packs: document.querySelector('#packs'),
  empty: document.querySelector('#empty'),
  error: document.querySelector('#error'),
  count: document.querySelector('#result-count'),
  search: document.querySelector('#search'),
  capability: document.querySelector('#capability'),
  sort: document.querySelector('#sort'),
  statPacks: document.querySelector('#stat-packs'),
  stage: document.querySelector('#stage-sky'),
  stageName: document.querySelector('#stage-name'),
  loose: document.querySelector('#loose-btn'),
  shuffle: document.querySelector('#shuffle-btn'),
};

const { escapeHtml, formatBytes, capabilityChips, packUrl, frameUrl, fetchCatalog } = window.HS;
const reduced = matchMedia('(prefers-reduced-motion: reduce)');

const packSearchText = (pack) => [
  pack.name, pack.description, pack.author?.name, pack.character?.name,
  pack.character?.source, pack.character?.rightsHolder, ...(pack.tags ?? []),
].join(' ').toLowerCase();

function visiblePacks() {
  const query = els.search.value.trim().toLowerCase();
  const capability = state.cap;
  const packs = state.packs.filter((pack) => {
    if (query && !packSearchText(pack).includes(query)) return false;
    if (capability === 'full') return pack.frames?.length === 46;
    if (capability !== 'all') return Boolean(pack.capabilities?.[capability]);
    return true;
  });

  return packs.sort((a, b) => {
    if (els.sort.value === 'name') return a.name.localeCompare(b.name);
    if (els.sort.value === 'author') return (a.author?.name ?? '').localeCompare(b.author?.name ?? '');
    return String(b.publishedAt).localeCompare(String(a.publishedAt));
  });
}

// A stable pastel hue per pack, so every card gets its own colour without any artwork.
const hueFor = (slug) => [...slug].reduce((h, c) => (h * 31 + c.charCodeAt(0)) % 360, 7);

function cardHtml(pack, index, { featured, isNew }) {
  const fallback = pack.preview?.animation || pack.preview?.image;
  return `
    <article class="pack-card reveal${featured ? ' featured' : ''}" data-slug="${escapeHtml(pack.slug)}" style="--i:${Math.min(index, 8)}">
      <span class="pack-inner" aria-hidden="true"></span>
      <div class="pack-preview" style="--h:${hueFor(pack.slug)}">
        <div class="badges">
          ${isNew ? '<span class="badge new">✨ New</span>' : ''}
          ${pack.frames?.length ? `<span class="badge">${pack.frames.length} frames</span>` : ''}
          <span class="badge src">${escapeHtml(pack.character?.source || 'Original')}</span>
        </div>
        <img class="sprite-fallback" src="${escapeHtml(fallback)}" alt="" loading="lazy" hidden>
        <canvas class="sprite" width="256" height="256" role="img" aria-label="${escapeHtml(pack.name)} preview"></canvas>
      </div>
      <div class="pack-body">
        <div class="pack-meta">
          <span>by ${escapeHtml(pack.author?.name)}</span>
          <span>v${escapeHtml(pack.version)}</span>
        </div>
        <h3><a class="pack-link" href="${escapeHtml(packUrl(pack.slug))}">${escapeHtml(pack.name)}</a></h3>
        <p>${escapeHtml(pack.description)}</p>
        <div class="chips">
          ${capabilityChips(pack).map((chip) => `<span class="chip">${escapeHtml(chip)}</span>`).join('')}
          ${(pack.tags ?? []).slice(0, featured ? 5 : 2).map((tag) => `<span class="chip neutral">${escapeHtml(tag)}</span>`).join('')}
        </div>
        <div class="pack-actions">
          <a class="button primary" href="${escapeHtml(pack.download?.url)}" download>⬇ Download · ${formatBytes(pack.download?.sizeBytes)}</a>
        </div>
      </div>
    </article>`;
}

/* ------------------------------------------------------------------ reveal on scroll */
const revealer = 'IntersectionObserver' in window
  ? new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (entry.isIntersecting) { entry.target.classList.add('in'); revealer.unobserve(entry.target); }
    }
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' })
  : null;
const watchReveals = (scope = document) => {
  scope.querySelectorAll('.reveal:not(.in)').forEach((node) => (revealer ? revealer.observe(node) : node.classList.add('in')));
};

/* ------------------------------------------------------------------ 3D tilt + cursor glow */
function enableTilt(card) {
  if (!matchMedia('(hover: hover)').matches || reduced.matches) return;
  card.addEventListener('pointermove', (event) => {
    if (event.pointerType !== 'mouse') return;
    const r = card.getBoundingClientRect();
    const x = (event.clientX - r.left) / r.width;
    const y = (event.clientY - r.top) / r.height;
    card.style.setProperty('--ry', `${((x - 0.5) * 9).toFixed(2)}deg`);
    card.style.setProperty('--rx', `${((0.5 - y) * 9).toFixed(2)}deg`);
    card.style.setProperty('--mx', `${(x * r.width).toFixed(0)}px`);
    card.style.setProperty('--my', `${(y * r.height).toFixed(0)}px`);
  });
  card.addEventListener('pointerleave', () => { card.style.setProperty('--rx', '0deg'); card.style.setProperty('--ry', '0deg'); });
}

function render() {
  const packs = visiblePacks();
  els.statPacks.textContent = String(state.packs.length);
  els.count.textContent = state.packs.length === 0
    ? 'The catalogue is ready for its first reviewed pack.'
    : `${packs.length} of ${state.packs.length} pack${state.packs.length === 1 ? '' : 's'}`;
  els.empty.hidden = packs.length !== 0;

  const newest = new Set([...state.packs].sort((a, b) => String(b.publishedAt).localeCompare(String(a.publishedAt))).slice(0, 3).map((p) => p.slug));
  const unfiltered = state.cap === 'all' && !els.search.value.trim();
  state.sprites?.destroy();
  els.packs.innerHTML = packs.map((pack, i) => cardHtml(pack, i, { featured: unfiltered && packs.length >= 3 && i === 0, isNew: newest.has(pack.slug) })).join('');
  const cards = [...els.packs.querySelectorAll('.pack-card')];
  cards.forEach(enableTilt);
  state.sprites = window.HS.cardSprites(cards);
  watchReveals(els.packs);
}

/* ------------------------------------------------------------------ hero: kinetic word, counter, mascot */
function kineticWord() {
  const holder = document.querySelector('.kinetic');
  if (!holder || reduced.matches) return;
  const words = ['companions', 'sidekicks', 'mascots', 'friends', 'troublemakers'];
  let i = 0;
  setInterval(() => {
    const old = holder.querySelector('.word');
    old.classList.add('out');
    setTimeout(() => {
      i = (i + 1) % words.length;
      const next = document.createElement('span');
      next.className = 'word grad-text enter';
      next.textContent = words[i];
      holder.replaceChildren(next);
    }, 300);
  }, 2600);
}

function countUp(node, to) {
  if (reduced.matches || to < 2) { node.textContent = String(to); return; }
  const t0 = performance.now();
  const tick = (now) => {
    const k = Math.min(1, (now - t0) / 900);
    node.textContent = String(Math.round(to * (1 - (1 - k) ** 3)));
    if (k < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

function pickHeroPack(avoid) {
  const pool = state.packs.filter((p) => p.slug !== avoid);
  return pool[Math.floor(Math.random() * pool.length)];
}

function mountMascot(pack) {
  if (!pack || !els.stage) return;
  state.roamer?.destroy();
  state.heroSlug = pack.slug;
  els.stageName.textContent = pack.name;
  state.roamer = window.HS.roamer({ slug: pack.slug, size: window.innerWidth < 620 ? 104 : 128, bounds: state.loose ? null : els.stage });
}

function setupHero() {
  els.shuffle?.addEventListener('click', () => mountMascot(pickHeroPack(state.heroSlug)));
  els.loose?.addEventListener('click', () => {
    state.loose = !state.loose;
    els.loose.setAttribute('aria-pressed', String(state.loose));
    els.loose.textContent = state.loose ? '🏠 Put the mascot back' : '🐾 Let the mascot loose';
    state.roamer?.setBounds(state.loose ? null : els.stage);
  });
}

async function loadCatalogue() {
  // Old shared links looked like index.html#pack=<slug>; send them to the pack's own page.
  const legacy = new URLSearchParams(location.hash.slice(1)).get('pack');
  if (legacy) { location.replace(packUrl(legacy)); return; }
  try {
    state.packs = await fetchCatalog();
    render();
    countUp(els.statPacks, state.packs.length);
    mountMascot(pickHeroPack());
  } catch (error) {
    console.error(error);
    els.error.hidden = false;
    els.empty.hidden = true;
    els.count.textContent = '';
  }
}

els.capability.addEventListener('click', (event) => {
  const chip = event.target.closest('[data-cap]');
  if (!chip) return;
  state.cap = chip.dataset.cap;
  els.capability.querySelectorAll('[data-cap]').forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
  render();
});
for (const element of [els.search, els.sort]) {
  element.addEventListener('input', render);
  element.addEventListener('change', render);
}
setupHero();
kineticWord();
watchReveals();
loadCatalogue();
