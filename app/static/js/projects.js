// Combine exact tags, so "Java" never includes JavaScript. Read the actual
// badges once instead of keeping a second project database in the browser.
const filters = document.querySelector('#filters');
const cards = [...document.querySelectorAll('.project')].map(element => ({
  element,
  category: element.dataset.category,
  tech: Array.from(element.querySelectorAll('.stack li'), badge => badge.textContent),
}));
const category = filters.elements.category;
const technology = filters.elements.tech;

function applyFilters() {
  let count = 0;
  for (const card of cards) {
    const match = (!category.value || category.value === card.category) &&
      (!technology.value || card.tech.includes(technology.value));
    card.element.hidden = !match;
    if (match) count++;
  }
  filters.querySelector('output').value = count + ' of ' + cards.length + ' projects';
  document.querySelector('#no-results').hidden = count !== 0;
}

// Keep selections shareable without accumulating an entry for each change.
// Clear stale fragments when a selection could hide the bookmarked project.
function saveFilters() {
  applyFilters();
  const url = new URL(location.href);
  url.hash = '';
  for (const select of [category, technology]) {
    if (select.value) url.searchParams.set(select.name, select.value);
    else url.searchParams.delete(select.name);
  }
  history.replaceState(null, '', url);
}

function readFilters() {
  const url = new URL(location.href);
  for (const select of [category, technology]) {
    select.value = url.searchParams.get(select.name) || '';
    if (select.selectedIndex < 0) select.selectedIndex = 0;
  }
  applyFilters();
  // The return anchors embedded in the demos always win over conflicting
  // filters, including when a visitor follows a link within this document.
  const target = document.getElementById(url.hash.slice(1));
  if (target?.matches('.project[hidden]')) {
    category.value = technology.value = '';
    applyFilters();
    url.searchParams.delete('category');
    url.searchParams.delete('tech');
    history.replaceState(null, '', url);
    target.scrollIntoView();
  }
}

filters.addEventListener('change', saveFilters);
filters.addEventListener('reset', event => {
  event.preventDefault();
  category.value = technology.value = '';
  saveFilters();
});
window.addEventListener('hashchange', readFilters);
window.addEventListener('pageshow', readFilters);
filters.hidden = false;
readFilters();
