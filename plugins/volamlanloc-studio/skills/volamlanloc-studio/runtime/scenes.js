(function() {
  const STROKE = "#2D2520";

  function esc(s) {
    return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function sharedDefs() {
    return `
      <defs>
        <filter id="vll-paper-grain" x="0%" y="0%" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.014" numOctaves="4" seed="7" result="noise"/>
          <feColorMatrix type="matrix" values="
            0 0 0 0 0.72
            0 0 0 0 0.56
            0 0 0 0 0.34
            0 0 0 0.17 0" in="noise" result="tint"/>
          <feComposite in="tint" in2="SourceGraphic" operator="atop"/>
        </filter>
        <linearGradient id="vll-night-sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#17203B"/>
          <stop offset="65%" stop-color="#223055"/>
          <stop offset="100%" stop-color="#2D3E69"/>
        </linearGradient>
        <radialGradient id="vll-moon-glow" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#FFFBE0" stop-opacity="0.45"/>
          <stop offset="55%" stop-color="#FAF3D0" stop-opacity="0.14"/>
          <stop offset="100%" stop-color="#FAF3D0" stop-opacity="0"/>
        </radialGradient>
        <linearGradient id="vll-day-sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#87BCE5"/>
          <stop offset="100%" stop-color="#C8E6F2"/>
        </linearGradient>
        <linearGradient id="vll-sunset-sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#E7B37C"/>
          <stop offset="100%" stop-color="#F6DFB8"/>
        </linearGradient>
        <linearGradient id="vll-parchment-bg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#D9B17C"/>
          <stop offset="50%" stop-color="#D2A46D"/>
          <stop offset="100%" stop-color="#C99860"/>
        </linearGradient>
      </defs>
    `;
  }

  function renderWatercolorParchmentBackdrop() {
    return `
      <rect width="1920" height="1080" fill="url(#vll-parchment-bg)"/>
      <!-- Organic watercolor blotches matching @VoLamLanLoc parchment wash -->
      <path d="M 460 440 Q 610 260 880 310 Q 1160 270 1280 450 Q 1340 650 1120 740 Q 860 790 610 700 Q 410 620 460 440 Z" fill="#BFA874" opacity="0.42"/>
      <path d="M 920 360 Q 1120 290 1320 420 Q 1410 570 1250 690 Q 1030 730 920 580 Z" fill="#C49A62" opacity="0.32"/>
      <path d="M 220 180 Q 420 110 560 240 Q 510 380 310 350 Q 160 310 220 180 Z" fill="#E3C18D" opacity="0.26"/>
      <path d="M 1420 680 Q 1660 610 1790 770 Q 1710 930 1480 880 Z" fill="#B98A54" opacity="0.22"/>
      <rect width="1920" height="1080" fill="#D4A875" opacity="0.18" filter="url(#vll-paper-grain)"/>
    `;
  }

  function renderWuxiaCloud(x, y, scale) {
    return `
      <g transform="translate(${x}, ${y}) scale(${scale || 1})">
        <path d="M -56 12 Q -68 12 -68 0 Q -68 -12 -52 -12 Q -46 -28 -26 -28 Q -12 -28 -4 -20 Q 6 -34 26 -30 Q 44 -26 46 -12 Q 66 -12 66 2 Q 66 12 52 12 Z"
              fill="#FAF6EE" stroke="${STROKE}" stroke-width="2.6" stroke-linejoin="round"/>
      </g>
    `;
  }

  function renderTopAndBottomBeats(sc, t, ctx) {
    let html = "";
    const topAt = sc.topBeatAt ? ctx.resolveCue(sc.topBeatAt, sc._start) - ctx.visualLead : sc._start;
    if (sc.topBeat && t >= topAt) {
      html += `<div class="vll-top-beat">${esc(sc.topBeat)}</div>`;
    }
    const botAt = sc.bottomTagAt ? ctx.resolveCue(sc.bottomTagAt, sc._start + 0.6) - ctx.visualLead : (sc.bottomTag ? sc._start : 999999);
    if (sc.bottomTag && t >= botAt) {
      const cls = sc.bottomCrimson ? "vll-bottom-tag crimson" : "vll-bottom-tag";
      html += `<div class="${cls}">${esc(sc.bottomTag)}</div>`;
    }
    if (Array.isArray(sc.beats)) {
      let activeBeat = null;
      for (const b of sc.beats) {
        const bt = b.at ? ctx.resolveCue(b.at, sc._start) - ctx.visualLead : sc._start;
        if (t >= bt) activeBeat = b;
      }
      if (activeBeat) {
        if (activeBeat.topBeat) html = `<div class="vll-top-beat">${esc(activeBeat.topBeat)}</div>`;
        if (activeBeat.bottomTag) {
          const cls = activeBeat.crimson ? "vll-bottom-tag crimson" : "vll-bottom-tag";
          html += `<div class="${cls}">${esc(activeBeat.bottomTag)}</div>`;
        }
      }
    }
    return html;
  }

  function renderPropsLayer(sc, t, ctx) {
    const props = Array.isArray(sc.props) ? sc.props : [];
    if (!props.length) return "";
    let out = "";
    for (const pr of props) {
      const at = pr.at ? ctx.resolveCue(pr.at, sc._start) - ctx.visualLead : sc._start;
      if (t < at) continue;
      if (pr.exitAt) {
        const ex = ctx.resolveCue(pr.exitAt, sc._end) - ctx.visualLead;
        if (t >= ex) continue;
      }
      const dt = Math.max(0, t - at);
      const dur = Number(pr.duration || 1.6);
      const p = Math.min(1, dt / Math.max(0.1, dur));
      const x = pr.fromX !== undefined && pr.toX !== undefined
        ? (Number(pr.fromX) + (Number(pr.toX) - Number(pr.fromX)) * p)
        : Number(pr.x !== undefined ? pr.x : 960);
      const yBase = pr.fromY !== undefined && pr.toY !== undefined
        ? (Number(pr.fromY) + (Number(pr.toY) - Number(pr.fromY)) * p)
        : Number(pr.y !== undefined ? pr.y : 520);
      const s = Number(pr.scale || 1.0);

      if (pr.type === "crow") {
        const flap = Math.sin(t * 16) * 18;
        const bob = Math.sin(t * 8) * 10;
        const flip = (pr.toX !== undefined && pr.fromX !== undefined && pr.toX > pr.fromX) ? -1 : 1;
        out += `
          <g transform="translate(${x.toFixed(1)}, ${(yBase + bob).toFixed(1)}) scale(${(s * flip).toFixed(2)}, ${s.toFixed(2)})">
            <ellipse cx="0" cy="0" rx="34" ry="20" fill="#252427" stroke="${STROKE}" stroke-width="2.6"/>
            <circle cx="-28" cy="-12" r="14" fill="#252427" stroke="${STROKE}" stroke-width="2.6"/>
            <polygon points="-40,-14 -56,-8 -39,-4" fill="#D99B38" stroke="${STROKE}" stroke-width="2.2"/>
            <circle cx="-31" cy="-14" r="3" fill="#FFFFFF"/>
            <circle cx="-32" cy="-14" r="1.4" fill="#111"/>
            <path d="M -6 -6 Q 16 ${(-38 + flap).toFixed(1)} 36 ${(-14 + flap * 0.5).toFixed(1)} Q 16 2 -6 -6 Z" fill="#1D1C1F" stroke="${STROKE}" stroke-width="2.4"/>
            <polygon points="28,-4 52,-14 48,8 28,6" fill="#252427" stroke="${STROKE}" stroke-width="2.4"/>
          </g>
        `;
      } else if (pr.type === "flying_arrow") {
        const angle = pr.angle || 0;
        out += `
          <g transform="translate(${x.toFixed(1)}, ${yBase.toFixed(1)}) rotate(${angle}) scale(${s})">
            <line x1="-70" y1="0" x2="55" y2="0" stroke="#6E4726" stroke-width="5"/>
            <polygon points="55,-9 82,0 55,9" fill="#D9DDE2" stroke="${STROKE}" stroke-width="2.4"/>
            <polygon points="-70,-12 -46,0 -70,12 -60,0" fill="#C93B2B" stroke="${STROKE}" stroke-width="2"/>
            <line x1="-115" y1="-8" x2="-82" y2="-8" stroke="#FFFFFF" stroke-width="2.4" opacity="0.7"/>
            <line x1="-105" y1="9" x2="-78" y2="9" stroke="#FFFFFF" stroke-width="2.4" opacity="0.7"/>
          </g>
        `;
      } else if (pr.type === "gold_pile") {
        const pop = Math.min(1, dt / 0.25);
        out += `
          <g transform="translate(${x.toFixed(1)}, ${yBase.toFixed(1)}) scale(${(s * pop).toFixed(2)})">
            <ellipse cx="-24" cy="14" rx="28" ry="14" fill="#E6B43B" stroke="${STROKE}" stroke-width="2.6"/>
            <ellipse cx="22" cy="14" rx="28" ry="14" fill="#E6B43B" stroke="${STROKE}" stroke-width="2.6"/>
            <ellipse cx="0" cy="-2" rx="30" ry="16" fill="#F4CC52" stroke="${STROKE}" stroke-width="2.6"/>
            <ellipse cx="0" cy="-12" rx="14" ry="7" fill="#FFF1A8" stroke="${STROKE}" stroke-width="2"/>
          </g>
        `;
      } else if (pr.type === "speech_bubble") {
        const pop = Math.min(1, dt / 0.18);
        const txt = String(pr.text || "!");
        const w = Math.max(82, txt.length * 18 + 36);
        out += `
          <g transform="translate(${x.toFixed(1)}, ${yBase.toFixed(1)}) scale(${(s * pop).toFixed(2)})">
            <rect x="${-w / 2}" y="-34" width="${w}" height="56" rx="22" fill="#FFFFFF" stroke="${STROKE}" stroke-width="3.2"/>
            <polygon points="-10,20 8,20 -6,38" fill="#FFFFFF" stroke="${STROKE}" stroke-width="3" stroke-linejoin="round"/>
            <rect x="-12" y="14" width="24" height="10" fill="#FFFFFF"/>
            <text x="0" y="3" text-anchor="middle" font-size="28" font-weight="900" fill="${pr.crimson ? "#C9332B" : "#2D2520"}">${esc(txt)}</text>
          </g>
        `;
      } else if (pr.type === "shock_lines") {
        const pulse = 0.92 + Math.sin(t * 22) * 0.08;
        out += `
          <g transform="translate(${x.toFixed(1)}, ${yBase.toFixed(1)}) scale(${(s * pulse).toFixed(2)})">
            <line x1="-58" y1="-44" x2="-34" y2="-22" stroke="#D93B2B" stroke-width="5" stroke-linecap="round"/>
            <line x1="0" y1="-64" x2="0" y2="-32" stroke="#D93B2B" stroke-width="5" stroke-linecap="round"/>
            <line x1="58" y1="-44" x2="34" y2="-22" stroke="#D93B2B" stroke-width="5" stroke-linecap="round"/>
          </g>
        `;
      }
    }
    return out;
  }

  function renderLightingOverlay(sc, t, ctx) {
    let dimOpacity = 0;
    if (sc.dim) {
      const dimAt = sc.dimAt ? ctx.resolveCue(sc.dimAt, sc._start) - ctx.visualLead : sc._start;
      if (t >= dimAt) {
        const p = Math.min(1, (t - dimAt) / 0.35);
        dimOpacity = (typeof sc.dim === "number" ? sc.dim : 0.44) * p;
      }
    }
    if (dimOpacity <= 0.01) return "";
    return `<rect width="1920" height="1080" fill="#120E0A" opacity="${dimOpacity.toFixed(2)}"/>`;
  }

  function stageFilterAttr(sc, t, ctx) {
    if (!sc.desaturate) return "";
    const at = sc.desaturateAt ? ctx.resolveCue(sc.desaturateAt, sc._start) - ctx.visualLead : sc._start;
    if (t < at) return "";
    return ` style="filter: saturate(0.32) contrast(0.95) brightness(0.86);"`;
  }

  function renderActorsLayer(sc, t, ctx, defaultPositions) {
    const actors = sc.actors || [];
    if (!actors.length) return "";
    const pos = defaultPositions || [
      [960],
      [620, 1300],
      [430, 960, 1490],
      [320, 745, 1175, 1600]
    ];
    const row = pos[Math.min(pos.length - 1, Math.max(0, actors.length - 1))];
    let out = "";
    for (let i = 0; i < actors.length; i++) {
      const a = Object.assign({}, actors[i]);
      if (a.x === undefined) a.x = row[i] !== undefined ? row[i] : (320 + i * 320);
      if (a.y === undefined) a.y = 1025;
      if (actors.length === 1) a._soloActor = true;
      out += window.VLL_RIG.renderLatDatActorSVG(a, t, sc._start, ctx);
    }
    if (sc.duelClash) {
      const pulse = Math.abs(Math.sin(t * 9.5));
      if (pulse > 0.55) {
        const s = (0.75 + pulse * 0.65).toFixed(2);
        out += `
          <g transform="translate(960, 720) scale(${s})">
            <polygon points="0,-58 15,-15 58,0 15,15 0,58 -15,15 -58,0 -15,-15" fill="#FFF3A1" stroke="#D9532F" stroke-width="3.8"/>
          </g>
        `;
      }
    }
    return out;
  }

  // 1. Parchment Focus Stage (Watercolor #D4A875 antique parchment matching @VoLamLanLoc)
  function parchmentFocusStage(sc, t, ctx) {
    let extra = "";
    if (sc.kanjiBreakdown && Array.isArray(sc.kanjiBreakdown)) {
      const n = sc.kanjiBreakdown.length;
      sc.kanjiBreakdown.forEach((item, idx) => {
        const at = item.at ? ctx.resolveCue(item.at, sc._start) - ctx.visualLead : sc._start;
        if (t >= at) {
          const kx = 960 + (idx - (n - 1) / 2) * 260;
          extra += `<text x="${kx}" y="470" text-anchor="middle" font-size="136" font-weight="900" fill="#FFFFFF" stroke="${STROKE}" stroke-width="11" paint-order="stroke fill">${esc(item.glyph || item.text)}</text>`;
        }
      });
    }
    return `
      <svg width="1920" height="1080" viewBox="0 0 1920 1080"${stageFilterAttr(sc, t, ctx)}>
        ${sharedDefs()}
        ${renderWatercolorParchmentBackdrop()}
        ${extra}
        ${renderActorsLayer(sc, t, ctx)}
        ${renderPropsLayer(sc, t, ctx)}
        ${renderLightingOverlay(sc, t, ctx)}
      </svg>
      ${renderTopAndBottomBeats(sc, t, ctx)}
    `;
  }

  // 2. Imperial Palace Throne Hall Stage (1-point perspective hall + 4 red/gold pillars + 3-peak mountain screen!)
  function imperialPalaceStage(sc, t, ctx) {
    return `
      <svg width="1920" height="1080" viewBox="0 0 1920 1080"${stageFilterAttr(sc, t, ctx)}>
        ${sharedDefs()}
        <!-- Royal Plum Palace Walls -->
        <rect width="1920" height="760" fill="#6F3763"/>
        <rect x="0" y="750" width="1920" height="330" fill="#A68255" stroke="${STROKE}" stroke-width="3"/>
        <!-- 4 Vermilion Pillars with Gold Collars -->
        <g>
          <rect x="190" y="0" width="64" height="760" fill="#A82F2A" stroke="${STROKE}" stroke-width="3"/>
          <rect x="184" y="130" width="76" height="24" fill="#E3B54C" stroke="${STROKE}" stroke-width="2.6"/>
          <rect x="505" y="0" width="54" height="685" fill="#9E2C27" stroke="${STROKE}" stroke-width="3"/>
          <rect x="500" y="130" width="64" height="22" fill="#E3B54C" stroke="${STROKE}" stroke-width="2.6"/>
          <rect x="1361" y="0" width="54" height="685" fill="#9E2C27" stroke="${STROKE}" stroke-width="3"/>
          <rect x="1356" y="130" width="64" height="22" fill="#E3B54C" stroke="${STROKE}" stroke-width="2.6"/>
          <rect x="1666" y="0" width="64" height="760" fill="#A82F2A" stroke="${STROKE}" stroke-width="3"/>
          <rect x="1660" y="130" width="76" height="24" fill="#E3B54C" stroke="${STROKE}" stroke-width="2.6"/>
        </g>
        <!-- 1-Point Perspective Hallway Floor -->
        <polygon points="710,505 1210,505 1920,1080 0,1080" fill="#A8A084" stroke="${STROKE}" stroke-width="3"/>
        <line x1="810" y1="505" x2="360" y2="1080" stroke="#7E7760" stroke-width="2.2" opacity="0.65"/>
        <line x1="910" y1="505" x2="770" y2="1080" stroke="#7E7760" stroke-width="2.2" opacity="0.65"/>
        <line x1="1010" y1="505" x2="1150" y2="1080" stroke="#7E7760" stroke-width="2.2" opacity="0.65"/>
        <line x1="1110" y1="505" x2="1560" y2="1080" stroke="#7E7760" stroke-width="2.2" opacity="0.65"/>
        <!-- Iconic 3-Peak Geometric Mountain Screen behind Throne -->
        <rect x="695" y="165" width="530" height="310" fill="#E6CA8E" stroke="${STROKE}" stroke-width="3.2"/>
        <polygon points="705,475 860,295 1015,475" fill="#8C836B" opacity="0.62" stroke="${STROKE}" stroke-width="2.2"/>
        <polygon points="815,475 995,240 1175,475" fill="#7D755E" opacity="0.72" stroke="${STROKE}" stroke-width="2.2"/>
        <polygon points="995,475 1110,335 1220,475" fill="#9A9075" opacity="0.6" stroke="${STROKE}" stroke-width="2.2"/>
        <!-- Stepped Imperial Throne Dais -->
        <polygon points="810,600 1110,600 1140,655 780,655" fill="#9E7C4C" stroke="${STROKE}" stroke-width="3"/>
        <rect x="835" y="510" width="250" height="90" fill="#B58C52" stroke="${STROKE}" stroke-width="3"/>
        <rect x="868" y="425" width="184" height="92" rx="4" fill="#A82C26" stroke="${STROKE}" stroke-width="3"/>
        <rect x="858" y="415" width="204" height="16" rx="3" fill="#D9A443" stroke="${STROKE}" stroke-width="2.6"/>
        ${renderActorsLayer(sc, t, ctx)}
        ${renderPropsLayer(sc, t, ctx)}
        ${renderLightingOverlay(sc, t, ctx)}
      </svg>
      ${renderTopAndBottomBeats(sc, t, ctx)}
    `;
  }

  // 3. Ancient Temple / Inn / Wooden Hall Stage (Exact Miếu Thiết Thương / Âm Mưu Đêm Tối!)
  function ancientTempleStage(sc, t, ctx) {
    return `
      <svg width="1920" height="1080" viewBox="0 0 1920 1080"${stageFilterAttr(sc, t, ctx)}>
        ${sharedDefs()}
        <!-- Warm Timber Wall -->
        <rect width="1920" height="755" fill="#7F634A"/>
        <!-- Subtle Vertical Wood Planks -->
        <g stroke="#644D39" stroke-width="2" opacity="0.45">
          <line x1="240" y1="0" x2="240" y2="755"/>
          <line x1="480" y1="0" x2="480" y2="755"/>
          <line x1="720" y1="0" x2="720" y2="755"/>
          <line x1="1200" y1="0" x2="1200" y2="755"/>
          <line x1="1440" y1="0" x2="1440" y2="755"/>
          <line x1="1680" y1="0" x2="1680" y2="755"/>
        </g>
        <!-- Dark Crimson Interior Pillars -->
        <rect x="290" y="0" width="46" height="755" fill="#7D2924" stroke="${STROKE}" stroke-width="3"/>
        <rect x="1584" y="0" width="46" height="755" fill="#7D2924" stroke="${STROKE}" stroke-width="3"/>
        <!-- Center Shrine Alcove & Statue Silhouette -->
        <rect x="750" y="210" width="420" height="390" fill="#5D4735" stroke="${STROKE}" stroke-width="3.4"/>
        <circle cx="960" cy="320" r="46" fill="#C49A68" stroke="${STROKE}" stroke-width="3"/>
        <polygon points="882,575 908,382 1012,382 1038,575" fill="#3B5B4A" stroke="${STROKE}" stroke-width="3"/>
        <!-- Shrine Spear / Incense Table -->
        <line x1="1125" y1="225" x2="1125" y2="590" stroke="#4D3422" stroke-width="7"/>
        <polygon points="1125,190 1114,232 1136,232" fill="#B8C0C8" stroke="${STROKE}" stroke-width="2.4"/>
        <rect x="720" y="575" width="480" height="44" fill="#9E332B" stroke="${STROKE}" stroke-width="3.2"/>
        <!-- Wooden Temple Floor -->
        <rect x="0" y="755" width="1920" height="325" fill="#5E4A3A" stroke="${STROKE}" stroke-width="3.4"/>
        <line x1="0" y1="860" x2="1920" y2="860" stroke="#4A3A2D" stroke-width="2.2" opacity="0.55"/>
        <line x1="0" y1="965" x2="1920" y2="965" stroke="#4A3A2D" stroke-width="2.2" opacity="0.55"/>
        ${renderActorsLayer(sc, t, ctx)}
        ${renderPropsLayer(sc, t, ctx)}
        ${renderLightingOverlay(sc, t, ctx)}
      </svg>
      ${renderTopAndBottomBeats(sc, t, ctx)}
    `;
  }

  // 4. Ancient City Gate & Marketplace Stage (Curved tiled eaves, swaying lanterns, street depth)
  function ancientCityMarketStage(sc, t, ctx) {
    let weather = "";
    if (sc.snow) {
      for (let i = 0; i < 42; i++) {
        const sx = ((i * 173 + t * 28) % 1920).toFixed(1);
        const sy = ((i * 97 + t * 65) % 980).toFixed(1);
        weather += `<circle cx="${sx}" cy="${sy}" r="${(i % 2) * 1.5 + 3.2}" fill="#FFFFFF" opacity="0.85"/>`;
      }
    }
    const skyFill = sc.night ? "url(#vll-night-sky)" : "url(#vll-day-sky)";
    const groundHex = sc.snow ? "#ECEFF3" : "#C9B79E";
    const sway = (Math.sin(t * 2.8) * 4).toFixed(1);
    return `
      <svg width="1920" height="1080" viewBox="0 0 1920 1080"${stageFilterAttr(sc, t, ctx)}>
        ${sharedDefs()}
        <rect width="1920" height="720" fill="${skyFill}"/>
        ${sc.night ? `<circle cx="1640" cy="145" r="56" fill="#FAF3D0"/>` : `${renderWuxiaCloud(310, 145, 1.05)}${renderWuxiaCloud(1560, 125, 0.95)}`}
        <!-- Distant Pagoda Roofline Silhouette -->
        <polygon points="0,720 260,520 560,720" fill="${sc.night ? "#232E47" : "#A9C5D1"}" opacity="0.6"/>
        <polygon points="1320,720 1650,490 1920,720" fill="${sc.night ? "#232E47" : "#A9C5D1"}" opacity="0.6"/>
        <!-- Song Curved-Eave City Gate -->
        <rect x="590" y="340" width="740" height="380" fill="#B8AEA1" stroke="${STROKE}" stroke-width="3.2"/>
        <!-- Stone Gate Masonry Lines -->
        <line x1="590" y1="440" x2="1330" y2="440" stroke="#968C7F" stroke-width="2.2"/>
        <line x1="590" y1="540" x2="1330" y2="540" stroke="#968C7F" stroke-width="2.2"/>
        <line x1="590" y1="640" x2="1330" y2="640" stroke="#968C7F" stroke-width="2.2"/>
        <path d="M 835 720 L 835 555 A 125 125 0 0 1 1085 555 L 1085 720 Z" fill="#46372C" stroke="${STROKE}" stroke-width="3.4"/>
        <!-- Curved Imperial Roof -->
        <path d="M 485 352 Q 960 280 1435 352 L 1505 278 Q 960 212 415 278 Z" fill="#5D748B" stroke="${STROKE}" stroke-width="3.2" stroke-linejoin="round"/>
        <rect x="860" y="362" width="200" height="58" rx="4" fill="#8E2C24" stroke="${STROKE}" stroke-width="2.8"/>
        <rect x="872" y="372" width="176" height="38" fill="none" stroke="#E5B95C" stroke-width="2.2"/>
        <!-- Side Tea/Wine Shops with Lattice Windows & Swaying Lanterns -->
        <rect x="65" y="455" width="435" height="265" fill="#E3D4BC" stroke="${STROKE}" stroke-width="3"/>
        <polygon points="25,460 535,460 475,375 85,375" fill="#A94E3E" stroke="${STROKE}" stroke-width="3"/>
        <rect x="150" y="520" width="120" height="105" fill="#8C6242" stroke="${STROKE}" stroke-width="2.6"/>
        <line x1="210" y1="520" x2="210" y2="625" stroke="#E3D4BC" stroke-width="2.4"/>
        <line x1="150" y1="572" x2="270" y2="572" stroke="#E3D4BC" stroke-width="2.4"/>
        <g transform="translate(455, 460) rotate(${sway})">
          <line x1="0" y1="0" x2="0" y2="28" stroke="${STROKE}" stroke-width="2.4"/>
          <ellipse cx="0" cy="46" rx="18" ry="22" fill="#D93B2B" stroke="${STROKE}" stroke-width="2.4"/>
          <line x1="0" y1="68" x2="0" y2="86" stroke="#E5B95C" stroke-width="3"/>
        </g>
        <rect x="1420" y="455" width="435" height="265" fill="#E3D4BC" stroke="${STROKE}" stroke-width="3"/>
        <polygon points="1385,460 1895,460 1835,375 1445,375" fill="#4D6962" stroke="${STROKE}" stroke-width="3"/>
        <rect x="1650" y="520" width="120" height="105" fill="#8C6242" stroke="${STROKE}" stroke-width="2.6"/>
        <line x1="1710" y1="520" x2="1710" y2="625" stroke="#E3D4BC" stroke-width="2.4"/>
        <line x1="1650" y1="572" x2="1770" y2="572" stroke="#E3D4BC" stroke-width="2.4"/>
        <g transform="translate(1465, 460) rotate(${(-Number(sway)).toFixed(1)})">
          <line x1="0" y1="0" x2="0" y2="28" stroke="${STROKE}" stroke-width="2.4"/>
          <ellipse cx="0" cy="46" rx="18" ry="22" fill="#D93B2B" stroke="${STROKE}" stroke-width="2.4"/>
          <line x1="0" y1="68" x2="0" y2="86" stroke="#E5B95C" stroke-width="3"/>
        </g>
        <!-- Perspective Street Ground -->
        <rect x="0" y="720" width="1920" height="360" fill="${groundHex}" stroke="${STROKE}" stroke-width="3"/>
        <polygon points="835,720 1085,720 1480,1080 440,1080" fill="${sc.snow ? "#DDE3EA" : "#BBA78B"}" opacity="0.65"/>
        ${weather}
        ${renderActorsLayer(sc, t, ctx)}
        ${renderPropsLayer(sc, t, ctx)}
        ${renderLightingOverlay(sc, t, ctx)}
      </svg>
      ${renderTopAndBottomBeats(sc, t, ctx)}
    `;
  }

  // 5. Battlefield & Northern Steppe Yurt Stage (Layered rolling hills + war banners + road depth)
  function battlefieldSteppeStage(sc, t, ctx) {
    const isSteppe = sc.subtheme !== "road";
    const wave = (Math.sin(t * 5.2) * 8).toFixed(1);
    let camp = "";
    if (isSteppe) {
      camp = `
        <!-- Layered Distant Steppe Hills -->
        <path d="M 0 660 Q 340 450 760 660 Z" fill="#6F9A60" stroke="${STROKE}" stroke-width="2.6"/>
        <path d="M 1020 660 Q 1480 420 1920 660 Z" fill="#638D55" stroke="${STROKE}" stroke-width="2.6"/>
        <path d="M 480 660 Q 960 510 1420 660 Z" fill="#77A366" stroke="${STROKE}" stroke-width="2.4"/>
        <!-- Waving War Banners -->
        <g transform="translate(520, 665)">
          <line x1="0" y1="0" x2="0" y2="-160" stroke="#4F3521" stroke-width="6"/>
          <path d="M 0 -155 Q 42 ${(-162 + Number(wave)).toFixed(1)} 88 ${(-145 - Number(wave)).toFixed(1)} L 76 -110 Q 38 ${(-122 + Number(wave)).toFixed(1)} 0 -116 Z" fill="#C4382B" stroke="${STROKE}" stroke-width="2.4"/>
        </g>
        <g transform="translate(1390, 665)">
          <line x1="0" y1="0" x2="0" y2="-160" stroke="#4F3521" stroke-width="6"/>
          <path d="M 0 -155 Q -42 ${(-162 - Number(wave)).toFixed(1)} -88 ${(-145 + Number(wave)).toFixed(1)} L -76 -110 Q -38 ${(-122 - Number(wave)).toFixed(1)} 0 -116 Z" fill="#2E5485" stroke="${STROKE}" stroke-width="2.4"/>
        </g>
        <!-- Detailed Jurchen/Mongol Yurts -->
        <g transform="translate(270, 685)">
          <ellipse cx="0" cy="4" rx="102" ry="12" fill="rgba(0,0,0,0.14)"/>
          <rect x="-90" y="-68" width="180" height="68" fill="#F6F1E6" stroke="${STROKE}" stroke-width="2.8"/>
          <path d="M -98 -68 Q 0 -132 98 -68 Z" fill="#E8DFCE" stroke="${STROKE}" stroke-width="2.8"/>
          <line x1="-90" y1="-34" x2="90" y2="-34" stroke="#B8503C" stroke-width="3.2" stroke-dasharray="14 8"/>
          <rect x="-22" y="-52" width="44" height="52" rx="4" fill="#9E3328" stroke="${STROKE}" stroke-width="2.4"/>
        </g>
        <g transform="translate(1640, 685)">
          <ellipse cx="0" cy="4" rx="102" ry="12" fill="rgba(0,0,0,0.14)"/>
          <rect x="-90" y="-68" width="180" height="68" fill="#F6F1E6" stroke="${STROKE}" stroke-width="2.8"/>
          <path d="M -98 -68 Q 0 -132 98 -68 Z" fill="#E8DFCE" stroke="${STROKE}" stroke-width="2.8"/>
          <line x1="-90" y1="-34" x2="90" y2="-34" stroke="#3B5E8C" stroke-width="3.2" stroke-dasharray="14 8"/>
          <rect x="-22" y="-52" width="44" height="52" rx="4" fill="#9E3328" stroke="${STROKE}" stroke-width="2.4"/>
        </g>
      `;
    } else {
      camp = `
        <path d="M 0 660 Q 480 540 960 640 Q 1440 530 1920 660 L 1920 690 L 0 690 Z" fill="#89A978" stroke="${STROKE}" stroke-width="2.4"/>
        <polygon points="730,660 1190,660 1660,1080 260,1080" fill="#D4C2AA" stroke="${STROKE}" stroke-width="2.6"/>
        <line x1="960" y1="680" x2="960" y2="1060" stroke="#BAA58B" stroke-width="4" stroke-dasharray="28 24" opacity="0.65"/>
      `;
    }
    return `
      <svg width="1920" height="1080" viewBox="0 0 1920 1080"${stageFilterAttr(sc, t, ctx)}>
        ${sharedDefs()}
        <rect width="1920" height="660" fill="url(#vll-day-sky)"/>
        ${renderWuxiaCloud(360, 128, 1.0)}
        ${renderWuxiaCloud(1500, 148, 0.92)}
        <rect x="0" y="660" width="1920" height="420" fill="${isSteppe ? "#82AD65" : "#9BB585"}" stroke="${STROKE}" stroke-width="2.8"/>
        ${camp}
        ${renderActorsLayer(sc, t, ctx)}
        ${renderPropsLayer(sc, t, ctx)}
        ${renderLightingOverlay(sc, t, ctx)}
      </svg>
      ${renderTopAndBottomBeats(sc, t, ctx)}
    `;
  }

  // 6. Mountain Cliff, Apricot Forest & Starry Peak Stage (Exact @VoLamLanLoc asymmetric night cliff + bonsai pine!)
  function mountainCliffForestStage(sc, t, ctx) {
    const isNight = Boolean(sc.night);
    const isForest = sc.subtheme === "forest";
    let bg = "";
    if (isNight) {
      let stars = "";
      for (let i = 0; i < 65; i++) {
        const sx = (i * 223 + 47) % 1880;
        const sy = (i * 97 + 28) % 640;
        const r = (i % 3 === 0) ? 2.4 : 1.5;
        const op = (0.45 + 0.45 * Math.abs(Math.sin(t * 1.8 + i))).toFixed(2);
        stars += `<circle cx="${sx}" cy="${sy}" r="${r}" fill="#FFF9D6" opacity="${op}"/>`;
      }
      bg = `
        <rect width="1920" height="1080" fill="url(#vll-night-sky)"/>
        ${stars}
        <!-- Glowing Full Moon -->
        <circle cx="1510" cy="185" r="145" fill="url(#vll-moon-glow)"/>
        <circle cx="1510" cy="185" r="72" fill="#FAF3D0"/>
        <!-- Asymmetric Craggy Mountain Cliff matching @VoLamLanLoc 0:00.58 -->
        <path d="M 330 960 L 420 420 L 580 120 L 740 0 L 1060 0 L 1120 180 L 1165 480 L 1020 960 Z"
              fill="#4E5061" stroke="${STROKE}" stroke-width="3.6" stroke-linejoin="round"/>
        <!-- Rock Strata Cracks -->
        <g stroke="#373947" stroke-width="3.2" stroke-linecap="round">
          <line x1="590" y1="220" x2="705" y2="235"/>
          <line x1="510" y1="395" x2="665" y2="418"/>
          <line x1="555" y1="560" x2="730" y2="578"/>
          <line x1="470" y1="735" x2="620" y2="752"/>
        </g>
        <!-- Iconic Bonsai Pine Tree clinging to right cliff edge -->
        <g transform="translate(1110, 175)">
          <path d="M 0 110 Q 12 45 2 -8" fill="none" stroke="#6E492D" stroke-width="9" stroke-linecap="round"/>
          <path d="M 4 28 Q 38 18 52 6" fill="none" stroke="#6E492D" stroke-width="5.5" stroke-linecap="round"/>
          <path d="M 3 52 Q -28 42 -42 32" fill="none" stroke="#6E492D" stroke-width="5" stroke-linecap="round"/>
          <ellipse cx="4" cy="-16" rx="44" ry="18" fill="#467A4B" stroke="${STROKE}" stroke-width="2.6"/>
          <ellipse cx="56" cy="4" rx="34" ry="14" fill="#3D6B42" stroke="${STROKE}" stroke-width="2.4"/>
          <ellipse cx="-44" cy="30" rx="28" ry="12" fill="#4E8553" stroke="${STROKE}" stroke-width="2.4"/>
        </g>
        <!-- Dark Cliff Ledge Floor -->
        <rect x="0" y="955" width="1920" height="125" fill="#292D3B" stroke="${STROKE}" stroke-width="3.4"/>
      `;
    } else if (isForest) {
      let petals = "";
      for (let i = 0; i < 18; i++) {
        const px = ((i * 191 + t * 42) % 1920).toFixed(1);
        const py = ((i * 113 + t * 55) % 860).toFixed(1);
        petals += `<ellipse cx="${px}" cy="${py}" rx="6" ry="3.5" fill="#FCE2D4" opacity="0.85" transform="rotate(${(i * 35 + t * 40) % 360} ${px} ${py})"/>`;
      }
      bg = `
        <rect width="1920" height="740" fill="url(#vll-sunset-sky)"/>
        <path d="M 0 740 Q 420 420 880 740 Z" fill="#D9AF7C" stroke="${STROKE}" stroke-width="2.4"/>
        <path d="M 960 740 Q 1460 390 1920 740 Z" fill="#CFA16C" stroke="${STROKE}" stroke-width="2.4"/>
        <rect x="0" y="740" width="1920" height="340" fill="#B68B56" stroke="${STROKE}" stroke-width="3"/>
        <polygon points="240,760 280,0 410,0 460,760" fill="#8C563E" stroke="${STROKE}" stroke-width="3"/>
        <polygon points="1420,760 1470,0 1600,0 1660,760" fill="#7D4C36" stroke="${STROKE}" stroke-width="3"/>
        <ellipse cx="345" cy="90" rx="220" ry="120" fill="#D6876B" opacity="0.78" stroke="${STROKE}" stroke-width="2.6"/>
        <ellipse cx="1535" cy="95" rx="230" ry="125" fill="#C97B60" opacity="0.78" stroke="${STROKE}" stroke-width="2.6"/>
        ${petals}
      `;
    } else {
      bg = `
        <rect width="1920" height="680" fill="url(#vll-day-sky)"/>
        <ellipse cx="420" cy="545" rx="420" ry="120" fill="#F9E0CE" opacity="0.88"/>
        <ellipse cx="1060" cy="525" rx="480" ry="135" fill="#F9E0CE" opacity="0.92"/>
        <ellipse cx="1640" cy="555" rx="390" ry="115" fill="#F9E0CE" opacity="0.88"/>
        <path d="M 0 760 Q 420 560 920 700 Q 1420 550 1920 720 L 1920 1080 L 0 1080 Z" fill="#A9BE96" stroke="${STROKE}" stroke-width="2.8"/>
        <rect x="0" y="795" width="1920" height="285" fill="#7C9691" stroke="${STROKE}" stroke-width="3"/>
      `;
    }
    let notes = "";
    if (sc.musicNotes) {
      const dy = Math.sin(t * 4.2) * 10;
      notes = `
        <text x="1220" y="${380 + dy}" font-size="68" font-weight="900" fill="#2D2520">♫</text>
        <text x="1335" y="${330 - dy}" font-size="58" font-weight="900" fill="#2D2520">♪</text>
      `;
    }
    return `
      <svg width="1920" height="1080" viewBox="0 0 1920 1080"${stageFilterAttr(sc, t, ctx)}>
        ${sharedDefs()}
        ${bg}
        ${notes}
        ${renderActorsLayer(sc, t, ctx)}
        ${renderPropsLayer(sc, t, ctx)}
        ${renderLightingOverlay(sc, t, ctx)}
      </svg>
      ${renderTopAndBottomBeats(sc, t, ctx)}
    `;
  }

  // 7. Prison Night Rain Stage (#242528 Đình Phong Ba / Văn Tự Ngục)
  function prisonNightRainStage(sc, t, ctx) {
    let bricks = "";
    for (let row = 0; row < 12; row++) {
      const y = row * 76;
      bricks += `<line x1="0" y1="${y}" x2="1920" y2="${y}" stroke="#17181B" stroke-width="3"/>`;
      const offset = (row % 2) * 90;
      for (let col = offset; col < 1920; col += 180) {
        bricks += `<line x1="${col}" y1="${y}" x2="${col}" y2="${y + 76}" stroke="#17181B" stroke-width="3"/>`;
      }
    }
    let bars = "";
    for (let x = 140; x <= 920; x += 68) {
      bars += `<line x1="${x}" y1="0" x2="${x}" y2="880" stroke="#131417" stroke-width="11"/>`;
      bars += `<line x1="${x - 2}" y1="0" x2="${x - 2}" y2="880" stroke="#3A3E47" stroke-width="2" opacity="0.5"/>`;
    }
    let rain = "";
    for (let i = 0; i < 40; i++) {
      const rx = ((i * 139 + t * 45) % 1920);
      const ry = ((i * 97 + t * 460) % 980);
      rain += `<line x1="${rx.toFixed(1)}" y1="${ry.toFixed(1)}" x2="${(rx - 8).toFixed(1)}" y2="${(ry + 38).toFixed(1)}" stroke="#7A879C" stroke-width="2.4" opacity="0.5"/>`;
    }
    return `
      <svg width="1920" height="1080" viewBox="0 0 1920 1080"${stageFilterAttr(sc, t, ctx)}>
        ${sharedDefs()}
        <rect width="1920" height="1080" fill="#26282C"/>
        ${bricks}
        ${bars}
        <rect x="0" y="880" width="1920" height="200" fill="#1E2024" stroke="#111214" stroke-width="4"/>
        ${rain}
        ${renderActorsLayer(sc, t, ctx)}
        ${renderPropsLayer(sc, t, ctx)}
        ${renderLightingOverlay(sc, t, ctx)}
      </svg>
      ${renderTopAndBottomBeats(sc, t, ctx)}
    `;
  }

  // 8. Pillar B — Rank Countdown Card Stage (Exact @VoLamLanLoc 0:21.33 Top 10 layout!)
  function rankCountdownCardStage(sc, t, ctx) {
    const actor = Object.assign(
      { char_id: sc.char_id || "nhac_bat_quan", showNameplate: false, _soloActor: true },
      (sc.actors && sc.actors[0]) || {},
      { x: 460, y: 1025, scale: 1.28 }
    );
    const rankAt = sc.rankAt ? ctx.resolveCue(sc.rankAt, sc._start) - ctx.visualLead : sc._start;
    const showRank = t >= rankAt;
    const rankLabel = sc.rankLabel || "Hạng 1";
    const subLabel = sc.characterAndWork || "";
    return `
      <svg width="1920" height="1080" viewBox="0 0 1920 1080">
        ${sharedDefs()}
        ${renderWatercolorParchmentBackdrop()}
        ${window.VLL_RIG.renderLatDatActorSVG(actor, t, sc._start, ctx)}
        ${renderPropsLayer(sc, t, ctx)}
      </svg>
      ${showRank ? `
        <div class="vll-rank-panel">
          <div class="vll-rank-number">${esc(rankLabel)}</div>
          <div class="vll-rank-sub">${esc(subLabel)}</div>
        </div>
      ` : ""}
      ${renderTopAndBottomBeats(sc, t, ctx)}
    `;
  }

  // 9. Pillar B — Staircase Hierarchy Stage (Zero-Spoiler Speak-To-Reveal with '?' locked badges!)
  function staircaseHierarchyStage(sc, t, ctx) {
    const steps = sc.steps || [];
    const n = Math.max(3, Math.min(8, steps.length || 6));
    const qColors = ["#B7BCC4", "#82C9B5", "#B39DDB", "#F48FB1", "#80CBC4", "#FFB74D", "#E57373", "#FFD54F"];
    let stepSvg = "";

    for (let i = 0; i < n; i++) {
      const st = steps[i] || { label: `Bậc ${i + 1}` };
      const sx = 240 + i * (1360 / Math.max(1, n - 1));
      const sy = 890 - i * (580 / Math.max(1, n - 1));
      const cueT = st.at ? ctx.resolveCue(st.at, sc._start + i * 1.2) - ctx.visualLead : (i === 0 ? sc._start : sc._start + 999);
      const unlocked = t >= cueT;

      stepSvg += `
        <rect x="${sx - 85}" y="${sy}" width="215" height="62" rx="8" fill="#C8BCA8" stroke="${STROKE}" stroke-width="3"/>
        <polyline points="${sx - 35},${sy + 14} ${sx - 20},${sy + 31} ${sx - 35},${sy + 48}" fill="none" stroke="#6E6558" stroke-width="2.5"/>
      `;

      const cy = sy - 74;
      if (unlocked && st.char_id) {
        stepSvg += `<g data-reveal-item="${i}">` + window.VLL_RIG.renderAvatarCircleSVG(st.char_id, sx + 10, cy, 56) + `
          <rect x="${sx - 72}" y="${sy + 10}" width="164" height="42" rx="12" fill="#EDE3CE" stroke="${STROKE}" stroke-width="2.8"/>
          <text x="${sx + 10}" y="${sy + 38}" text-anchor="middle" font-size="22" font-weight="800" fill="#2D2520">${esc(st.label || "")}</text>
        </g>`;
      } else {
        const cHex = qColors[i % qColors.length];
        stepSvg += `
          <circle cx="${sx + 10}" cy="${cy}" r="52" fill="${cHex}" stroke="#FFFFFF" stroke-width="5"/>
          <circle cx="${sx + 10}" cy="${cy}" r="54" fill="none" stroke="${STROKE}" stroke-width="2.6"/>
          <text x="${sx + 10}" y="${cy + 16}" text-anchor="middle" font-size="48" font-weight="900" fill="#FFFFFF" opacity="0.88">?</text>
        `;
      }
    }

    return `
      <svg width="1920" height="1080" viewBox="0 0 1920 1080">
        ${sharedDefs()}
        <rect width="1920" height="1080" fill="#F2E4C9"/>
        <polygon points="120,1080 940,210 1860,1080" fill="#E4CCA1" opacity="0.7"/>
        <polygon points="0,1080 1920,380 1920,1080" fill="#D5BC90"/>
        ${stepSvg}
      </svg>
      ${renderTopAndBottomBeats(sc, t, ctx)}
    `;
  }

  window.SCENE_RENDERERS = {
    parchmentFocusStage,
    imperialPalaceStage,
    ancientTempleStage,
    ancientCityMarketStage,
    battlefieldSteppeStage,
    mountainCliffForestStage,
    prisonNightRainStage,
    rankCountdownCardStage,
    staircaseHierarchyStage,
    // Safe fallback aliases
    kineticHook: parchmentFocusStage,
    codeCanvasDiagram: parchmentFocusStage,
    progressiveFlowBoard: staircaseHierarchyStage,
    vsDuel: battlefieldSteppeStage,
    statementCard: rankCountdownCardStage
  };
})();
