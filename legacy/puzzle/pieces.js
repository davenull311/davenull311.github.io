/**
 * Jigsaw geometry is expressed in cells, never viewport pixels. Each cell
 * spans [0, 1] on both axes. Resizing a display thus changes only the drawing
 * transform, never the solved state, target positions or shape of a piece.
 */
function tab() {
    // Offset the neck slightly and choose whether the tab points in or out.
    return { center: .37 + Math.random() * .26, depth: Math.random() < .5 ? -.2 : .2 };
}

/** Draw a horizontal edge in local coordinates, then turn it onto a side. */
function edge(path, joint, transform, reverse) {
    // addPath would begin a separate subpath for each side, leaving the
    // center hollow. Map the control points into the same path instead.
    function point(x, y) {
        return [transform.a * x + transform.c * y + transform.e,
                transform.b * x + transform.d * y + transform.f];
    }
    if (joint) {
        // Adjacent pieces traverse the same seam in opposite directions.
        // Reflect both axes so the two Bézier curves coincide exactly.
        const x = reverse ? 1 - joint.center : joint.center;
        const y = reverse ? -joint.depth : joint.depth;
        path.lineTo(...point(x - .075, 0));
        path.bezierCurveTo(...point(x - .075, y * .25), ...point(x - .19, y), ...point(x, y));
        path.bezierCurveTo(...point(x + .19, y), ...point(x + .075, y * .25), ...point(x + .075, 0));
    }
    path.lineTo(...point(1, 0));
}

/** Build one closed outline. Keep the four sides in a single subpath so
 * clipping includes the center as well as each protruding tab. */
function outline(top, right, bottom, left) {
    const path = new Path2D();
    path.moveTo(0, 0);
    edge(path, top, new DOMMatrix(), false);
    edge(path, right, new DOMMatrix([0, 1, -1, 0, 1, 0]), false);
    edge(path, bottom, new DOMMatrix([-1, 0, 0, -1, 1, 1]), true);
    edge(path, left, new DOMMatrix([0, -1, 1, 0, 0, 1]), true);
    path.closePath();
    return path;
}

/** Keep pieces in solution order. Only the tray's array of IDs is shuffled. */
export function makePieces(size) {
    const pieces = [];
    for (let id = 0; id < size * size; id++) {
        const row = Math.floor(id / size);
        const col = id % size;
        const right = col === size - 1 ? null : tab();
        const bottom = row === size - 1 ? null : tab();
        const shape = outline(
            pieces[id - size]?.bottom, right, bottom, col ? pieces[id - 1].right : null
        );
        const target = new Path2D();
        target.addPath(shape, new DOMMatrix().translate(col, row));
        pieces.push({ id, row, col, right, bottom, shape, target, placed: false });
    }
    return pieces;
}

/** Center-crop the source only once per frame. Both the board and all visible
 * thumbnails sample this same square, even as a live video changes. */
export function capture(frame, source) {
    const width = source.videoWidth || source.naturalWidth;
    const height = source.videoHeight || source.naturalHeight;
    const side = Math.min(width, height);
    if (!side) return;
    const context = frame.getContext('2d');
    // Transparent pixels in a new photo must never reveal a previous frame.
    context.clearRect(0, 0, frame.width, frame.height);
    context.drawImage(source, (width - side) / 2, (height - side) / 2,
        side, side, 0, 0, frame.width, frame.height);
}

/** Rebuild these compound paths only when a piece is placed. Video frames
 * reuse the paths, so even a 400-piece puzzle takes at most two image draws
 * on the board. A finished board has no visible seams. */
export function boardPaths(pieces) {
    const solved = new Path2D();
    const seams = new Path2D();
    let remaining = 0;
    for (const piece of pieces) {
        if (piece.placed) solved.addPath(piece.target);
        else {
            seams.addPath(piece.target);
            remaining++;
        }
    }
    return { solved, seams, remaining };
}

export function drawBoard(canvas, frame, paths, size, guide) {
    const { solved, seams, remaining } = paths;
    const ctx = canvas.getContext('2d');
    const scale = canvas.width / size;
    ctx.setTransform(scale, 0, 0, scale, 0, 0);
    ctx.clearRect(0, 0, size, size);
    if (guide || !remaining) {
        ctx.globalAlpha = remaining ? .46 : 1;
        ctx.drawImage(frame, 0, 0, size, size);
        ctx.globalAlpha = 1;
    }
    if (!remaining) return;
    ctx.save();
    ctx.clip(solved);
    ctx.drawImage(frame, 0, 0, size, size);
    ctx.restore();
    ctx.strokeStyle = '#25345499';
    ctx.lineWidth = 1.4 * size / canvas.clientWidth;
    ctx.stroke(seams);
}

export function drawPiece(canvas, frame, piece, size) {
    const ctx = canvas.getContext('2d');
    // Leave room around each piece for its four possible tabs.
    const scale = canvas.width / 1.55;
    const margin = (canvas.width - scale) / 2;
    ctx.setTransform(scale, 0, 0, scale, margin, margin);
    ctx.clearRect(-.3, -.3, 1.6, 1.6);
    ctx.save();
    ctx.clip(piece.shape);
    ctx.drawImage(frame, -piece.col, -piece.row, size, size);
    ctx.restore();
    ctx.strokeStyle = '#17223d88';
    ctx.lineWidth = 3 / scale;
    ctx.stroke(piece.shape);
}
