import { boardPaths, capture, drawBoard, drawPiece, makePieces } from './pieces.js';

const byId = id => document.getElementById(id);
const board = byId('puzzleCanvas');
const targets = byId('targets');
const tray = byId('tray');
const status = byId('status');
const settings = byId('settings');
const setup = byId('setup');
const compact = matchMedia('(max-width: 46rem)');
const frame = document.createElement('canvas');
frame.width = frame.height = board.width = board.height = 1080;

const click = new Audio('sounds/click.wav');
const win = new Audio('sounds/win.wav');
function play(sound) {
    if (!byId('sound').checked) return;
    sound.volume = .2;
    sound.currentTime = 0;
    // Browser media policies must never block a move or completion.
    sound.play().catch(() => {});
}

// IDs are row-major solution indices. Keep only unplaced IDs in the tray.
// Rebuilding a page of thumbnails never changes the board or the timer.
let size = 3;
let pieces = [];
let paths;
let remaining = [];
let page = 0;
let selected = null;
let drag = null;
let started;
let timer;
let camera;
let animation;
let pending;

function updateTime() {
    const seconds = Math.floor((performance.now() - started) / 1000);
    const pad = n => String(n).padStart(2, '0');
    byId('time').textContent = pad(Math.floor(seconds / 60)) + ':' + pad(seconds % 60);
}

function draw() {
    if (!paths) return;
    drawBoard(board, frame, paths, size, byId('guide').checked);
    for (const canvas of tray.querySelectorAll('canvas')) {
        drawPiece(canvas, frame, pieces[canvas.parentElement.dataset.id], size);
    }
}

function showTray() {
    const count = compact.matches ? 3 : 9;
    const pages = Math.max(1, Math.ceil(remaining.length / count));
    page = Math.min(page, pages - 1);
    byId('previous').disabled = page === 0;
    byId('next').disabled = page === pages - 1;
    byId('page').textContent = (page + 1) + ' / ' + pages;
    byId('progress').textContent = (pieces.length - remaining.length) + ' / ' + pieces.length + ' placed';
    tray.replaceChildren();
    for (const id of remaining.slice(page * count, (page + 1) * count)) {
        const button = document.createElement('button');
        const canvas = document.createElement('canvas');
        canvas.width = canvas.height = 256;
        button.dataset.id = id;
        button.setAttribute('aria-label', 'Piece ' + (id + 1));
        button.setAttribute('aria-pressed', String(id === selected));
        button.append(canvas);
        tray.append(button);
    }
    draw();
}

function focusCell(id) {
    // One tab stop for the whole board, even with 400 destinations.
    targets.querySelector('[tabindex="0"]').tabIndex = -1;
    const cell = targets.children[id];
    cell.tabIndex = 0;
    cell.focus();
}

function choose(id) {
    selected = id;
    targets.querySelector('.hint')?.classList.remove('hint');
    byId('hint').disabled = id === null;
    for (const button of tray.children) {
        button.setAttribute('aria-pressed', String(Number(button.dataset.id) === id));
    }
    if (id === null) return;
    if (started === undefined) {
        started = performance.now();
        timer = setInterval(updateTime, 250);
    }
    status.textContent = 'Piece ' + (id + 1) + ' selected. Choose a spot on the board.';
}

function startGame(source) {
    stopCamera();
    clearInterval(timer);
    started = undefined;
    byId('time').textContent = '00:00';
    size = Number(byId('difficulty').value);
    byId('level').textContent = byId('difficulty').selectedOptions[0].text;
    byId('result').hidden = true;
    pieces = makePieces(size);
    paths = boardPaths(pieces);
    remaining = pieces.map(piece => piece.id);
    // Fisher–Yates gives every possible tray order equal probability.
    for (let i = remaining.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [remaining[i], remaining[j]] = [remaining[j], remaining[i]];
    }
    targets.replaceChildren();
    targets.style.setProperty('--size', size);
    for (const piece of pieces) {
        const cell = document.createElement('button');
        cell.tabIndex = piece.id === 0 ? 0 : -1;
        cell.dataset.id = piece.id;
        cell.setAttribute('aria-label', 'Row ' + (piece.row + 1) + ', column ' + (piece.col + 1));
        targets.append(cell);
    }
    page = 0;
    choose(null);
    capture(frame, source);
    showTray();
    if (source instanceof HTMLVideoElement) runCamera(source);
    status.textContent = 'Drag a piece onto the board, or tap a piece and then its spot.';
}

function place(cell, keyboard) {
    if (!remaining.length) return;
    if (selected === null) {
        status.textContent = 'Select a piece from the tray first.';
        return;
    }
    if (!cell || Number(cell.dataset.id) !== selected) {
        status.textContent = 'That piece fits elsewhere. Try again or use Hint.';
        return;
    }
    pieces[selected].placed = true;
    paths = boardPaths(pieces);
    cell.setAttribute('aria-label', cell.getAttribute('aria-label') + ', filled');
    remaining.splice(remaining.indexOf(selected), 1);
    choose(null);
    showTray();
    if (remaining.length) {
        play(click);
        status.textContent = 'It fits! ' + remaining.length + ' left.';
        if (keyboard) tray.firstElementChild.focus();
    } else {
        clearInterval(timer);
        updateTime();
        stopCamera();
        play(win);
        status.textContent = 'Puzzle complete in ' + byId('time').textContent + '! Choose New game to play again.';
        byId('result').hidden = false;
        byId('result').querySelector('p').textContent = pieces.length + ' pieces in ' + byId('time').textContent;
        if (keyboard) byId('again').focus();
    }
}

function changePage(delta) {
    choose(null);
    page += delta;
    showTray();
    status.textContent = 'Choose a piece on this page.';
}
byId('previous').onclick = () => changePage(-1);
byId('next').onclick = () => changePage(1);
byId('guide').onchange = draw;
byId('hint').onclick = () => {
    if (selected === null) return;
    const { row, col } = pieces[selected];
    targets.children[selected].classList.add('hint');
    status.textContent = 'Try row ' + (row + 1) + ', column ' + (col + 1) + '.';
    focusCell(selected);
};

// Native clicks cover tap, mouse and assistive technology. Move keyboard
// focus to the board after selection to avoid tabbing through the entire tray.
tray.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (!button) return;
    choose(Number(button.dataset.id));
    if (event.detail === 0) focusCell(Number(targets.querySelector('[tabindex="0"]').dataset.id));
});
targets.addEventListener('click', event => {
    if (!event.target.matches('button')) return;
    const keyboard = event.detail === 0;
    place(keyboard ? event.target : destination(event), keyboard);
});
targets.addEventListener('keydown', event => {
    const { row, col, id } = pieces[event.target.dataset.id];
    const moves = {
        ArrowLeft: col > 0 ? -1 : 0,
        ArrowRight: col < size - 1 ? 1 : 0,
        ArrowUp: row > 0 ? -size : 0,
        ArrowDown: row < size - 1 ? size : 0,
    };
    if (Object.hasOwn(moves, event.key)) {
        event.preventDefault();
        focusCell(id + moves[event.key]);
    }
});

// A curved tab can extend into the neighboring button. Accept a pointer
// inside the selected piece's true outline as well as its rectangular cell.
// Canvas hit tests take backing-store pixels, not viewport coordinates.
function destination({ clientX, clientY }) {
    const cell = document.elementFromPoint(clientX, clientY)?.closest('#targets button');
    if (!cell || selected === null) return cell;
    const rect = board.getBoundingClientRect();
    const x = (clientX - rect.left) * board.width / rect.width;
    const y = (clientY - rect.top) * board.height / rect.height;
    return board.getContext('2d').isPointInPath(pieces[selected].target, x, y)
        ? targets.children[selected] : cell;
}

// Capture on the piece, not the document. Short gestures still generate a
// normal click. The ghost is transparent to hit testing, so elementFromPoint
// finds the actual destination even after the pointer leaves the tray.
function cancelDrag() {
    drag?.ghost?.remove();
    targets.querySelector('.over')?.classList.remove('over');
    drag = null;
}
tray.addEventListener('pointerdown', event => {
    const button = event.target.closest('button');
    if (!button || !event.isPrimary || event.button !== 0) return;
    button.setPointerCapture(event.pointerId);
    drag = { button, pointer: event.pointerId, x: event.clientX, y: event.clientY };
});
tray.addEventListener('pointermove', event => {
    if (event.pointerId !== drag?.pointer) return;
    const { clientX: x, clientY: y } = event;
    if (!drag.ghost) {
        if (Math.hypot(x - drag.x, y - drag.y) < 6) return;
        choose(Number(drag.button.dataset.id));
        const ghost = document.createElement('canvas');
        ghost.width = ghost.height = 256;
        ghost.className = 'dragging';
        ghost.style.width = ghost.style.height = Math.max(60, board.clientWidth / size * 1.55) + 'px';
        drawPiece(ghost, frame, pieces[selected], size);
        document.body.append(ghost);
        drag.ghost = ghost;
    }
    drag.ghost.style.left = x + 'px';
    drag.ghost.style.top = y + 'px';
    targets.querySelector('.over')?.classList.remove('over');
    destination(event)?.classList.add('over');
});
tray.addEventListener('pointerup', event => {
    if (event.pointerId !== drag?.pointer || !drag.ghost) return;
    const cell = destination(event);
    cancelDrag();
    if (cell) place(cell, false);
});
tray.addEventListener('lostpointercapture', cancelDrag);
window.addEventListener('keydown', event => {
    if (event.key !== 'Escape' || settings.open || selected === null) return;
    cancelDrag();
    tray.querySelector('[aria-pressed="true"]')?.focus();
    choose(null);
    status.textContent = 'Selection cleared.';
});
// Recalculate seam thickness even when a resize stays within one breakpoint.
new ResizeObserver(draw).observe(board);
compact.addEventListener('change', () => {
    cancelDrag();
    page = Math.floor(Math.max(0, remaining.indexOf(selected)) / (compact.matches ? 3 : 9));
    showTray();
});

// Still images redraw only on interaction. Video refreshes at most 24 fps.
// When the camera stops, the last captured frame remains playable.
function release(video) {
    for (const track of video?.srcObject?.getTracks() ?? []) track.stop();
    if (video) video.srcObject = null;
}
function stopCamera() {
    cancelAnimationFrame(animation);
    release(camera);
    camera = null;
    byId('stop').hidden = true;
}
function freezeCamera() {
    if (!camera) return;
    stopCamera();
    status.textContent = 'Camera stopped. Keep playing with the last picture.';
}
function runCamera(video) {
    camera = video;
    byId('stop').hidden = false;
    video.srcObject.getVideoTracks()[0].addEventListener('ended', freezeCamera, { once: true });
    let last = 0;
    function refresh(now) {
        if (camera !== video) return;
        if (now - last >= 1000 / 24 && video.readyState >= 2) {
            capture(frame, video);
            draw();
            last = now;
        }
        animation = requestAnimationFrame(refresh);
    }
    animation = requestAnimationFrame(refresh);
}
byId('stop').onclick = freezeCamera;

// The current game survives a denied permission, bad image or cancelled
// dialog. getUserMedia cannot be aborted, so release a late stream explicitly.
function cancelRequest() {
    release(pending?.video);
    pending = null;
    byId('start').disabled = false;
}
async function loadSource(request) {
    const choice = setup.elements.source.value;
    if (choice === 'camera') {
        if (!navigator.mediaDevices?.getUserMedia) {
            throw new Error('Camera access needs HTTPS or localhost. Choose a photo instead.');
        }
        const video = document.createElement('video');
        video.muted = true;
        video.playsInline = true;
        request.video = video;
        try {
            video.srcObject = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
            if (pending !== request) return release(video);
            await video.play();
            return video;
        } catch {
            throw new Error('Camera unavailable. Check permissions or choose a photo.');
        }
    }
    let image = setup.querySelector('input:checked + img');
    let url;
    if (choice === 'file') {
        const file = byId('photo').files[0];
        if (!file) throw new Error('Choose a photo first.');
        image = new Image();
        url = URL.createObjectURL(file);
        image.src = url;
    }
    try {
        await image.decode();
        return image;
    } catch {
        throw new Error('Could not open this picture. Choose another photo.');
    } finally {
        if (url) URL.revokeObjectURL(url);
    }
}

async function begin() {
    const request = {};
    pending = request;
    byId('start').disabled = true;
    byId('error').textContent = '';
    try {
        const source = await loadSource(request);
        if (pending !== request) return;
        startGame(source);
        pending = null; // Ownership of a successful stream passes to runCamera.
        settings.close();
    } catch (error) {
        if (pending !== request) return;
        release(request.video);
        pending = null;
        byId('error').textContent = error.message;
        if (!settings.open) status.textContent = error.message + ' Select New game to retry.';
    } finally {
        if (!pending) byId('start').disabled = false;
    }
}
byId('new-game').onclick = () => {
    byId('error').textContent = '';
    settings.showModal();
};
byId('again').onclick = () => byId('new-game').click();
byId('cancel').onclick = () => settings.close();
settings.addEventListener('close', cancelRequest);
setup.onchange = event => {
    cancelRequest();
    if (event.target === byId('photo')) setup.elements.source.value = 'file';
};
setup.onsubmit = event => {
    event.preventDefault();
    begin();
};
window.addEventListener('pagehide', () => {
    cancelRequest();
    freezeCamera();
});

// Never prompt for permission on load, including after a form-state restore.
setup.reset();
begin();
