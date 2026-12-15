/* caibat-docu-studio · Deterministic Episode Compiler & Multi-Scene Timeline Engine
 * Compiles `window.EPISODE_SPEC` (`episode.json`) + `window.TIMING` (`timing.js`)
 * into a 100% deterministic player where `window.setTime(t)` renders any exact frame
 * with white-flash, zoom-punch, or hard cuts between scenes.
 */
(function () {
  const W = 1920, H = 1080;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  class CueResolver {
    constructor(timing) {
      this.timing = timing || { duration: 30, sentences: [], sections: [], words: [] };
      this.sMap = {};
      for (const s of this.timing.sentences || []) this.sMap[s.id] = s;
      this.secMap = {};
      for (const s of this.timing.sections || []) this.secMap[s.id] = s;
    }
    norm(s) {
      return String(s).toLowerCase().replace(/[.,!?;:"'()\[\]…–—]/g, '').trim();
    }
    resolve(cue, fallback = 0) {
      if (typeof cue === 'number' && !Number.isNaN(cue)) return cue;
      if (!cue || typeof cue !== 'string') return fallback;
      let expr = cue.trim();
      if (expr.startsWith('@')) expr = expr.slice(1);
      let offset = 0;
      const om = expr.match(/([+-]\d+(?:\.\d+)?)$/);
      if (om) {
        offset = parseFloat(om[1]);
        expr = expr.slice(0, -om[1].length).trim();
      }
      if (/^\d+(?:\.\d+)?$/.test(expr)) return Math.max(0, parseFloat(expr) + offset);
      if (expr.startsWith('scene:')) {
        const parts = expr.split(':');
        const sec = this.secMap[parts[1]];
        if (!sec) return Math.max(0, fallback + offset);
        return Math.max(0, (parts[2] === 'end' ? sec.end : sec.start) + offset);
      }
      const colon = expr.indexOf(':');
      const sid = colon >= 0 ? expr.slice(0, colon).trim() : expr;
      const tail = colon >= 0 ? expr.slice(colon + 1).trim() : '';
      const sent = this.sMap[sid];
      if (!sent) return Math.max(0, fallback + offset);
      if (!tail || tail === 'start') return Math.max(0, sent.start + offset);
      if (tail === 'end') return Math.max(0, sent.end + offset);
      if (tail === 'mid') return Math.max(0, (sent.start + sent.end) / 2 + offset);

      const toks = tail.split(/\s+/).map(x => this.norm(x)).filter(Boolean);
      const sw = (this.timing.words || []).filter(w => w.sid === sid);
      for (let i = 0; i <= sw.length - toks.length; i++) {
        let ok = true;
        for (let k = 0; k < toks.length; k++) {
          const wt = this.norm(sw[i + k].text);
          if (wt !== toks[k] && !wt.includes(toks[k])) { ok = false; break; }
        }
        if (ok) return Math.max(0, sw[i].start + offset);
      }
      const idx = sent.text.toLowerCase().indexOf(tail.toLowerCase());
      if (idx >= 0) {
        const ratio = idx / Math.max(1, sent.text.length);
        return Math.max(0, sent.start + (sent.end - sent.start) * ratio + offset);
      }
      return Math.max(0, sent.start + offset);
    }
  }

  class CaibatDirector {
    constructor(spec, timing) {
      this.spec = spec;
      this.cues = new CueResolver(timing);
      this.duration = timing?.duration || 30;
      this.stage = document.getElementById('stage');
      this.stage.innerHTML = '';

      this.flashEl = document.createElement('div');
      this.flashEl.id = 'cb-flash';

      this.compiled = [];
      this.compile();
      this.stage.appendChild(this.flashEl);

      window.__duration = this.duration;
      window.__director = this;
      window.setTime = t => this.render(t);
    }

    compile() {
      const scenes = this.spec.scenes || [];
      scenes.forEach((sc, idx) => {
        const sec = this.cues.secMap[sc.id];
        const tStart = sc.start !== undefined
          ? this.cues.resolve(sc.start, 0)
          : (idx === 0 ? 0 : (sec ? sec.start : idx * 6));
        const nextSc = scenes[idx + 1];
        const nextSec = nextSc ? this.cues.secMap[nextSc.id] : null;
        const tEnd = sc.end !== undefined
          ? this.cues.resolve(sc.end, this.duration)
          : (nextSc ? (nextSc.start !== undefined ? this.cues.resolve(nextSc.start, this.duration) : (nextSec ? nextSec.start : tStart + 6)) : this.duration);

        sc._tStart = tStart;
        sc._tEnd = Math.max(tStart + 0.5, tEnd);

        const builder = window.CaibatScenes[sc.type];
        if (!builder) throw new Error(`Unknown Caibat scene type: ${sc.type}`);
        const built = builder(sc);
        // Apply Vision face/subject focal point (`window.VISION_MANIFEST`) to every static <img> in this scene
        const vman = window.VISION_MANIFEST || {};
        built.node.querySelectorAll('img').forEach(im => {
          if (im.classList.contains('cb-blur-bg')) return;
          const raw = im.getAttribute('data-vref') || im.getAttribute('src') || '';
          const base = String(raw).split('/').pop().split('?')[0];
          const vm = vman[base];
          if (vm && vm.focalX !== undefined && vm.focalY !== undefined) {
            im.style.objectPosition = `${Number(vm.focalX).toFixed(1)}% ${Number(vm.focalY).toFixed(1)}%`;
            im.style.transformOrigin = `${Number(vm.focalX).toFixed(1)}% ${Number(vm.focalY).toFixed(1)}%`;
            if (!im.getAttribute('data-vref')) im.setAttribute('data-vref', base);
          }
        });
        this.stage.appendChild(built.node);

        this.compiled.push({
          id: sc.id,
          title: sc.title || sc.id,
          type: sc.type,
          transition: sc.transition || 'cut',
          tStart: sc._tStart,
          tEnd: sc._tEnd,
          node: built.node,
          renderFn: built.render,
        });
      });
    }

    render(t) {
      const ct = clamp(t, 0, this.duration);
      let active = this.compiled[this.compiled.length - 1];
      for (const s of this.compiled) {
        if (ct >= s.tStart && ct < s.tEnd) { active = s; break; }
      }

      let flashOp = 0;
      for (const s of this.compiled) {
        if (s === active) {
          s.node.style.display = 'block';
          const localT = ct - s.tStart;
          const dur = Math.max(0.4, s.tEnd - s.tStart);
          s.renderFn(ct, localT, dur, this.cues);

          // Entry transition visual polish
          if (s.transition === 'flash') {
            if (localT < 0.12) flashOp = Math.max(flashOp, (1 - localT / 0.12) * 0.80);
          } else if (s.transition === 'zoom') {
            const p = clamp(localT / 0.22, 0, 1);
            const sc = 1.08 - 0.08 * (1 - Math.pow(1 - p, 3));
            s.node.style.transform = `scale(${sc.toFixed(4)})`;
          } else {
            s.node.style.transform = '';
          }
          // Pre-cut flash out on next scene
          const idx = this.compiled.indexOf(s);
          const nxt = this.compiled[idx + 1];
          if (nxt && nxt.transition === 'flash') {
            const rem = s.tEnd - ct;
            if (rem < 0.08) flashOp = Math.max(flashOp, (1 - rem / 0.08) * 0.68);
          }
        } else {
          s.node.style.display = 'none';
          s.node.style.transform = '';
        }
      }
      this.flashEl.style.opacity = flashOp.toFixed(3);
      return true;
    }

    /** Inspector API used by validate.py */
    inspect(t) {
      this.render(t);
      const stRect = this.stage.getBoundingClientRect();
      let active = this.compiled[this.compiled.length - 1];
      for (const s of this.compiled) {
        if (t >= s.tStart && t < s.tEnd) { active = s; break; }
      }
      const visible = [];
      if (active) {
        const els = active.node.querySelectorAll('.cb-node, .cb-pill, .cb-rec-pill, .cb-news-sheet, .cb-news-full, .cb-tw-bar, .cb-vchain, .cb-speech, .cb-outro-card, .cb-tbl, .cb-notice-doc, .cb-comment-card, .cb-browser, .cb-phone-3d, .cb-pcard, .cb-ed-left, .cb-ed-right, .cb-duel-card, .cb-bshow-win, .cb-map-inset, .cb-kh-ribbon, .cb-kh-center-card, .cb-kh-bento-badge, .cb-kh-stamp, .cb-stmt-box, .cb-stmt-portrait');
        els.forEach((el, idx) => {
          if (el.hasAttribute('data-noclip')) return;
          const cs = getComputedStyle(el);
          if (cs.display === 'none' || parseFloat(cs.opacity || '1') < 0.25) return;
          const r = el.getBoundingClientRect();
          if (r.width < 8 || r.height < 8) return;
          visible.push({
            id: el.getAttribute('data-role') || el.className.split(' ')[0] + '_' + idx,
            cls: el.className,
            x1: Math.round(r.left - stRect.left),
            y1: Math.round(r.top - stRect.top),
            x2: Math.round(r.right - stRect.left),
            y2: Math.round(r.bottom - stRect.top),
          });
        });
      }
      return { t, scene: active ? active.id : '', type: active ? active.type : '', visible };
    }
  }

  window.CaibatEngine = {
    boot() {
      const dir = new CaibatDirector(window.EPISODE_SPEC, window.TIMING);
      document.fonts.ready.then(() => {
        dir.render(0);
        window.__ready = true;
        if (typeof window.initCaibatPreview === 'function') window.initCaibatPreview(dir);
      });
      return dir;
    },
  };
})();
