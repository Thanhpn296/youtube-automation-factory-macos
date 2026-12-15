/* caibat-docu-studio v3.0 · Authentic Glassless Mascot & Borderless Flat/Isometric Editorial Vector Library
 * Calibrated frame-by-frame to @cáibát5.0 (f_0015, f_0016, f_0028, f_0165 & all_12_thumbs.jpg):
 *   - Mascot Cái Bát: NO glasses, 3/4 comic face, spiky black hair, almond eyes + thick arched brows,
 *     royal-blue pocket T-shirt (#1355EE), speckled lime-green shorts (#2AE82A), grey/red/white sneakers.
 *   - Borderless Flat Editorial & Isometric Vectors: NO thick black cartoon outlines on infographic art.
 */
(function () {
  const INK = '#141820';

  function escXml(s) {
    return String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  /** 1. Authentic Mascot "Thằng Cái Bát" — NO glasses, 3/4 comic head, pocket tee, speckled green shorts, sporty sneakers */
  function mascotSvg(pose = 'shrug', height = 340, flip = false) {
    const w = Math.round(height * 0.58);
    const tf = flip ? 'transform="translate(180,0) scale(-1,1)"' : '';

    const faces = {
      shrug: `
        <path d="M62 60 Q73 53 84 58" stroke="${INK}" stroke-width="3.6" fill="none" stroke-linecap="round"/>
        <path d="M98 58 Q109 53 119 60" stroke="${INK}" stroke-width="3.6" fill="none" stroke-linecap="round"/>
        <ellipse cx="75" cy="72" rx="9" ry="6.5" fill="#ffffff" stroke="${INK}" stroke-width="2.4"/>
        <circle cx="77" cy="72" r="3.4" fill="${INK}"/>
        <ellipse cx="106" cy="72" rx="9" ry="6.5" fill="#ffffff" stroke="${INK}" stroke-width="2.4"/>
        <circle cx="108" cy="72" r="3.4" fill="${INK}"/>
        <path d="M91 74 L95 84 L89 86" fill="none" stroke="${INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M80 95 Q92 102 103 94" stroke="${INK}" stroke-width="2.8" fill="none" stroke-linecap="round"/>`,
      think: `
        <path d="M62 61 L84 57" stroke="${INK}" stroke-width="3.6" fill="none" stroke-linecap="round"/>
        <path d="M98 55 Q109 49 120 58" stroke="${INK}" stroke-width="3.6" fill="none" stroke-linecap="round"/>
        <ellipse cx="75" cy="72" rx="9" ry="6.5" fill="#ffffff" stroke="${INK}" stroke-width="2.4"/>
        <circle cx="78" cy="71" r="3.4" fill="${INK}"/>
        <ellipse cx="106" cy="72" rx="9" ry="6.5" fill="#ffffff" stroke="${INK}" stroke-width="2.4"/>
        <circle cx="109" cy="71" r="3.4" fill="${INK}"/>
        <path d="M91 74 L95 84 L89 86" fill="none" stroke="${INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M83 96 L99 94" stroke="${INK}" stroke-width="2.8" fill="none" stroke-linecap="round"/>`,
      laugh: `
        <path d="M62 56 Q73 48 84 56" stroke="${INK}" stroke-width="3.6" fill="none" stroke-linecap="round"/>
        <path d="M98 56 Q109 48 120 56" stroke="${INK}" stroke-width="3.6" fill="none" stroke-linecap="round"/>
        <path d="M67 73 Q75 65 83 73" stroke="${INK}" stroke-width="3.2" fill="none" stroke-linecap="round"/>
        <path d="M99 73 Q107 65 115 73" stroke="${INK}" stroke-width="3.2" fill="none" stroke-linecap="round"/>
        <path d="M91 74 L95 83 L89 85" fill="none" stroke="${INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M76 91 Q92 112 108 91 Z" fill="#dc2626" stroke="${INK}" stroke-width="2.6"/>
        <path d="M80 91 L104 91 L101 97 L83 97 Z" fill="#ffffff"/>`,
      shock: `
        <path d="M62 52 Q73 44 84 52" stroke="${INK}" stroke-width="3.6" fill="none" stroke-linecap="round"/>
        <path d="M98 52 Q109 44 120 52" stroke="${INK}" stroke-width="3.6" fill="none" stroke-linecap="round"/>
        <ellipse cx="75" cy="71" rx="9.5" ry="8" fill="#ffffff" stroke="${INK}" stroke-width="2.4"/>
        <circle cx="76" cy="71" r="3.6" fill="${INK}"/>
        <ellipse cx="106" cy="71" rx="9.5" ry="8" fill="#ffffff" stroke="${INK}" stroke-width="2.4"/>
        <circle cx="107" cy="71" r="3.6" fill="${INK}"/>
        <path d="M91 74 L95 83 L89 85" fill="none" stroke="${INK}" stroke-width="2.2" stroke-linecap="round"/>
        <ellipse cx="91" cy="98" rx="9.5" ry="11.5" fill="#7f1d1d" stroke="${INK}" stroke-width="2.6"/>`,
      point: `
        <path d="M63 59 L84 61" stroke="${INK}" stroke-width="3.6" fill="none" stroke-linecap="round"/>
        <path d="M98 61 L118 57" stroke="${INK}" stroke-width="3.6" fill="none" stroke-linecap="round"/>
        <ellipse cx="75" cy="72" rx="9" ry="6.5" fill="#ffffff" stroke="${INK}" stroke-width="2.4"/>
        <circle cx="78" cy="72" r="3.4" fill="${INK}"/>
        <ellipse cx="106" cy="72" rx="9" ry="6.5" fill="#ffffff" stroke="${INK}" stroke-width="2.4"/>
        <circle cx="109" cy="72" r="3.4" fill="${INK}"/>
        <path d="M91 74 L95 84 L89 86" fill="none" stroke="${INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M79 94 Q92 103 106 92" stroke="${INK}" stroke-width="2.8" fill="none" stroke-linecap="round"/>`,
      wave: `
        <path d="M62 56 Q73 50 84 56" stroke="${INK}" stroke-width="3.6" fill="none" stroke-linecap="round"/>
        <path d="M98 56 Q109 50 120 56" stroke="${INK}" stroke-width="3.6" fill="none" stroke-linecap="round"/>
        <ellipse cx="75" cy="72" rx="9" ry="6.5" fill="#ffffff" stroke="${INK}" stroke-width="2.4"/>
        <circle cx="77" cy="72" r="3.4" fill="${INK}"/>
        <ellipse cx="106" cy="72" rx="9" ry="6.5" fill="#ffffff" stroke="${INK}" stroke-width="2.4"/>
        <circle cx="108" cy="72" r="3.4" fill="${INK}"/>
        <path d="M91 74 L95 84 L89 86" fill="none" stroke="${INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M78 93 Q91 106 104 93" stroke="${INK}" stroke-width="2.8" fill="none" stroke-linecap="round"/>`,
    };

    const arms = {
      shrug: `
        <path d="M56 140 C38 158 42 178 60 184" stroke="#f6cca2" stroke-width="13" stroke-linecap="round" fill="none"/>
        <path d="M56 140 C38 158 42 178 60 184" stroke="${INK}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
        <path d="M124 140 C142 158 138 178 120 184" stroke="#f6cca2" stroke-width="13" stroke-linecap="round" fill="none"/>
        <path d="M124 140 C142 158 138 178 120 184" stroke="${INK}" stroke-width="2.8" stroke-linecap="round" fill="none"/>`,
      think: `
        <path d="M56 140 C40 164 46 184 58 192" stroke="#f6cca2" stroke-width="13" stroke-linecap="round" fill="none"/>
        <path d="M56 140 C40 164 46 184 58 192" stroke="${INK}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
        <path d="M124 140 C144 146 128 118 103 106" stroke="#f6cca2" stroke-width="13" stroke-linecap="round" fill="none"/>
        <path d="M124 140 C144 146 128 118 103 106" stroke="${INK}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
        <circle cx="101" cy="105" r="8.5" fill="#f6cca2" stroke="${INK}" stroke-width="2.6"/>`,
      laugh: `
        <path d="M56 140 C36 150 38 176 60 180" stroke="#f6cca2" stroke-width="13" stroke-linecap="round" fill="none"/>
        <path d="M56 140 C36 150 38 176 60 180" stroke="${INK}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
        <path d="M124 140 C144 150 142 176 120 180" stroke="#f6cca2" stroke-width="13" stroke-linecap="round" fill="none"/>
        <path d="M124 140 C144 150 142 176 120 180" stroke="${INK}" stroke-width="2.8" stroke-linecap="round" fill="none"/>`,
      shock: `
        <path d="M56 136 C34 118 38 92 55 86" stroke="#f6cca2" stroke-width="13" stroke-linecap="round" fill="none"/>
        <path d="M56 136 C34 118 38 92 55 86" stroke="${INK}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
        <circle cx="55" cy="86" r="8.5" fill="#f6cca2" stroke="${INK}" stroke-width="2.6"/>
        <path d="M124 136 C146 118 142 92 125 86" stroke="#f6cca2" stroke-width="13" stroke-linecap="round" fill="none"/>
        <path d="M124 136 C146 118 142 92 125 86" stroke="${INK}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
        <circle cx="125" cy="86" r="8.5" fill="#f6cca2" stroke="${INK}" stroke-width="2.6"/>`,
      point: `
        <path d="M56 140 C42 164 46 184 58 192" stroke="#f6cca2" stroke-width="13" stroke-linecap="round" fill="none"/>
        <path d="M56 140 C42 164 46 184 58 192" stroke="${INK}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
        <path d="M124 136 C146 128 160 118 171 112" stroke="#f6cca2" stroke-width="13" stroke-linecap="round" fill="none"/>
        <path d="M124 136 C146 128 160 118 171 112" stroke="${INK}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
        <circle cx="170" cy="112" r="8.5" fill="#f6cca2" stroke="${INK}" stroke-width="2.6"/>`,
      wave: `
        <path d="M56 140 C42 164 46 184 58 192" stroke="#f6cca2" stroke-width="13" stroke-linecap="round" fill="none"/>
        <path d="M56 140 C42 164 46 184 58 192" stroke="${INK}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
        <path d="M124 136 C148 118 156 88 154 68" stroke="#f6cca2" stroke-width="13" stroke-linecap="round" fill="none"/>
        <path d="M124 136 C148 118 156 88 154 68" stroke="${INK}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
        <circle cx="154" cy="64" r="9.5" fill="#f6cca2" stroke="${INK}" stroke-width="2.6"/>`,
    };

    return `<svg width="${w}" height="${height}" viewBox="0 0 180 310" style="overflow:visible">
      <g ${tf}>
        <ellipse cx="90" cy="300" rx="46" ry="8" fill="rgba(0,0,0,0.24)"/>
        <!-- Legs & white socks -->
        <rect x="68" y="236" width="14" height="36" rx="6" fill="#f6cca2" stroke="${INK}" stroke-width="2.8"/>
        <rect x="98" y="236" width="14" height="36" rx="6" fill="#f6cca2" stroke="${INK}" stroke-width="2.8"/>
        <rect x="67" y="260" width="16" height="14" fill="#ffffff" stroke="${INK}" stroke-width="2.4"/>
        <rect x="97" y="260" width="16" height="14" fill="#ffffff" stroke="${INK}" stroke-width="2.4"/>
        <!-- Sporty grey/red/white sneakers -->
        <path d="M54 274 Q54 268 72 268 L86 268 L88 294 Q88 298 80 298 L56 298 Q52 298 54 274 Z" fill="#9ca3af" stroke="${INK}" stroke-width="2.8"/>
        <path d="M53 288 L88 288 L88 296 L55 296 Z" fill="#ffffff"/>
        <path d="M53 292 L88 292 L88 298 L55 298 Z" fill="#dc2626"/>
        <path d="M94 268 L108 268 Q126 268 126 274 Q128 298 122 298 L98 298 Q92 298 92 294 Z" fill="#9ca3af" stroke="${INK}" stroke-width="2.8"/>
        <path d="M92 288 L127 288 L126 296 L92 296 Z" fill="#ffffff"/>
        <path d="M92 292 L127 292 L126 298 L92 298 Z" fill="#dc2626"/>
        <!-- Speckled neon lime-green shorts (#2AE82A) + drawstring -->
        <path d="M58 198 L122 198 L127 244 L96 244 L90 222 L84 244 L53 244 Z" fill="#2ae82a" stroke="${INK}" stroke-width="3" stroke-linejoin="round"/>
        <circle cx="67" cy="214" r="2.2" fill="${INK}"/><circle cx="76" cy="228" r="2" fill="${INK}"/><circle cx="63" cy="233" r="2" fill="${INK}"/>
        <circle cx="105" cy="212" r="2.2" fill="${INK}"/><circle cx="114" cy="228" r="2" fill="${INK}"/><circle cx="102" cy="234" r="2" fill="${INK}"/>
        <path d="M86 198 Q84 210 81 215 M92 198 Q95 210 98 215" fill="none" stroke="#166534" stroke-width="2.4" stroke-linecap="round"/>
        <!-- Arms -->
        ${arms[pose] || arms.shrug}
        <!-- Royal-blue pocket crew-neck t-shirt (#1355EE) -->
        <path d="M56 126 Q90 116 124 126 L136 152 L120 156 L122 200 L58 200 L60 156 L44 152 Z" fill="#1355ee" stroke="${INK}" stroke-width="3" stroke-linejoin="round"/>
        <path d="M77 122 Q90 135 103 122" fill="none" stroke="${INK}" stroke-width="2.6"/>
        <path d="M98 148 H115 V165 Q106.5 170 98 165 Z" fill="#1d4ed8" stroke="${INK}" stroke-width="2.2"/>
        <!-- Neck + ears + 3/4 comic head (NO glasses) -->
        <rect x="81" y="106" width="18" height="20" rx="5" fill="#f6cca2" stroke="${INK}" stroke-width="2.6"/>
        <circle cx="55" cy="78" r="8" fill="#f6cca2" stroke="${INK}" stroke-width="2.6"/>
        <circle cx="125" cy="78" r="8" fill="#f6cca2" stroke="${INK}" stroke-width="2.6"/>
        <path d="M57 60 Q56 32 90 32 Q124 32 123 60 L121 90 Q118 112 90 112 Q62 112 59 90 Z" fill="#f6cca2" stroke="${INK}" stroke-width="3"/>
        <!-- Swept-up black spiky comic hair -->
        <path d="M56 64 C52 38 64 20 82 18 L89 9 L98 18 L112 12 L114 24 C126 28 130 44 124 64 C118 46 105 40 90 42 C74 40 62 46 56 64 Z" fill="#14171f" stroke="${INK}" stroke-width="2.6" stroke-linejoin="round"/>
        <!-- Face expression -->
        ${faces[pose] || faces.shrug}
      </g>
    </svg>`;
  }

  /** 2. Authentic Channel Badge: Yellow Circle + Smiling White Bowl Emblem */
  function badgeSvg(size = 54) {
    return `<svg width="${size}" height="${size}" viewBox="0 0 64 64">
      <circle cx="32" cy="32" r="29" fill="#ffd400" stroke="${INK}" stroke-width="3.5"/>
      <path d="M16 30 H48 C48 43 40 49 32 49 C24 49 16 43 16 30 Z" fill="#ffffff" stroke="${INK}" stroke-width="2.8" stroke-linejoin="round"/>
      <rect x="24" y="48" width="16" height="4.5" rx="2" fill="#ffffff" stroke="${INK}" stroke-width="2.4"/>
      <ellipse cx="32" cy="30" rx="16" ry="3.6" fill="#fef08a" stroke="${INK}" stroke-width="2.2"/>
      <circle cx="27" cy="38" r="2" fill="${INK}"/><circle cx="37" cy="38" r="2" fill="${INK}"/>
      <path d="M29 42 Q32 45 35 42" stroke="${INK}" stroke-width="2" fill="none" stroke-linecap="round"/>
      <path d="M26 21 Q24 17 27 14 M33 20 Q31 16 34 13 M40 21 Q38 17 41 14" stroke="#ffffff" stroke-width="2.2" fill="none" stroke-linecap="round"/>
    </svg>`;
  }

  /** 3. Comic Street Vendor NPC for comicSkit scenes */
  function vendorSvg(kind = 'banhmi', height = 340) {
    const w = Math.round(height * 0.85);
    if (kind === 'banhmi') {
      return `<svg width="${w}" height="${height}" viewBox="0 0 260 310" style="overflow:visible">
        <ellipse cx="135" cy="296" rx="95" ry="9" fill="rgba(0,0,0,0.2)"/>
        <rect x="130" y="96" width="54" height="72" rx="18" fill="#15803d" stroke="${INK}" stroke-width="3"/>
        <circle cx="157" cy="64" r="28" fill="#f6cca2" stroke="${INK}" stroke-width="3"/>
        <path d="M128 60 Q157 34 186 60 Z" fill="#eab308" stroke="${INK}" stroke-width="3"/>
        <circle cx="147" cy="64" r="3" fill="${INK}"/><circle cx="167" cy="64" r="3" fill="${INK}"/>
        <path d="M148 77 Q157 85 166 77" stroke="${INK}" stroke-width="2.8" fill="none" stroke-linecap="round"/>
        <rect x="36" y="148" width="180" height="114" rx="12" fill="#f8fafc" stroke="${INK}" stroke-width="3.5"/>
        <rect x="36" y="148" width="180" height="30" rx="8" fill="#dc2626" stroke="${INK}" stroke-width="3"/>
        <text x="126" y="170" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="16" fill="#ffd400">BÁNH MÌ</text>
        <circle cx="72" cy="272" r="20" fill="#334155" stroke="${INK}" stroke-width="3.5"/>
        <circle cx="180" cy="272" r="20" fill="#334155" stroke="${INK}" stroke-width="3.5"/>
        <ellipse cx="95" cy="136" rx="34" ry="12" fill="#d97706" stroke="${INK}" stroke-width="2.8"/>
      </svg>`;
    }
    return `<svg width="${w}" height="${height}" viewBox="0 0 220 310" style="overflow:visible">
      <ellipse cx="110" cy="298" rx="48" ry="8" fill="rgba(0,0,0,0.2)"/>
      <rect x="78" y="128" width="64" height="86" rx="14" fill="#ea580c" stroke="${INK}" stroke-width="3"/>
      <rect x="86" y="212" width="18" height="68" rx="6" fill="#334155" stroke="${INK}" stroke-width="3"/>
      <rect x="116" y="212" width="18" height="68" rx="6" fill="#334155" stroke="${INK}" stroke-width="3"/>
      <circle cx="110" cy="76" r="34" fill="#f6cca2" stroke="${INK}" stroke-width="3"/>
      <path d="M78 66 Q110 26 142 66 Z" fill="#27272a" stroke="${INK}" stroke-width="3"/>
      <circle cx="97" cy="76" r="3.4" fill="${INK}"/><circle cx="123" cy="76" r="3.4" fill="${INK}"/>
      <path d="M99 95 Q110 104 121 95" stroke="${INK}" stroke-width="3" fill="none" stroke-linecap="round"/>
    </svg>`;
  }

  /** 4. Borderless 3D Isometric Store on Smartphone Slab + Orange Sale Starburst (f_0015.jpg) */
  function isometricStoreSvg(tag = 'BRAND', badgeText = 'SUPER $ALE!', size = 410) {
    const tw = Math.max(120, String(tag).length * 14 + 34);
    const tx = Math.round(210 - tw / 2);
    return `<svg width="${size}" height="${size}" viewBox="0 0 420 380" style="overflow:visible;filter:drop-shadow(0 26px 40px rgba(0,0,0,0.42))">
      <!-- Floating brand label above -->
      <rect x="${tx}" y="16" width="${tw}" height="36" rx="4" fill="#ffffff"/>
      <text x="210" y="41" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="21" fill="#111827">${escXml(tag)}</text>
      <!-- Jagged orange SUPER SALE starburst on left -->
      <g transform="translate(18, 92)">
        <polygon points="56,0 72,22 98,10 92,38 118,46 98,68 112,92 84,88 74,114 54,94 30,108 32,80 6,72 24,52 10,28 38,30" fill="#f97316"/>
        <text x="61" y="54" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="14" fill="#ffffff">${escXml(badgeText.split(' ')[0] || 'SUPER')}</text>
        <text x="61" y="73" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="16" fill="#fef08a">${escXml(badgeText.split(' ').slice(1).join(' ') || '$ALE!')}</text>
      </g>
      <!-- Isometric smartphone base -->
      <polygon points="210,188 372,262 210,338 48,262" fill="#0f172a"/>
      <polygon points="48,262 210,338 210,356 48,280" fill="#1e293b"/>
      <polygon points="210,338 372,262 372,280 210,356" fill="#334155"/>
      <polygon points="210,198 350,262 210,326 70,262" fill="#14b8a6"/>
      <!-- Isometric 3D retail store walls -->
      <polygon points="120,174 215,126 215,244 120,290" fill="#fbbf24"/>
      <polygon points="215,126 308,174 308,290 215,244" fill="#f59e0b"/>
      <!-- Glass door & windows with diagonal highlight -->
      <polygon points="236,204 286,229 286,278 236,253" fill="#38bdf8"/>
      <polygon points="242,208 260,217 248,256 238,251" fill="rgba(255,255,255,0.42)"/>
      <polygon points="142,202 194,176 194,218 142,244" fill="#bae6fd"/>
      <!-- Striped awnings -->
      <polygon points="134,196 198,164 212,182 148,214" fill="#ef4444"/>
      <polygon points="150,188 166,180 180,198 164,206" fill="#ffffff"/>
      <polygon points="180,173 196,165 210,183 194,191" fill="#ffffff"/>
      <!-- Crisp 3D white overhanging roof slab -->
      <polygon points="214,82 324,138 214,196 104,138" fill="#ffffff"/>
      <polygon points="104,138 214,196 214,208 104,150" fill="#e2e8f0"/>
      <polygon points="214,196 324,138 324,150 214,208" fill="#cbd5e1"/>
      <!-- Pink promo fascia sign on roof -->
      <polygon points="148,136 200,110 200,136 148,162" fill="#ec4899"/>
      <!-- Cute mini $ mascot badge -->
      <circle cx="94" cy="242" r="22" fill="#2563eb"/>
      <text x="94" y="250" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="24" fill="#ffffff">$</text>
    </svg>`;
  }

  /** 5. Borderless Architectural Storefronts for streetStrip (f_0028.jpg — zero black comic borders!) */
  function editorialShopSvg(variant = 0, brandName = 'SHOP', accentColor = '#b91c1c', badgeText = 'SUPER $ALE!', height = 300) {
    const v = variant % 3;
    const star = badgeText
      ? `<g transform="translate(4, 144) scale(1.12)">
          <polygon points="48,0 60,18 82,8 78,30 100,36 82,54 94,74 70,70 62,92 44,76 24,88 26,64 4,58 20,40 8,20 32,22" fill="#f97316"/>
          <text x="51" y="42" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="13.5" fill="#ffffff">${escXml(badgeText.split(' ')[0] || 'SUPER')}</text>
          <text x="51" y="59" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="14.5" fill="#fef08a">${escXml(badgeText.split(' ').slice(1).join(' ') || '$ALE!')}</text>
        </g>`
      : '';
    const phoneIcon = `<g transform="translate(152, 4) rotate(-8)">
      <rect width="34" height="58" rx="6" fill="#1e293b"/>
      <rect x="3" y="6" width="28" height="44" rx="3" fill="#38bdf8"/>
      <circle cx="30" cy="8" r="9" fill="#ea580c"/>
    </g>`;

    if (v === 1) {
      // Grand modern glass facade storefront (like Hoàng Hà Mobile in f_0028)
      return `<svg width="${Math.round(height * 1.15)}" height="${height}" viewBox="0 0 340 290" style="overflow:visible;filter:drop-shadow(0 16px 26px rgba(15,23,42,0.16))">
        ${phoneIcon}
        <text x="170" y="80" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="22" fill="${accentColor}">${escXml(brandName)}</text>
        <rect x="40" y="92" width="260" height="22" fill="#f1f5f9"/>
        <rect x="52" y="114" width="236" height="162" fill="#ffffff"/>
        <rect x="52" y="114" width="236" height="46" fill="${accentColor}"/>
        <rect x="92" y="124" width="156" height="26" rx="4" fill="#fbbf24"/>
        <rect x="66" y="176" width="96" height="100" fill="#bae6fd"/>
        <rect x="178" y="176" width="96" height="100" fill="#bae6fd"/>
        <polygon points="74,176 112,176 88,276 66,276" fill="rgba(255,255,255,0.45)"/>
        <polygon points="186,176 224,176 200,276 178,276" fill="rgba(255,255,255,0.45)"/>
        <rect x="34" y="276" width="272" height="12" fill="#cbd5e1"/>
        ${star}
      </svg>`;
    }
    if (v === 2) {
      // Striped awning flagship boutique (like Di Động Việt in f_0028)
      return `<svg width="${Math.round(height * 1.1)}" height="${height}" viewBox="0 0 320 290" style="overflow:visible;filter:drop-shadow(0 16px 26px rgba(15,23,42,0.16))">
        <text x="160" y="82" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="22" fill="#1e293b">${escXml(brandName)}</text>
        <rect x="46" y="94" width="228" height="24" fill="${accentColor}"/>
        <rect x="52" y="118" width="216" height="158" fill="#1e293b"/>
        <!-- Red/white striped awning -->
        ${Array.from({ length: 8 }, (_, k) => `<rect x="${42 + k * 29.5}" y="118" width="15" height="26" fill="#dc2626"/><rect x="${57 + k * 29.5}" y="118" width="14.5" height="26" fill="#ffffff"/>`).join('')}
        <rect x="74" y="160" width="172" height="116" fill="#334155"/>
        <rect x="86" y="172" width="148" height="92" fill="#fbbf24" opacity="0.92"/>
        <text x="160" y="226" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="26" fill="#991b1b">${escXml(brandName.slice(0, 12))}</text>
        <rect x="38" y="276" width="244" height="12" fill="#94a3b8"/>
        ${star}
      </svg>`;
    }
    // Variant 0: Red minimalist retail storefront (like CellphoneS in f_0028)
    return `<svg width="${Math.round(height * 1.1)}" height="${height}" viewBox="0 0 320 290" style="overflow:visible;filter:drop-shadow(0 16px 26px rgba(15,23,42,0.16))">
      ${phoneIcon}
      <text x="160" y="82" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="22" fill="${accentColor}">${escXml(brandName)}</text>
      <rect x="86" y="92" width="148" height="26" rx="3" fill="#fbbf24"/>
      <rect x="36" y="118" width="248" height="22" fill="#f8fafc"/>
      <rect x="44" y="140" width="232" height="136" fill="${accentColor}"/>
      <rect x="98" y="166" width="124" height="110" fill="#93c5fd"/>
      <line x1="160" y1="166" x2="160" y2="276" stroke="#e2e8f0" stroke-width="3"/>
      <polygon points="104,166 142,166 122,276 98,276" fill="rgba(255,255,255,0.4)"/>
      <rect x="32" y="276" width="256" height="12" fill="#cbd5e1"/>
      ${star}
    </svg>`;
  }

  /** 6. Executive Navy-Suited Arm Holding Silver Scissors (f_0165.jpg — borderless flat vector!) */
  function executiveScissorsArmSvg(width = 620) {
    return `<svg width="${width}" height="${Math.round(width * 0.56)}" viewBox="0 0 620 350" style="overflow:visible;filter:drop-shadow(0 18px 30px rgba(0,0,0,0.28))">
      <!-- Silver scissors blades & black ergonomic handles -->
      <g transform="translate(18, 86)">
        <polygon points="0,34 195,95 178,116 14,56" fill="#e2e8f0"/>
        <polygon points="10,162 200,82 214,106 32,174" fill="#cbd5e1"/>
        <circle cx="152" cy="96" r="6" fill="#0f172a"/>
        <!-- Upper & lower black finger loops -->
        <path d="M188 76 C220 34 294 26 306 58 C316 84 268 106 206 96 Z" fill="#111827"/>
        <ellipse cx="256" cy="64" rx="28" ry="15" transform="rotate(-14 256 64)" fill="#496a9c"/>
        <path d="M198 112 C232 106 310 124 314 156 C318 186 244 196 200 144 Z" fill="#111827"/>
        <ellipse cx="262" cy="148" rx="30" ry="15" transform="rotate(14 262 148)" fill="#496a9c"/>
      </g>
      <!-- Hand fingers gripping black loops -->
      <path d="M276 116 C318 102 396 106 430 142 C450 166 446 218 408 238 C368 258 310 256 286 232 C266 210 282 184 316 184 L326 150 C292 146 268 134 276 116 Z" fill="#e9b284"/>
      <rect x="278" y="182" width="68" height="22" rx="11" fill="#dba172"/>
      <!-- White dress shirt cuff + dark navy suit sleeve extending off-screen right -->
      <polygon points="410,118 462,102 496,244 438,262" fill="#ffffff"/>
      <polygon points="444,94 640,26 640,214 476,260" fill="#172554"/>
    </svg>`;
  }

  /** 7. Borderless White-Circle Employee Portrait Medallions for orgCut (f_0165.jpg) */
  function employeeMedallionSvg(variant = 0, radius = 46) {
    const d = radius * 2;
    const skins = ['#f6cca2', '#f1c096', '#e7b388', '#f6cca2', '#edc098', '#f3c69e'];
    const hairs = ['#1e293b', '#451a03', '#334155', '#292524', '#7c2d12', '#18181b'];
    const suits = ['#dc2626', '#2563eb', '#1e40af', '#0284c7', '#4f46e5', '#0f766e'];
    const v = variant % 6;
    const hairBack = v % 2 === 1
      ? `<path d="M25 46 Q25 18 46 18 Q67 18 67 46 L70 68 L22 68 Z" fill="${hairs[v]}"/>`
      : '';
    return `<svg width="${d}" height="${d}" viewBox="0 0 92 92" style="overflow:visible;filter:drop-shadow(0 8px 16px rgba(0,0,0,0.22))">
      <circle cx="46" cy="46" r="44" fill="#ffffff"/>
      <clipPath id="mc_${v}_${radius}"><circle cx="46" cy="46" r="41"/></clipPath>
      <g clip-path="url(#mc_${v}_${radius})">
        <rect width="92" height="92" fill="#f8fafc"/>
        ${hairBack}
        <path d="M18 92 Q18 60 46 60 Q74 60 74 92 Z" fill="${suits[v]}"/>
        <polygon points="41,62 51,62 48,86 44,86" fill="#ffffff"/>
        <circle cx="46" cy="41" r="14" fill="${skins[v]}"/>
        <path d="M31 38 Q34 21 48 22 Q61 23 61 38 Q52 29 31 38 Z" fill="${hairs[v]}"/>
      </g>
    </svg>`;
  }

  /** 8. Modern Borderless Flat-Editorial Icons (NO thick black outlines!) */
  const ICONS = {
    storefront: (s, tag) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <rect x="22" y="54" width="96" height="72" rx="8" fill="#0ea5e9"/>
      <rect x="22" y="54" width="96" height="16" fill="#0284c7"/>
      <polygon points="12,56 26,28 114,28 128,56" fill="#f97316"/>
      <polygon points="38,28 56,28 52,56 32,56" fill="#fef08a"/>
      <polygon points="84,28 102,28 108,56 88,56" fill="#fef08a"/>
      <rect x="34" y="76" width="32" height="50" rx="4" fill="#1e3a8a"/>
      <rect x="76" y="76" width="30" height="30" rx="4" fill="#e0f2fe"/>
      ${tag ? `<rect x="20" y="4" width="100" height="24" rx="4" fill="#ffffff"/><text x="70" y="21" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="13" fill="#111827">${escXml(tag)}</text>` : ''}
    </svg>`,

    moneyStack: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <rect x="18" y="78" width="96" height="44" rx="8" fill="#15803d"/>
      <rect x="24" y="60" width="96" height="44" rx="8" fill="#22c55e"/>
      <rect x="30" y="42" width="96" height="44" rx="8" fill="#4ade80"/>
      <rect x="66" y="42" width="24" height="44" fill="#facc15"/>
      <text x="78" y="72" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="24" fill="#111827">$</text>
    </svg>`,

    chartDown: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <rect x="14" y="18" width="112" height="104" rx="14" fill="#ffffff"/>
      <rect x="28" y="46" width="16" height="60" rx="3" fill="#94a3b8"/>
      <rect x="54" y="60" width="16" height="46" rx="3" fill="#64748b"/>
      <rect x="80" y="78" width="16" height="28" rx="3" fill="#ef4444"/>
      <path d="M26 36 L60 54 L84 44 L112 88" fill="none" stroke="#dc2626" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M98 88 L114 90 L114 74" fill="none" stroke="#dc2626" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>`,

    chartUp: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <rect x="14" y="18" width="112" height="104" rx="14" fill="#ffffff"/>
      <rect x="28" y="80" width="16" height="26" rx="3" fill="#93c5fd"/>
      <rect x="54" y="64" width="16" height="42" rx="3" fill="#60a5fa"/>
      <rect x="80" y="44" width="16" height="62" rx="3" fill="#16a34a"/>
      <path d="M26 84 L58 62 L84 68 L114 34" fill="none" stroke="#16a34a" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M98 34 L115 33 L114 50" fill="none" stroke="#16a34a" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>`,

    ceoDesk: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <circle cx="70" cy="40" r="18" fill="#f6cca2"/>
      <path d="M40 94 Q40 62 70 62 Q100 62 100 94 Z" fill="#1e3a8a"/>
      <polygon points="66,64 74,64 71,86 69,86" fill="#dc2626"/>
      <rect x="18" y="88" width="104" height="30" rx="6" fill="#78350f"/>
      <rect x="46" y="66" width="48" height="24" rx="4" fill="#94a3b8"/>
    </svg>`,

    handcuffs: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <circle cx="42" cy="86" r="24" fill="none" stroke="#475569" stroke-width="10"/>
      <circle cx="98" cy="86" r="24" fill="none" stroke="#475569" stroke-width="10"/>
      <path d="M54 64 Q70 42 86 64" fill="none" stroke="#94a3b8" stroke-width="7" stroke-linecap="round"/>
    </svg>`,

    scissors: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 10px 16px rgba(0,0,0,0.18))">
      <line x1="30" y1="30" x2="108" y2="108" stroke="#cbd5e1" stroke-width="10" stroke-linecap="round"/>
      <line x1="108" y1="30" x2="30" y2="108" stroke="#e2e8f0" stroke-width="10" stroke-linecap="round"/>
      <circle cx="34" cy="108" r="15" fill="none" stroke="#111827" stroke-width="8"/>
      <circle cx="106" cy="108" r="15" fill="none" stroke="#111827" stroke-width="8"/>
    </svg>`,

    phone: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <rect x="40" y="14" width="60" height="112" rx="12" fill="#1e293b"/>
      <rect x="46" y="24" width="48" height="90" rx="6" fill="#38bdf8"/>
      <rect x="58" y="18" width="24" height="4" rx="2" fill="#0f172a"/>
    </svg>`,

    bank: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <polygon points="70,18 122,46 18,46" fill="#1e293b"/>
      <rect x="26" y="46" width="88" height="60" fill="#e2e8f0"/>
      <rect x="34" y="54" width="12" height="44" fill="#94a3b8"/>
      <rect x="64" y="54" width="12" height="44" fill="#94a3b8"/>
      <rect x="94" y="54" width="12" height="44" fill="#94a3b8"/>
      <rect x="18" y="106" width="104" height="14" rx="3" fill="#334155"/>
    </svg>`,

    glasses: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <rect x="14" y="52" width="48" height="36" rx="10" fill="#bae6fd" stroke="#1e293b" stroke-width="5"/>
      <rect x="78" y="52" width="48" height="36" rx="10" fill="#bae6fd" stroke="#1e293b" stroke-width="5"/>
      <path d="M62 66 Q70 60 78 66" fill="none" stroke="#1e293b" stroke-width="5"/>
    </svg>`,

    coffee: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <path d="M40 44 H100 L92 118 H48 Z" fill="#ffffff"/>
      <rect x="36" y="34" width="68" height="14" rx="4" fill="#1e293b"/>
      <rect x="44" y="66" width="52" height="28" fill="#d97706"/>
      <circle cx="70" cy="80" r="9" fill="#fef08a"/>
    </svg>`,

    warning: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <polygon points="70,18 124,116 16,116" fill="#facc15"/>
      <rect x="65" y="50" width="10" height="38" rx="4" fill="#111827"/>
      <circle cx="70" cy="101" r="6" fill="#111827"/>
    </svg>`,

    megaphone: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <polygon points="24,62 104,28 104,104 24,78" fill="#ef4444"/>
      <rect x="34" y="76" width="16" height="32" rx="4" fill="#1e293b"/>
      <rect x="104" y="28" width="12" height="76" rx="4" fill="#fbbf24"/>
      <path d="M122 52 Q132 66 122 80" stroke="#fbbf24" stroke-width="5" fill="none" stroke-linecap="round"/>
    </svg>`,

    court: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <rect x="28" y="96" width="84" height="18" rx="4" fill="#78350f"/>
      <rect x="52" y="26" width="52" height="26" rx="5" fill="#92400e" transform="rotate(-28 76 42)"/>
      <line x1="74" y1="42" x2="106" y2="86" stroke="#b45309" stroke-width="10" stroke-linecap="round"/>
    </svg>`,

    factory: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <rect x="18" y="64" width="104" height="58" rx="4" fill="#64748b"/>
      <path d="M18 64 L48 44 L48 64 L78 44 L78 64 L108 44 L108 64" fill="#475569"/>
      <rect x="98" y="20" width="18" height="44" fill="#dc2626"/>
      <rect x="34" y="82" width="18" height="18" fill="#fef08a"/><rect x="64" y="82" width="18" height="18" fill="#fef08a"/>
    </svg>`,

    users: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <circle cx="46" cy="54" r="15" fill="#93c5fd"/><path d="M22 104 Q22 76 46 76 Q70 76 70 104 Z" fill="#2563eb"/>
      <circle cx="94" cy="54" r="15" fill="#fde68a"/><path d="M70 104 Q70 76 94 76 Q118 76 118 104 Z" fill="#f97316"/>
      <circle cx="70" cy="46" r="17" fill="#f6cca2"/><path d="M44 112 Q44 76 70 76 Q96 76 96 112 Z" fill="#16a34a"/>
    </svg>`,

    saleTag: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <polygon points="22,26 74,26 120,72 72,120 26,74" fill="#dc2626"/>
      <circle cx="46" cy="46" r="8" fill="#ffd400"/>
      <text x="72" y="84" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="24" fill="#ffd400" transform="rotate(-45 72 78)">SALE</text>
    </svg>`,

    trophy: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 140 140" style="filter:drop-shadow(0 12px 18px rgba(0,0,0,0.18))">
      <path d="M36 26 L104 26 L96 72 Q70 94 44 72 Z" fill="#facc15"/>
      <rect x="62" y="82" width="16" height="24" fill="#eab308"/>
      <rect x="44" y="106" width="52" height="14" rx="4" fill="#78350f"/>
    </svg>`,

    goldBars: (s, tag) => `<svg width="${s}" height="${s}" viewBox="0 0 180 180" style="overflow:visible;filter:drop-shadow(0 16px 26px rgba(0,0,0,0.28))">
      <ellipse cx="90" cy="144" rx="72" ry="18" fill="rgba(185,28,28,0.85)"/>
      <ellipse cx="90" cy="140" rx="68" ry="15" fill="#dc2626"/>
      <g transform="translate(18,58) rotate(-8)">
        <polygon points="10,36 24,10 92,10 106,36" fill="#fde047"/>
        <polygon points="24,10 92,10 84,22 30,22" fill="#fef9c3"/>
        <polygon points="10,36 106,36 98,50 18,50" fill="#ca8a04"/>
        <circle cx="58" cy="24" r="10" fill="#eab308"/><polygon points="58,17 60,22 65,22 61,25 62,30 58,27 54,30 55,25 51,22 56,22" fill="#713f12"/>
      </g>
      <g transform="translate(56,74) rotate(7)">
        <polygon points="10,36 24,10 92,10 106,36" fill="#facc15"/>
        <polygon points="24,10 92,10 84,22 30,22" fill="#fef08a"/>
        <polygon points="10,36 106,36 98,50 18,50" fill="#a16207"/>
        <circle cx="58" cy="24" r="10" fill="#ca8a04"/><polygon points="58,17 60,22 65,22 61,25 62,30 58,27 54,30 55,25 51,22 56,22" fill="#fef9c3"/>
      </g>
      <polygon points="44,24 48,36 60,40 48,44 44,56 40,44 28,40 40,36" fill="#fef08a"/>
      <polygon points="138,34 141,42 149,45 141,48 138,56 135,48 127,45 135,42" fill="#fde047"/>
      ${tag ? `<rect x="24" y="148" width="132" height="26" rx="5" fill="#111827"/><text x="90" y="166" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="14" fill="#ffd400">${escXml(tag)}</text>` : ''}
    </svg>`,

    vintageBicycle: (s, tag) => `<svg width="${Math.round(s*1.25)}" height="${s}" viewBox="0 0 240 190" style="overflow:visible;filter:drop-shadow(0 16px 24px rgba(0,0,0,0.24))">
      <ellipse cx="120" cy="166" rx="96" ry="10" fill="rgba(15,23,42,0.20)"/>
      <!-- Rear & Front spoked wheels -->
      <g stroke="#334155" stroke-width="5" fill="none">
        <circle cx="58" cy="128" r="34"/><circle cx="184" cy="128" r="34"/>
      </g>
      <g stroke="#94a3b8" stroke-width="1.6">
        <line x1="58" y1="94" x2="58" y2="162"/><line x1="24" y1="128" x2="92" y2="128"/>
        <line x1="34" y1="104" x2="82" y2="152"/><line x1="82" y1="104" x2="34" y2="152"/>
        <line x1="184" y1="94" x2="184" y2="162"/><line x1="150" y1="128" x2="218" y2="128"/>
        <line x1="160" y1="104" x2="208" y2="152"/><line x1="208" y1="104" x2="160" y2="152"/>
      </g>
      <!-- Overflowing bamboo basket of blue pens on rear rack -->
      <rect x="20" y="42" width="66" height="46" rx="7" fill="#d97706"/>
      <line x1="20" y1="56" x2="86" y2="56" stroke="#92400e" stroke-width="3"/>
      <line x1="20" y1="72" x2="86" y2="72" stroke="#92400e" stroke-width="3"/>
      <!-- Bundles of blue ballpoint pens sticking out of basket -->
      ${[26,35,44,53,62,71,78].map((px, i) => `<rect x="${px}" y="${22 + (i%2)*5}" width="5" height="24" rx="2" fill="${i%3===0?'#2563eb':'#1d4ed8'}"/><rect x="${px+1}" y="${19 + (i%2)*5}" width="3" height="5" fill="#f8fafc"/>`).join('')}
      <rect x="24" y="88" width="60" height="6" rx="2" fill="#475569"/>
      <!-- Steel bicycle frame -->
      <g stroke="#0f766e" stroke-width="5.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <polyline points="58,128 112,128 156,82 96,82 58,128"/>
        <line x1="96" y1="70" x2="112" y2="128"/>
        <polyline points="184,128 152,64 138,60"/>
      </g>
      <rect x="84" y="64" width="24" height="8" rx="4" fill="#1e293b"/>
      <circle cx="112" cy="128" r="9" fill="#475569"/>
      ${tag ? `<rect x="44" y="168" width="152" height="24" rx="5" fill="#111827"/><text x="120" y="185" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="13.5" fill="#ffd400">${escXml(tag)}</text>` : ''}
    </svg>`,

    ballpointPen: (s, tag) => `<svg width="${Math.round(s*1.2)}" height="${s}" viewBox="0 0 220 180" style="overflow:visible;filter:drop-shadow(0 16px 26px rgba(0,0,0,0.24))">
      <g transform="translate(110,86) rotate(-28) translate(-110,-24)">
        <!-- Clicker button & clip -->
        <rect x="4" y="16" width="20" height="16" rx="4" fill="#1d4ed8"/>
        <path d="M26 10 H78 L74 16 H26 Z" fill="#2563eb"/>
        <!-- Transparent hexagonal barrel -->
        <rect x="22" y="13" width="136" height="22" rx="4" fill="#e0f2fe" stroke="#93c5fd" stroke-width="2"/>
        <rect x="22" y="16" width="136" height="5" fill="rgba(255,255,255,0.72)"/>
        <!-- Inner blue ink refill tube -->
        <rect x="36" y="21" width="118" height="6" rx="2" fill="#1e40af"/>
        <!-- Blue triangular rubber grip -->
        <rect x="122" y="12" width="38" height="24" rx="4" fill="#2563eb"/>
        <line x1="130" y1="14" x2="130" y2="34" stroke="#60a5fa" stroke-width="2"/>
        <line x1="139" y1="14" x2="139" y2="34" stroke="#60a5fa" stroke-width="2"/>
        <line x1="148" y1="14" x2="148" y2="34" stroke="#60a5fa" stroke-width="2"/>
        <!-- Transparent cone + brass nib + 0.5mm tungsten ball -->
        <polygon points="160,13 196,21 196,27 160,35" fill="#bae6fd"/>
        <polygon points="196,21 208,23 208,25 196,27" fill="#eab308"/>
        <circle cx="210" cy="24" r="2.6" fill="#334155"/>
      </g>
      <!-- Smooth blue ink wave drawn below -->
      <path d="M36 144 Q78 124 114 140 T190 134" fill="none" stroke="#2563eb" stroke-width="4.5" stroke-linecap="round"/>
      ${tag ? `<rect x="34" y="152" width="152" height="26" rx="5" fill="#1d4ed8"/><text x="110" y="170" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="14" fill="#ffffff">${escXml(tag)}</text>` : ''}
    </svg>`,

    micronTip: (s, tag) => `<svg width="${s}" height="${s}" viewBox="0 0 200 200" style="overflow:visible;filter:drop-shadow(0 16px 26px rgba(0,0,0,0.32))">
      <circle cx="100" cy="96" r="82" fill="#0f172a" stroke="#38bdf8" stroke-width="3"/>
      <circle cx="100" cy="96" r="72" fill="none" stroke="rgba(56,189,248,0.28)" stroke-dasharray="5 5" stroke-width="1.5"/>
      <!-- Brass socket cutaway walls -->
      <polygon points="56,30 82,30 82,92 70,118 52,92" fill="#eab308"/>
      <polygon points="144,30 118,30 118,92 130,118 148,92" fill="#ca8a04"/>
      <!-- Central ink channel -->
      <rect x="82" y="30" width="36" height="54" fill="#2563eb"/>
      <!-- Precision 0.5mm Tungsten Carbide sphere -->
      <defs>
        <radialGradient id="tcBall" cx="38%" cy="35%" r="65%">
          <stop offset="0%" stop-color="#f8fafc"/><stop offset="45%" stop-color="#94a3b8"/><stop offset="100%" stop-color="#1e293b"/>
        </radialGradient>
      </defs>
      <circle cx="100" cy="112" r="27" fill="url(#tcBall)" stroke="#38bdf8" stroke-width="2"/>
      <!-- Dimension calipers 0.5mm -->
      <line x1="72" y1="152" x2="128" y2="152" stroke="#ffd400" stroke-width="2.5"/>
      <line x1="72" y1="145" x2="72" y2="159" stroke="#ffd400" stroke-width="2.5"/>
      <line x1="128" y1="145" x2="128" y2="159" stroke="#ffd400" stroke-width="2.5"/>
      <text x="100" y="170" text-anchor="middle" font-family="JBM,monospace" font-weight="800" font-size="15" fill="#ffd400">${escXml(tag || '0,5 MM')}</text>
    </svg>`,

    parkingTicket: (s, tag) => `<svg width="${Math.round(s*1.15)}" height="${s}" viewBox="0 0 210 175" style="overflow:visible;filter:drop-shadow(0 14px 22px rgba(0,0,0,0.22))">
      <g transform="rotate(5 105 88)">
        <rect x="18" y="34" width="174" height="104" rx="10" fill="#dbeafe" stroke="#2563eb" stroke-width="3"/>
        <line x1="62" y1="34" x2="62" y2="138" stroke="#2563eb" stroke-width="2.5" stroke-dasharray="6 5"/>
        <circle cx="18" cy="86" r="10" fill="#0f172a"/><circle cx="192" cy="86" r="10" fill="#0f172a"/>
        <text x="122" y="64" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="15" fill="#1e3a8a">PHIẾU GIỮ XE</text>
        <text x="122" y="95" text-anchor="middle" font-family="BVP,sans-serif" font-weight="900" font-size="20" fill="#dc2626">${escXml(tag || '5.000Đ')}</text>
        <text x="122" y="120" text-anchor="middle" font-family="BVP,sans-serif" font-weight="700" font-size="12.5" fill="#334155">XE MÁY · 1 LƯỢT</text>
        <circle cx="40" cy="96" r="9" fill="#1e40af"/><circle cx="40" cy="70" r="6" fill="#60a5fa"/>
      </g>
    </svg>`,

    midnightClock: (s, tag) => `<svg width="${s}" height="${s}" viewBox="0 0 190 190" style="overflow:visible;filter:drop-shadow(0 16px 28px rgba(0,0,0,0.34))">
      <circle cx="95" cy="92" r="74" fill="#0f172a" stroke="#eab308" stroke-width="5"/>
      <circle cx="95" cy="92" r="64" fill="#1e293b"/>
      <!-- Crescent moon inside midnight clock -->
      <path d="M72 52 A16 16 0 1 0 92 72 A13 13 0 1 1 72 52 Z" fill="#fde047"/>
      <!-- Clock ticks & 02:00 AM hands -->
      ${[0,30,60,90,120,150,180,210,240,270,300,330].map(a => `<line x1="95" y1="34" x2="95" y2="41" stroke="#94a3b8" stroke-width="2.5" transform="rotate(${a} 95 92)"/>`).join('')}
      <line x1="95" y1="92" x2="95" y2="48" stroke="#f8fafc" stroke-width="4.5" stroke-linecap="round"/>
      <line x1="95" y1="92" x2="124" y2="74" stroke="#ffd400" stroke-width="5.5" stroke-linecap="round"/>
      <circle cx="95" cy="92" r="6" fill="#ef4444"/>
      <!-- Green cash bills badge -->
      <rect x="22" y="142" width="146" height="34" rx="8" fill="#15803d" stroke="#4ade80" stroke-width="2.5"/>
      <text x="95" y="165" text-anchor="middle" font-family="JBM,monospace" font-weight="900" font-size="16" fill="#ffffff">${escXml(tag || '+65 TRIỆU/GIỜ')}</text>
    </svg>`,

    syringeInk: (s, tag) => `<svg width="${s}" height="${s}" viewBox="0 0 180 180" style="overflow:visible;filter:drop-shadow(0 14px 22px rgba(0,0,0,0.24))">
      <!-- White shirt pocket with black ink stain -->
      <path d="M92 68 H158 V128 L125 146 L92 128 Z" fill="#f8fafc" stroke="#cbd5e1" stroke-width="3"/>
      <line x1="92" y1="84" x2="158" y2="84" stroke="#cbd5e1" stroke-width="2.5"/>
      <circle cx="124" cy="114" r="16" fill="#1e293b"/>
      <circle cx="137" cy="124" r="9" fill="#0f172a"/>
      <circle cx="111" cy="126" r="7" fill="#1e293b"/>
      <!-- Ink syringe -->
      <g transform="translate(18,22) rotate(32)">
        <rect x="28" y="0" width="16" height="22" fill="#94a3b8"/>
        <rect x="20" y="0" width="32" height="5" rx="2" fill="#475569"/>
        <rect x="22" y="22" width="28" height="58" rx="4" fill="#e2e8f0" stroke="#475569" stroke-width="2.5"/>
        <rect x="24" y="44" width="24" height="34" fill="#1e1b4b"/>
        <line x1="36" y1="80" x2="36" y2="108" stroke="#334155" stroke-width="3"/>
      </g>
      ${tag ? `<rect x="20" y="152" width="140" height="24" rx="5" fill="#dc2626"/><text x="90" y="169" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="13" fill="#ffffff">${escXml(tag)}</text>` : ''}
    </svg>`,

    globeExport: (s, tag) => `<svg width="${s}" height="${s}" viewBox="0 0 190 190" style="overflow:visible;filter:drop-shadow(0 16px 26px rgba(0,0,0,0.28))">
      <circle cx="95" cy="90" r="68" fill="#1d4ed8"/>
      <ellipse cx="95" cy="90" rx="34" ry="68" fill="none" stroke="#60a5fa" stroke-width="2"/>
      <line x1="27" y1="90" x2="163" y2="90" stroke="#60a5fa" stroke-width="2"/>
      <path d="M55 58 Q78 46 92 66 Q104 84 86 108 Q68 98 55 58 Z" fill="#22c55e" opacity="0.88"/>
      <path d="M112 52 Q138 56 144 82 Q132 114 114 102 Z" fill="#22c55e" opacity="0.88"/>
      <!-- Dotted flight arcs -->
      <path d="M95 86 Q50 30 22 66" fill="none" stroke="#ffd400" stroke-width="3" stroke-dasharray="5 4"/>
      <path d="M95 86 Q138 24 168 62" fill="none" stroke="#ffd400" stroke-width="3" stroke-dasharray="5 4"/>
      <path d="M95 86 Q146 116 164 134" fill="none" stroke="#fde047" stroke-width="3" stroke-dasharray="5 4"/>
      <circle cx="95" cy="86" r="7" fill="#ef4444" stroke="#ffffff" stroke-width="2.5"/>
      ${tag ? `<rect x="22" y="148" width="146" height="30" rx="7" fill="#0f172a" stroke="#ffd400" stroke-width="2"/><text x="95" y="168" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="14.5" fill="#ffd400">${escXml(tag)}</text>` : ''}
    </svg>`,

    japanDeal: (s, tag) => `<svg width="${Math.round(s*1.18)}" height="${s}" viewBox="0 0 220 185" style="overflow:visible;filter:drop-shadow(0 16px 26px rgba(0,0,0,0.28))">
      <!-- M&A Document sheet -->
      <rect x="36" y="18" width="148" height="132" rx="10" fill="#ffffff" stroke="#cbd5e1" stroke-width="2.5"/>
      <!-- Vietnam flag & Japan flag side by side -->
      <rect x="52" y="34" width="50" height="34" rx="4" fill="#dc2626"/>
      <polygon points="77,41 80,50 89,50 82,55 84,64 77,59 70,64 72,55 65,50 74,50" fill="#facc15"/>
      <rect x="118" y="34" width="50" height="34" rx="4" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2"/>
      <circle cx="143" cy="51" r="10" fill="#dc2626"/>
      <!-- Arrow & 65.01% bar -->
      <rect x="52" y="78" width="116" height="14" rx="4" fill="#e2e8f0"/>
      <rect x="52" y="78" width="76" height="14" rx="4" fill="#dc2626"/>
      <text x="110" y="116" text-anchor="middle" font-family="JBM,monospace" font-weight="900" font-size="18.5" fill="#0f172a">${escXml(tag || '65,01% · KOKUYO')}</text>
      <circle cx="110" cy="144" r="14" fill="#eab308"/><circle cx="110" cy="144" r="10" fill="#ca8a04"/>
    </svg>`,

    boardChairs: (s, tag) => `<svg width="${Math.round(s*1.15)}" height="${s}" viewBox="0 0 210 180" style="overflow:visible;filter:drop-shadow(0 14px 22px rgba(0,0,0,0.26))">
      <!-- 4 empty executive chairs -->
      ${[34, 78, 122, 166].map(cx => `
        <rect x="${cx-15}" y="34" width="30" height="42" rx="7" fill="#334155" stroke="#94a3b8" stroke-width="2"/>
        <rect x="${cx-17}" y="72" width="34" height="10" rx="3" fill="#1e293b"/>
      `).join('')}
      <!-- Mahogany boardroom table -->
      <polygon points="16,96 194,96 206,134 4,134" fill="#78350f"/>
      <rect x="4" y="134" width="202" height="10" rx="3" fill="#451a03"/>
      <rect x="64" y="106" width="82" height="18" rx="3" fill="#facc15"/>
      <text x="105" y="119" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="11" fill="#111827">HỘI ĐỒNG QUẢN TRỊ</text>
      ${tag ? `<rect x="26" y="152" width="158" height="25" rx="5" fill="#dc2626"/><text x="105" y="169" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="13.5" fill="#ffffff">${escXml(tag)}</text>` : ''}
    </svg>`,

    tabletAi: (s, tag) => `<svg width="${s}" height="${s}" viewBox="0 0 185 185" style="overflow:visible;filter:drop-shadow(0 16px 26px rgba(0,0,0,0.26))">
      <rect x="22" y="26" width="140" height="106" rx="12" fill="#0f172a" stroke="#475569" stroke-width="3"/>
      <rect x="30" y="34" width="124" height="90" rx="6" fill="#1e293b"/>
      <rect x="40" y="44" width="54" height="22" rx="5" fill="#2563eb"/>
      <text x="67" y="60" text-anchor="middle" font-family="JBM,monospace" font-weight="900" font-size="14" fill="#ffffff">AI DOC</text>
      <rect x="40" y="74" width="102" height="8" rx="3" fill="#64748b"/>
      <rect x="40" y="88" width="84" height="8" rx="3" fill="#64748b"/>
      <path d="M110 108 L122 116 L142 96" fill="none" stroke="#4ade80" stroke-width="4.5" stroke-linecap="round"/>
      <!-- Stylus pen floating -->
      <g transform="translate(132,38) rotate(32)">
        <rect x="0" y="0" width="9" height="72" rx="4" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.5"/>
        <polygon points="0,72 9,72 4.5,82" fill="#38bdf8"/>
      </g>
      ${tag ? `<rect x="24" y="146" width="138" height="26" rx="6" fill="#2563eb"/><text x="93" y="164" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="13.5" fill="#ffffff">${escXml(tag)}</text>` : ''}
    </svg>`,

    earthPenLoop: (s, tag) => `<svg width="${s}" height="${s}" viewBox="0 0 200 200" style="overflow:visible;filter:drop-shadow(0 16px 28px rgba(0,0,0,0.32))">
      <circle cx="100" cy="96" r="54" fill="#1d4ed8"/>
      <path d="M72 68 Q96 56 108 78 Q118 98 96 124 Q74 112 72 68 Z" fill="#22c55e"/>
      <ellipse cx="100" cy="96" rx="88" ry="26" fill="none" stroke="#ffd400" stroke-width="5" stroke-dasharray="16 7" transform="rotate(-18 100 96)"/>
      <ellipse cx="100" cy="96" rx="84" ry="24" fill="none" stroke="#38bdf8" stroke-width="4" stroke-dasharray="14 6" transform="rotate(20 100 96)"/>
      <ellipse cx="100" cy="96" rx="90" ry="18" fill="none" stroke="#f97316" stroke-width="3.5" stroke-dasharray="14 6" transform="rotate(-2 100 96)"/>
      ${tag ? `<rect x="18" y="160" width="164" height="28" rx="7" fill="#0f172a" stroke="#ffd400" stroke-width="2"/><text x="100" y="179" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="14" fill="#ffd400">${escXml(tag)}</text>` : ''}
    </svg>`,

    coinJar: (s, tag) => `<svg width="${s}" height="${s}" viewBox="0 0 185 185" style="overflow:visible;filter:drop-shadow(0 16px 26px rgba(0,0,0,0.26))">
      <!-- Small 350d coin multiplying into gold stack -->
      <circle cx="44" cy="64" r="22" fill="#cbd5e1" stroke="#64748b" stroke-width="3"/>
      <text x="44" y="69" text-anchor="middle" font-family="JBM,monospace" font-weight="900" font-size="12" fill="#0f172a">350Đ</text>
      <path d="M72 64 H102 L94 56 M102 64 L94 72" fill="none" stroke="#eab308" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
      ${[122, 106, 90, 74, 58, 42].map((yy, i) => `
        <ellipse cx="136" cy="${yy}" rx="30" ry="9" fill="${i%2===0?'#facc15':'#eab308'}" stroke="#a16207" stroke-width="2"/>
      `).join('')}
      ${tag ? `<rect x="20" y="148" width="146" height="26" rx="6" fill="#15803d"/><text x="93" y="166" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="13.5" fill="#ffffff">${escXml(tag)}</text>` : ''}
    </svg>`,
  };

  function iconSvg(name, size = 120, tag = '') {
    const fn = ICONS[name] || ICONS.storefront;
    return fn(size, tag);
  }

  window.CaibatArt = {
    mascotSvg,
    badgeSvg,
    vendorSvg,
    iconSvg,
    isometricStoreSvg,
    editorialShopSvg,
    executiveScissorsArmSvg,
    employeeMedallionSvg,
    ICONS,
  };
})();
