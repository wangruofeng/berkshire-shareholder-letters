const root = document.documentElement;
const switches = document.querySelectorAll('[data-switch]');
const lang = () => root.dataset.lang;

function refreshNavigation() {
  switches.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.switch === lang())));
  for (const link of document.querySelectorAll('a[href*=".html"]')) {
    const url = new URL(link.href);
    if (url.origin !== location.origin || !url.pathname.startsWith(new URL('.', document.baseURI).pathname.replace(/read\/$/, ''))) continue;
    url.searchParams.set('lang', lang());
    link.href = url.href;
  }
  const y = document.querySelector('#year')?.value;
  document.title = y ? (lang() === 'en' ? y + ' Letter to Shareholders · Wesco' : y + ' 年致股东信 · Wesco') : (lang() === 'en' ? 'Letters to Shareholders · Wesco' : '致股东的信 · Wesco');
}

function switchLanguage(next) {
  if (lang() === next) return;
  const firstSection = document.querySelector('article[data-l="' + lang() + '"] section');
  const marker = firstSection ? parseFloat(getComputedStyle(firstSection).scrollMarginTop) + 2 : 0;
  const active = Array.from(document.querySelectorAll('article[data-l="' + lang() + '"] section'))
    .reverse().find(section => section.getBoundingClientRect().top <= marker);
  const offset = active ? (marker - active.getBoundingClientRect().top) / active.offsetHeight : 0;
  const url = new URL(location.href);
  url.searchParams.set('lang', next);
  if (active) url.hash = next + '-s' + active.dataset.section;
  root.dataset.lang = next;
  root.lang = next === 'en' ? 'en' : 'zh-CN';
  try { localStorage.setItem('wesco-language', next); } catch {}
  history.replaceState(null, '', url);
  refreshNavigation();
  if (active) {
    const target = document.getElementById(next + '-s' + active.dataset.section);
    if (target) window.scrollBy(0, target.getBoundingClientRect().top + offset * target.offsetHeight - marker);
  }
}
switches.forEach(button => button.addEventListener('click', () => switchLanguage(button.dataset.switch)));
document.querySelector('#year')?.addEventListener('change', event => {
  location.href = event.target.value + '.html?lang=' + lang();
});
const sections = document.querySelector('.sections');
if (sections && matchMedia('(max-width: 800px)').matches) sections.open = false;
refreshNavigation();
