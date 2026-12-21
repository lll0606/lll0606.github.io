/* The email address is stored only as base64, never as plain text in the page.
   Hold the button for 3 seconds to show it; "Get in touch" decodes it on click. */
(function () {
  var HOLD = 3000;
  function addr(el) { try { return atob(el.getAttribute('data-e')); } catch (e) { return ''; } }

  document.querySelectorAll('.reveal').forEach(function (btn) {
    var timer = null, start = 0, raf = null;
    function stop() {
      clearTimeout(timer); cancelAnimationFrame(raf); timer = null;
      btn.classList.remove('holding'); btn.style.setProperty('--p', 0);
    }
    function tick() {
      btn.style.setProperty('--p', Math.min(1, (Date.now() - start) / HOLD));
      raf = requestAnimationFrame(tick);
    }
    function done() {
      var e = addr(btn); if (!e) return stop();
      var a = document.createElement('a');
      a.href = 'mailto:' + e; a.textContent = e; a.className = 'revealed';
      btn.replaceWith(a);
    }
    function begin(ev) {
      if (timer) return;
      if (ev && ev.cancelable) ev.preventDefault();
      start = Date.now(); btn.classList.add('holding'); tick();
      timer = setTimeout(function () { cancelAnimationFrame(raf); done(); }, HOLD);
    }
    btn.addEventListener('pointerdown', begin);
    ['pointerup', 'pointerleave', 'pointercancel'].forEach(function (t) { btn.addEventListener(t, stop); });
    btn.addEventListener('keydown', function (ev) { if ((ev.key === 'Enter' || ev.key === ' ') && !ev.repeat) begin(ev); });
    btn.addEventListener('keyup', function (ev) { if (ev.key === 'Enter' || ev.key === ' ') stop(); });
    btn.addEventListener('contextmenu', function (ev) { ev.preventDefault(); });
  });

  document.querySelectorAll('.touch[data-e]').forEach(function (a) {
    a.addEventListener('click', function (ev) {
      ev.preventDefault();
      var e = addr(a); if (!e) return;
      window.location.href = 'mailto:' + e + '?subject=' + encodeURIComponent(a.getAttribute('data-subject') || '');
    });
  });
})();
