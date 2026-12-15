/* canvas-explainer engine — deterministic infinite-canvas animation for 1920x1080 explainers.
 * Everything is a pure function of time: window.setTime(t) renders the frame at t seconds.
 * No CSS transitions / requestAnimationFrame are used, so Playwright frame capture is exact.
 *
 * Usage (inside scene.js):
 *   const S = Explainer.create({ duration: 95 });
 *   const chip = S.add({ id:'chip', x:0, y:0, html: C.chip(C.logo('rust')) });
 *   chip.show(1.2, 'pop');            // appear
 *   chip.to(4, { x: 300, scale: .8 }, .8);   // tween at t=4 over .8s
 *   S.cam(0, { x:0, y:0, z:1 });      // camera keyframes (world coords of screen centre)
 *   S.cam(6, { x:300, y:0, z:1.4 }, 1.2);
 *   S.ready();
 */
(function () {
  const W = 1920, H = 1080;

  // ---------- easing ----------
  const Ease = {
    linear: p => p,
    in: p => p * p * p,
    out: p => 1 - Math.pow(1 - p, 3),
    inOut: p => (p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2),
    outBack: p => { const c1 = 1.20, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); }, // ~6% overshoot
    outBackSoft: p => { const c1 = 0.8, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); },
    inQuad: p => p * p,
    outQuad: p => 1 - (1 - p) * (1 - p),
    inOutSine: p => -(Math.cos(Math.PI * p) - 1) / 2,
  };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, p) => a + (b - a) * p;

  // ---------- tracks: sequential tweens per property ----------
  class Track {
    constructor(base) { this.base = base; this.segs = []; }
    add(t0, dur, to, ease, from) { this.segs.push({ t0, t1: t0 + Math.max(dur, 1e-4), to, ease: ease || 'inOut', from }); this.segs.sort((a, b) => a.t0 - b.t0); }
    value(t) {
      let v = this.base;
      for (const s of this.segs) {
        if (t < s.t0) break;
        const start = s.from !== undefined ? s.from : v;
        if (t >= s.t1) { v = s.to; continue; }
        const p = (t - s.t0) / (s.t1 - s.t0);
        v = lerp(start, s.to, (Ease[s.ease] || Ease.inOut)(p));
        break;
      }
      return v;
    }
  }

  const DEFAULTS = { x: 0, y: 0, scale: 1, sx: 1, sy: 1, rot: 0, opacity: 0, blur: 0, draw: 1, tilt: 0, count: 0, prog: 0, dx: 0, dy: 0 };

  class El {
    constructor(scene, o) {
      this.scene = scene; this.id = o.id || ('el' + scene.els.length);
      this.tracks = {}; this.o = o; this.update = o.update || null; this.events = [];
      const base = Object.assign({}, DEFAULTS, { x: o.x || 0, y: o.y || 0, scale: o.scale ?? 1, rot: o.rot || 0, opacity: o.opacity ?? 0 });
      if (o.props) Object.assign(base, o.props);
      for (const k in base) this.tracks[k] = new Track(base[k]);
      const d = document.createElement('div');
      d.className = 'el' + (o.cls ? ' ' + o.cls : ''); d.id = this.id;
      d.style.zIndex = o.z ?? 10;
      if (o.origin) d.style.transformOrigin = o.origin;   // e.g. 'left center' for bars that grow
      d.innerHTML = o.html || '';
      this.anchor = o.anchor || 'center';
      (o.screen ? scene.hud : scene.world).appendChild(d);
      this.node = d;
    }
    tr(k) { if (!this.tracks[k]) this.tracks[k] = new Track(DEFAULTS[k] ?? 0); return this.tracks[k]; }
    /** tween properties: el.to(t, {x:..,opacity:..}, dur=.6, ease='inOut') */
    to(t, props, dur = .6, ease = 'inOut') { for (const k in props) this.tr(k).add(t, dur, props[k], ease); return this; }
    set(t, props) { for (const k in props) this.tr(k).add(t, 1e-4, props[k], 'linear'); return this; }
    /** appear. styles: pop | fade | up | down | left | right | grow | none | drop */
    show(t, style = 'pop', dur) {
      const s = style;
      if (s === 'pop') { dur = dur ?? .55; this.tr('opacity').add(t, dur * .5, 1, 'out', 0); this.tr('scale').add(t, dur, this.tracks.scale.base, 'outBack', this.tracks.scale.base * .55); }
      else if (s === 'fade') { dur = dur ?? .5; this.tr('opacity').add(t, dur, 1, 'out', 0); }
      else if (s === 'up' || s === 'down' || s === 'left' || s === 'right') {
        dur = dur ?? .6; const off = 38;
        const k = (s === 'up' || s === 'down') ? 'dy' : 'dx'; const sign = (s === 'up' || s === 'left') ? 1 : -1;
        this.tr('opacity').add(t, dur * .7, 1, 'out', 0); this.tr(k).add(t, dur, 0, 'out', off * sign);
      }
      else if (s === 'drop') { dur = dur ?? .6; this.tr('opacity').add(t, dur * .4, 1, 'out', 0); this.tr('dy').add(t, dur, 0, 'outBack', -60); }
      else if (s === 'grow') { dur = dur ?? .6; this.tr('opacity').add(t, dur * .4, 1, 'out', 0); this.tr('sy').add(t, dur, 1, 'out', 0); }
      else if (s === 'draw') { dur = dur ?? .8; this.tr('opacity').add(t, .01, 1, 'linear', 0); this.tr('draw').add(t, dur, 1, 'inOut', 0); }
      else { this.tr('opacity').add(t, 1e-4, 1, 'linear', 0); }
      this.tIn = t; return this;
    }
    hide(t, style = 'fade', dur = .45) {
      if (style === 'pop') { this.tr('scale').add(t, dur, .6, 'in'); }
      if (style === 'up') { this.tr('dy').add(t, dur, -30, 'in'); }
      this.tr('opacity').add(t, dur, 0, 'inOut'); this.tOut = t + dur; return this;
    }
    /** dim (spotlight) to a level, e.g. .25, and back with undim */
    dim(t, level = .25, dur = .5) { this.tr('opacity').add(t, dur, level); return this; }
    undim(t, dur = .5) { this.tr('opacity').add(t, dur, 1); return this; }
    /** shake horizontally (error / crash) */
    shake(t, amp = 10, dur = .45) {
      const n = 6; for (let i = 0; i < n; i++) this.tr('dx').add(t + i * dur / n, dur / n, (i === n - 1 ? 0 : (i % 2 ? -amp : amp) * (1 - i / n)), 'inOut');
      return this;
    }
    pulse(t, amt = 1.12, dur = .4) { const b = this.tracks.scale.value(t); this.tr('scale').add(t, dur / 2, b * amt, 'out'); this.tr('scale').add(t + dur / 2, dur / 2, b, 'inOut'); return this; }
    /** fire a discrete callback once t passes (state change, e.g. swap content) */
    at(t, fn) { this.events.push({ t, fn }); this.events.sort((a, b) => a.t - b.t); return this; }
    render(t) {
      const v = {}; for (const k in this.tracks) v[k] = this.tracks[k].value(t);
      const n = this.node;
      if (v.opacity <= 0.001) { n.style.display = 'none'; } else { n.style.display = ''; }
      n.style.opacity = clamp(v.opacity, 0, 1);
      const tx = v.x + v.dx, ty = v.y + v.dy;
      const anc = this.anchor === 'center' ? 'translate(-50%,-50%)' : this.anchor === 'top' ? 'translate(-50%,0)' : this.anchor === 'bottom' ? 'translate(-50%,-100%)' : this.anchor === 'left' ? 'translate(0,-50%)' : '';
      n.style.transform = `translate(${tx}px,${ty}px) ${anc} rotate(${v.rot}deg) scale(${v.scale * v.sx},${v.scale * v.sy})`;
      if (v.blur > 0.01) n.style.filter = `blur(${v.blur}px)`; else n.style.filter = '';
      // discrete events: re-apply in order every frame for determinism (events must be idempotent)
      if (this.events.length) { let last = null; for (const e of this.events) if (t >= e.t) last = e; if (last !== this._lastEv) { if (last) last.fn(n, this); else if (this.o.html !== undefined && this._lastEv) n.innerHTML = this.o.html; this._lastEv = last; } }
      if (this.update) this.update(v, n, t, this);
    }
  }

  /** Wire = curved SVG connector in world coordinates with draw-on animation. */
  class Wire extends El {
    constructor(scene, o) {
      super(scene, Object.assign({}, o, { html: '', anchor: 'none', z: o.z ?? 5 }));
      this.pts = o.points || [o.from, o.to];
      const color = o.color || '#d9774a', width = o.width || 2.6;
      this.node.innerHTML = `<svg class="wire" style="position:absolute;left:0;top:0;overflow:visible" width="1" height="1"><path fill="none" stroke="${color}" stroke-width="${width}" stroke-linecap="round" ${o.dash ? `stroke-dasharray="${o.dash}"` : ''}/></svg>`;
      this.path = this.node.querySelector('path');
      this.curve = o.curve ?? 'auto';
      this.setPoints(this.pts);
      this.tracks.draw.base = 0; this.tracks.opacity.base = 0;
      this.flowDots = o.flow || 0;
    }
    setPoints(pts) {
      const [a, b] = pts; let d;
      if (pts.length > 2) d = 'M' + pts.map(p => p.join(',')).join(' L');
      else if (this.curve === 'straight') d = `M${a[0]},${a[1]} L${b[0]},${b[1]}`;
      else if (this.curve === 'v') { const my = (a[1] + b[1]) / 2; d = `M${a[0]},${a[1]} C${a[0]},${my} ${b[0]},${my} ${b[0]},${b[1]}`; }
      else { const mx = (a[0] + b[0]) / 2; d = `M${a[0]},${a[1]} C${mx},${a[1]} ${mx},${b[1]} ${b[0]},${b[1]}`; } // 'h' / auto
      this.path.setAttribute('d', d);
      this.len = this.path.getTotalLength();
      this.path.style.strokeDasharray = this.o.dash ? this.o.dash : this.len;
    }
    show(t, style = 'draw', dur) { return super.show(t, 'draw', dur ?? .8); }
    render(t) {
      super.render(t);
      this.node.style.transform = '';
      const v = this.tracks.draw.value(t);
      if (!this.o.dash) this.path.style.strokeDashoffset = this.len * (1 - v);
    }
  }

  class Scene {
    constructor(opt) {
      this.opt = Object.assign({ duration: 60, bg: '#101116', theme: 'grid', grid: 108, gridColor: 'rgba(255,255,255,0.028)' }, opt || {});
      this.duration = this.opt.duration;
      this.els = []; this.camTrack = { x: new Track(0), y: new Track(0), z: new Track(1) };
      const stage = document.getElementById('stage');
      if (this.opt.theme === 'spotlight') {
        stage.style.background = 'radial-gradient(ellipse 75% 65% at 50% 45%, #161d2b 0%, #0d1016 70%, #090b10 100%)';
        stage.classList.add('theme-spotlight');
      } else {
        stage.style.background = this.opt.bg;
      }
      this.gridEl = document.createElement('div'); this.gridEl.className = 'grid'; stage.appendChild(this.gridEl);
      this.world = document.createElement('div'); this.world.className = 'world'; stage.appendChild(this.world);
      this.hud = document.createElement('div'); this.hud.className = 'hud'; stage.appendChild(this.hud);
      this.drifts = [];
      window.setTime = t => this.render(t);
      window.__duration = this.duration;
    }
    add(o) { const e = new El(this, o); this.els.push(e); return e; }
    wire(o) { const e = new Wire(this, o); this.els.push(e); return e; }
    /** camera keyframe: centre of the screen looks at world (x,y) with zoom z. dur = move duration ending... starting at t */
    cam(t, { x, y, z }, dur = 1.2, ease = 'inOut') {
      if (x !== undefined) this.camTrack.x.add(t, dur, x, ease);
      if (y !== undefined) this.camTrack.y.add(t, dur, y, ease);
      if (z !== undefined) this.camTrack.z.add(t, dur, z, ease);
      return this;
    }
    /** slow constant drift between t0..t1 (adds on top of keyframes) — the original keeps the canvas alive */
    drift(t0, t1, { dx = 0, dy = 0, dz = 0 } = {}) { this.drifts.push({ t0, t1, dx, dy, dz }); return this; }
    camAt(t) {
      let x = this.camTrack.x.value(t), y = this.camTrack.y.value(t), z = this.camTrack.z.value(t);
      for (const d of this.drifts) { if (t <= d.t0) continue; const p = Math.min(t, d.t1) - d.t0; const k = p / (d.t1 - d.t0); x += d.dx * k; y += d.dy * k; z *= 1 + d.dz * k; }
      return { x, y, z };
    }
    render(t) {
      const c = this.camAt(t);
      const tf = `translate(${W / 2}px,${H / 2}px) scale(${c.z}) translate(${-c.x}px,${-c.y}px)`;
      this.world.style.transform = tf;
      // grid moves with camera
      const g = this.opt.grid * c.z;
      const ox = (W / 2 - c.x * c.z) % g, oy = (H / 2 - c.y * c.z) % g;
      this.gridEl.style.backgroundSize = `${g}px ${g}px`;
      this.gridEl.style.backgroundPosition = `${ox}px ${oy}px`;
      for (const e of this.els) e.render(t);
      return true;
    }
    ready() { document.fonts.ready.then(() => { this.render(0); window.__ready = true; }); }
  }

  /** Timing helper built from words.json produced by scripts/tts.py
   *  T.s('hook.2') -> start of sentence id ; T.e(id) -> end ; T.w('70%', after) -> first word matching after time */
  function Timing(data) {
    const sent = {}; (data.sentences || []).forEach(s => sent[s.id] = s);
    const words = data.words || [];
    const norm = s => s.toLowerCase().normalize('NFC').replace(/[.,!?;:"“”()]/g, '');
    return {
      data, words, sentences: data.sentences || [],
      s: id => { if (!sent[id]) throw new Error('no sentence ' + id); return sent[id].start; },
      e: id => { if (!sent[id]) throw new Error('no sentence ' + id); return sent[id].end; },
      /** time of a word (or phrase start) inside sentence id, e.g. T.ws('s5','bộ thu gom') */
      ws: (id, phrase, which = 'start') => {
        const s = sent[id]; if (!s) throw new Error('no sentence ' + id);
        const toks = norm(phrase).split(/\s+/);
        const ws = words.filter(w => w.start >= s.start - .01 && w.end <= s.end + .05);
        for (let i = 0; i < ws.length; i++) {
          let ok = true; for (let j = 0; j < toks.length; j++) { if (!ws[i + j] || norm(ws[i + j].text) !== toks[j]) { ok = false; break; } }
          if (ok) return which === 'end' ? ws[i + toks.length - 1].end : ws[i].start;
        }
        console.warn('phrase not found', id, phrase); return s.start;
      },
      w: (phrase, after = 0) => {
        const toks = norm(phrase).split(/\s+/);
        for (let i = 0; i < words.length; i++) {
          if (words[i].start < after) continue;
          let ok = true; for (let j = 0; j < toks.length; j++) { if (!words[i + j] || norm(words[i + j].text) !== toks[j]) { ok = false; break; } }
          if (ok) return words[i].start;
        }
        console.warn('word not found', phrase); return after;
      },
      duration: data.duration,
    };
  }

  window.Explainer = { create: o => new Scene(o), Ease, Timing, W, H };
})();
