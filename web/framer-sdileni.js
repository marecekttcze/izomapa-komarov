// Framer /komarov, vlastní kód na konci <head>, spustit jednou.
(() => {
  const mapOrigin = 'https://izomapa-komarov.pages.dev';
  const embed = 'iframe[src^="' + mapOrigin + '/"]';
  const viewHash = /^#[a-z-]*@-?\d+(?:\.\d+)?,-?\d+(?:\.\d+)?(?:,\d+(?:\.\d+)?){0,2}(?:\?.*)?$/;

  function forwardView() {
    const { pathname, hash } = window.location;
    if (!/^\/komarov\/?$/.test(pathname) || hash.length > 2500 || !viewHash.test(hash)) return;
    const frame = document.querySelector(embed);
    if (!frame) return;
    const url = new URL(frame.src);
    url.hash = hash;
    if (url.href !== frame.src) frame.src = url.href;
  }

  window.addEventListener('hashchange', forwardView);
  new MutationObserver(forwardView).observe(document.documentElement, {
    subtree: true, childList: true, attributes: true, attributeFilter: ['src'],
  });
  forwardView();
})();
