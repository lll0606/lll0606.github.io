/* Light / dark switch. The first visit follows the system setting; a click is remembered. */
(function () {
  var root = document.documentElement, btn = document.querySelector('.theme-btn');
  if (!btn) return;
  function set(t, save) {
    root.setAttribute('data-theme', t);
    btn.setAttribute('aria-pressed', t === 'dark' ? 'true' : 'false');
    if (save) { try { localStorage.setItem('theme', t); } catch (e) {} }
    document.dispatchEvent(new CustomEvent('themechange', { detail: t }));
  }
  set(root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light', false);
  btn.addEventListener('click', function () { set(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark', true); });
  if (window.matchMedia) {
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function (e) {
      var saved = null; try { saved = localStorage.getItem('theme'); } catch (x) {}
      if (!saved) set(e.matches ? 'dark' : 'light', false);
    });
  }
})();
