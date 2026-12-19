// SPDX-License-Identifier: GPL-3.0-only
// Shared between the battle, Aslain's preview and the offline editor (Gameface ES5).
(function () {
    'use strict';
    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)');
    var metricsByKey = {}, metricKeys = [];
    var spritesByKey = {}, spriteKeys = [];

    function measure(ctx, text, font, px) {
        var key = font + ':' + text;
        if (metricsByKey[key]) return metricsByKey[key];
        ctx.font = font;
        ctx.textBaseline = 'top';
        var metrics = ctx.measureText(text);
        // Do not cache an unloaded font's estimated metrics.
        if (!metrics.width) return {width: text.length * px * 0.6};
        if (metricKeys.length === 96) delete metricsByKey[metricKeys.shift()];
        metricKeys.push(key);
        metricsByKey[key] = metrics;
        return metrics;
    }

    function line(ctx, s, time) {
        var separate = time && s.split;
        var size = separate ? s.timeSize : s.size;
        var weight = separate ? s.timeWeight : s.weight;
        var value = time ? s.time : s.dispersion;
        var family = s.font === 'Condensed' ? 'PFDINMax, "Arial Narrow", sans-serif' :
            s.font === 'Mono' ? 'monospace' : 'Warhelios, sans-serif';
        var font = weight + ' ' + size + 'px ' + family;
        var label = s.minimalLabels ? (time ? 'AIM' : 'DISP') : '';
        var labelSize = s.labelSize ? Math.max(8, Math.round(s.labelSize)) : Math.max(8, Math.round(size * 0.45));
        var labelFont = '600 ' + labelSize + 'px ' + family;
        var metrics = measure(ctx, value, font, size);
        var labelWidth = 0;
        if (label) {
            if (labelSize < 20) {
                var hiSize = labelSize * 4;
                labelWidth = s.labelGap + measure(ctx, label, '600 ' + hiSize + 'px ' + family, hiSize).width / 4;
            } else {
                labelWidth = s.labelGap + measure(ctx, label, labelFont, labelSize).width;
            }
        }
        return {value: value, font: font, size: size, weight: weight, family: family,
            label: label, labelFamily: family, labelFont: labelFont,
            labelSize: labelSize, metrics: metrics, width: metrics.width + labelWidth,
            time: time, alpha: separate ? s.timeAlpha : s.alpha, x: 0, y: 0};
    }

    // Geometry is recomputed only on new samples, not on animation frames. The first
    // row remains the saved anchor, including when a second value becomes hidden.
    function layout(canvas, ctx, s) {
        var lines = [];
        if (s.dispersion) lines.push(line(ctx, s, false));
        if (s.time) lines.push(line(ctx, s, true));
        if (s.reverse) lines.reverse();
        var a = lines[0], b = lines[1];
        var row = s.layout === 'Horizontal' || (s.layout === 'Auto' && (s.style === 'Arc' || s.style === 'Ribbon'));
        var size = b ? Math.max(a.size, b.size) : a.size;
        var gap = Math.max(size * 0.45, s.outlineWidth + 4) + s.labelGap;
        var width = b ? (row ? a.width + gap + b.width : Math.max(a.width, b.width)) : a.width;
        var top = -(row ? size : a.size) * 0.6;
        var bottom = -top;
        a.x = -width / 2;
        if (b) {
            if (row) b.x = width / 2 - b.width;
            else {
                b.x = -width / 2;
                b.y = Math.max((a.size + b.size) * 0.55 + s.outlineWidth, (s.referenceHeight || canvas.height) * s.spacing);
                bottom = b.y + b.size * 0.6;
                if (s.style !== 'Minimal') {
                    a.x = -a.width / 2;
                    b.x = -b.width / 2;
                }
            }
        }
        if (s.style === 'Bracket' || (s.style === 'Minimal' && s.time)) {
            // Keep the bracket height and anchor while centering it on the visible digits.
            var halfHeight = (bottom - top) / 2;
            top = Infinity;
            bottom = -Infinity;
            for (var i = 0; i < lines.length; i++) {
                var l = lines[i], origin = Math.round(l.y - l.size / 2);
                var metrics = l.metrics;
                // Older Gameface canvases only expose width.
                var measured = metrics.actualBoundingBoxDescent + metrics.actualBoundingBoxAscent > 0;
                top = Math.min(top, origin - (measured ? metrics.actualBoundingBoxAscent : 0));
                bottom = Math.max(bottom, origin + (measured ? metrics.actualBoundingBoxDescent : l.size * 0.75));
            }
            if (s.style === 'Bracket') {
                var center = (top + bottom) / 2;
                halfHeight = Math.max(halfHeight, (bottom - top) / 2 + s.outlineWidth / 2);
                top = center - halfHeight;
                bottom = center + halfHeight;
            } else {
                var overhang = Math.max(1, Math.round(size * 0.08));
                top -= overhang;
                bottom += overhang;
            }
        }
        var maxH = size;
        if (a.label) maxH = Math.max(maxH, a.labelSize);
        if (b && b.label) maxH = Math.max(maxH, b.labelSize);
        var haloPad = s.shadow && s.shadowAlpha ? Math.max(8, Math.min(14, Math.round(maxH * 0.4))) : 0;
        var pad = 6 + Math.ceil(s.outlineWidth + maxH * 0.12) + (haloPad ? haloPad + 8 : 0);
        var extra = Math.max(8, maxH * 0.4);
        var half = width / 2 + pad + extra;
        var labelOver = Math.max(0, (maxH - size) * 0.5);
        var above = pad - top + labelOver + (s.style === 'Arc' && s.time ? width * 0.15 + extra : extra);
        var below = bottom + labelOver + pad + extra;
        var scale = Math.min(1, canvas.width / (2 * half), canvas.height / (above + below));
        var x = Math.round(canvas.width * (0.5 + s.x));
        var y = Math.round(canvas.height * (0.5 + s.y));
        x = Math.max(half * scale, Math.min(canvas.width - half * scale, x));
        y = Math.max(above * scale, Math.min(canvas.height - below * scale, y));
        return {lines: lines, width: width, top: top, bottom: bottom, size: size,
            x: x, y: y, scale: scale, box: {
                left: Math.max(0, Math.floor(x - half * scale)), top: Math.max(0, Math.floor(y - above * scale)),
                right: Math.min(canvas.width, Math.ceil(x + half * scale)),
                bottom: Math.min(canvas.height, Math.ceil(y + below * scale))}};
    }

    function glyph(ctx, s, value, font, size, x, y, color, alpha, width, shadow) {
        ctx.font = font;
        x = Math.round(x);
        y = Math.round(y - size / 2);
        if (shadow && s.shadowAlpha) {
            ctx.fillStyle = '#000000';
            ctx.strokeStyle = '#000000';
            ctx.lineJoin = ctx.lineCap = 'round';
            ctx.globalAlpha = alpha * s.shadowAlpha * 0.5;
            ctx.lineWidth = width + 6;
            ctx.strokeText(value, x, y);
            ctx.globalAlpha = alpha * s.shadowAlpha * 0.65;
            ctx.lineWidth = width + 3;
            ctx.strokeText(value, x, y);
        }
        if (width && s.outlineAlpha) {
            ctx.globalAlpha = alpha * s.outlineAlpha;
            ctx.strokeStyle = s.outline;
            ctx.lineWidth = width;
            ctx.strokeText(value, x, y);
        }
        ctx.globalAlpha = alpha;
        ctx.fillStyle = color;
        ctx.fillText(value, x, y);
    }

    function decoration(ctx, s, g, accent, progress, alpha) {
        var w = g.width / 2, t = g.top, b = g.bottom;
        var d = Math.max(5, g.size * 0.3), thickness = Math.max(2, g.size * 0.12);
        ctx.globalAlpha = alpha;
        ctx.strokeStyle = ctx.fillStyle = accent;
        ctx.lineWidth = thickness;
        if (s.style === 'Bracket') {
            ctx.beginPath();
            for (var side = -1; side <= 1; side += 2) {
                var edge = side * (w + d);
                ctx.moveTo(side * w, t - 2);
                ctx.lineTo(edge, t - 2);
                ctx.lineTo(edge, b + 2);
                ctx.lineTo(side * w, b + 2);
            }
            ctx.stroke();
        } else if (s.style === 'Ribbon') {
            ctx.globalAlpha = alpha * 0.78;
            ctx.fillStyle = '#10181C';
            ctx.beginPath();
            ctx.moveTo(-w - d, b + d);
            ctx.lineTo(-w - 2, t - d);
            ctx.lineTo(w + d, t - d);
            ctx.lineTo(w + 2, b + d);
            ctx.closePath();
            ctx.fill();
            ctx.globalAlpha = alpha;
        }
        if (!s.time || s.style === 'Classic' || s.style === 'Bracket') return;
        for (var layer = 0; layer < 2; layer++) {
            var fraction = layer ? progress : 1;
            ctx.strokeStyle = layer ? accent : '#435257';
            ctx.beginPath();
            if (s.style === 'Arc') {
                var radius = w * 2;
                ctx.arc(0, t - d - radius, radius, Math.PI * 2 / 3, Math.PI * (2 - fraction) / 3, true);
            } else if (s.style === 'Minimal') {
                ctx.moveTo(-w - d, b);
                ctx.lineTo(-w - d, b - (b - t) * fraction);
            } else {
                ctx.moveTo(-w, b + d);
                ctx.lineTo(w * (2 * fraction - 1), b + d);
            }
            ctx.stroke();
        }
    }

    function clear(ch) {
        var box = ch.box;
        if (box) ch.ctx.clearRect(box.left, box.top, box.right - box.left, box.bottom - box.top);
        ch.box = null;
    }

    function blend(a, b, t) {
        if (a === b || t >= 1) return b;
        var v = 0;
        for (var i = 1; i < 7; i += 2) {
            var first = parseInt(a.substr(i, 2), 16);
            var last = parseInt(b.substr(i, 2), 16);
            v = v * 256 + Math.round(first + (last - first) * t);
        }
        return '#' + (0x1000000 + v).toString(16).slice(1);
    }

    // Gameface's <18px bitmap glyph renderer leaks a faint tinted quad behind each character.
    // Rasterize small labels at 4x (SDF >= 32px) and box-downsample 4x -> 2x -> 1x for crisp AA.
    function labelSprite(doc, text, family, size, color) {
        if (!doc || !doc.createElement) return null;
        var key = text + '|' + size + '|' + family + '|' + color;
        if (spritesByKey[key]) return spritesByKey[key];
        var hiSize = size * 4;
        var hiFont = '600 ' + hiSize + 'px ' + family;
        var hi = doc.createElement('canvas');
        var hctx = hi.getContext && hi.getContext('2d');
        if (!hctx) return null;
        hctx.font = hiFont;
        hctx.textBaseline = 'top';
        var measured = hctx.measureText(text);
        var measuredWidth = measured.width || text.length * hiSize * 0.6;
        var w1 = Math.max(1, Math.ceil(measuredWidth / 4) + 2);
        var h1 = Math.max(1, Math.ceil(size * 1.4) + 2);
        var w2 = w1 * 2, h2 = h1 * 2;
        var w4 = w1 * 4, h4 = h1 * 4;
        hi.width = w4;
        hi.height = h4;
        hctx.clearRect(0, 0, w4, h4);
        hctx.font = hiFont;
        hctx.textAlign = 'left';
        hctx.textBaseline = 'top';
        hctx.fillStyle = color;
        hctx.fillText(text, 4, 4);
        var mid = doc.createElement('canvas');
        mid.width = w2;
        mid.height = h2;
        var mctx = mid.getContext('2d');
        mctx.clearRect(0, 0, w2, h2);
        mctx.drawImage(hi, 0, 0, w4, h4, 0, 0, w2, h2);
        var sprite = {canvas: mid, sw: w2, sh: h2, w: w1, h: h1};
        if (measured.width) {
            if (spriteKeys.length === 24) delete spritesByKey[spriteKeys.shift()];
            spriteKeys.push(key);
            spritesByKey[key] = sprite;
        }
        return sprite;
    }

    function ensureBuffer(buf, w, h) {
        if (buf.canvas.width < w || buf.canvas.height < h) {
            buf.canvas.width = Math.max(buf.canvas.width, w);
            buf.canvas.height = Math.max(buf.canvas.height, h);
        }
        buf.ctx.globalAlpha = 1;
        buf.ctx.clearRect(0, 0, buf.canvas.width, buf.canvas.height);
    }

    function makeBuffer(doc) {
        var canvas = doc.createElement('canvas');
        var ctx = canvas.getContext && canvas.getContext('2d');
        return ctx ? {canvas: canvas, ctx: ctx} : null;
    }

    function blit(dst, src, sw, sh, dw, dh, alpha) {
        dst.ctx.globalAlpha = alpha;
        dst.ctx.drawImage(src.canvas, 0, 0, sw, sh, 0, 0, dw, dh);
    }

    // Rasterize value text at 4x (above Gameface's 32px SDF threshold) and box-downsample
    // 4x -> 2x -> 1x so fill and strokeText outline stay crisp at battle sizes. When shadow
    // is enabled, build a centered soft ambient halo via a 2:1 bilinear pyramid (Gameface
    // Canvas 2D does not support shadowBlur/shadowOffsetX/Y/shadowColor).
    // Reuses scratch buffers per line to avoid per-frame allocations.
    function valueSprite(ch, doc, slotIndex, l, s, color) {
        if (!doc || !doc.createElement) return null;
        if (!ch.scratch) ch.scratch = [];
        var slot = ch.scratch[slotIndex];
        if (!slot) {
            var hi = makeBuffer(doc);
            var mid = makeBuffer(doc);
            if (!hi || !mid) return null;
            slot = ch.scratch[slotIndex] = {hi: hi, mid: mid, mips: null, key: null};
        }
        var width = s.outlineWidth && s.outlineAlpha ? s.outlineWidth : 0;
        var shadowAlpha = s.shadow && s.shadowAlpha ? s.shadowAlpha : 0;
        var key = [l.value, l.family, l.weight, l.size, color,
            width ? s.outline : '', width, width ? s.outlineAlpha : 0, shadowAlpha].join('|');
        if (slot.key === key) return slot;

        var useHalo = false;
        if (shadowAlpha) {
            if (!slot.mips) {
                var q1 = makeBuffer(doc), q2 = makeBuffer(doc), q4 = makeBuffer(doc), q8 = makeBuffer(doc);
                if (q1 && q2 && q4 && q8) slot.mips = [q1, q2, q4, q8];
            }
            useHalo = !!slot.mips;
        }

        var hctx = slot.hi.ctx;
        var hiSize = l.size * 4;
        var hiFont = l.weight + ' ' + hiSize + 'px ' + l.family;
        hctx.font = hiFont;
        hctx.textBaseline = 'top';
        var measured = hctx.measureText(l.value);
        var measuredWidth = measured.width || l.metrics.width * 4;
        var haloPad = useHalo ? Math.max(8, Math.min(14, Math.round(l.size * 0.4))) : 0;
        var pad = Math.ceil(width / 2) + haloPad + 4;
        var rawW1 = Math.max(1, Math.ceil(measuredWidth / 4) + pad * 2);
        var rawH1 = Math.max(1, Math.ceil(l.size * 1.4) + pad * 2);
        var w1 = useHalo ? Math.ceil(rawW1 / 8) * 8 : rawW1;
        var h1 = useHalo ? Math.ceil(rawH1 / 8) * 8 : rawH1;
        var w2 = w1 * 2, h2 = h1 * 2;
        var w4 = w1 * 4, h4 = h1 * 4;
        var ox = pad * 4, oy = pad * 4;

        ensureBuffer(slot.hi, w4, h4);
        ensureBuffer(slot.mid, w2, h2);

        if (useHalo) {
            var q1b = slot.mips[0], q2b = slot.mips[1], q4b = slot.mips[2], q8b = slot.mips[3];
            var wq2 = w1 / 2, hq2 = h1 / 2;
            var wq4 = w1 / 4, hq4 = h1 / 4;
            var wq8 = w1 / 8, hq8 = h1 / 8;

            // Black expanded silhouette at 4x (2px past outer outline edge).
            hctx.font = hiFont;
            hctx.textAlign = 'left';
            hctx.textBaseline = 'top';
            hctx.lineJoin = hctx.lineCap = 'round';
            hctx.globalAlpha = 1;
            hctx.strokeStyle = '#000000';
            hctx.fillStyle = '#000000';
            hctx.lineWidth = (width + 4) * 4;
            hctx.strokeText(l.value, ox, oy);
            hctx.fillText(l.value, ox, oy);

            // Exact 2:1 downsample pyramid preserves pixel-center symmetry.
            blit(slot.mid, slot.hi, w4, h4, w2, h2, 1);
            ensureBuffer(q1b, w1, h1);
            blit(q1b, slot.mid, w2, h2, w1, h1, 1);
            ensureBuffer(q2b, wq2, hq2);
            blit(q2b, q1b, w1, h1, wq2, hq2, 1);
            ensureBuffer(q4b, wq4, hq4);
            blit(q4b, q2b, wq2, hq2, wq4, hq4, 1);
            ensureBuffer(q8b, wq8, hq8);
            blit(q8b, q4b, wq4, hq4, wq8, hq8, 1);

            // Tight halo layer (q4 -> q2 -> q1 -> mid).
            ensureBuffer(q2b, wq2, hq2);
            blit(q2b, q4b, wq4, hq4, wq2, hq2, 1);
            ensureBuffer(q1b, w1, h1);
            blit(q1b, q2b, wq2, hq2, w1, h1, 1);
            ensureBuffer(slot.mid, w2, h2);
            blit(slot.mid, q1b, w1, h1, w2, h2, shadowAlpha);

            // Wide soft halo layer (q8 -> q4 -> q2 -> q1 -> mid).
            ensureBuffer(q4b, wq4, hq4);
            blit(q4b, q8b, wq8, hq8, wq4, hq4, 1);
            ensureBuffer(q2b, wq2, hq2);
            blit(q2b, q4b, wq4, hq4, wq2, hq2, 1);
            ensureBuffer(q1b, w1, h1);
            blit(q1b, q2b, wq2, hq2, w1, h1, 1);
            blit(slot.mid, q1b, w1, h1, w2, h2, Math.min(1, shadowAlpha * 0.85));

            ensureBuffer(slot.hi, w4, h4);
        }

        hctx.font = hiFont;
        hctx.textAlign = 'left';
        hctx.textBaseline = 'top';
        hctx.lineJoin = hctx.lineCap = 'round';
        if (width) {
            hctx.globalAlpha = s.outlineAlpha;
            hctx.strokeStyle = s.outline;
            hctx.lineWidth = width * 4;
            hctx.strokeText(l.value, ox, oy);
        }
        hctx.globalAlpha = 1;
        hctx.fillStyle = color;
        hctx.fillText(l.value, ox, oy);

        blit(slot.mid, slot.hi, w4, h4, w2, h2, 1);

        slot.sw = w2;
        slot.sh = h2;
        slot.w = w1;
        slot.h = h1;
        slot.pad = pad;
        slot.key = measured.width ? key : null;
        return slot;
    }

    function paint(ch) {
        var ctx = ch.ctx, s = ch.state, g = ch.geometry, v = ch.shown;
        clear(ch);
        if (!v.opacity) return;
        ch.box = g.box;
        ctx.save();
        ctx.translate(g.x, g.y);
        if (g.scale !== 1) ctx.scale(g.scale, g.scale);
        ctx.textAlign = 'left';
        ctx.textBaseline = 'top';
        ctx.lineJoin = ctx.lineCap = 'round';
        decoration(ctx, s, g, v.accent, v.progress, v.opacity * g.lines[0].alpha);
        var doc = ch.canvas.ownerDocument || window.document;
        for (var i = 0; i < g.lines.length; i++) {
            var l = g.lines[i], opacity = l.alpha * v.opacity;
            var valueColor = l.time ? v.time : v.color;
            var vSprite = valueSprite(ch, doc, i, l, s, valueColor);
            ctx.save();
            if (vSprite) {
                var vx = Math.round(l.x) - vSprite.pad;
                var vy = Math.round(l.y - l.size / 2) - vSprite.pad;
                ctx.globalAlpha = opacity;
                ctx.drawImage(vSprite.mid.canvas, 0, 0, vSprite.sw, vSprite.sh, vx, vy, vSprite.w, vSprite.h);
            } else {
                glyph(ctx, s, l.value, l.font, l.size, l.x, l.y, valueColor, opacity, s.outlineWidth, s.shadow);
            }
            ctx.restore();
            if (l.label) {
                var lx = Math.round(l.x + l.metrics.width + s.labelGap);
                var ly = Math.round(l.y - l.labelSize / 2);
                var sprite = l.labelSize < 20 ? labelSprite(doc, l.label, l.labelFamily, l.labelSize, v.accent) : null;
                ctx.save();
                if (sprite) {
                    ctx.globalAlpha = opacity;
                    ctx.drawImage(sprite.canvas, 0, 0, sprite.sw, sprite.sh, lx - 1, ly - 1, sprite.w, sprite.h);
                } else {
                    glyph(ctx, s, l.label, l.labelFont, l.labelSize, lx, l.y, v.accent, opacity, 0, false);
                }
                ctx.restore();
            }
        }
        ctx.restore();
    }

    function tick(ch) {
        var t = Math.min(1, (Date.now() - ch.start) / 140);
        var a = ch.from, b = ch.target;
        if (t >= 1) ch.shown = b;
        else {
            ch.shown = {opacity: a.opacity + (b.opacity - a.opacity) * t,
                progress: a.progress + (b.progress - a.progress) * t,
                color: blend(a.color, b.color, t), time: blend(a.time, b.time, t), accent: blend(a.accent, b.accent, t)};
        }
        paint(ch);
        ch.frame = t < 1 ? window.requestAnimationFrame(ch.step) : null;
    }

    function render(canvas, s, callback, instant) {
        var ch = canvas._caphHud;
        if (!ch) {
            ch = canvas._caphHud = {canvas: canvas, ctx: canvas.getContext('2d'), frame: null};
            ch.step = function () { tick(ch); };
        }
        var visible = s && (s.dispersion || s.time);
        if (!visible && !ch.state) return null;
        if (visible) {
            ch.state = s;
            ch.geometry = layout(canvas, ch.ctx, s);
        }
        s = ch.state;
        var tint = s.stateColors ? (s.seconds <= 0 ? s.readyColor : s.movingColor) : null;
        var next = {opacity: visible ? 1 : 0, progress: s.style === 'Classic' || s.style === 'Bracket' ? 0 : s.progress,
            color: tint || s.color, time: tint || (s.split ? s.timeColor : s.color), accent: tint || s.accent};
        var old = ch.target;
        if (instant || !s.animations || (reduced && reduced.matches)) {
            if (ch.frame !== null) window.cancelAnimationFrame(ch.frame);
            ch.frame = null;
            ch.shown = ch.target = next;
            paint(ch);
        } else if (old && next.opacity === old.opacity && next.progress === old.progress &&
                   next.color === old.color && next.time === old.time && next.accent === old.accent) {
            paint(ch);
        } else {
            ch.from = ch.shown || {opacity: 0, progress: next.progress, color: next.color, time: next.time, accent: next.accent};
            ch.target = next;
            ch.start = Date.now();
            if (ch.frame === null) tick(ch);
            else paint(ch);
        }
        var box = visible ? ch.geometry.box : null;
        if (callback) callback(box);
        return box;
    }

    window.CaphHud = {
        draw: function (canvas, state) { return render(canvas, state, null, true); },
        present: function (canvas, state, onBounds) { return render(canvas, state, onBounds, false); }
    };
}());
