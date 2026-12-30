// Reveal only the selected panel. Both the path chooser and each diagram
// use native buttons with aria-controls so Enter and Space work by default.
function connectSteps(group, onSelect) {
  const buttons = [...group.querySelectorAll('button')];
  function select(active) {
    buttons.forEach((button, index) => {
      const selected = index === active;
      button.setAttribute('aria-pressed', String(selected));
      document.getElementById(button.getAttribute('aria-controls')).hidden = !selected;
    });
    onSelect?.(active, buttons.length);
  }
  buttons.forEach((button, index) => button.addEventListener('click', () => select(index)));
  select(0);
  group.hidden = false;
  return select;
}

for (const path of document.querySelectorAll('.path')) {
  path.querySelector('h3').hidden = true;
  const next = path.querySelector('.next');
  let following;
  const select = connectSteps(path.querySelector('.nodes'), (index, length) => {
    following = (index + 1) % length;
    next.textContent = following === 0 ? 'Start again ↻' : 'Next step →';
  });
  next.addEventListener('click', () => select(following));
  next.hidden = false;
}
connectSteps(document.querySelector('.path-switch'));

// All values are fictional aggregate MB/s. Each worker can consume up to
// 100 MB/s. A supply limit only constrains throughput once demand reaches it.
const scenarios = {
  shared: [2000, 1500, 1000],
  busy: [600, 1500, 1800],
  link: [2000, 400, 1800],
};
const workers = document.querySelector('#workers');
const scenario = document.querySelector('#scenario');
const meters = document.querySelectorAll('.meters meter');
const format = new Intl.NumberFormat('en-US', {maximumFractionDigits: 1});

function estimate() {
  const count = workers.valueAsNumber;
  const demand = count * 100;
  const limits = scenarios[scenario.value];
  const ceiling = Math.min(...limits);
  const throughput = Math.min(demand, ceiling);
  const resource = ['Compute', 'Network', 'Storage'][limits.indexOf(ceiling)];
  const diagnosis = demand < ceiling ? 'All requests fit.' : resource + ' is at capacity.';

  document.querySelector('#worker-count').value = count;
  [demand, ...limits].forEach((value, i) => {
    const meter = meters[i];
    meter.value = value;
    meter.previousElementSibling.textContent = format.format(value) + ' MB/s';
    meter.parentElement.classList.toggle('limiting', i > 0 && value === throughput);
  });
  document.querySelector('.estimate').textContent =
    diagnosis + ' Estimated throughput is ' + format.format(throughput) +
    ' MB/s total, or ' + format.format(throughput / count) + ' MB/s per worker.';
}

workers.addEventListener('input', estimate);
scenario.addEventListener('change', estimate);
window.addEventListener('pageshow', estimate);
estimate();
document.querySelector('.model').hidden = false;
