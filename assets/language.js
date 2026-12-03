(() => {
  const url = new URL(location.href);
  let language = url.searchParams.get('lang');
  if (!['zh', 'en'].includes(language)) {
    try { language = localStorage.getItem('berkshire-archive-language') || localStorage.getItem('wesco-language'); } catch {}
  }
  if (/^#(en|zh)-s\d+$/.test(url.hash)) language = url.hash.slice(1, 3);
  document.documentElement.dataset.lang = language === 'en' ? 'en' : 'zh';
  document.documentElement.lang = language === 'en' ? 'en' : 'zh-CN';
})();
