/* canvas-explainer components — HTML/SVG builders that match the measured "Đất" channel look.
 * Every function returns an HTML string to pass as `html:` to S.add({...}).
 * Palette measured from the reference video frames (see references/style-guide.md).
 */
(function () {
  const P = {
    bg: '#101116', panel: '#1b1f25', panel2: '#22262d', border: '#2c3139', borderHi: '#3a3f48',
    text: '#f4f4f5', muted: '#8d939c', faint: '#4a4f58', skel: '#c9ccd2', skel2: '#555a63',
    blue: '#7cc4ee', gold: '#f0b54a', goldFill: '#3b3223', goldLine: '#c9a14a',
    red: '#e5575f', redFill: '#4a1c20', orange: '#d9774a', green: '#86d07a', greenFill: '#1f3323',
    brick: '#b65a3a', brickDark: '#8c3f27', outline: '#2a1d1d', cream: '#f3e9dc', teal: '#4f7d99',
  };
  const BASE = (window.ASSET_BASE || '../engine/assets');
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');

  const C = {
    P,
    /** brand logo from assets/logos/<name>.svg (devicon) */
    logo: (name, size = 64) => `<img src="${BASE}/logos/${name}.svg" style="width:${size}px;height:${size}px;display:block;object-fit:contain">`,
    /** illustrated character / object PNG from assets/characters/<name>.png */
    art: (name, size = 150) => `<img src="${BASE}/characters/${name}.png" style="width:${size}px;height:auto;display:block">`,
    /** rounded dark tile that holds a logo/icon (the most common unit in the style) */
    tile: (inner, size = 92, opt = {}) => `<div class="tile" style="width:${size}px;height:${size}px;border-radius:${opt.r ?? Math.round(size * .17)}px;${opt.accent ? `border-color:${opt.accent};box-shadow:0 0 0 1px ${opt.accent} inset;` : ''}${opt.bg ? `background:${opt.bg};` : ''}">${inner}${opt.badge ? `<div class="badge">${opt.badge}</div>` : ''}</div>`,
    /** group strip of tiles in one dark capsule (e.g. ecosystem logos) */
    strip: (inners, size = 64, gap = 14) => `<div class="strip" style="gap:${gap}px;padding:${gap}px ${gap + 4}px">${inners.map(i => `<div style="width:${size}px;height:${size}px;display:flex;align-items:center;justify-content:center">${i}</div>`).join('')}</div>`,
    /** bare label text (no box) — the style's only text */
    label: (text, opt = {}) => `<div class="label" style="font-size:${opt.size ?? 40}px;color:${opt.color ?? P.text};font-weight:${opt.weight ?? 700};${opt.mono ? 'font-family:JBM,monospace;' : ''}${opt.nowrap === false ? '' : 'white-space:nowrap;'}${opt.style || ''}">${text}</div>`,
    /** emphasis title: bold sans + italic serif accent (used from 04/12 videos on) */
    title: (plain, accent, opt = {}) => `<div class="label" style="font-size:${opt.size ?? 64}px;color:${P.text};font-weight:800;white-space:nowrap">${plain} <span style="font-family:LoraI,serif;font-style:italic;font-weight:600;color:${opt.color ?? P.gold}">${accent}</span></div>`,
    bigNumber: (text, opt = {}) => `<div class="label" style="font-size:${opt.size ?? 120}px;color:${opt.color ?? P.gold};font-weight:800;letter-spacing:-2px">${text}</div>`,
    /** source caption (tiny, muted) — the video shows citations like "Microsoft MSRC 2019 · Google Chromium 2020" */
    source: text => `<div class="label" style="font-size:20px;color:${P.muted};font-weight:600;white-space:nowrap">${esc(text)}</div>`,
    /** CPU chip with gold pins; inner = logo or icon html */
    chip: (inner = '', size = 120) => {
      const pins = n => Array.from({ length: n }, () => '<i></i>').join('');
      return `<div class="chip" style="width:${size}px;height:${size}px"><div class="pins t">${pins(8)}</div><div class="pins b">${pins(8)}</div><div class="pins l">${pins(8)}</div><div class="pins r">${pins(8)}</div><div class="core">${inner}</div></div>`;
    },
    /** list card that grows row by row (skeleton text lines + gold pill) — rows: [{icon, w}] */
    listRow: (icon, w = 150, pill = P.gold) => `<div class="lrow"><div class="lic">${icon}</div><div class="lines"><b style="width:${w}px"></b><i style="width:${Math.round(w * .55)}px"></i></div><div class="pill" style="background:${pill}"></div></div>`,
    card: (inner, opt = {}) => `<div class="card" style="${opt.w ? `width:${opt.w}px;` : ''}${opt.h ? `height:${opt.h}px;` : ''}${opt.pad !== undefined ? `padding:${opt.pad}px;` : ''}${opt.accent ? `border-color:${opt.accent};` : ''}">${opt.title ? `<div class="ctitle" style="${opt.accent ? `color:${opt.accent}` : ''}">${opt.title}</div>` : ''}${inner}</div>`,
    /** memory cell; state: empty | gold | red | dashed | blue | green | grey */
    cell: (v = '', state = 'empty', size = 64) => `<div class="cell ${state}" style="width:${size}px;height:${size}px;font-size:${Math.round(size * .34)}px">${v}</div>`,
    cells: (arr, size = 64, gap = 10) => `<div style="display:flex;gap:${gap}px">${arr.map(c => typeof c === 'string' ? C.cell('', c, size) : C.cell(c.v ?? '', c.s ?? 'empty', size)).join('')}</div>`,
    /** code panel with fake syntax colours. lines: array of strings; use [[k]]keyword[[/]], [[s]]string[[/]], [[n]]number[[/]], [[c]]comment[[/]], [[h]]highlight-box[[/]]
     *  opt.highlight: 1-based line numbers to tint blue; opt.bracket: [startLine, endLine, color] glowing vertical side-bar */
    code: (title, lines, opt = {}) => {
      const fmt = l => esc(l).replace(/\[\[(k|s|n|c|f|h|r|g)\]\]/g, (_, c) => `<span class="tk-${c}">`).replace(/\[\[\/\]\]/g, '</span>');
      const hl = new Set(opt.highlight || []);
      const brk = opt.bracket || null;
      return `<div class="code" style="width:${opt.w ?? 560}px;font-size:${opt.size ?? 19}px;${opt.border ? `border-color:${opt.border};` : ''}"><div class="cbar"><i></i><i></i><i></i><span>${esc(title)}</span></div><div class="cbody">${lines.map((l, i) => {
        const ln = i + 1;
        const isHl = hl.has(ln);
        const isBrk = brk && ln >= brk[0] && ln <= brk[1];
        return `<div class="cl${isHl ? ' hl' : ''}${isBrk ? ' brk' : ''}"${isBrk ? ` style="--brk:${brk[2] || P.green}"` : ''}><em>${opt.nums === false ? '' : ln}</em><span>${fmt(l)}</span></div>`;
      }).join('')}</div></div>`;
    },
    /** compiler / runtime error panel (red outline), lines highlighted like rustc output */
    errorPanel: (lines, opt = {}) => C.code(opt.title ?? '', lines, Object.assign({ border: P.red, nums: false }, opt)).replace('<div class="cbar">', `<div class="cbar" style="${opt.title ? '' : 'display:none'}">`),
    /** single-line error pill e.g. "Segmentation fault (core dumped)" */
    errorPill: (text, opt = {}) => `<div class="epill" style="font-size:${opt.size ?? 22}px">${esc(text)}</div>`,
    /** small rounded code token, e.g. &mut, 'a, async fn */
    token: (text, color = P.gold) => `<div class="token" style="color:${color};border-color:${color}">${esc(text)}</div>`,
    /** red X / green check badges */
    xBadge: (size = 44) => `<div class="xb" style="width:${size}px;height:${size}px"><svg viewBox="0 0 24 24" width="${size * .55}" height="${size * .55}"><path d="M5 5L19 19M19 5L5 19" stroke="${P.red}" stroke-width="3" stroke-linecap="round"/></svg></div>`,
    checkBadge: (size = 44) => `<div class="cb" style="width:${size}px;height:${size}px"><svg viewBox="0 0 24 24" width="${size * .6}" height="${size * .6}"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="${P.green}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></div>`,
    /** mouse cursor (white arrow) */
    cursor: (size = 46) => `<svg width="${size}" height="${size * 1.3}" viewBox="0 0 20 26"><path d="M2 2 L2 21 L7 16.5 L10.5 24 L13.5 22.6 L10 15.3 L16.5 15.3 Z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>`,
    /** gauge (speed) & shield (safety) icons — line icons inside tiles */
    icon: (name, size = 46, color) => {
      const s = (d, c = color || P.text, w = 2.2) => `<svg viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
      const I = {
        gauge: s(`<path d="M4.5 16a8 8 0 1 1 15 0"/><path d="M12 13l4-2.5" stroke="${P.orange}"/>`),
        shield: s(`<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z" stroke="${P.blue}"/><path d="M9 12l2 2 4-4" stroke="${P.green}"/>`),
        ram: s(`<rect x="2" y="7" width="20" height="9" rx="1.5"/><path d="M5 10h2v3H5zM9 10h2v3H9zM13 10h2v3h-2zM17 10h2v3h-2zM4 16v2M8 16v2M12 16v2M16 16v2M20 16v2"/>`, P.muted, 1.6),
        server: s(`<rect x="4" y="3" width="16" height="6" rx="1.5"/><rect x="4" y="11" width="16" height="6" rx="1.5"/><path d="M7 6h5M7 14h5"/><circle cx="16.5" cy="6" r=".6" stroke="${P.green}"/><circle cx="16.5" cy="14" r=".6" stroke="${P.green}"/>`, P.muted),
        doc: s(`<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/><circle cx="12" cy="14" r="3.2" stroke="${P.red}"/>`, P.cream, 1.8),
        terminal: s(`<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 10l3 2-3 2M12 15h5"/>`, P.muted),
        globe: s(`<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c3 3 3 14 0 17M12 3.5c-3 3-3 14 0 17"/>`, P.blue),
        bolt: s(`<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>`, P.gold),
        clock: s(`<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3 2"/>`, P.text),
        lock: s(`<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>`, P.gold),
        user: s(`<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4.5 4.5-6.5 8-6.5s7 2 8 6.5"/>`, P.text),
        gear: s(`<circle cx="12" cy="12" r="3.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.2 5.2l2.1 2.1M16.7 16.7l2.1 2.1M5.2 18.8l2.1-2.1M16.7 7.3l2.1-2.1"/>`, P.gold),
        loop: s(`<path d="M7 8a4 4 0 1 0 0 8c3 0 7-8 10-8a4 4 0 1 1 0 8c-3 0-7-8-10-8z"/>`, P.text),
        book: s(`<path d="M3 5c3-1 6-1 9 1 3-2 6-2 9-1v14c-3-1-6-1-9 1-3-2-6-2-9-1z"/><path d="M12 6v14"/>`, P.cream, 1.8),
        chart: s(`<path d="M4 20V4M4 20h16"/><path d="M7 15l4-4 3 3 5-6" stroke="${P.green}"/>`, P.muted),
        money: s(`<ellipse cx="12" cy="7" rx="7" ry="3"/><path d="M5 7v5c0 1.7 3.1 3 7 3s7-1.3 7-3V7M5 12v5c0 1.7 3.1 3 7 3s7-1.3 7-3v-5"/>`, P.gold),
        warn: s(`<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/>`, P.red),
        cloud: s(`<path d="M7 18a5 5 0 0 1-.5-10A6 6 0 0 1 18 9a4.5 4.5 0 0 1-.5 9z"/>`, P.orange),
        database: s(`<ellipse cx="12" cy="5.5" rx="7" ry="2.8"/><path d="M5 5.5v13c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8v-13M5 12c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8"/>`, P.blue),
        phone: s(`<rect x="7" y="2.5" width="10" height="19" rx="2"/><path d="M11 18.5h2"/>`, P.text),
        brain: s(`<path d="M9 4a3 3 0 0 0-3 3 3 3 0 0 0-2 5 3 3 0 0 0 2 5 3 3 0 0 0 3 3V4zM15 4a3 3 0 0 1 3 3 3 3 0 0 1 2 5 3 3 0 0 1-2 5 3 3 0 0 1-3 3V4z"/>`, P.blue),
      };
      return I[name] || s('<circle cx="12" cy="12" r="8"/>');
    },
    /** balance scale (trade-off device). update tilt via props {tilt:-1..1} with C.scaleUpdate */
    scale: (left = '', right = '', leftLabel = '', rightLabel = '') => `<div class="scale">
      <div class="beam"><div class="bar"></div><div class="pivot"></div>
        <div class="pan l"><svg width="150" height="110" viewBox="0 0 150 110"><path d="M75 4 L18 78 M75 4 L132 78" stroke="#c9ccd2" stroke-width="2.2"/><path d="M8 80 Q75 112 142 80 Z" fill="#2a2e35" stroke="#3a3f48" stroke-width="2"/></svg><div class="pc">${left}</div><div class="pl">${leftLabel}</div></div>
        <div class="pan r"><svg width="150" height="110" viewBox="0 0 150 110"><path d="M75 4 L18 78 M75 4 L132 78" stroke="#c9ccd2" stroke-width="2.2"/><path d="M8 80 Q75 112 142 80 Z" fill="#2a2e35" stroke="#3a3f48" stroke-width="2"/></svg><div class="pc">${right}</div><div class="pl">${rightLabel}</div></div>
      </div><div class="post"></div><div class="foot"></div></div>`,
    scaleUpdate: (v, n) => {
      const deg = v.tilt * 9; const beam = n.querySelector('.beam'); if (!beam) return;
      beam.style.transform = `rotate(${deg}deg)`;
      n.querySelectorAll('.pan').forEach(p => p.style.transform = `translateX(-50%) rotate(${-deg}deg)`);
    },
    /** barrier gate (compiler checkpoint). props {prog:0 closed → 1 open}, lights turn green when open */
    gate: (logoInner = '', w = 300) => `<div class="gate" style="width:${w}px">
      <div class="gtop">${['', ''].map(() => '<i class="lt"></i>').join(`<div class="glogo">${logoInner}</div>`)}</div>
      <div class="gcol l">${'<b></b>'.repeat(5)}</div><div class="gcol r">${'<b></b>'.repeat(5)}</div>
      <div class="garm"><div class="arm"></div><div class="hub"></div></div><div class="gfoot l"></div><div class="gfoot r"></div></div>`,
    gateUpdate: (v, n) => {
      const arm = n.querySelector('.garm'); if (!arm) return;
      arm.style.transform = `rotate(${-v.prog * 52}deg)`;
      n.querySelectorAll('.lt').forEach(l => l.style.background = v.prog > .5 ? P.green : '#ef5a5a');
    },
    /** brick wall */
    bricks: (cols = 3, rows = 7, bw = 34, bh = 17) => {
      let out = ''; for (let r = 0; r < rows; r++) for (let c = 0; c < cols + (r % 2); c++) { const x = c * bw - (r % 2 ? bw / 2 : 0); out += `<rect x="${Math.max(0, x) + 1}" y="${r * bh + 1}" width="${Math.min(bw - 2, x < 0 ? bw / 2 - 2 : bw - 2, cols * bw - x - 2)}" height="${bh - 2}" rx="1.5"/>`; }
      return `<svg width="${cols * bw}" height="${rows * bh}" class="bricks"><g fill="${P.brick}" stroke="${P.brickDark}" stroke-width="1.5">${out}</g></svg>`;
    },
    /** AI agent robot (orange pixel robot used as the AI character) */
    robot: (size = 110) => `<svg width="${size}" height="${size * .78}" viewBox="0 0 64 50"><rect x="10" y="6" width="44" height="30" rx="3" fill="#d9654f"/><rect x="4" y="18" width="7" height="4" fill="#d9654f"/><rect x="53" y="18" width="7" height="4" fill="#d9654f"/><rect x="22" y="15" width="4" height="9" fill="#2a1d1d"/><rect x="38" y="15" width="4" height="9" fill="#2a1d1d"/><g fill="#d9654f"><rect x="14" y="36" width="4" height="7"/><rect x="24" y="36" width="4" height="7"/><rect x="36" y="36" width="4" height="7"/><rect x="46" y="36" width="4" height="7"/></g></svg>`,
    /** monitor with code lines */
    monitor: (w = 220) => `<svg width="${w}" height="${w * .9}" viewBox="0 0 120 108"><rect x="4" y="4" width="112" height="72" rx="4" fill="#1d2228" stroke="#3a3f48" stroke-width="3"/><g stroke-linecap="round" stroke-width="4"><path d="M16 20h26" stroke="#f4f4f5"/><path d="M16 31h40" stroke="#6fa8c7"/><path d="M22 42h34" stroke="#6fa8c7"/><path d="M22 53h44" stroke="#5fae7a"/><path d="M16 64h22" stroke="#e0a83a"/></g><rect x="54" y="76" width="12" height="16" fill="#c9ccd2"/><rect x="28" y="92" width="64" height="7" rx="2" fill="#c9ccd2"/><path d="M28 104h64" stroke="#c9ccd2" stroke-width="3" stroke-dasharray="2 3"/></svg>`,
    /** latency chart panel; points 0..1 (y up). color red for spiky, green for flat */
    chart: (points, opt = {}) => {
      const w = opt.w ?? 520, h = opt.h ?? 150, pad = 26;
      const pts = points.map((y, i) => `${pad + i * (w - 2 * pad) / (points.length - 1)},${h - pad - y * (h - 2 * pad - 20)}`).join(' ');
      return `<div class="chartp" style="width:${w}px;height:${h}px"><div class="clab">${opt.label ?? 'độ trễ'}</div><svg width="${w}" height="${h}"><polyline points="${pts}" fill="none" stroke="${opt.color ?? P.red}" stroke-width="2.6" stroke-linejoin="round" pathLength="1" class="cline"/></svg></div>`;
    },
    chartUpdate: (v, n) => { const l = n.querySelector('.cline'); if (l) { l.style.strokeDasharray = 1; l.style.strokeDashoffset = 1 - v.prog; } },
    spikes: (n = 60, at = [20, 40], h = .9) => Array.from({ length: n }, (_, i) => at.some(a => Math.abs(i - a) === 0) ? h : at.some(a => Math.abs(i - a) === 1) ? .12 : .1),
    /** waffle grid (percent visual). filled cells coloured */
    waffle: (cols = 10, rows = 10, filled = 70, color = P.red, size = 26, gap = 6) => {
      let out = ''; const total = cols * rows; for (let i = 0; i < total; i++) { const on = i < filled; out += `<i style="width:${size}px;height:${size}px;background:${on ? '#7a2630' : '#22262d'};border-color:${on ? color : '#2c3139'}"></i>`; }
      return `<div class="waffle" style="grid-template-columns:repeat(${cols},${size}px);gap:${gap}px">${out}</div>`;
    },
    /** progress / resource bar made of blocks (CPU ███) */
    blocks: (n, color = P.gold, size = 22) => `<div style="display:flex;gap:6px">${Array.from({ length: n }, () => `<i style="display:block;width:${size}px;height:${size}px;border-radius:4px;background:${color}"></i>`).join('')}</div>`,
    /** curly braces {  } around content (scope) */
    braces: (inner, h = 260) => `<div style="display:flex;align-items:center;gap:30px"><svg width="40" height="${h}" viewBox="0 0 40 260"><path d="M34 6 C14 6 18 30 18 60 L18 110 C18 124 12 130 4 130 C12 130 18 136 18 150 L18 200 C18 230 14 254 34 254" fill="none" stroke="#9aa0a8" stroke-width="6" stroke-linecap="round"/></svg>${inner}<svg width="40" height="${h}" viewBox="0 0 40 260"><path d="M6 6 C26 6 22 30 22 60 L22 110 C22 124 28 130 36 130 C28 130 22 136 22 150 L22 200 C22 230 26 254 6 254" fill="none" stroke="#9aa0a8" stroke-width="6" stroke-linecap="round"/></svg></div>`,
    /** 'VS' divider */
    vs: () => `<div class="vs">VS</div>`,
    /** generic outlined region (e.g. "Hệ thống", "Web", "Dữ liệu" zones) */
    zone: (title, w, h, color = P.border) => `<div class="zone" style="width:${w}px;height:${h}px;border-color:${color}"><span style="color:${color === P.border ? P.muted : color}">${title}</span></div>`,
    /** conveyor: a long strip of items that scrolls inside a fixed window (requests / command queue).
     *  html: C.conveyor(itemsHtml, {w, h});  update: C.conveyorUpdate({t0, speed, stop, dir})  (speed px/s, stop = time it freezes) */
    conveyor: (items, opt = {}) => `<div class="conv" style="width:${opt.w ?? 600}px;height:${opt.h ?? 80}px;overflow:hidden;position:relative;${opt.fade === false ? '' : '-webkit-mask-image:linear-gradient(90deg,transparent,#000 12%,#000 88%,transparent);'}"><div class="convin" style="position:absolute;top:50%;display:flex;gap:${opt.gap ?? 12}px;transform:translateY(-50%)">${items}${items}${items}</div></div>`,
    conveyorUpdate: ({ t0 = 0, speed = 80, stop = 1e9, dir = -1 } = {}) => (v, n, t) => {
      const inn = n.querySelector('.convin'); if (!inn) return;
      const tt = Math.max(0, Math.min(t, stop) - t0); const period = inn.scrollWidth / 3 || 1;
      const off = (tt * speed) % period; inn.style.left = (dir < 0 ? -off : off - period) + 'px';
    },
    /** dots flowing along a line (requests) */
    dotsLine: (n = 8, gap = 34, color = P.gold) => `<div style="display:flex;align-items:center;gap:${gap - 12}px">${Array.from({ length: n }, () => `<i style="display:block;width:12px;height:12px;border-radius:50%;background:${color}"></i>`).join('')}</div>`,

    /* ---- Gen-2 components (Python / Linus / Load Balancer / Docker) ---- */
    /** concept badge card: bold white title + italic coral/orange serif subtitle */
    concept: (title, sub = '', opt = {}) => `<div class="concept" style="${opt.w ? `width:${opt.w}px;` : ''}">${`<div class="ct">${esc(title)}</div>`}${sub ? `<div class="cs" style="${opt.color ? `color:${opt.color};` : ''}">${esc(sub)}</div>` : ''}</div>`,
    /** stacked architecture layers (Docker image layers / VM stack). layers: [{icon, label, right, accent, dashed}] */
    layerStack: (layers, opt = {}) => `<div class="lstack" style="width:${opt.w ?? 500}px">${layers.map(l => `<div class="lrow-bar${l.dashed ? ' dashed' : ''}" style="${l.accent && !l.dashed ? `border-left-color:${l.accent};` : ''}"><div class="ll">${l.icon || ''}<span>${esc(l.label)}</span></div>${l.right ? `<div class="lr">${esc(l.right)}</div>` : ''}</div>`).join('')}</div>`,
    /** horizontal benchmark bar chart (Python video). rows: [{icon, label, pct (0..100), val, color}] */
    barChart: (rows, opt = {}) => `<div class="barchart" style="width:${opt.w ?? 720}px">${rows.map(r => `<div class="brow"><div class="bl">${r.icon || ''}<span>${esc(r.label)}</span></div><div class="bt"><div class="bf" data-pct="${r.pct}" style="width:${r.pct}%;background:${r.color || P.gold}"></div></div><div class="bv" style="color:${r.color || P.gold}">${esc(r.val)}</div></div>`).join('')}</div>`,
    barChartUpdate: (v, n) => { n.querySelectorAll('.bf').forEach(b => { b.style.transform = `scaleX(${Math.max(0, Math.min(1, v.prog))})`; }); },
    /** minimal terminal command box (Docker ghostty). animate typing with C.terminalUpdate */
    terminal: (title, cmd, opt = {}) => `<div class="term" style="width:${opt.w ?? 560}px"><div class="tbar"><span>${esc(title)}</span></div><div class="tbody"><span class="prompt">&gt;</span><span class="tcmd" data-cmd="${esc(cmd)}">${esc(cmd)}</span></div></div>`,
    terminalUpdate: (v, n) => { const el = n.querySelector('.tcmd'); if (!el) return; const full = el.dataset.cmd || ''; el.textContent = full.slice(0, Math.round(full.length * Math.max(0, Math.min(1, v.prog)))); },
    /** server resource meters (CPU / RAM / Disk). rows: [{label, pct, color}] */
    meters: (rows, opt = {}) => `<div class="meters" style="width:${opt.w ?? 320}px">${rows.map(r => `<div class="mrow"><div class="ml">${esc(r.label)}</div><div class="mt"><div class="mf" style="width:${r.pct}%;background:${r.color || (r.pct > 80 ? P.red : P.green)}"></div></div><div class="mv">${r.pct}%</div></div>`).join('')}</div>`,
    /** compact summary checklist card (max 4 short items). items: [{text, ok:true|false}] */
    checklist: (title, items, opt = {}) => `<div class="chk" style="width:${opt.w ?? 460}px">${title ? `<div class="chkt">${esc(title)}</div>` : ''}${items.map(it => `<div class="chkr"><span>${esc(it.text)}</span>${it.ok ? C.checkBadge(28) : C.xBadge(28)}</div>`).join('')}</div>`,
    /** gold pill for dates/years ("25 · 8 · 1991", "2005") */
    datePill: (text, opt = {}) => `<div class="datepill" style="${opt.bg ? `background:${opt.bg};` : ''}${opt.color ? `color:${opt.color};` : ''}">${esc(text)}</div>`,
    /** real-person circular portrait with gold ring + pill name tag */
    portrait: (src, name, size = 160) => `<div class="portrait"><div class="pring" style="width:${size}px;height:${size}px"><img src="${src}"></div>${name ? `<div class="pname">${esc(name)}</div>` : ''}</div>`,
    /** big stat card (Docker 11:00 — "30M+ người dùng Docker Hub") */
    statCard: (num, caption = '', opt = {}) => `<div class="statcard" style="${opt.w ? `width:${opt.w}px;` : ''}"><div class="sn" style="${opt.color ? `color:${opt.color};` : ''}">${esc(num)}</div>${caption ? `<div class="sc">${esc(caption)}</div>` : ''}</div>`,
    /** numbered 1..4 summary / takeaway card (Docker 12:28 — "Chi phí ẩn" / "Bắt đầu với...") */
    numberedCard: (title, items, opt = {}) => `<div class="numcard" style="width:${opt.w ?? 560}px">${title ? `<div class="nct">${esc(title)}</div>` : ''}${items.map((it, i) => `<div class="ncr"><div class="ncb">${i + 1}</div><div><div class="nch">${esc(it.head)}</div>${it.sub ? `<div class="ncs">${esc(it.sub)}</div>` : ''}</div></div>`).join('')}</div>`,
    /** quote card or debunked myth card with red strikethrough (PC Parts 1:12, Linus 7:20) */
    quoteCard: (textHtml, opt = {}) => `<div class="qcard${opt.myth ? ' myth' : ''}" style="width:${opt.w ?? 700}px"><span class="qmark">&ldquo;</span><div class="qtxt">${textHtml}</div></div>`,
    /** viewer objection speech bubble with downward pointer (PC Parts 2:48, Linus 5:30) */
    speechBubble: (text, opt = {}) => `<div class="sbubble" style="width:${opt.w ?? 520}px">${esc(text)}</div>`,
    /** FIFO visual queue tube with circular joints (Queue 2:00, 3:12). items: array of inner HTML */
    queueTube: (items) => `<div class="qtube">${items.map(it => `<div class="qslot">${it}</div>`).join('')}</div>`,
    /** vertical bar chart (PC Parts 0:48, 1:36). bars: [{label, h (px), color}] */
    vBarChart: (bars, opt = {}) => `<div class="vbarchart" style="height:${opt.h ?? 240}px">${bars.map(b => `<div class="vbcol"><div class="vbbar" style="height:${b.h}px;background:${b.color || P.gold}"></div>${b.label ? `<div class="vblab">${esc(b.label)}</div>` : ''}</div>`).join('')}</div>`,
    vBarUpdate: (v, n) => { n.querySelectorAll('.vbbar').forEach(b => { b.style.transform = `scaleY(${Math.max(0, Math.min(1, v.prog))})`; }); },
    /** angled red warning stamp (Load Balancer 12:28 — "TRÀN BỘ NHỚ") */
    stamp: (text) => `<div class="stamp">${esc(text)}</div>`,
    /** clean signature outro (Linus 9:10) */
    outro: (logoHtml = '', sub = 'hẹn gặp lại trong video tiếp theo') => `<div class="outro">${C.title('Cảm ơn bạn', 'đã xem', { size: 68, color: P.orange })}<div class="opill">${esc(sub)}</div>${logoHtml ? C.tile(logoHtml, 92) : ''}</div>`,
  };
  window.C = C;
})();
