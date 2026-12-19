// SPDX-License-Identifier: GPL-3.0-only
// OpenWG loads this script only in the Aslain window that owns our child view.
(function () {
    'use strict';
    var id, model, timer, observer, subscription, state, hud, note, host, fontStyle;
    var selector = '.mm-opts[data-mod="caphhh.realtimeDispersionAimTimeRemaining"] .mm-image-frame';
    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var fontCss = [
        "@font-face{font-family:'CaphHudSans';font-style:normal;font-weight:400;src:url('coui://gui/gameface/fonts/Warhelios-Regular.ttf') format('truetype')}",
        "@font-face{font-family:'CaphHudSans';font-style:normal;font-weight:500;src:url('coui://gui/gameface/fonts/Warhelios-Regular.ttf') format('truetype')}",
        "@font-face{font-family:'CaphHudSans';font-style:normal;font-weight:600;src:url('coui://gui/gameface/fonts/Warhelios-Bold.ttf') format('truetype')}",
        "@font-face{font-family:'CaphHudSans';font-style:normal;font-weight:700;src:url('coui://gui/gameface/fonts/Warhelios-Bold.ttf') format('truetype')}",
        "@font-face{font-family:'CaphHudCondensed';font-style:normal;font-weight:400;src:url('coui://gui/gameface/fonts/pfdinmax/PFDINMax-CompressedRegular.ttf') format('truetype')}",
        "@font-face{font-family:'CaphHudCondensed';font-style:normal;font-weight:500;src:url('coui://gui/gameface/fonts/pfdinmax/PFDINMax-CompressedMedium.ttf') format('truetype')}",
        "@font-face{font-family:'CaphHudCondensed';font-style:normal;font-weight:600;src:url('coui://gui/gameface/fonts/pfdinmax/PFDINMax-CompressedSemiBold.ttf') format('truetype')}",
        "@font-face{font-family:'CaphHudCondensed';font-style:normal;font-weight:700;src:url('coui://gui/gameface/fonts/pfdinmax/PFDINMax-CompressedBold.ttf') format('truetype')}",
        "@font-face{font-family:'CaphHudMono';font-style:normal;font-weight:400;src:url('coui://gui/gameface/mods/caphhhHud/fonts/MapleMono-Regular.ttf') format('truetype')}",
        "@font-face{font-family:'CaphHudMono';font-style:normal;font-weight:500;src:url('coui://gui/gameface/mods/caphhhHud/fonts/MapleMono-Medium.ttf') format('truetype')}",
        "@font-face{font-family:'CaphHudMono';font-style:normal;font-weight:600;src:url('coui://gui/gameface/mods/caphhhHud/fonts/MapleMono-SemiBold.ttf') format('truetype')}",
        "@font-face{font-family:'CaphHudMono';font-style:normal;font-weight:700;src:url('coui://gui/gameface/mods/caphhhHud/fonts/MapleMono-Bold.ttf') format('truetype')}"
    ].join('');

    function ensureFonts() {
        var existing = document.getElementById('caphhh-hud-fonts');
        if (existing) {
            fontStyle = existing;
            return;
        }
        var head = document.head || document.getElementsByTagName('head')[0] || document.documentElement;
        if (!head) return;
        fontStyle = document.createElement('style');
        fontStyle.id = 'caphhh-hud-fonts';
        fontStyle.textContent = fontCss;
        head.appendChild(fontStyle);
    }

    function paint() {
        if (!hud || !state) return;
        var demo = state.demo && !reduced;
        var seconds = demo ? Math.max(0, 3 - (Date.now() % 4200) / 1000) : 1.24;
        var dispersion = demo ? 0.235 + seconds * 0.092 : 0.327;
        state.dispersion = state.showDispersion ? dispersion.toFixed(state.dispersionDigits) + state.meters : '';
        state.time = state.showTime ? seconds.toFixed(state.timeDigits) + state.secondsUnit : '';
        state.seconds = Number(seconds.toFixed(state.timeDigits));
        state.progress = 1 / (1 + state.seconds);
        window.CaphHud.present(hud, state);
        if (demo && (state.dispersion || state.time)) timer = window.setTimeout(paint, 100);
    }

    function surface(tag) {
        var node = document.createElement(tag);
        node.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;';
        if (tag === 'canvas') {
            node.width = 380;
            node.height = 180;
        }
        host.appendChild(node);
        return node;
    }

    function refresh() {
        window.clearTimeout(timer);
        if (!host || !model.hudDraft) return;
        state = JSON.parse(model.hudDraft);
        note.textContent = state.status;
        paint();
    }

    function mount() {
        var target = document.querySelector(selector);
        if (target === host) return;
        window.clearTimeout(timer);
        host = target;
        state = hud = null;
        if (!host) return;
        ensureFonts();
        hud = surface('canvas');
        note = surface('div');
        note.style.cssText = 'position:absolute;left:6rem;bottom:4rem;font-size:14rem;color:white;background-color:rgba(0,0,0,0.65);pointer-events:none;';
        refresh();
    }

    function onData(data, indexes, ids) {
        if (ids.indexOf(subscription) !== -1) refresh();
    }

    function connect() {
        if (!window.CaphHud) {
            timer = window.setTimeout(connect, 50);
            return;
        }
        var ids = window.subViews.ids();
        for (var i = 0; i < ids.length; i++) {
            var candidate = window.subViews.get(ids[i]).model;
            if (candidate && candidate.ModInjectModel && candidate.ModInjectModel.name === 'CaphHudPreview') {
                id = ids[i];
                model = candidate;
                break;
            }
        }
        if (!model) return;
        subscription = viewEnv.addDataChangedCallback('model', id, true);
        engine.on('viewEnv.onDataChanged', onData);
        observer = new MutationObserver(mount);
        observer.observe(document.getElementById('mm-opts'), {childList:true, subtree:true});
        mount();
    }
    window.addEventListener('unload', function () {
        window.clearTimeout(timer);
        if (observer) observer.disconnect();
        if (fontStyle && fontStyle.parentNode) fontStyle.parentNode.removeChild(fontStyle);
        if (model) {
            engine.off('viewEnv.onDataChanged', onData);
            viewEnv.removeDataChangedCallback(subscription, id);
        }
    });
    connect();
}());
