/* Zoomable dot map for the Places section. No country borders are drawn. */
(function () {
  var C = MAPCFG;
  var root = document.getElementById('placesMap');
  if (!root) return;
  var canvas = root.querySelector('canvas');
  var pinBox = root.querySelector('.map-pins');
  var tip = root.querySelector('.map-tip');
  var ctx = canvas.getContext('2d');

  var INK, SEA, SUN, DOT, SEA_L, SUN_L;
  function readColors() {   // colours come from the stylesheet, so the map follows light / dark mode
    var cs = getComputedStyle(document.documentElement), v = function (n, d) { return (cs.getPropertyValue(n) || '').trim() || d; };
    INK = v('--ink', '#1d2733'); SEA = v('--sea', '#1f6f9f'); SUN = v('--sun', '#f2c230');
    DOT = v('--map-dot', '#b8c2ce'); SEA_L = v('--map-sea-l', '#7fb3d6'); SUN_L = v('--map-sun-l', '#f3cf5e');
  }
  readColors();
  var COSM = Math.cos(((C.lat0 + C.lat1) / 2) * Math.PI / 180);
  var UW = (C.lon1 - C.lon0) * COSM, UH = C.lat1 - C.lat0;   // map size in "units"

  // land mask: 1 bit per cell, rows padded to whole bytes, most significant bit first
  var raw = atob(C.mask), rowBytes = Math.ceil(C.w / 8);
  function land(i, j) {
    if (i < 0 || j < 0 || i >= C.w || j >= C.h) return false;
    return (raw.charCodeAt(j * rowBytes + (i >> 3)) >> (7 - (i & 7))) & 1;
  }

  function ux(lon) { return (lon - C.lon0) * COSM; }
  function uy(lat) { return C.lat1 - lat; }

  function lang() { var l = (document.documentElement.lang || 'en').slice(0, 2); return l === 'zh' || l === 'es' ? l : 'en'; }
  var places = C.places.map(function (p) { return { names: p.n, k: p.k, x: ux(p.lon), y: uy(p.lat), lat: p.lat, lon: p.lon }; });
  var journey = C.journey.map(function (p) { return { x: ux(p.lon), y: uy(p.lat) }; });

  // view: screen = unit * s + t
  var W = 0, H = 0, s0 = 1, s = 1, tx = 0, ty = 0, dpr = 1, ZMAX = 10;

  function clamp() {
    s = Math.max(s0, Math.min(s0 * ZMAX, s));
    tx = Math.min(0, Math.max(W - UW * s, tx));
    ty = Math.min(0, Math.max(H - UH * s, ty));
    root.style.touchAction = s > s0 * 1.01 ? 'none' : 'pan-y';
  }

  function resize() {
    var z = s / s0, cx = (W / 2 - tx) / s, cy = (H / 2 - ty) / s;
    W = root.clientWidth; H = Math.round(W * UH / UW);
    root.style.height = H + 'px';
    dpr = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    canvas.style.width = W + 'px'; canvas.style.height = H + 'px';
    s0 = W / UW;
    if (!isFinite(cx)) { s = s0; tx = 0; ty = 0; }
    else { s = s0 * z; tx = W / 2 - cx * s; ty = H / 2 - cy * s; }
    clamp(); draw();
  }

  function zoomAt(f, px, py) {
    var ns = Math.max(s0, Math.min(s0 * ZMAX, s * f));
    f = ns / s;
    tx = px - (px - tx) * f; ty = py - (py - ty) * f; s = ns;
    clamp(); draw();
  }

  var pending = false;
  function draw() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(function () { pending = false; render(); });
  }

  function render() {
    readColors();
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    // dot spacing about 9 px on screen, whatever the zoom
    var cellPx = C.cell * s;
    var k = Math.max(1, Math.round(9 / cellPx));
    var step = k * cellPx, r = Math.max(1, Math.min(3.2, step * 0.29));
    var glowL = 20 / s, glowV = 15 / s;          // glow radius in units, fixed on screen
    var i0 = Math.max(0, Math.floor((-tx / s) / (C.cell * COSM) / k) * k);
    var i1 = Math.min(C.w - 1, Math.ceil(((W - tx) / s) / (C.cell * COSM)));
    var j0 = Math.max(0, Math.floor((-ty / s) / C.cell / k) * k);
    var j1 = Math.min(C.h - 1, Math.ceil(((H - ty) / s) / C.cell));
    var groups = { d: [], l: [], v: [] };
    for (var j = j0; j <= j1; j += k) {
      for (var i = i0; i <= i1; i += k) {
        if (!land(i, j)) continue;
        var ux_ = (i + 0.5) * C.cell * COSM, uy_ = (j + 0.5) * C.cell;
        var g = 'd', best = 1e9, bestL = 1e9;
        for (var q = 0; q < places.length; q++) {
          var dx = places[q].x - ux_, dy = places[q].y - uy_, dd = dx * dx + dy * dy;
          if (dd < best) best = dd;
          if (places[q].k === 'lived' && dd < bestL) bestL = dd;
        }
        if (bestL < glowL * glowL) g = 'l'; else if (best < glowV * glowV) g = 'v';
        groups[g].push(ux_ * s + tx, uy_ * s + ty);
      }
    }
    [['d', DOT], ['v', SEA_L], ['l', SUN_L]].forEach(function (gc) {
      var a = groups[gc[0]]; ctx.fillStyle = gc[1]; ctx.beginPath();
      for (var n = 0; n < a.length; n += 2) { ctx.moveTo(a[n] + r, a[n + 1]); ctx.arc(a[n], a[n + 1], r, 0, 6.2832); }
      ctx.fill();
    });
    // journey arcs with a small plane on the long leg
    ctx.strokeStyle = SEA; ctx.lineWidth = 2; ctx.setLineDash([5, 6]); ctx.lineCap = 'round';
    for (var m = 0; m + 1 < journey.length; m++) {
      var a1 = journey[m], a2 = journey[m + 1];
      var x1 = a1.x * s + tx, y1 = a1.y * s + ty, x2 = a2.x * s + tx, y2 = a2.y * s + ty;
      var mx = (x1 + x2) / 2, my = Math.min(y1, y2) - 0.18 * Math.abs(x2 - x1) - 14;
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.quadraticCurveTo(mx, my, x2, y2); ctx.stroke();
      if (Math.abs(x2 - x1) > 200) {
        var px = 0.25 * x1 + 0.5 * mx + 0.25 * x2, py = 0.25 * y1 + 0.5 * my + 0.25 * y2;
        ctx.save(); ctx.setLineDash([]); ctx.translate(px, py); ctx.rotate(Math.atan2(y2 - y1, x2 - x1));
        ctx.beginPath(); ctx.moveTo(-9, -7); ctx.lineTo(11, 0); ctx.lineTo(-9, 7); ctx.lineTo(-4, 0); ctx.closePath();
        ctx.fillStyle = '#fff'; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 1.6; ctx.stroke(); ctx.restore();
        ctx.strokeStyle = SEA; ctx.lineWidth = 2; ctx.setLineDash([5, 6]);
      }
    }
    ctx.setLineDash([]);
    // pins (HTML buttons so they can be hovered, tapped and reached with the keyboard)
    pinEls.forEach(function (el) {
      var p = el._p, x = p.x * s + tx, y = p.y * s + ty;
      el.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px)';
      el.style.display = (x < -10 || y < -10 || x > W + 10 || y > H + 10) ? 'none' : '';
    });
    hideTip();
  }

  // pins: visited ones on top, so close neighbours of a lived city stay reachable
  var pinEls = places.slice().sort(function (a, b) { return (a.k === 'lived' ? 0 : 1) - (b.k === 'lived' ? 0 : 1); })
    .map(function (p) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'pin ' + p.k; b.setAttribute('aria-label', p.names[lang()] || p.names.en); b._p = p;
      b.addEventListener('mouseenter', function () { showTip(b); });
      b.addEventListener('mouseleave', hideTip);
      b.addEventListener('focus', function () { showTip(b); });
      b.addEventListener('blur', hideTip);
      b.addEventListener('click', function (e) { e.stopPropagation(); showTip(b); });
      pinBox.appendChild(b);
      return b;
    });

  function showTip(b) {
    var p = b._p;
    tip.textContent = p.names[lang()] || p.names.en;
    tip.style.left = (p.x * s + tx) + 'px';
    tip.style.top = (p.y * s + ty) + 'px';
    tip.classList.add('on');
  }
  function hideTip() { tip.classList.remove('on'); }
  document.addEventListener('click', function (e) { if (!root.contains(e.target)) hideTip(); });

  // buttons
  root.querySelector('.map-ctrl').addEventListener('click', function (e) {
    var z = e.target.closest('button'); if (!z) return;
    e.stopPropagation();
    if (z.dataset.z === 'in') zoomAt(1.7, W / 2, H / 2);
    else if (z.dataset.z === 'out') zoomAt(1 / 1.7, W / 2, H / 2);
    else { s = s0; tx = 0; ty = 0; clamp(); draw(); }
  });

  // wheel: pinch on a trackpad (sends ctrl+wheel), or ctrl/cmd + scroll; plain scrolling scrolls the page
  root.addEventListener('wheel', function (e) {
    if (!(e.ctrlKey || e.metaKey)) return;
    e.preventDefault();
    var b = root.getBoundingClientRect();
    zoomAt(Math.exp(-e.deltaY * 0.01), e.clientX - b.left, e.clientY - b.top);
  }, { passive: false });

  root.addEventListener('dblclick', function (e) {
    if (e.target.closest('.pin, .map-ctrl')) return;
    var b = root.getBoundingClientRect();
    zoomAt(1.8, e.clientX - b.left, e.clientY - b.top);
  });

  // drag to pan, two fingers to pinch
  var pts = {}, last = null, pinch = null;
  root.addEventListener('pointerdown', function (e) {
    if (e.target.closest('.pin, .map-ctrl')) return;
    pts[e.pointerId] = { x: e.clientX, y: e.clientY };
    var ids = Object.keys(pts);
    if (ids.length === 2) {
      var a = pts[ids[0]], b = pts[ids[1]];
      pinch = { d: Math.hypot(a.x - b.x, a.y - b.y) }; last = null;
    } else if (ids.length === 1 && (s > s0 * 1.01 || e.pointerType === 'mouse')) {
      last = { x: e.clientX, y: e.clientY }; root.classList.add('grab');
    }
  });
  window.addEventListener('pointermove', function (e) {
    if (!pts[e.pointerId]) return;
    pts[e.pointerId] = { x: e.clientX, y: e.clientY };
    var ids = Object.keys(pts);
    if (pinch && ids.length === 2) {
      var a = pts[ids[0]], b = pts[ids[1]], d = Math.hypot(a.x - b.x, a.y - b.y);
      var r = root.getBoundingClientRect();
      zoomAt(d / pinch.d, (a.x + b.x) / 2 - r.left, (a.y + b.y) / 2 - r.top);
      pinch.d = d;
    } else if (last) {
      tx += e.clientX - last.x; ty += e.clientY - last.y; last = { x: e.clientX, y: e.clientY };
      clamp(); draw();
    }
  });
  function up(e) {
    delete pts[e.pointerId];
    if (Object.keys(pts).length < 2) pinch = null;
    if (!Object.keys(pts).length) { last = null; root.classList.remove('grab'); }
  }
  window.addEventListener('pointerup', up);
  window.addEventListener('pointercancel', up);

  document.addEventListener('themechange', function () { draw(); });
  document.addEventListener('langchange', function () {
    hideTip();
    pinEls.forEach(function (b) { b.setAttribute('aria-label', b._p.names[lang()] || b._p.names.en); });
  });

  window.addEventListener('resize', resize);
  resize();
})();
