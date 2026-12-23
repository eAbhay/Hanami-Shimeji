const { escapeHtml, formatBytes, capabilityChips, packUrl, frameUrl, fetchCatalog } = window.HS;
const { TICK_MS, groups, all: allActions, actionsUsingFrame } = window.HS.actions;

const root = document.querySelector('#pack');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

const notFound = (message) => {
  document.title = 'Pack not found — Hanami Shimeji';
  root.innerHTML = `
    <div class="empty">
      <div class="empty-mark" aria-hidden="true">🌸</div>
      <h2>${escapeHtml(message)}</h2>
      <p><a class="button primary" href="index.html#catalogue">Back to the catalogue</a></p>
    </div>`;
};

/* ------------------------------------------------------------------ action player */

function setupPlayer(pack) {
  const have = new Set((pack.frames ?? []).map(Number));
  const maxFrame = Math.max(46, ...have);
  const size = pack.frameSize?.width ?? 256;

  const stage = root.querySelector('.stage-box');
  const gif = root.querySelector('.stage-gif');
  const canvas = root.querySelector('.stage-canvas');
  const world = root.querySelector('.stage-world');
  const caption = root.querySelector('.action-caption');
  const slider = root.querySelector('#frame-slider');
  const sliderLabel = root.querySelector('#frame-label');
  const playButton = root.querySelector('#play-toggle');
  const faceRight = root.querySelector('#face-right');
  const buttons = [...root.querySelectorAll('[data-action]')];

  canvas.width = size;
  canvas.height = pack.frameSize?.height ?? size;
  const ctx = canvas.getContext('2d');

  // Every frame is a small PNG; load them all quietly so switching actions is instant.
  const images = new Map();
  const imageFor = (n) => {
    if (!images.has(n)) {
      const img = new Image();
      img.decoding = 'async';
      img.src = frameUrl(pack.slug, n);
      images.set(n, img);
    }
    return images.get(n);
  };
  const preload = () => { for (let n = 1; n <= maxFrame; n += 1) if (have.has(n)) imageFor(n); };
  if ('requestIdleCallback' in window) requestIdleCallback(preload, { timeout: 2500 }); else setTimeout(preload, 800);

  const state = { action: null, paused: false, elapsed: 0, last: 0, raf: 0, shown: 0, sx: 0, sy: 0 };

  const draw = (n) => {
    const img = imageFor(n);
    const paint = () => { ctx.clearRect(0, 0, canvas.width, canvas.height); ctx.drawImage(img, 0, 0, canvas.width, canvas.height); };
    state.shown = n;
    if (img.complete && img.naturalWidth) paint();
    else img.addEventListener('load', () => { if (state.shown === n) paint(); }, { once: true });
  };

  const showCanvas = () => { gif.hidden = true; canvas.hidden = false; stage.dataset.mode = 'canvas'; };
  const showGif = () => { gif.hidden = false; canvas.hidden = true; stage.dataset.mode = 'gif'; };

  // Frames drawn facing right (pull-up) are flipped when the pet faces left, so the toggle inverts for them.
  const applyFacing = () => stage.classList.toggle('face-right', faceRight.checked !== Boolean(state.action?.mirror));

  const setActive = (id) => buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.action === id)));

  const stepAt = (action, ms) => {
    let t = ms % (action.totalTicks * TICK_MS);
    for (const step of action.steps) {
      const len = step.ticks * TICK_MS;
      if (t < len) return step;
      t -= len;
    }
    return action.steps[0];
  };

  // The frames in the order they play (a walk is 1 · 2 · 1 · 3), long cycles shortened to the frames they use.
  const frameLabel = (action) => {
    const order = action.steps.map((s) => s.frame).filter((f, i, a) => i === 0 || f !== a[i - 1]);
    return (order.length <= 8 ? order : action.frames).join(' · ');
  };
  const seconds = (action) => action.describeSeconds ?? (action.totalTicks * TICK_MS / 1000);

  function describe(action) {
    const played = action.playTicks * TICK_MS / 1000;
    const loop = action.extra
      ? `${action.animated ? `${seconds(action).toFixed(1)} s round, ` : 'one pose, '}Hanami plays it for ${played.toFixed(1)} s`
      : action.animated
        ? `loops every ${seconds(action).toFixed(1)} s`
        : action.totalTicks >= 100 ? 'one pose, held until the pet does something else' : `one pose, Hanami holds it for ${seconds(action).toFixed(1)} s`;
    const note = action.note ? ` · ${escapeHtml(action.note)}` : '';
    caption.innerHTML = `<strong>${escapeHtml(action.label)}</strong> · frame${action.frames.length > 1 ? 's' : ''} ${frameLabel(action)} · ${loop}${note}`;
  }

  function loop(now) {
    state.raf = 0;
    const action = state.action;
    if (!action || state.paused) return;
    const dt = state.last ? Math.min(100, now - state.last) : 0;
    state.last = now;
    state.elapsed += dt;
    const step = stepAt(action, state.elapsed);
    if (step.frame !== state.shown) draw(step.frame);
    if (action.moving) {
      // Scenery drifts the opposite way to the pet's movement, so you see it walk or climb.
      const k = (canvas.clientWidth / size) * 0.9;
      const dir = faceRight.checked ? -1 : 1;
      state.sx += dir * -step.vx * k * (dt / TICK_MS);
      state.sy += -step.vy * k * (dt / TICK_MS);
      world.style.backgroundPosition = `${state.sx}px ${state.sy}px`;
    }
    if (action.animated || action.moving) state.raf = requestAnimationFrame(loop);
  }

  function kick() {
    cancelAnimationFrame(state.raf);
    state.last = 0;
    if (state.action && !state.paused) state.raf = requestAnimationFrame(loop);
  }

  function play(id) {
    const action = allActions.find((a) => a.id === id);
    if (!action) return;
    state.action = action;
    state.elapsed = 0;
    state.paused = reducedMotion.matches;
    stage.classList.toggle('moving', action.moving);
    applyFacing();
    setActive(id);
    showCanvas();
    draw(action.steps[0].frame);
    describe(action);
    slider.value = String(action.steps[0].frame);
    sliderLabel.textContent = `Frame ${action.steps[0].frame}`;
    syncPlayButton();
    kick();
  }

  function backToPreview() {
    cancelAnimationFrame(state.raf);
    state.action = null;
    stage.classList.remove('moving');
    applyFacing();
    setActive('preview');
    showGif();
    caption.innerHTML = '<strong>Preview</strong> · the pack\'s default animation: walk cycle, sit, idle and wave';
    syncPlayButton();
  }

  function syncPlayButton() {
    playButton.disabled = !state.action;
    playButton.textContent = state.paused ? '▶ Play' : '⏸ Pause';
    playButton.setAttribute('aria-pressed', String(state.paused));
  }

  root.querySelector('.actions').addEventListener('click', (event) => {
    const button = event.target.closest('[data-action]');
    if (!button) return;
    if (button.dataset.action === 'preview') backToPreview(); else play(button.dataset.action);
  });

  playButton.addEventListener('click', () => {
    if (!state.action) return;
    state.paused = !state.paused;
    syncPlayButton();
    kick();
  });

  faceRight.addEventListener('change', applyFacing);

  slider.addEventListener('input', () => {
    const n = Number(slider.value);
    cancelAnimationFrame(state.raf);
    state.action = null;
    stage.classList.remove('moving');
    applyFacing();
    setActive(null);
    showCanvas();
    draw(n);
    sliderLabel.textContent = `Frame ${n}`;
    const used = actionsUsingFrame(n);
    caption.innerHTML = `<strong>Frame ${n}</strong> · ${used.length ? `used by ${escapeHtml(used.join(', '))}` : 'an extra classic frame that Hanami does not use in an action yet'}`;
    syncPlayButton();
  });

  reducedMotion.addEventListener?.('change', () => { if (reducedMotion.matches) { state.paused = true; syncPlayButton(); cancelAnimationFrame(state.raf); } });
  syncPlayButton();
}

/* ------------------------------------------------------------------ page */

function actionsHtml(pack) {
  const have = new Set((pack.frames ?? []).map(Number));
  const maxFrame = Math.max(46, ...have);
  const group = (g) => `
    <div class="action-group">
      <h3>${escapeHtml(g.label)}</h3>
      <div class="action-buttons">
        ${g.actions.map((a) => {
          const ok = a.frames.every((n) => have.has(n));
          return `<button type="button" class="action-btn" data-action="${a.id}" aria-pressed="false"${ok ? '' : ' disabled title="This pack does not include the frames for this action"'}>${escapeHtml(a.label)}</button>`;
        }).join('')}
      </div>
    </div>`;
  return `
    <section class="actions" aria-label="Actions this pet can perform">
      <div class="actions-head">
        <div>
          <h2>What it can do</h2>
          <p class="action-caption" aria-live="polite"></p>
        </div>
        <div class="actions-tools">
          <button type="button" class="action-btn" data-action="preview" aria-pressed="true">Preview</button>
          <button type="button" class="action-btn" id="play-toggle" aria-pressed="false">⏸ Pause</button>
          <label class="face-toggle"><input type="checkbox" id="face-right"> Face right</label>
        </div>
      </div>
      <div class="action-groups">
        ${groups.map(group).join('')}
      </div>
      <div class="frame-browser">
        <label for="frame-slider"><span>Step through all frames</span> <output id="frame-label">Frame 1</output></label>
        <input id="frame-slider" type="range" min="1" max="${maxFrame}" step="1" value="1">
      </div>
      <div class="download-row">
        <a class="button primary" href="${escapeHtml(pack.download?.url)}" download>Download pack · ${formatBytes(pack.download?.sizeBytes)}</a>
        <span>Hanami-ready ZIP, checked before it is listed</span>
      </div>
    </section>`;
}

function renderPack(pack, others) {
  const image = pack.preview?.animation || pack.preview?.image;
  document.title = `${pack.name} — Hanami Shimeji`;
  document.querySelector('meta[name="description"]')?.setAttribute('content', pack.description ?? '');

  const tags = (pack.tags ?? []).map((tag) => `<span class="chip neutral">${escapeHtml(tag)}</span>`).join('');
  const more = others.map((item) => `
    <a class="mini-card" href="${escapeHtml(packUrl(item.slug))}">
      <img src="${escapeHtml(item.preview?.animation || item.preview?.image)}" alt="" loading="lazy">
      <span>${escapeHtml(item.name)}</span>
    </a>`).join('');

  root.innerHTML = `
    <p class="crumbs"><a href="index.html#catalogue">← All packs</a></p>
    <article class="pack-detail">
      <header class="pack-head">
        <p class="eyebrow">${escapeHtml(pack.character?.source || 'Original character')} · v${escapeHtml(pack.version)}</p>
        <h1>${escapeHtml(pack.name)}</h1>
        <div class="chips">${capabilityChips(pack).map((chip) => `<span class="chip">${escapeHtml(chip)}</span>`).join('')}${tags}</div>
      </header>
      <div class="detail-preview">
        <div class="stage-box" data-mode="gif">
          <div class="stage-world" aria-hidden="true"></div>
          <img class="stage-gif" src="${escapeHtml(image)}" alt="${escapeHtml(pack.name)} preview">
          <canvas class="stage-canvas" hidden role="img" aria-label="${escapeHtml(pack.name)} animation"></canvas>
        </div>
      </div>
      ${actionsHtml(pack)}
      <div class="detail-info">
        <h2>About this pack</h2>
        <p class="detail-desc">${escapeHtml(pack.description)}</p>
        <h2>Credits and licence</h2>
        <dl class="detail-list">
          <div><dt>Author</dt><dd>${escapeHtml(pack.author?.name)}</dd></div>
          <div><dt>Character</dt><dd>${escapeHtml(pack.character?.name)}</dd></div>
          <div><dt>Rights holder</dt><dd>${escapeHtml(pack.character?.rightsHolder)}</dd></div>
          <div><dt>Licence</dt><dd>${escapeHtml(pack.licence?.name)} (${escapeHtml(pack.licence?.basis)})</dd></div>
          <div class="wide"><dt>Attribution</dt><dd>${escapeHtml(pack.attribution)}</dd></div>
          <div><dt>Frames</dt><dd>${pack.frames?.length} frames · ${pack.frameSize?.width}×${pack.frameSize?.height}</dd></div>
          <div class="wide"><dt>Download</dt><dd>${formatBytes(pack.download?.sizeBytes)} · SHA-256 ${escapeHtml(pack.download?.sha256)}</dd></div>
        </dl>
      </div>
    </article>
    ${others.length ? `<section class="more"><h2>More packs</h2><div class="mini-grid">${more}</div></section>` : ''}
  `;
  setupPlayer(pack);
  root.querySelector('.action-caption').innerHTML = '<strong>Preview</strong> · the pack\'s default animation: walk cycle, sit, idle and wave';
}

async function load() {
  const slug = new URLSearchParams(location.search).get('slug');
  if (!slug) return notFound('No pack selected');
  try {
    const packs = await fetchCatalog();
    const pack = packs.find((item) => item.slug === slug);
    if (!pack) return notFound('That pack is not in the catalogue');
    renderPack(pack, packs.filter((item) => item.slug !== slug).slice(0, 4));
  } catch (error) {
    console.error(error);
    notFound('The catalogue could not load');
  }
}

load();
