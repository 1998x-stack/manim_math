'use strict';
const search = document.querySelector('#search');
if (search) {
  const stage = document.querySelector('#stage');
  const domain = document.querySelector('#domain');
  const cards = [...document.querySelectorAll('.topic-card')];
  const count = document.querySelector('#result-count');
  const empty = document.querySelector('#no-results');
  const params = new URLSearchParams(location.search);
  search.value = params.get('q') || '';
  stage.value = params.get('stage') || '';
  domain.value = params.get('domain') || '';
  function filter() {
    const query = search.value.trim().toLocaleLowerCase();
    let shown = 0;
    for (const card of cards) {
      card.hidden = !(card.dataset.search.includes(query) && (!stage.value || card.dataset.stage === stage.value) && (!domain.value || card.dataset.domain === domain.value));
      if (!card.hidden) shown += 1;
    }
    count.textContent = `显示 ${shown} / ${cards.length} 个知识点`;
    empty.hidden = shown !== 0;
    const next = new URLSearchParams();
    if (query) next.set('q', search.value.trim());
    if (stage.value) next.set('stage', stage.value);
    if (domain.value) next.set('domain', domain.value);
    history.replaceState(null, '', location.pathname + (next.size ? '?' + next.toString() : ''));
  }
  search.addEventListener('input', filter);
  stage.addEventListener('change', filter);
  domain.addEventListener('change', filter);
  filter();
}
