// SPDX-FileCopyrightText: 2026 aulait91
// SPDX-License-Identifier: MIT

"use strict";

// KWin exposes a transform signal, but no readable transform property on LogicalOutput.
let panel = null;
let layout = null;
let rotation = null;
const saved = new Map();
const watched = new Set();

function rectangle(rect) {
    return {x: rect.x, y: rect.y, width: rect.width, height: rect.height};
}

function relative(rect, origin) {
    return {x: rect.x - origin.x, y: rect.y - origin.y,
        width: rect.width, height: rect.height};
}

function landscape(rect) {
    return rect.width > rect.height;
}

function closeEnough(first, second, tolerance) {
    return Math.abs(first.x - second.x) <= tolerance
        && Math.abs(first.y - second.y) <= tolerance
        && Math.abs(first.width - second.width) <= tolerance
        && Math.abs(first.height - second.height) <= tolerance;
}

function ordinary(window) {
    return window.output === panel && window.normalWindow && !window.specialWindow
        && !window.popupWindow && !window.transient && !window.inputMethod
        && !window.hidden && !window.minimized && !window.fullScreen
        && window.maximizeMode === 0 && !window.tile
        && window.moveable && !window.move && !window.resize;
}

function keyboardClient(windows) {
    // KWin owns keyboard occlusion and its own window geometry restoration.
    return windows.some(window => window.inputMethod && !window.hidden)
        ? workspace.activeWindow : null;
}

function fitSize(size, current, limit, minimum, maximum, tolerance) {
    if (size <= limit + tolerance && Math.abs(size - current) <= tolerance) {
        return size;
    }
    const fittingSize = size > limit + tolerance ? Math.floor(limit) : size;
    return Math.min(size, Math.max(minimum, Math.min(maximum, fittingSize)));
}

function fitFrame(window, frame, area, tolerance) {
    let {x, y, width, height} = frame;
    if (window.resizeable) {
        const minimum = window.minSize;
        const maximum = window.maxSize;
        const client = window.clientGeometry;
        const current = window.frameGeometry;
        const borderWidth = Math.max(0, current.width - client.width);
        const borderHeight = Math.max(0, current.height - client.height);
        width = fitSize(width, current.width, area.width,
            minimum.width + borderWidth, maximum.width + borderWidth, tolerance);
        height = fitSize(height, current.height, area.height,
            minimum.height + borderHeight, maximum.height + borderHeight, tolerance);
    }
    x = Math.max(area.x, Math.min(x, area.x + area.width - width));
    y = Math.max(area.y, Math.min(y, area.y + area.height - height));
    return {x, y, width, height};
}

function watchAdjustment(window) {
    if (watched.has(window)) {
        return;
    }
    watched.add(window);
    window.interactiveMoveResizeStarted.connect(() => saved.delete(window));
    window.outputChanged.connect(() => {
        if (!rotation && window.output !== panel) {
            saved.delete(window);
        }
    });
}

function captureRotation() {
    if (rotation || landscape(layout) === landscape(panel.geometry)) {
        return;
    }
    const windows = workspace.windowList();
    const activeInput = keyboardClient(windows);
    const frames = new Map();
    for (const window of windows) {
        if (ordinary(window) && window !== activeInput) {
            frames.set(window, relative(window.frameGeometry, layout));
        }
    }
    rotation = {from: layout, frames};
}

function adjustRotation(change, destination) {
    const returning = landscape(destination);
    const activeDesktop = workspace.currentDesktopForScreen(panel);
    const windows = workspace.windowList();
    const activeInput = keyboardClient(windows);
    const tolerance = 1 / panel.devicePixelRatio + 0.01;
    for (const window of windows) {
        const original = change.frames.get(window);
        if (!original || !ordinary(window) || window === activeInput) {
            continue;
        }
        const desktop = window.onAllDesktops || window.desktops.includes(activeDesktop)
            ? activeDesktop : window.desktops[0];
        if (!desktop) {
            continue;
        }
        const area = workspace.clientArea(KWin.MaximizeArea, panel, desktop);
        if (area.width <= 0 || area.height <= 0) {
            continue;
        }
        const current = rectangle(window.frameGeometry);
        let target = current;
        const previous = saved.get(window);
        if (returning && previous && closeEnough(previous.adjusted, original, tolerance * 2)) {
            const old = previous.original;
            target = {x: destination.x + old.x, y: destination.y + old.y,
                width: window.resizeable ? old.width : current.width,
                height: window.resizeable ? old.height : current.height};
        }
        const fitted = fitFrame(window, target, area, tolerance);
        if (closeEnough(fitted, current, tolerance)) {
            continue;
        }
        if (!returning) {
            // Keep only geometry actually requested by this script. KWin may restore it itself.
            saved.set(window, {original, adjusted: relative(fitted, destination)});
            watchAdjustment(window);
        }
        window.frameGeometry = fitted;
    }
    if (returning) {
        saved.clear();
    }
}

function outputConfigurationChanged() {
    const candidate = workspace.screens.find(screen => /^eDP-\d+$/.test(screen.name)) || null;
    if (candidate !== panel) {
        if (panel) {
            panel.transformChanged.disconnect(captureRotation);
        }
        panel = candidate;
        rotation = null;
        saved.clear();
        if (panel) {
            panel.transformChanged.connect(captureRotation);
        }
    }
    const change = rotation;
    rotation = null;
    layout = panel ? rectangle(panel.geometry) : null;
    if (change && landscape(change.from) !== landscape(layout)) {
        adjustRotation(change, layout);
    }
}

workspace.windowRemoved.connect(window => {
    saved.delete(window);
    watched.delete(window);
    if (rotation) {
        rotation.frames.delete(window);
    }
});
workspace.screensChanged.connect(outputConfigurationChanged);
outputConfigurationChanged();
