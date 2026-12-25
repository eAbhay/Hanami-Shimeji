// Seasonal live background: a fixed canvas behind the page plus a small season switcher.
// spring = cherry-blossom petals, summer = rotating sunrays and fireflies,
// autumn = tumbling leaves, winter = snowfall. The pick is remembered in localStorage.
(() => {
  const SEASONS = [
    { id: 'spring', icon: '🌸', label: 'Spring: cherry blossom petals' },
    { id: 'summer', icon: '☀️', label: 'Summer: rotating sunrays' },
    { id: 'autumn', icon: '🍂', label: 'Autumn: falling leaves' },
    { id: 'winter', icon: '❄️', label: 'Winter: snowfall' },
    { id: 'off', icon: '✕', label: 'Plain background' },
  ];
  const KEY = 'hs-season';
  const rand = (min, max) => min + Math.random() * (max - min);
  const pick = (list) => list[Math.floor(Math.random() * list.length)];
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

  const monthSeason = (month) => {
    if (month === 11 || month <= 1) return 'winter';
    if (month <= 4) return 'spring';
    if (month <= 7) return 'summer';
    return 'autumn';
  };
  const stored = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
  const store = (id) => { try { localStorage.setItem(KEY, id); } catch { /* private mode: fine */ } };

  const darkQuery = matchMedia('(prefers-color-scheme: dark)');
  const motionQuery = matchMedia('(prefers-reduced-motion: reduce)');

  const canvas = document.createElement('canvas');
  canvas.id = 'sky';
  canvas.setAttribute('aria-hidden', 'true');
  document.body.prepend(canvas);
  const ctx = canvas.getContext('2d');

  let season = SEASONS.some((s) => s.id === stored()) ? stored() : monthSeason(new Date().getMonth());
  let w = 0; let h = 0; let dpr = 1;
  let parts = [];
  let angle = 0;
  let last = 0;
  let raf = 0;

  // ---- particles ---------------------------------------------------------
  const makers = {
    winter: () => {
      const r = rand(1.4, 4.2);
      return { x0: rand(0, w), y: rand(-h, h), r, vy: 16 + r * 11, amp: rand(10, 28), speed: rand(0.4, 1.1), phase: rand(0, 6.28), alpha: rand(0.5, 0.95) };
    },
    spring: () => ({
      x0: rand(0, w), y: rand(-h, h), s: rand(6, 13), vy: rand(22, 52), vx: rand(8, 26), amp: rand(14, 34),
      speed: rand(0.5, 1.2), phase: rand(0, 6.28), rot: rand(0, 6.28), vr: rand(-1.2, 1.2), flutter: rand(1.5, 3.5),
      color: pick(['255,183,207', '255,209,223', '255,155,189', '255,224,234']), alpha: rand(0.65, 0.95),
    }),
    autumn: () => ({
      x0: rand(0, w), y: rand(-h, h), s: rand(10, 19), vy: rand(30, 66), vx: rand(-10, 26), amp: rand(20, 46),
      speed: rand(0.5, 1.1), phase: rand(0, 6.28), rot: rand(0, 6.28), vr: rand(-1.6, 1.6),
      color: pick(['224,122,47', '200,69,43', '229,164,49', '168,83,42', '190,98,36']), alpha: rand(0.7, 0.95),
    }),
    summer: () => ({
      x0: rand(0, w), y: rand(0, h), r: rand(1.4, 3.4), vy: -rand(5, 16), amp: rand(10, 30),
      speed: rand(0.3, 0.8), phase: rand(0, 6.28), twinkle: rand(0.8, 2.2),
    }),
  };

  const countFor = () => {
    const area = w * h;
    if (season === 'winter') return clamp(Math.round(area / 15000), 30, 100);
    if (season === 'summer') return clamp(Math.round(area / 42000), 14, 36);
    return clamp(Math.round(area / 36000), 16, 44);
  };

  function reset() {
    parts = [];
    if (!makers[season]) return;
    const make = makers[season];
    for (let i = 0, n = countFor(); i < n; i += 1) parts.push(make());
  }

  function step(p, dt) {
    p.phase += p.speed * dt;
    p.y += p.vy * dt;
    if (p.vx) p.x0 += p.vx * dt;
    if (p.rot !== undefined) p.rot += p.vr * dt;
    p.x = p.x0 + Math.sin(p.phase) * p.amp;
    const size = p.s ?? p.r ?? 10;
    if (p.vy > 0 && p.y > h + size * 2) { p.y = -size * 2; p.x0 = rand(-40, w); }
    if (p.vy < 0 && p.y < -size * 2) { p.y = h + size * 2; p.x0 = rand(0, w); }
    if (p.x0 > w + 60) p.x0 = -40;
    if (p.x0 < -80) p.x0 = w + 40;
  }

  // ---- drawing -----------------------------------------------------------
  function drawSnow(dark) {
    const rgb = dark ? '255,255,255' : '90,135,205';
    for (const p of parts) {
      ctx.fillStyle = `rgba(${rgb},${p.alpha * (dark ? 0.9 : 0.85)})`;
      ctx.beginPath();
      ctx.arc(p.x ?? p.x0, p.y, p.r, 0, 6.2832);
      ctx.fill();
    }
  }

  function drawPetals() {
    for (const p of parts) {
      ctx.save();
      ctx.translate(p.x ?? p.x0, p.y);
      ctx.rotate(p.rot);
      ctx.scale(1, 0.35 + Math.abs(Math.cos(p.phase * p.flutter)) * 0.65);
      ctx.fillStyle = `rgba(${p.color},${p.alpha})`;
      const s = p.s;
      ctx.beginPath();
      ctx.moveTo(0, -s);
      ctx.bezierCurveTo(s * 0.95, -s * 0.55, s * 0.7, s * 0.75, 0, s);
      ctx.bezierCurveTo(-s * 0.7, s * 0.75, -s * 0.95, -s * 0.55, 0, -s);
      ctx.fill();
      ctx.restore();
    }
  }

  function drawLeaves() {
    for (const p of parts) {
      ctx.save();
      ctx.translate(p.x ?? p.x0, p.y);
      ctx.rotate(p.rot);
      ctx.scale(0.55 + Math.abs(Math.cos(p.phase * 1.7)) * 0.45, 1);
      const s = p.s;
      ctx.fillStyle = `rgba(${p.color},${p.alpha})`;
      ctx.beginPath();
      ctx.moveTo(0, -s);
      ctx.quadraticCurveTo(s * 0.95, -s * 0.15, 0, s);
      ctx.quadraticCurveTo(-s * 0.95, -s * 0.15, 0, -s);
      ctx.fill();
      ctx.strokeStyle = 'rgba(90,40,20,.35)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, -s * 0.85);
      ctx.lineTo(0, s * 1.1);
      ctx.stroke();
      ctx.restore();
    }
  }

  function drawSummer(dark, time) {
    // Sun in the top-right corner with slowly rotating rays.
    const cx = w * 0.9;
    const cy = -h * 0.04;
    const reach = Math.hypot(w, h) * 1.1;
    const rgb = dark ? '255,214,120' : '255,184,64';
    const peak = dark ? 0.2 : 0.26;
    const glow = ctx.createRadialGradient(cx, cy, 0, cx, cy, reach);
    glow.addColorStop(0, `rgba(${rgb},${peak})`);
    glow.addColorStop(0.6, `rgba(${rgb},${peak * 0.35})`);
    glow.addColorStop(1, `rgba(${rgb},0)`);
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(angle);
    ctx.fillStyle = glow;
    ctx.translate(-cx, -cy);
    const rays = 16;
    for (let i = 0; i < rays; i += 1) {
      const a1 = (i / rays) * 6.2832;
      const a2 = a1 + (6.2832 / rays) * 0.42;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(cx + Math.cos(a1) * reach, cy + Math.sin(a1) * reach);
      ctx.lineTo(cx + Math.cos(a2) * reach, cy + Math.sin(a2) * reach);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();

    const halo = ctx.createRadialGradient(cx, cy, 0, cx, cy, Math.min(w, h) * 0.32);
    halo.addColorStop(0, `rgba(${rgb},${dark ? 0.5 : 0.6})`);
    halo.addColorStop(1, `rgba(${rgb},0)`);
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(cx, cy, Math.min(w, h) * 0.32, 0, 6.2832);
    ctx.fill();

    // Fireflies / sun motes drifting upward.
    for (const p of parts) {
      const a = 0.25 + 0.75 * Math.abs(Math.sin(time * p.twinkle + p.phase));
      const x = p.x ?? p.x0;
      ctx.fillStyle = `rgba(${rgb},${0.16 * a})`;
      ctx.beginPath(); ctx.arc(x, p.y, p.r * 3.2, 0, 6.2832); ctx.fill();
      ctx.fillStyle = `rgba(255,${dark ? 236 : 170},${dark ? 170 : 60},${0.8 * a})`;
      ctx.beginPath(); ctx.arc(x, p.y, p.r, 0, 6.2832); ctx.fill();
    }
  }

  function frame(now, animate = true) {
    const seconds = now / 1000;
    const dt = animate && last ? Math.min(0.05, seconds - last) : 0;
    last = seconds;
    angle += dt * 0.045;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    for (const p of parts) step(p, dt);
    const dark = document.documentElement.dataset.theme === 'dark';
    if (season === 'winter') drawSnow(dark);
    else if (season === 'spring') drawPetals();
    else if (season === 'autumn') drawLeaves();
    else if (season === 'summer') drawSummer(dark, seconds);
    if (animate) raf = requestAnimationFrame(frame);
  }

  function start() {
    cancelAnimationFrame(raf);
    last = 0;
    reset();
    if (season === 'off') { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, canvas.width, canvas.height); return; }
    if (motionQuery.matches) frame(performance.now(), false); // one still frame, no motion
    else raf = requestAnimationFrame(frame);
  }

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    w = window.innerWidth;
    h = window.innerHeight;
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    start();
  }

  // ---- switcher ----------------------------------------------------------
  const switcher = document.createElement('div');
  switcher.className = 'seasons';
  switcher.setAttribute('role', 'group');
  switcher.setAttribute('aria-label', 'Background season');
  switcher.innerHTML = SEASONS.map((s) => `<button type="button" data-season="${s.id}" title="${s.label}" aria-label="${s.label}">${s.icon}</button>`).join('');
  document.querySelector('.nav')?.append(switcher);

  function apply(id, save) {
    season = id;
    document.documentElement.dataset.season = id;
    switcher.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.season === id)));
    if (save) store(id);
    start();
  }
  switcher.addEventListener('click', (event) => {
    const button = event.target.closest('button[data-season]');
    if (button) apply(button.dataset.season, true);
  });

  let resizeTimer = 0;
  window.addEventListener('resize', () => { clearTimeout(resizeTimer); resizeTimer = setTimeout(resize, 150); });
  window.addEventListener('hs-theme', start);
  motionQuery.addEventListener?.('change', start);

  document.documentElement.dataset.season = season;
  switcher.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.season === season)));
  resize();
})();
