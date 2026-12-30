// This is a local skills explorer. Commands only look up existing catalog
// entries. No shell, network or HTML evaluation is involved.
const terminal = document.querySelector('.terminal');
const output = terminal.querySelector('#output');
const input = terminal.querySelector('input');

// Preserve display casing while accepting Python, python, C# and REST APIs.
const skills = new Map();
for (const entry of document.querySelectorAll('.catalog details')) {
  const name = entry.querySelector('strong').textContent;
  skills.set(name.toLowerCase(), {name, work: entry.querySelector('.work').textContent});
}

function printLine(text) {
  const line = document.createElement('p');
  line.textContent = text;
  output.append(line);
  // Keep long sessions inexpensive and make the newest response visible.
  if (output.childElementCount > 60) output.firstElementChild.remove();
  output.scrollTop = output.scrollHeight;
}

function runCommand(value) {
  const command = value.trim();
  if (!command) return;
  const normalized = command.toLowerCase();
  if (normalized === 'clear') {
    output.replaceChildren();
    return;
  }

  printLine('$ ' + command);
  const query = /^show projects --skill=(.+)$/i.exec(command);
  if (normalized === 'help') {
    printLine('Try list skills, show projects --skill=Python or clear.');
  } else if (normalized === 'list skills') {
    printLine(Array.from(skills.values(), skill => skill.name).join(', '));
  } else if (query) {
    const skill = skills.get(query[1].trim().toLowerCase());
    printLine(skill ? skill.name + ' · ' + skill.work : 'Unknown skill. Try list skills.');
  } else {
    printLine('Unknown command. Try help.');
  }
}

// Native form submission works with Enter, mobile keyboards and the Run button.
terminal.querySelector('form').addEventListener('submit', event => {
  event.preventDefault();
  runCommand(input.value);
  input.value = '';
  input.focus();
});
for (const button of terminal.querySelectorAll('[data-command]')) {
  button.addEventListener('click', () => runCommand(button.dataset.command));
}
printLine('Explore my skills. Type a command or try an example below.');
terminal.hidden = false;
