/* Lola Labs. The red yarn that unwinds as the page scrolls, the drawings that fill
   with color, and the line that traces Lola and becomes the logo. Without this file
   the page shows everything, only still. */
(() => {
  const $ = s => document.querySelector(s), all = s => document.querySelectorAll(s);
  const site = $('#site'), path = $('#yp'), ball = $('#ball'), svg = $('#yarn');
  if (!site || !path) return;
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = v => Math.max(0, Math.min(1, v));
  const R = 19;
  const STEP = 12; // px of yarn per sample when mapping scroll to length
  let pts = [], len = 0, cur = 0, raf = 0, first = 0, laidOut = '', pending = 0;

  // A smooth curve through the points (Catmull-Rom style, tension scaled by distance).
  const spline = p => {
    let d = `M${p[0][0]} ${p[0][1]}`;
    const h = (u, v) => Math.hypot(v[0] - u[0], v[1] - u[1]) || 1;
    for (let i = 0; i < p.length - 1; i++) {
      const a = p[i - 1] || p[i], b = p[i], c = p[i + 1], e = p[i + 2] || c;
      const g = h(b, c) * .36, m1 = g / h(a, c), m2 = g / h(b, e);
      d += `C${b[0] + (c[0] - a[0]) * m1} ${b[1] + (c[1] - a[1]) * m1} ${c[0] - (e[0] - b[0]) * m2} ${c[1] - (e[1] - b[1]) * m2} ${c[0]} ${c[1]}`;
    }
    return d;
  };

  // Lay the yarn out around the sections as they are on screen now.
  const build = () => {
    pending = 0;
    const o = site.getBoundingClientRect(), size = `${Math.round(o.width)}x${Math.round(o.height)}`;
    if (size === laidOut) return;
    laidOut = size;
    const q = s => { const b = site.querySelector(s).getBoundingClientRect(); return { l: b.left - o.left, r: b.right - o.left, t: b.top - o.top, b: b.bottom - o.top, x: (b.left + b.right) / 2 - o.left }; };
    const W = o.width, cat = q('.sit svg'), hero = q('.hero'), app = q('.app'), fan = q('.fan'), draw = q('.draw'), pics = q('.pics'),
      more = q('.more'), dh = q('.draw h2'), lola = q('.lola'), word = q('.word'), wc = q('.word svg'), wl = q('.word span:last-child');
    const sw = Math.max(4, Math.min(7, W / 190)), fl = cat.b + sw / 2, m = Math.max(11, Math.min(W * .03, (W - 1120) / 4)),
      wob = W < 760 ? 0 : Math.min(12, m * .4), base = word.b - (word.b - word.t) * .075, lr = Math.min(58, W * .07);
    // The yarn crosses the drawings section between its heading and the pictures, and its loop fits below them.
    const gy = dh.b + (pics.t - dh.b) / 2, lr2 = Math.max(14, Math.min(lr, (draw.b - pics.b - 84) / 2));
    const loop = (x, y, r, dir) => [0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => [x + dir * Math.sin(i * Math.PI / 4) * r + dir * (i - 4) * r * .07, y + Math.cos(i * Math.PI / 4) * r]);
    const side = (x, a, b, s) => { const n = Math.max(2, Math.round((b - a) / 260)), v = []; for (let i = 0; i <= n; i++) v.push([x + (i % 2 ? wob : 0) * s, a + (b - a) * i / n]); return v; };
    const start = [[cat.r - 20, fl], [cat.x, fl], [W * .4, fl + 1], [W * .16, fl]];
    const P = [...start,
      [m + R, fl + 14], [m + 8, fl + 54], [W * .12, hero.b - 4], [W * .36, hero.b + 26], ...loop(W * .5, hero.b + 34 - lr, lr, 1), [W * .8, hero.b + 32], [W - m - 14, hero.b + 58],
      ...side(W - m, hero.b + 120, fan.b - 60, -1), [W * .86, app.b - 64], [W * .6, app.b - 44], [W * .3, app.b - 52], [m + 30, app.b - 6],
      [m, draw.t + 50], ...side(m, draw.t + 100, Math.max(draw.t + 130, dh.b - 4), 1), [W * .14, gy + 5], [W * .5, gy - 5], [W * .86, gy + 3], [W - m, pics.t + 20],
      ...side(W - m, pics.t + 120, draw.b - 170, -1), [W * .9, draw.b - 76], ...loop(W * .62, draw.b - 70 - lr2, lr2, -1), [W * .3, draw.b - 62], [m + 24, draw.b - 30],
      ...side(m, more.t + 60, more.b - 20, 1), [m, lola.t + 50], ...side(m, lola.t + 150, lola.b - 40, 1), ...side(m, lola.b + 60, word.t - 10, 1),
      [m, base - 70], [m + 16, base - 14], [W * .16, base], [wc.l, base], [(wc.r + wl.l) / 2, base]];
    svg.setAttribute('width', W); svg.setAttribute('height', o.height); path.setAttribute('stroke-width', sw);
    path.setAttribute('d', spline(start)); first = path.getTotalLength();
    path.setAttribute('d', spline(P)); len = path.getTotalLength();
    // For each STEP px of yarn, the lowest point reached so far, to map scroll to length.
    pts = []; let mx = 0; for (let s = 0; s <= len; s += STEP) { mx = Math.max(mx, path.getPointAtLength(s).y); pts.push(mx); }
    cur = Math.min(cur, len); svg.classList.add('on'); step();
  };

  const target = () => {
    const max = document.documentElement.scrollHeight - innerHeight, k = max > 0 ? Math.min(1, scrollY / max) : 1;
    if (k > .985) return len;
    const y = scrollY + innerHeight * (.5 + .3 * k) - (site.getBoundingClientRect().top + scrollY);
    let a = 0, b = pts.length - 1; while (a < b) { const c = (a + b + 1) >> 1; pts[c] <= y ? a = c : b = c - 1; }
    return scrollY < 8 ? first : Math.max(first, a * STEP);
  };

  const paint = () => {
    path.style.strokeDasharray = `${cur} ${len + 50}`;
    const p = path.getPointAtLength(cur), q = path.getPointAtLength(Math.max(0, cur - 3)), dx = p.x - q.x;
    const sz = Math.max(.6, Math.min(1.15, innerWidth / 1100));
    ball.setAttribute('transform', `translate(${p.x} ${p.y - R * sz * .82}) scale(${sz}) rotate(${(dx < 0 ? -1 : 1) * cur / R / sz * 57.3 % 360})`);
  };

  // The trace: Lola's photo with the logo's own line drawn over it, part by part,
  // then the photo fades and the line takes the logo's weight and color.
  const tr = $('#tr'), photo = $('.fig image');
  const trace = k => {
    if (!tr) return;
    const e = clamp((k - .6) / .26), m = e * e * (3 - 2 * e), out = clamp((k - .56) / .2), dr = clamp((k - .06) / .42) * tr.children.length;
    photo.style.opacity = 1 - out;
    tr.style.stroke = `color-mix(in srgb, var(--mk) ${m * 100}%, var(--yarn))`;
    tr.style.strokeWidth = 1.9 + m * 5.1;
    [...tr.children].forEach((p, i) => { const v = clamp(dr - i); p.style.strokeDasharray = v >= 1 ? 'none' : `${v} 2`; p.style.visibility = v > 0 ? 'visible' : 'hidden'; });
  };

  const scrollFx = () => {
    const vh = innerHeight;
    all('.pic').forEach(e => { const b = e.getBoundingClientRect(), k = still.matches ? 1 : (vh * .86 - b.top) / (vh * .5); e.style.setProperty('--p', clamp(k) * 100 - (k <= 0 ? 17 : 0)); });
    const z = $('.bec'); if (z) {
      // Progress runs from a quarter-stage before the stage pins to the moment it unpins.
      const b = z.getBoundingClientRect(), s = $('.stk'), h = s.offsetHeight, top = parseFloat(getComputedStyle(s).top) || 0;
      trace(still.matches ? .52 : (top - b.top + h * .25) / (b.height - h * .75));
    }
    const f = $('.fan'); if (f) { const b = f.getBoundingClientRect(); f.style.setProperty('--s', still.matches ? 0 : Math.max(-1, Math.min(1, (b.top + b.height / 2 - vh / 2) / vh))); }
  };

  const step = () => {
    raf = 0; if (!len) return;
    const t = still.matches ? len : target(), d = t - cur;
    cur = still.matches || Math.abs(d) < 1 ? t : cur + Math.sign(d) * Math.min(Math.abs(d) * .11 + .6, Math.max(70, Math.abs(d) * .2));
    paint(); scrollFx(); if (cur !== t) raf = requestAnimationFrame(step);
  };
  const kick = () => { if (!raf) raf = requestAnimationFrame(step); };

  addEventListener('scroll', kick, { passive: true });
  still.addEventListener?.('change', kick);
  // Lay out again only when the page's size really changed, at most once a frame.
  const later = () => { if (!pending) pending = requestAnimationFrame(build); };
  new ResizeObserver(later).observe(site);
  // Once the web fonts are in, text has moved even if the page kept its size: lay out again.
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => { laidOut = ''; later(); });
})();
