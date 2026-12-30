(function () {
  'use strict';
  const themeKey = 'geupjido-cs-theme-v1';
  const readKey = 'geupjido-cs-read-v1';
  const lessons = ['01-request-path','02-cookie-http','03-spring-layers','04-connection-pool','05-transactions','06-postgis','07-batch-data','08-docker','09-snapshot-time','10-deployment','11-e2e','12-schema-migration','13-trade-matching','14-vote-aggregation','15-ranking','16-failure-observability','17-kubernetes'];
  const storage = {
    get(key) { try { return localStorage.getItem(key); } catch (_) { return null; } },
    set(key, value) { try { localStorage.setItem(key, value); } catch (_) {} }
  };
  function readSet() {
    try {
      const values = JSON.parse(storage.get(readKey) || '[]');
      return new Set(Array.isArray(values) ? values.filter(value => lessons.includes(value)) : []);
    } catch (_) { return new Set(); }
  }
  function syncRead() {
    const read = readSet();
    const label = document.getElementById('progress-label');
    if (label) label.textContent = `${read.size} / ${lessons.length} 읽음`;
    document.querySelectorAll('[data-read-indicator]').forEach(el => {
      const done = read.has(el.dataset.readIndicator);
      el.textContent = done ? '읽음 ✓' : '읽기 전';
      el.classList.toggle('is-read', done);
    });
    document.querySelectorAll('[data-mark-read]').forEach(button => {
      const done = read.has(button.dataset.markRead);
      button.setAttribute('aria-pressed', String(done));
      const label = button.querySelector('.read-button-label');
      if (label) label.textContent = done ? '읽음 완료 · 취소하기' : '읽음 표시';
    });
  }
  const savedTheme = storage.get(themeKey);
  if (savedTheme === 'dark' || savedTheme === 'light') document.documentElement.dataset.theme = savedTheme;
  document.getElementById('theme-toggle')?.addEventListener('click', () => {
    const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    storage.set(themeKey, next);
  });
  document.querySelectorAll('[data-mark-read]').forEach(button => button.addEventListener('click', () => {
    const read = readSet();
    const slug = button.dataset.markRead;
    if (read.has(slug)) read.delete(slug); else read.add(slug);
    storage.set(readKey, JSON.stringify([...read]));
    syncRead();
  }));
  const search = document.getElementById('lesson-search');
  const filters = [...document.querySelectorAll('[data-filter]')];
  let activeFilter = 'all';
  function filterCards() {
    const term = (search?.value || '').trim().toLowerCase();
    let visible = 0;
    document.querySelectorAll('.lesson-card').forEach(card => {
      const show = (activeFilter === 'all' || card.dataset.category === activeFilter) && (!term || card.dataset.search.includes(term));
      card.hidden = !show;
      if (show) visible++;
    });
    const empty = document.getElementById('empty-state');
    if (empty) empty.hidden = visible !== 0;
  }
  search?.addEventListener('input', filterCards);
  filters.forEach(button => button.addEventListener('click', () => {
    activeFilter = button.dataset.filter;
    filters.forEach(item => item.classList.toggle('is-active', item === button));
    filterCards();
  }));
  syncRead();
})();
