// Live sprites built from a pack's own frames (packs/<slug>/src/frames/shime1..46.png).
//  - HS.roamer(): a mascot that walks, sits, naps and waves on its own, can be picked up and
//    thrown, falls with gravity and bounces. It lives inside a bounds element (the hero stage) or
//    loose on the whole viewport.
//  - HS.cardSprites(): tiny idle/hover animations for the catalogue cards.
// Frame meanings follow assets/actions.js: 1 stand, 2/3 walk, 4 fall, 5/6 held, 7-10 swing,
// 11 sit, 18/19 bounce, 29 wave, 45 sleep. Frames face left; facing right is a mirror.
(() => {
  const { frameUrl } = window.HS;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const rand = (a, b) => a + Math.random() * (b - a);
  const WALK = [1, 2, 1, 3];

  const imageCache = new Map();
  function image(slug, n) {
    const key = `${slug}/${n}`;
    if (!imageCache.has(key)) {
      const img = new Image();
      img.decoding = 'async';
      img.src = frameUrl(slug, n);
      imageCache.set(key, img);
    }
    return imageCache.get(key);
  }
  const preload = (slug, list) => list.forEach((n) => image(slug, n));

  function paint(ctx, img) {
    ctx.clearRect(0, 0, 256, 256);
    if (img.complete && img.naturalWidth) ctx.drawImage(img, 0, 0, 256, 256);
  }

  /* ------------------------------------------------------------------ roamer */

  function roamer({ slug, size = 124, bounds = null, hint = 'Drag me!' }) {
    const el = document.createElement('div');
    el.className = 'roamer';
    el.style.width = `${size}px`;
    el.style.height = `${size}px`;
    el.innerHTML = `<span class="roamer-hint" aria-hidden="true">${hint}</span><canvas width="256" height="256" role="img" aria-label="Draggable desktop pet"></canvas><span class="roamer-shadow" aria-hidden="true"></span>`;
    document.body.append(el);
    const canvas = el.querySelector('canvas');
    const ctx = canvas.getContext('2d');
    preload(slug, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 18, 19, 29, 45]);

    const s = {
      x: 0, y: 0, vx: 0, vy: 0, dir: -1, mode: 'fall', until: 0, t: 0, frame: 0,
      held: false, hx: 0, hy: 0, lastX: 0, lastY: 0, lastT: 0, tvx: 0, tvy: 0, grabDx: 0, grabDy: 0,
      raf: 0, last: 0, dead: false, hinted: true,
    };

    // The play area in viewport pixels (re-read every frame so scrolling and resizing just work).
    const area = () => {
      if (bounds) {
        const r = bounds.getBoundingClientRect();
        return { l: r.left + 6, r: r.right - 6, t: r.top, b: r.bottom - 8 };
      }
      return { l: 4, r: innerWidth - 4, t: 0, b: innerHeight - 6 };
    };

    const show = (n, flip) => {
      if (s.frame !== n || s.flip !== flip) {
        s.frame = n; s.flip = flip;
        paint(ctx, image(slug, n));
        canvas.classList.toggle('flip', flip);
      }
    };
    // Re-paint once frames finish loading.
    const repaint = () => { s.frame = 0; };
    [1, 4, 5, 11, 45].forEach((n) => image(slug, n).addEventListener?.('load', repaint, { once: true }));

    const startAt = () => {
      const a = area();
      s.x = a.l + (a.r - a.l - size) * rand(0.15, 0.7);
      s.y = a.t - size * 0.5;
      s.vx = 0; s.vy = 0; s.mode = 'fall';
    };

    function choose(now) {
      // Pick what to do next while standing on the ground.
      const roll = Math.random();
      s.t = now;
      if (reduced.matches) { s.mode = 'stand'; s.until = now + 4000; return; }
      if (roll < 0.58) { s.mode = 'walk'; s.dir = Math.random() < 0.5 ? -1 : 1; s.until = now + rand(2200, 5200); }
      else if (roll < 0.74) { s.mode = 'sit'; s.until = now + rand(2500, 5000); }
      else if (roll < 0.86) { s.mode = 'sleep'; s.until = now + rand(3000, 6000); }
      else if (roll < 0.95) { s.mode = 'wave'; s.until = now + 1300; }
      else { s.mode = 'stand'; s.until = now + rand(1200, 2400); }
    }

    function tick(now) {
      s.raf = requestAnimationFrame(tick);
      if (s.dead) return;
      const dt = Math.min(0.05, s.last ? (now - s.last) / 1000 : 0);
      s.last = now;
      const a = area();
      // A bounded pet is hidden while its stage is scrolled off screen (and never floats over the nav bar).
      el.style.visibility = bounds && (a.b < 70 || a.t > innerHeight) ? 'hidden' : '';
      const floor = a.b - size;
      const left = a.l; const right = a.r - size;
      const speed = size * 0.5;

      if (s.held) {
        // Follow the pointer; frames depend on how fast it is being swung sideways.
        s.x = s.hx - s.grabDx; s.y = s.hy - s.grabDy;
        const v = s.tvx;
        let f; let flip = s.dir > 0;
        if (v < -520) f = 9; else if (v < -140) f = 7; else if (v > 520) f = 10; else if (v > 140) f = 8;
        else { f = Math.floor(now / 140) % 2 ? 6 : 5; }
        show(f, flip);
      } else if (s.mode === 'fall') {
        s.vy += 1900 * dt;
        s.x += s.vx * dt; s.y += s.vy * dt;
        if (s.x < left) { s.x = left; s.vx = Math.abs(s.vx) * 0.55; }
        if (s.x > right) { s.x = right; s.vx = -Math.abs(s.vx) * 0.55; }
        if (s.y >= floor) {
          s.y = floor;
          if (s.vy > 520) { s.vy = -s.vy * 0.32; s.vx *= 0.6; s.mode = 'bounce'; s.until = now + 260; s.t = now; el.classList.add('thud'); setTimeout(() => el.classList.remove('thud'), 220); }
          else { s.vy = 0; s.vx = 0; s.mode = 'land'; s.until = now + 220; }
        }
        if (s.mode === 'fall') show(4, s.dir > 0);
      } else if (s.mode === 'bounce') {
        s.vy += 1900 * dt; s.x += s.vx * dt; s.y += s.vy * dt;
        if (s.y >= floor) { s.y = floor; s.vy = 0; s.vx = 0; }
        show(Math.floor((now - s.t) / 130) % 2 ? 19 : 18, s.dir > 0);
        if (now > s.until && s.y >= floor) { s.mode = 'land'; s.until = now + 120; }
      } else if (s.mode === 'land') {
        s.y = Math.min(s.y, floor);
        show(1, s.dir > 0);
        if (now > s.until) choose(now);
      } else {
        // On the ground (or the floor moved because the page scrolled/resized).
        s.y = floor;
        if (s.x < left) s.x = left;
        if (s.x > right) s.x = right;
        if (s.mode === 'walk') {
          s.x += s.dir * speed * dt;
          if (s.x <= left) { s.x = left; s.dir = 1; }
          if (s.x >= right) { s.x = right; s.dir = -1; }
          show(WALK[Math.floor((now - s.t) / 150) % 4], s.dir > 0);
        } else if (s.mode === 'sit') show(11, s.dir > 0);
        else if (s.mode === 'sleep') show(45, s.dir > 0);
        else if (s.mode === 'wave') show(29, s.dir > 0);
        else show(1, s.dir > 0);
        if (now > s.until) choose(now);
      }

      el.style.transform = `translate3d(${s.x}px, ${s.y}px, 0)`;
    }

    // ---- pointer: pick up, swing, throw ------------------------------------
    el.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      el.setPointerCapture(e.pointerId);
      const r = el.getBoundingClientRect();
      s.held = true; s.hx = e.clientX; s.hy = e.clientY;
      s.grabDx = e.clientX - r.left; s.grabDy = e.clientY - r.top;
      s.lastX = e.clientX; s.lastY = e.clientY; s.lastT = performance.now(); s.tvx = 0; s.tvy = 0;
      s.mode = 'held';
      el.classList.add('held');
      if (s.hinted) { s.hinted = false; el.classList.add('hint-gone'); }
    });
    el.addEventListener('pointermove', (e) => {
      if (!s.held) return;
      const now = performance.now();
      const dt = Math.max(8, now - s.lastT) / 1000;
      s.tvx = s.tvx * 0.6 + ((e.clientX - s.lastX) / dt) * 0.4;
      s.tvy = s.tvy * 0.6 + ((e.clientY - s.lastY) / dt) * 0.4;
      s.lastX = e.clientX; s.lastY = e.clientY; s.lastT = now;
      s.hx = e.clientX; s.hy = e.clientY;
      if (Math.abs(s.tvx) > 140) s.dir = s.tvx > 0 ? 1 : -1;
    });
    const release = () => {
      if (!s.held) return;
      s.held = false;
      el.classList.remove('held');
      const cap = (v, m) => Math.max(-m, Math.min(m, v));
      s.vx = cap(s.tvx, 1400) * 0.7; s.vy = cap(s.tvy, 1400) * 0.7;
      if (Math.abs(s.vx) > 80) s.dir = s.vx > 0 ? 1 : -1;
      s.mode = 'fall';
    };
    el.addEventListener('pointerup', release);
    el.addEventListener('pointercancel', release);
    el.addEventListener('dblclick', () => { if (!s.held) { s.mode = 'wave'; s.until = performance.now() + 1300; s.t = performance.now(); } });
    el.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); s.mode = 'wave'; s.until = performance.now() + 1300; } });
    canvas.tabIndex = 0;

    startAt();
    s.raf = requestAnimationFrame(tick);

    return {
      el,
      destroy() { s.dead = true; cancelAnimationFrame(s.raf); el.remove(); },
      setBounds(next) { bounds = next; startAt(); },
      wave() { s.mode = 'wave'; s.until = performance.now() + 1300; s.t = performance.now(); },
    };
  }

  /* ------------------------------------------------------------------ card sprites */

  // One shared ticker animates the cards that are on screen: stand (with an occasional wave),
  // and the walk cycle while a card is hovered or focused.
  function cardSprites(cards) {
    const live = new Set();
    let timer = 0;
    const items = new Map();

    const draw = (item, n) => {
      if (item.shown === n) return;
      item.shown = n;
      const img = image(item.slug, n);
      if (img.complete && img.naturalWidth) paint(item.ctx, img);
      else img.addEventListener('load', () => { if (item.shown === n) paint(item.ctx, img); }, { once: true });
    };

    function step() {
      const now = performance.now();
      for (const item of live) {
        let n = 1;
        if (item.hover && !reduced.matches) n = WALK[Math.floor((now - item.t0) / 150) % 4];
        else if (now > item.waveAt && now < item.waveAt + 1200 && !reduced.matches) n = 29;
        else if (now >= item.waveAt + 1200) item.waveAt = now + rand(4200, 9000);
        draw(item, n);
      }
    }
    const ensureTimer = () => { if (!timer && live.size) timer = setInterval(step, 80); if (timer && !live.size) { clearInterval(timer); timer = 0; } };

    const io = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        const item = items.get(entry.target);
        if (!item) continue;
        if (entry.isIntersecting) {
          preload(item.slug, [1, 2, 3, 29]);
          live.add(item); draw(item, 1);
        } else live.delete(item);
      }
      ensureTimer();
    }, { rootMargin: '120px' });

    cards.forEach((card) => {
      const canvas = card.querySelector('canvas.sprite');
      if (!canvas) return;
      const item = { slug: card.dataset.slug, ctx: canvas.getContext('2d'), shown: 0, hover: false, t0: 0, waveAt: performance.now() + rand(1500, 5000) };
      items.set(card, item);
      const on = () => { item.hover = true; item.t0 = performance.now(); preload(item.slug, [1, 2, 3]); };
      const off = () => { item.hover = false; };
      card.addEventListener('pointerenter', on); card.addEventListener('pointerleave', off);
      card.addEventListener('focusin', on); card.addEventListener('focusout', off);
      io.observe(card);
    });

    return { destroy() { io.disconnect(); clearInterval(timer); } };
  }

  window.HS.roamer = roamer;
  window.HS.cardSprites = cardSprites;
})();
