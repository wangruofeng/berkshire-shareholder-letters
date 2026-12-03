const root = document.documentElement;
const switches = document.querySelectorAll('[data-switch]');
const lang = () => root.dataset.lang;

function refreshNavigation() {
  switches.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.switch === lang())));
  for (const link of document.querySelectorAll('a[href]')) {
    const href = link.getAttribute('href');
    if (href.startsWith('#') || !/\.html(?:[?#]|$)/.test(href) || link.closest('article') || link.classList.contains('original')) continue;
    const url = new URL(link.href);
    if (url.origin !== location.origin || url.protocol !== location.protocol) continue;
    url.searchParams.set('lang', lang());
    link.href = url.href;
  }
  document.title = document.querySelector('title').dataset[lang()];
}

function switchLanguage(next) {
  if (lang() === next) return;
  const article = document.querySelector('article[data-l="' + lang() + '"]');
  const first = article?.querySelector('section');
  const marker = first ? parseFloat(getComputedStyle(first).scrollMarginTop) + 2 : 0;
  const section = article && Array.from(article.children).reverse()
    .find(el => el.getBoundingClientRect().top <= marker);
  const alignSections = document.querySelector('.reading')?.dataset.aligned === 'true';
  const reference = alignSections ? section : article;
  const progress = section ? Math.min(1, Math.max(0, (marker - reference.getBoundingClientRect().top) / reference.offsetHeight)) : 0;
  root.dataset.lang = next;
  root.lang = next === 'en' ? 'en' : 'zh-CN';
  const url = new URL(location.href);
  url.searchParams.set('lang', next);
  const target = alignSections && section ? document.getElementById(next + '-s' + section.dataset.section) : document.querySelector('article[data-l="' + next + '"]');
  if (article) url.hash = section && target?.id ? target.id : '';
  try { localStorage.setItem('berkshire-archive-language', next); } catch {}
  history.replaceState(null, '', url);
  refreshNavigation();
  if (target && section) window.scrollBy(0, target.getBoundingClientRect().top + progress * target.offsetHeight - marker);
}

switches.forEach(button => button.addEventListener('click', () => switchLanguage(button.dataset.switch)));
document.querySelector('#year')?.addEventListener('change', event => {
  location.href = event.target.value + '.html?lang=' + lang();
});
const sections = document.querySelector('.sections');
if (sections && matchMedia('(max-width: 800px)').matches) sections.open = false;
refreshNavigation();
