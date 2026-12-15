/**
 * Misha AI Procedural Vector & Motion Drawing Kit (`runtime/draw_kit.js`)
 * Synthesizes deterministic spring/spline physics (`lemo-opuscar/core/lib.js`),
 * stroke-by-stroke SVG ink/marker drawing (`sketchnote`), cursor + mascot UI acting (`living-screencast`),
 * and 3-tone isometric + vector explainer illustrations (`iso-infographic`).
 * 100% deterministic f(t): safe for multi-worker headless Chromium frame rendering.
 */
(function() {
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, t) => a + (b - a) * t;
  const seg = (t, a, b) => clamp((t - a) / Math.max(0.0001, b - a));
  const eo = (t) => 1 - Math.pow(1 - clamp(t), 3);
  const eio = (t) => {
    const c = clamp(t);
    return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
  };
  const back = (t, s = 1.75) => {
    const c = clamp(t) - 1;
    return 1 + c * c * ((s + 1) * c + s);
  };
  /** Damped spring 0 -> 1 with natural 1-2 micro-rebounds */
  const spring = (dt, k = 8.4, z = 0.36) => {
    if (dt <= 0) return 0;
    if (dt > 1.6) return 1;
    return 1 - Math.exp(-z * k * dt) * Math.cos(k * Math.sqrt(1 - z * z) * dt * 1.55);
  };
  /** Impact squash & stretch scale pair {sx, sy} */
  const squash = (dt, dur = 0.36, amp = 0.13) => {
    if (dt <= 0) return { sx: 0.75, sy: 0.75 };
    if (dt >= dur) return { sx: 1, sy: 1 };
    const p = dt / dur;
    const wave = Math.sin(p * Math.PI * 2.5) * Math.exp(-p * 3.4) * amp;
    return { sx: 1 + wave, sy: 1 - wave };
  };
  const hash = (n) => {
    const x = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
    return x - Math.floor(x);
  };
  /** Continuous subtle living idle float so elements never freeze dead */
  const floatY = (t, speed = 1.65, amp = 5.5, phase = 0) => Math.sin(t * speed + phase) * amp;
  const floatRot = (t, speed = 1.25, amp = 0.55, phase = 0) => Math.sin(t * speed + phase) * amp;

  /** Fritsch-Carlson monotone cubic keyframe curve: [[t0, v0], [t1, v1], ...] */
  function monotone(keys) {
    const n = keys.length;
    if (!n) return () => 0;
    if (n === 1) return () => keys[0][1];
    const xs = keys.map(k => k[0]), ys = keys.map(k => k[1]);
    const d = [], m = new Array(n).fill(0);
    for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / Math.max(0.0001, xs[i + 1] - xs[i]));
    m[0] = d[0]; m[n - 1] = d[n - 2];
    for (let i = 1; i < n - 1; i++) m[i] = (d[i - 1] * d[i] <= 0) ? 0 : (d[i - 1] + d[i]) * 0.5;
    return (t) => {
      if (t <= xs[0]) return ys[0];
      if (t >= xs[n - 1]) return ys[n - 1];
      let i = 0;
      while (i < n - 2 && t > xs[i + 1]) i++;
      const h = Math.max(0.0001, xs[i + 1] - xs[i]);
      const u = (t - xs[i]) / h, u2 = u * u, u3 = u2 * u;
      return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1];
    };
  }

  /** Progressive SVG path stroke-by-stroke renderer */
  function strokePath(d, prog, opts = {}) {
    const p = clamp(prog);
    if (p <= 0.001) return "";
    const col = opts.color || "#1A1A1A";
    const w = opts.width || 5;
    const cap = opts.cap || "round";
    const dashOff = (100 * (1 - eo(p))).toFixed(2);
    return `<path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="${cap}" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="${dashOff}" ${opts.extra || ""}/>`;
  }

  /** Hand-drawn progressive arrow (shaft 0..0.72, head wings 0.72..1.0) */
  function handArrow(x1, y1, x2, y2, prog, opts = {}) {
    const p = clamp(prog);
    if (p <= 0.01) return "";
    const col = opts.color || "#5263F3";
    const w = opts.width || 6;
    const bend = opts.bend ?? -18;
    const mx = (x1 + x2) * 0.5, my = (y1 + y2) * 0.5 + bend;
    const shaftP = clamp(p / 0.72);
    const headP = clamp((p - 0.68) / 0.32);
    const ang = Math.atan2(y2 - my, x2 - mx);
    const hl = opts.headLen || 20;
    const wx1 = (x2 - hl * Math.cos(ang - 0.52)).toFixed(1);
    const wy1 = (y2 - hl * Math.sin(ang - 0.52)).toFixed(1);
    const wx2 = (x2 - hl * Math.cos(ang + 0.52)).toFixed(1);
    const wy2 = (y2 - hl * Math.sin(ang + 0.52)).toFixed(1);
    const dShaft = `M ${x1} ${y1} Q ${mx.toFixed(1)} ${my.toFixed(1)} ${x2} ${y2}`;
    const dHead = `M ${wx1} ${wy1} L ${x2} ${y2} L ${wx2} ${wy2}`;
    return `<g>
      ${strokePath(dShaft, shaftP, { color: "#1A1A1A", width: w + 3.5 })}
      ${strokePath(dShaft, shaftP, { color: col, width: w })}
      ${headP > 0 ? strokePath(dHead, headP, { color: "#1A1A1A", width: w + 3.5 }) : ""}
      ${headP > 0 ? strokePath(dHead, headP, { color: col, width: w }) : ""}
    </g>`;
  }

  /** Sketchy double-loop hand-drawn marker ellipse around focal numbers/buttons */
  function handCircle(cx, cy, rx, ry, prog, color = "#EB6A50", width = 5.5) {
    const p = clamp(prog);
    if (p <= 0.01) return "";
    const d = `M ${(cx - rx * 0.92).toFixed(1)} ${(cy - ry * 0.25).toFixed(1)} `
      + `C ${(cx - rx * 0.85).toFixed(1)} ${(cy - ry * 1.18).toFixed(1)}, ${(cx + rx * 0.95).toFixed(1)} ${(cy - ry * 1.12).toFixed(1)}, ${(cx + rx * 1.02).toFixed(1)} ${(cy - ry * 0.05).toFixed(1)} `
      + `C ${(cx + rx * 1.06).toFixed(1)} ${(cy + ry * 1.08).toFixed(1)}, ${(cx - rx * 0.98).toFixed(1)} ${(cy + ry * 1.14).toFixed(1)}, ${(cx - rx * 1.03).toFixed(1)} ${(cy + ry * 0.08).toFixed(1)} `
      + `C ${(cx - rx * 1.05).toFixed(1)} ${(cy - ry * 0.72).toFixed(1)}, ${(cx - rx * 0.35).toFixed(1)} ${(cy - ry * 1.05).toFixed(1)}, ${(cx + rx * 0.22).toFixed(1)} ${(cy - ry * 0.96).toFixed(1)}`;
    return `<g style="filter:drop-shadow(2px 2px 0 rgba(26,26,26,0.35));">
      ${strokePath(d, p, { color, width })}
    </g>`;
  }

  /** Progressive hand-drawn ink checkmark inside 42x42 box */
  function handCheckSvg(prog, color = "#1A1A1A") {
    const p = clamp(prog);
    if (p <= 0.01) return "";
    return `<svg width="28" height="28" viewBox="0 0 28 28" style="overflow:visible;">
      ${strokePath("M 4 15 L 11.5 22.5 L 24.5 6", p, { color, width: 4.5 })}
    </svg>`;
  }

  /** Animated Neo-Brutalist Pointer Cursor + Click Squash + Expanding Ink Sparks */
  function cursorOverlay(x, y, clickAge = -1, scale = 1.0) {
    const isClick = clickAge >= 0 && clickAge < 0.45;
    const cProg = isClick ? clickAge / 0.45 : 0;
    const press = isClick ? (1 - 0.16 * Math.sin(clamp(clickAge / 0.16) * Math.PI)) : 1;
    let rays = "";
    if (isClick) {
      const r0 = 14 + 28 * eo(cProg);
      const r1 = 24 + 42 * eo(cProg);
      const op = (1 - eo(cProg)).toFixed(2);
      for (let i = 0; i < 6; i++) {
        const a = (i * 60 - 25) * Math.PI / 180;
        const x1 = (Math.cos(a) * r0).toFixed(1), y1 = (Math.sin(a) * r0).toFixed(1);
        const x2 = (Math.cos(a) * r1).toFixed(1), y2 = (Math.sin(a) * r1).toFixed(1);
        const rc = i % 2 === 0 ? "#F7DF4B" : "#EB6A50";
        rays += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#1A1A1A" stroke-width="6" stroke-linecap="round" opacity="${op}"/>`;
        rays += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${rc}" stroke-width="3.5" stroke-linecap="round" opacity="${op}"/>`;
      }
    }
    return `<div style="position:absolute;left:${x.toFixed(1)}px;top:${y.toFixed(1)}px;pointer-events:none;z-index:65;transform:scale(${(scale * press).toFixed(3)});transform-origin:8px 6px;">
      <svg width="72" height="72" viewBox="-24 -24 72 72" style="overflow:visible;filter:drop-shadow(4px 4px 0 #1A1A1A);">
        ${rays}
        <path d="M 4 3 L 36 22 L 21 26 L 29 41 L 21 45 L 13 30 L 4 39 Z" fill="#FFFDF8" stroke="#1A1A1A" stroke-width="4" stroke-linejoin="round"/>
      </svg>
    </div>`;
  }

  /** Deterministic Neo-Brutalist Confetti / Sparkle / Star Burst */
  function confettiBurst(prog, seed = 11, count = 12, radius = 195) {
    const p = clamp(prog);
    if (p <= 0.01 || p >= 1.0) return "";
    const cols = ["#F7DF4B", "#98E4CC", "#B9AEFA", "#EB6A50", "#5263F3"];
    const ep = eo(p);
    const op = clamp(1.25 - p * 1.25).toFixed(2);
    let shapes = "";
    for (let i = 0; i < count; i++) {
      const ang = (i / count) * Math.PI * 2 + (hash(seed + i * 7) - 0.5) * 0.45;
      const dist = (0.45 + 0.55 * hash(seed + i * 13)) * radius * ep;
      const gx = Math.cos(ang) * dist;
      const gy = Math.sin(ang) * dist * 0.68 + 26 * p * p;
      const rot = (hash(seed + i * 19) * 260 - 130) * ep;
      const col = cols[i % cols.length];
      if (i % 3 === 0) {
        shapes += `<g transform="translate(${gx.toFixed(1)},${gy.toFixed(1)}) rotate(${rot.toFixed(1)})" opacity="${op}">
          <path d="M0 -13 L3.8 -3.8 L13 0 L3.8 3.8 L0 13 L-3.8 3.8 L-13 0 L-3.8 -3.8 Z" fill="${col}" stroke="#1A1A1A" stroke-width="2.4"/>
        </g>`;
      } else {
        shapes += `<g transform="translate(${gx.toFixed(1)},${gy.toFixed(1)}) rotate(${rot.toFixed(1)})" opacity="${op}">
          <rect x="-9" y="-6" width="18" height="12" rx="3" fill="${col}" stroke="#1A1A1A" stroke-width="2.4"/>
        </g>`;
      }
    }
    return `<svg viewBox="-260 -170 520 340" style="position:absolute;left:50%;top:50%;width:520px;height:340px;transform:translate(-50%,-50%);pointer-events:none;overflow:visible;z-index:48;">${shapes}</svg>`;
  }

  /** Animated Misha AI Bot Mini-Mascot Actor (blinks, bobs antenna, glances, cheers!) */
  function mascotBot(t, opts = {}) {
    const sz = opts.size || 106;
    const mood = opts.mood || "happy";
    const bob = Math.sin(t * 4.2) * 3.5;
    const tilt = Math.sin(t * 2.1) * 2.4;
    // Irregular natural blink every ~2.6s
    const blinkCycle = (t * 0.92 + 0.3) % 2.5;
    const isBlink = blinkCycle > 2.36;
    const lookX = opts.lookX ?? (Math.sin(t * 1.5) * 3.2);
    const eyeHtml = isBlink
      ? `<line x1="-22" y1="0" x2="-8" y2="0" stroke="#F7DF4B" stroke-width="4.5" stroke-linecap="round"/>
         <line x1="8" y1="0" x2="22" y2="0" stroke="#F7DF4B" stroke-width="4.5" stroke-linecap="round"/>`
      : (mood === "cheer"
          ? `<path d="M -23 3 Q -15 -7 -7 3" fill="none" stroke="#F7DF4B" stroke-width="4.5" stroke-linecap="round"/>
             <path d="M 7 3 Q 15 -7 23 3" fill="none" stroke="#F7DF4B" stroke-width="4.5" stroke-linecap="round"/>`
          : `<circle cx="${(-15 + lookX).toFixed(1)}" cy="0" r="7.5" fill="#F7DF4B"/><circle cx="${(-13 + lookX).toFixed(1)}" cy="-2.5" r="2.5" fill="#FFFDF8"/>
             <circle cx="${(15 + lookX).toFixed(1)}" cy="0" r="7.5" fill="#F7DF4B"/><circle cx="${(17 + lookX).toFixed(1)}" cy="-2.5" r="2.5" fill="#FFFDF8"/>`);
    return `<svg width="${sz}" height="${sz}" viewBox="-64 -76 128 134" style="overflow:visible;filter:drop-shadow(5px 5px 0 #1A1A1A);">
      <g transform="translate(0,${bob.toFixed(1)}) rotate(${tilt.toFixed(2)})">
        <line x1="0" y1="-40" x2="${(Math.sin(t * 6) * 3).toFixed(1)}" y2="-58" stroke="#1A1A1A" stroke-width="5" stroke-linecap="round"/>
        <circle cx="${(Math.sin(t * 6) * 3).toFixed(1)}" cy="-64" r="9" fill="#F7DF4B" stroke="#1A1A1A" stroke-width="4"/>
        <rect x="-54" y="-12" width="10" height="26" rx="5" fill="#B9AEFA" stroke="#1A1A1A" stroke-width="3.8"/>
        <rect x="44" y="-12" width="10" height="26" rx="5" fill="#98E4CC" stroke="#1A1A1A" stroke-width="3.8"/>
        <rect x="-46" y="-40" width="92" height="80" rx="22" fill="#FFFDF8" stroke="#1A1A1A" stroke-width="4.5"/>
        <rect x="-34" y="-24" width="68" height="38" rx="13" fill="#1A1A1A"/>
        ${eyeHtml}
        <rect x="-26" y="7" width="8" height="4" rx="2" fill="#EB6A50"/>
        <rect x="18" y="7" width="8" height="4" rx="2" fill="#EB6A50"/>
        <rect x="-21" y="21" width="8" height="8" rx="2" fill="#F7DF4B" stroke="#1A1A1A" stroke-width="2.2"/>
        <rect x="-9" y="21" width="8" height="8" rx="2" fill="#5263F3" stroke="#1A1A1A" stroke-width="2.2"/>
        <rect x="3" y="21" width="8" height="8" rx="2" fill="#EB6A50" stroke="#1A1A1A" stroke-width="2.2"/>
        <rect x="15" y="21" width="8" height="8" rx="2" fill="#98E4CC" stroke="#1A1A1A" stroke-width="2.2"/>
      </g>
    </svg>`;
  }

  /**
   * Bespoke Animated Vector Mini-Illustrations (`DK.illust(kind, t, localDt)`)
   * Brings every card, flow diagram, and bento box to life with continuous 30fps drawings!
   */
  function illust(kind, t, localDt = 1.0) {
    const p = clamp(localDt / 0.55);
    switch (kind) {
      case "mic_wave": {
        const bars = Array.from({ length: 9 }, (_, i) => {
          const h = 14 + Math.abs(Math.sin(t * 7.5 + i * 0.75)) * 44;
          const col = i % 2 === 0 ? "#5263F3" : "#EB6A50";
          return `<rect x="${-12 + i * 13}" y="${(-h * 0.5).toFixed(1)}" width="8" height="${h.toFixed(1)}" rx="4" fill="${col}" stroke="#1A1A1A" stroke-width="2"/>`;
        }).join("");
        return `<svg viewBox="-115 -56 230 112" style="width:100%;height:118px;overflow:visible;">
          <g transform="translate(-66,0)">
            <rect x="-18" y="-34" width="36" height="50" rx="18" fill="#F7DF4B" stroke="#1A1A1A" stroke-width="3.8"/>
            <path d="M -27 -4 A 27 27 0 0 0 27 -4" fill="none" stroke="#1A1A1A" stroke-width="3.8" stroke-linecap="round"/>
            <line x1="0" y1="23" x2="0" y2="38" stroke="#1A1A1A" stroke-width="3.8" stroke-linecap="round"/>
            <line x1="-14" y1="38" x2="14" y2="38" stroke="#1A1A1A" stroke-width="3.8" stroke-linecap="round"/>
          </g>
          <g transform="translate(8,0)">${bars}</g>
        </svg>`;
      }
      case "local_pc": {
        const pulse = 1 + 0.07 * Math.sin(t * 5.2);
        return `<svg viewBox="-115 -56 230 112" style="width:100%;height:118px;overflow:visible;">
          <rect x="-74" y="-40" width="124" height="74" rx="10" fill="#FFFDF8" stroke="#1A1A1A" stroke-width="3.8"/>
          <rect x="-64" y="-30" width="104" height="52" rx="6" fill="#DCD6FF" stroke="#1A1A1A" stroke-width="2.5"/>
          <path d="M -88 34 L 64 34 L 76 46 L -100 46 Z" fill="#1A1A1A"/>
          <g transform="translate(52,2) scale(${pulse.toFixed(3)})">
            <path d="M 0 -30 L 28 -18 L 28 6 C 28 24 0 36 0 36 C 0 36 -28 24 -28 6 L -28 -18 Z" fill="#98E4CC" stroke="#1A1A1A" stroke-width="3.6" stroke-linejoin="round"/>
            <rect x="-10" y="-4" width="20" height="16" rx="4" fill="#F7DF4B" stroke="#1A1A1A" stroke-width="2.6"/>
            <path d="M -6 -4 V -10 A 6 6 0 0 1 6 -10 V -4" fill="none" stroke="#1A1A1A" stroke-width="2.6"/>
          </g>
        </svg>`;
      }
      case "video_dub": {
        const waveShift = (t * 36) % 24;
        return `<svg viewBox="-115 -56 230 112" style="width:100%;height:118px;overflow:visible;">
          <rect x="-92" y="-38" width="126" height="76" rx="12" fill="#B9AEFA" stroke="#1A1A1A" stroke-width="3.6"/>
          <polygon points="-38,-16 -38,16 -10,0" fill="#F7DF4B" stroke="#1A1A1A" stroke-width="3.2" stroke-linejoin="round"/>
          <g transform="translate(54,-10)">
            <rect x="-34" y="-26" width="76" height="44" rx="14" fill="#98E4CC" stroke="#1A1A1A" stroke-width="3.4"/>
            <text x="4" y="4" text-anchor="middle" font-family="JetBrains Mono,monospace" font-weight="900" font-size="20" fill="#1A1A1A">MP4</text>
          </g>
          <path d="M -78 24 Q ${(-52 + waveShift * 0.4).toFixed(1)} 12 -28 24 T 22 24" fill="none" stroke="#FFFDF8" stroke-width="3.5" stroke-linecap="round"/>
        </svg>`;
      }
      case "video_select_edit": {
        const boxP = clamp((localDt - 0.15) / 0.55);
        const swapped = localDt > 0.85;
        const cx = lerp(-18, 46, eo(boxP)), cy = lerp(-14, 16, eo(boxP));
        return `<svg viewBox="-125 -56 250 112" style="width:100%;height:118px;overflow:visible;">
          <rect x="-108" y="-42" width="216" height="84" rx="14" fill="#1A1A1A" stroke="#1A1A1A" stroke-width="3.5"/>
          <text x="-88" y="7" font-family="Be Vietnam Pro,sans-serif" font-weight="900" font-size="23" fill="#FFFDF8">Video</text>
          <rect x="-16" y="-19" width="${(106 * eo(boxP)).toFixed(1)}" height="38" rx="7" fill="${swapped ? '#98E4CC' : 'rgba(247,223,75,0.22)'}" stroke="${swapped ? '#98E4CC' : '#F7DF4B'}" stroke-width="3" stroke-dasharray="${swapped ? 'none' : '6 4'}"/>
          <text x="37" y="7" text-anchor="middle" font-family="Be Vietnam Pro,sans-serif" font-weight="900" font-size="22" fill="${swapped ? '#1A1A1A' : '#F7DF4B'}">${swapped ? 'MỚI ✓' : '1 chữ'}</text>
          <path d="M ${cx.toFixed(1)} ${cy.toFixed(1)} l 18 10 l -8 2 l 4 9 l -4 2 l -4 -9 l -6 5 z" fill="#FFFDF8" stroke="#1A1A1A" stroke-width="2.2"/>
        </svg>`;
      }
      case "scissors_token": {
        const snip = Math.abs(Math.sin(t * 5.5)) * 16;
        return `<svg viewBox="-120 -56 240 112" style="width:100%;height:118px;overflow:visible;">
          <!-- Long bloated chat scroll on left -->
          <rect x="-102" y="-40" width="76" height="80" rx="10" fill="#FFFDF8" stroke="#1A1A1A" stroke-width="3.4"/>
          <line x1="-88" y1="-24" x2="-40" y2="-24" stroke="#B5AFA4" stroke-width="5" stroke-linecap="round"/>
          <line x1="-88" y1="-10" x2="-44" y2="-10" stroke="#B5AFA4" stroke-width="5" stroke-linecap="round"/>
          <line x1="-88" y1="4" x2="-40" y2="4" stroke="#EB6A50" stroke-width="4" stroke-dasharray="5 5"/>
          <line x1="-88" y1="20" x2="-46" y2="20" stroke="#98E4CC" stroke-width="7" stroke-linecap="round"/>
          <!-- Animated Scissors in middle -->
          <g transform="translate(-6,0)">
            <line x1="-14" y1="${(-12 - snip * 0.4).toFixed(1)}" x2="18" y2="${(10 + snip * 0.4).toFixed(1)}" stroke="#1A1A1A" stroke-width="4.5" stroke-linecap="round"/>
            <line x1="-14" y1="${(12 + snip * 0.4).toFixed(1)}" x2="18" y2="${(-10 - snip * 0.4).toFixed(1)}" stroke="#1A1A1A" stroke-width="4.5" stroke-linecap="round"/>
            <circle cx="-18" cy="${(-14 - snip * 0.3).toFixed(1)}" r="8" fill="#EB6A50" stroke="#1A1A1A" stroke-width="3"/>
            <circle cx="-18" cy="${(14 + snip * 0.3).toFixed(1)}" r="8" fill="#EB6A50" stroke="#1A1A1A" stroke-width="3"/>
          </g>
          <!-- -43% Token badge on right -->
          <g transform="translate(64,${floatY(t, 3, 3.5).toFixed(1)})">
            <rect x="-42" y="-28" width="84" height="56" rx="16" fill="#F7DF4B" stroke="#1A1A1A" stroke-width="3.6"/>
            <text x="0" y="2" text-anchor="middle" font-family="Be Vietnam Pro,sans-serif" font-weight="900" font-size="25" fill="#1A1A1A">-43%</text>
            <text x="0" y="20" text-anchor="middle" font-family="JetBrains Mono,monospace" font-weight="800" font-size="13" fill="#1A1A1A">TOKEN</text>
          </g>
        </svg>`;
      }
      case "ui_palette_magic": {
        const morph = clamp((localDt - 0.1) / 0.65);
        return `<svg viewBox="-120 -56 240 112" style="width:100%;height:118px;overflow:visible;">
          <rect x="-98" y="-42" width="132" height="84" rx="12" fill="#FFFDF8" stroke="#1A1A1A" stroke-width="3.6"/>
          <rect x="-86" y="-30" width="108" height="22" rx="6" fill="${morph > 0.3 ? '#B9AEFA' : '#E0DBD1'}" stroke="#1A1A1A" stroke-width="2.4"/>
          <rect x="-86" y="-1" width="50" height="30" rx="6" fill="${morph > 0.5 ? '#98E4CC' : '#E0DBD1'}" stroke="#1A1A1A" stroke-width="2.4"/>
          <rect x="-28" y="-1" width="50" height="30" rx="6" fill="${morph > 0.65 ? '#F7DF4B' : '#E0DBD1'}" stroke="#1A1A1A" stroke-width="2.4"/>
          <!-- Swatch wheel on right -->
          <g transform="translate(68,0) rotate(${(Math.sin(t * 2.2) * 8).toFixed(1)})">
            <circle cx="0" cy="0" r="34" fill="#F6AFA2" stroke="#1A1A1A" stroke-width="3.6"/>
            <circle cx="-11" cy="-10" r="7" fill="#F7DF4B" stroke="#1A1A1A" stroke-width="2.2"/>
            <circle cx="11" cy="-8" r="7" fill="#5263F3" stroke="#1A1A1A" stroke-width="2.2"/>
            <circle cx="0" cy="13" r="7" fill="#98E4CC" stroke="#1A1A1A" stroke-width="2.2"/>
          </g>
        </svg>`;
      }
      case "web_store_card": {
        const buyPop = spring(clamp((localDt - 0.18) * 1.6), 240, 15, 1);
        return `<svg viewBox="-120 -56 240 112" style="width:100%;height:118px;overflow:visible;">
          <rect x="-104" y="-44" width="208" height="88" rx="14" fill="#FFFDF8" stroke="#1A1A1A" stroke-width="3.6"/>
          <rect x="-90" y="-30" width="76" height="60" rx="10" fill="#B9AEFA" stroke="#1A1A1A" stroke-width="2.6"/>
          <circle cx="-52" cy="-2" r="16" fill="#F7DF4B" stroke="#1A1A1A" stroke-width="2.4"/>
          <rect x="0" y="-26" width="84" height="10" rx="5" fill="#1A1A1A"/>
          <rect x="0" y="-10" width="60" height="8" rx="4" fill="#A09A8E"/>
          <g transform="translate(44,18) scale(${(0.4 + 0.6 * buyPop).toFixed(3)})">
            <rect x="-44" y="-14" width="88" height="28" rx="10" fill="#98E4CC" stroke="#1A1A1A" stroke-width="2.8"/>
            <text x="0" y="5" text-anchor="middle" font-family="Be Vietnam Pro,sans-serif" font-weight="900" font-size="14" fill="#1A1A1A">MUA ✓</text>
          </g>
        </svg>`;
      }
      case "fast_answer_doc": {
        const chk = clamp((localDt - 0.15) / 0.45);
        return `<svg viewBox="-120 -56 240 112" style="width:100%;height:118px;overflow:visible;">
          <rect x="-102" y="-42" width="136" height="84" rx="14" fill="#FFFDF8" stroke="#1A1A1A" stroke-width="3.6"/>
          <rect x="-86" y="-22" width="104" height="12" rx="6" fill="#98E4CC" stroke="#1A1A1A" stroke-width="2.2"/>
          <rect x="-86" y="2" width="82" height="12" rx="6" fill="#F7DF4B" stroke="#1A1A1A" stroke-width="2.2"/>
          <g transform="translate(68,${floatY(t, 5, 3.5).toFixed(1)})">
            <circle cx="0" cy="0" r="30" fill="#98E4CC" stroke="#1A1A1A" stroke-width="3.6"/>
            <path d="M -13 1 L -3 11 L 15 -9" fill="none" stroke="#1A1A1A" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"
              pathLength="1" stroke-dasharray="1" stroke-dashoffset="${(1 - eo(chk)).toFixed(3)}"/>
          </g>
        </svg>`;
      }
      default: {
        return `<svg viewBox="-100 -50 200 100" style="width:100%;height:105px;overflow:visible;">
          <rect x="-60" y="-32" width="120" height="64" rx="16" fill="#F7DF4B" stroke="#1A1A1A" stroke-width="3.6"/>
          <path d="M -22 2 L -6 16 L 24 -14" fill="none" stroke="#1A1A1A" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>`;
      }
    }
  }

  window.DRAW_KIT = {
    clamp, lerp, seg, eo, eio, back, spring, squash, hash,
    floatY, floatRot, monotone,
    strokePath, handArrow, handCircle, handCheckSvg,
    cursorOverlay, confettiBurst, mascotBot, illust
  };
})();
