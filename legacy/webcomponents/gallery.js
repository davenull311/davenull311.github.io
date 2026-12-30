// Filter in place so a checked control or paused animation keeps its state.
const filters = document.querySelector('#filters');
const buttons = filters.querySelectorAll('button');
const examples = document.querySelectorAll('.gallery article');

function showCategory(selected) {
    const category = selected.textContent;
    let count = 0;
    for (const button of buttons) {
        button.setAttribute('aria-pressed', String(button === selected));
    }
    for (const example of examples) {
        example.hidden = category !== 'All' && category !== example.dataset.category;
        if (!example.hidden) count++;
    }
    filters.querySelector('[role="status"]').textContent = count + ' examples';
}

for (const button of buttons) {
    button.addEventListener('click', () => showCategory(button));
}
showCategory(buttons[0]);
filters.hidden = false;
