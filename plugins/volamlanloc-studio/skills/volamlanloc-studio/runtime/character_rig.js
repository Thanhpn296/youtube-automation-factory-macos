(function() {
  const STROKE = "#2D2520";
  const SW = 3.2;

  function esc(s) {
    return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function hashPhase(id) {
    let h = 2166136261;
    const s = String(id || "char");
    for (let i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return ((h >>> 0) % 1000) / 1000.0;
  }

  function resolveCharacterDNA(charId, variantName) {
    const bible = (window.CHARACTER_BIBLE && window.CHARACTER_BIBLE.characters) || {};
    const base = bible[charId] || {
      char_id: charId || "vo_danh",
      display_name: charId || "Giang Hồ Khách",
      skin_hex: "#FCE6D4",
      hair_hex: "#221E1D",
      headgear: "topknot_headband",
      headband_hex: "#3B5E9C",
      beard_style: "none",
      beard_hex: "#221E1D",
      torso_template: "hanfu_robe",
      primary_robe_hex: "#4A6B82",
      secondary_trim_hex: "#FFFFFF",
      belt_hex: "#2B404F",
      signature_prop: "none"
    };
    const dna = Object.assign({}, base);
    if (variantName && base.lifecycle_variants && base.lifecycle_variants[variantName]) {
      Object.assign(dna, base.lifecycle_variants[variantName]);
    }
    return dna;
  }

  function drawTorso(dna, pouchCount) {
    const p = dna.primary_robe_hex || "#4A6B82";
    const s = dna.secondary_trim_hex || "#FFFFFF";
    const b = dna.belt_hex || "#283848";
    const tpl = dna.torso_template || "hanfu_robe";

    let out = `
      <ellipse cx="0" cy="0" rx="84" ry="11" fill="rgba(0,0,0,0.13)"/>
      <path d="M -73 -14 L 73 -14 Q 76 0 66 0 L -66 0 Q -76 0 -73 -14 Z" fill="#DBD4CA" stroke="${STROKE}" stroke-width="${SW}"/>
    `;

    if (tpl === "lamellar_armor") {
      out += `
        <polygon points="-45,-232 45,-232 74,-12 -74,-12" fill="${p}" stroke="${STROKE}" stroke-width="${SW}" stroke-linejoin="round"/>
        <polygon points="-50,-118 50,-118 58,-28 -58,-28" fill="${s}" stroke="${STROKE}" stroke-width="${SW}"/>
        <line x1="-53" y1="-88" x2="53" y2="-88" stroke="${STROKE}" stroke-width="2.4"/>
        <line x1="-56" y1="-58" x2="56" y2="-58" stroke="${STROKE}" stroke-width="2.4"/>
        <line x1="-28" y1="-118" x2="-31" y2="-28" stroke="${STROKE}" stroke-width="2.2"/>
        <line x1="0" y1="-118" x2="0" y2="-28" stroke="${STROKE}" stroke-width="2.2"/>
        <line x1="28" y1="-118" x2="31" y2="-28" stroke="${STROKE}" stroke-width="2.2"/>
        <ellipse cx="-44" cy="-214" rx="22" ry="14" fill="${s}" stroke="${STROKE}" stroke-width="${SW}"/>
        <ellipse cx="44" cy="-214" rx="22" ry="14" fill="${s}" stroke="${STROKE}" stroke-width="${SW}"/>
        <rect x="-42" y="-222" width="84" height="86" rx="16" fill="${s}" stroke="${STROKE}" stroke-width="${SW}"/>
        <path d="M -22 -194 Q -8 -180 -22 -166" fill="none" stroke="#D9A13B" stroke-width="3.4" stroke-linecap="round"/>
        <path d="M 22 -194 Q 8 -180 22 -166" fill="none" stroke="#D9A13B" stroke-width="3.4" stroke-linecap="round"/>
        <rect x="-51" y="-136" width="102" height="19" rx="4" fill="${b}" stroke="${STROKE}" stroke-width="${SW}"/>
        <line x1="-18" y1="-133" x2="-18" y2="-120" stroke="#FFFFFF" stroke-width="2.6"/>
        <line x1="-12" y1="-133" x2="-12" y2="-120" stroke="#FFFFFF" stroke-width="2.6"/>
      `;
    } else if (tpl === "monk_kasaya") {
      out += `
        <polygon points="-44,-232 44,-232 73,-12 -73,-12" fill="${p}" stroke="${STROKE}" stroke-width="${SW}" stroke-linejoin="round"/>
        <path d="M -22 -232 L 0 -190 L 22 -232" fill="none" stroke="#F4EFE6" stroke-width="5"/>
        <polygon points="-44,-216 54,-116 72,-12 -18,-12 -52,-154" fill="${s}" stroke="${STROKE}" stroke-width="${SW}" stroke-linejoin="round"/>
        <line x1="-30" y1="-180" x2="32" y2="-118" stroke="#E0B15A" stroke-width="2.6"/>
        <line x1="-18" y1="-120" x2="54" y2="-50" stroke="#E0B15A" stroke-width="2.6"/>
      `;
    } else if (tpl === "imperial_dragon_robe") {
      out += `
        <polygon points="-44,-232 44,-232 74,-12 -74,-12" fill="${p}" stroke="${STROKE}" stroke-width="${SW}" stroke-linejoin="round"/>
        <path d="M -22 -232 L 4 -152 M 22 -232 L -10 -178" fill="none" stroke="${s}" stroke-width="7" stroke-linecap="round"/>
        <path d="M -22 -232 L 4 -152 M 22 -232 L -10 -178" fill="none" stroke="${STROKE}" stroke-width="2.5" stroke-linecap="round"/>
        <circle cx="0" cy="-185" r="18" fill="none" stroke="#D96B27" stroke-width="3" stroke-dasharray="6 3"/>
        <rect x="-51" y="-138" width="102" height="18" rx="4" fill="${b}" stroke="${STROKE}" stroke-width="${SW}"/>
        <rect x="-12" y="-137" width="24" height="16" rx="3" fill="#F5E6A8" stroke="${STROKE}" stroke-width="2.4"/>
        <line x1="0" y1="-120" x2="0" y2="-12" stroke="${STROKE}" stroke-width="2.4"/>
      `;
    } else {
      out += `
        <polygon points="-44,-232 44,-232 73,-12 -73,-12" fill="${p}" stroke="${STROKE}" stroke-width="${SW}" stroke-linejoin="round"/>
        <polygon points="-24,-232 24,-232 0,-168" fill="#FAF7F2" stroke="${STROKE}" stroke-width="2.6"/>
        <path d="M -28 -232 L 6 -144" fill="none" stroke="${s}" stroke-width="8" stroke-linecap="round"/>
        <path d="M -28 -232 L 6 -144" fill="none" stroke="${STROKE}" stroke-width="2.8" stroke-linecap="round"/>
        <path d="M 28 -232 L -6 -178" fill="none" stroke="${s}" stroke-width="8" stroke-linecap="round"/>
        <path d="M 28 -232 L -6 -178" fill="none" stroke="${STROKE}" stroke-width="2.8" stroke-linecap="round"/>
        <rect x="-52" y="-140" width="104" height="19" rx="3" fill="${b}" stroke="${STROKE}" stroke-width="${SW}"/>
        <line x1="0" y1="-121" x2="0" y2="-12" stroke="${STROKE}" stroke-width="2.4"/>
      `;
      if (tpl === "beggar_patched_robe") {
        out += `
          <rect x="-46" y="-96" width="24" height="20" rx="2" fill="${s}" stroke="${STROKE}" stroke-width="2.4"/>
          <rect x="20" y="-64" width="26" height="22" rx="2" fill="#A6937C" stroke="${STROKE}" stroke-width="2.4"/>
        `;
      }
    }

    const pouches = Number(pouchCount || 0);
    if (pouches > 0) {
      for (let i = 0; i < Math.min(9, pouches); i++) {
        const px = -40 + (i % 3) * 16;
        const py = -205 + Math.floor(i / 3) * 18;
        out += `<ellipse cx="${px}" cy="${py}" rx="7" ry="8.5" fill="#D8B888" stroke="${STROKE}" stroke-width="2.2"/>`;
      }
    }
    return out;
  }

  function drawFaceAndBeard(dna, expr, isBlink, mouthOpenRatio) {
    const skin = dna.skin_hex || "#FCE6D4";
    const beard = dna.beard_style || "none";
    const bHex = dna.beard_hex || "#221E1D";

    let out = `
      <rect x="-15" y="-248" width="30" height="20" fill="${skin}" stroke="${STROKE}" stroke-width="${SW}"/>
      <circle cx="-69" cy="-300" r="13.5" fill="${skin}" stroke="${STROKE}" stroke-width="${SW}"/>
      <circle cx="69" cy="-300" r="13.5" fill="${skin}" stroke="${STROKE}" stroke-width="${SW}"/>
      <ellipse cx="0" cy="-306" rx="70" ry="64" fill="${skin}" stroke="${STROKE}" stroke-width="${SW}"/>
      <ellipse cx="-41" cy="-290" rx="12.5" ry="7" fill="#E89286" opacity="0.56"/>
      <ellipse cx="41" cy="-290" rx="12.5" ry="7" fill="#E89286" opacity="0.56"/>
    `;

    if (expr === "ko_dead" || expr === "x_eyes") {
      out += `
        <path d="M -33 -314 L -19 -300 M -19 -314 L -33 -300" stroke="${STROKE}" stroke-width="3.6" stroke-linecap="round"/>
        <path d="M 19 -314 L 33 -300 M 33 -314 L 19 -300" stroke="${STROKE}" stroke-width="3.6" stroke-linecap="round"/>
      `;
    } else if (isBlink || expr === "closed_eyes" || expr === "deadpan") {
      out += `
        <path d="M -34 -306 Q -26 -301 -18 -306" fill="none" stroke="${STROKE}" stroke-width="3.4" stroke-linecap="round"/>
        <path d="M 18 -306 Q 26 -301 34 -306" fill="none" stroke="${STROKE}" stroke-width="3.4" stroke-linecap="round"/>
      `;
    } else if (expr === "happy") {
      out += `
        <path d="M -34 -304 Q -26 -317 -18 -304" fill="none" stroke="${STROKE}" stroke-width="3.8" stroke-linecap="round"/>
        <path d="M 18 -304 Q 26 -317 34 -304" fill="none" stroke="${STROKE}" stroke-width="3.8" stroke-linecap="round"/>
      `;
    } else if (expr === "shocked" || expr === "shocked_wide") {
      out += `
        <path d="M -36 -327 Q -26 -334 -16 -327" fill="none" stroke="${STROKE}" stroke-width="3" stroke-linecap="round"/>
        <path d="M 16 -327 Q 26 -334 36 -327" fill="none" stroke="${STROKE}" stroke-width="3" stroke-linecap="round"/>
        <circle cx="-26" cy="-308" r="12.5" fill="#FFFFFF" stroke="${STROKE}" stroke-width="3"/>
        <circle cx="-26" cy="-308" r="3.4" fill="${STROKE}"/>
        <circle cx="26" cy="-308" r="12.5" fill="#FFFFFF" stroke="${STROKE}" stroke-width="3"/>
        <circle cx="26" cy="-308" r="3.4" fill="${STROKE}"/>
      `;
    } else if (expr === "angry") {
      out += `
        <line x1="-37" y1="-325" x2="-15" y2="-316" stroke="${STROKE}" stroke-width="3.8" stroke-linecap="round"/>
        <line x1="37" y1="-325" x2="15" y2="-316" stroke="${STROKE}" stroke-width="3.8" stroke-linecap="round"/>
        <circle cx="-25" cy="-306" r="5.6" fill="${STROKE}"/>
        <circle cx="25" cy="-306" r="5.6" fill="${STROKE}"/>
      `;
    } else if (expr === "sad") {
      out += `
        <line x1="-36" y1="-317" x2="-16" y2="-324" stroke="${STROKE}" stroke-width="3.2" stroke-linecap="round"/>
        <line x1="36" y1="-317" x2="16" y2="-324" stroke="${STROKE}" stroke-width="3.2" stroke-linecap="round"/>
        <circle cx="-25" cy="-306" r="5.4" fill="${STROKE}"/>
        <circle cx="25" cy="-306" r="5.4" fill="${STROKE}"/>
        <ellipse cx="34" cy="-296" rx="3.5" ry="6" fill="#73C2FB"/>
      `;
    } else if (expr === "smug" || expr === "scheming") {
      out += `
        <line x1="-36" y1="-319" x2="-15" y2="-316" stroke="${STROKE}" stroke-width="3.0" stroke-linecap="round"/>
        <line x1="36" y1="-319" x2="15" y2="-316" stroke="${STROKE}" stroke-width="3.0" stroke-linecap="round"/>
        <circle cx="-22" cy="-307" r="5.2" fill="${STROKE}"/>
        <circle cx="28" cy="-307" r="5.2" fill="${STROKE}"/>
      `;
    } else {
      out += `
        <path d="M -35 -321 Q -25 -326 -16 -321" fill="none" stroke="${STROKE}" stroke-width="2.9" stroke-linecap="round"/>
        <path d="M 16 -321 Q 25 -326 35 -321" fill="none" stroke="${STROKE}" stroke-width="2.9" stroke-linecap="round"/>
        <circle cx="-25" cy="-307" r="5.5" fill="${STROKE}"/>
        <circle cx="25" cy="-307" r="5.5" fill="${STROKE}"/>
      `;
    }

    if (beard === "full_warrior_beard") {
      out += `
        <path d="M -64 -292 Q -52 -242 0 -240 Q 52 -242 64 -292 Q 36 -266 0 -266 Q -36 -266 -64 -292 Z" fill="${bHex}" stroke="${STROKE}" stroke-width="2.8" stroke-linejoin="round"/>
        <path d="M -22 -281 Q 0 -291 22 -281" fill="none" stroke="${bHex}" stroke-width="5.5" stroke-linecap="round"/>
      `;
    } else if (beard === "handlebar_mustache") {
      out += `
        <path d="M -2 -283 Q -20 -286 -23 -263 Q -15 -275 -2 -279 Z" fill="${bHex}" stroke="${STROKE}" stroke-width="2.2"/>
        <path d="M 2 -283 Q 20 -286 23 -263 Q 15 -275 2 -279 Z" fill="${bHex}" stroke="${STROKE}" stroke-width="2.2"/>
      `;
    } else if (beard === "long_scholar_goatee") {
      out += `
        <path d="M -18 -282 Q 0 -290 18 -282" fill="none" stroke="${bHex}" stroke-width="4.5" stroke-linecap="round"/>
        <polygon points="-11,-264 11,-264 3,-206 -5,-214" fill="${bHex}" stroke="${STROKE}" stroke-width="2.5" stroke-linejoin="round"/>
      `;
    }

    if (mouthOpenRatio > 0.25 || expr === "shocked") {
      const ry = expr === "shocked" ? 8.5 : (4.5 + mouthOpenRatio * 6.5);
      const rx = expr === "shocked" ? 7.0 : 9.5;
      out += `<ellipse cx="0" cy="-276" rx="${rx.toFixed(1)}" ry="${ry.toFixed(1)}" fill="#8E2E26" stroke="${STROKE}" stroke-width="2.6"/>`;
    } else if (expr === "happy") {
      out += `<path d="M -11 -279 Q 0 -268 11 -279" fill="none" stroke="${STROKE}" stroke-width="3.2" stroke-linecap="round"/>`;
    } else if (expr === "sad" || expr === "angry") {
      out += `<path d="M -10 -273 Q 0 -281 10 -273" fill="none" stroke="${STROKE}" stroke-width="3.0" stroke-linecap="round"/>`;
    } else {
      out += `<path d="M -7 -277 Q 0 -274 7 -277" fill="none" stroke="${STROKE}" stroke-width="2.8" stroke-linecap="round"/>`;
    }

    return out;
  }

  function drawHeadgear(dna) {
    const hg = dna.headgear || "topknot_headband";
    const hair = dna.hair_hex || "#221E1D";
    const acc = dna.headband_hex || "#FFFFFF";

    if (hg === "pheasant_war_crown") {
      return `
        <!-- Twin long crimson-gold pheasant tail plumes of Lữ Bố -->
        <path d="M -8 -396 Q -76 -468 -134 -404 Q -82 -432 -12 -388" fill="none" stroke="#C9332B" stroke-width="6.5" stroke-linecap="round"/>
        <path d="M 8 -396 Q 76 -468 134 -404 Q 82 -432 12 -388" fill="none" stroke="#C9332B" stroke-width="6.5" stroke-linecap="round"/>
        <path d="M -8 -396 Q -68 -454 -118 -402" fill="none" stroke="#E5AF44" stroke-width="2.5" stroke-dasharray="7 5" stroke-linecap="round"/>
        <path d="M 8 -396 Q 68 -454 118 -402" fill="none" stroke="#E5AF44" stroke-width="2.5" stroke-dasharray="7 5" stroke-linecap="round"/>
        <path d="M -69 -322 Q -68 -372 0 -372 Q 68 -372 69 -322 Z" fill="${hair}" stroke="${STROKE}" stroke-width="${SW}"/>
        <polygon points="-28,-370 28,-370 20,-404 0,-414 -20,-404" fill="#E5AF44" stroke="${STROKE}" stroke-width="3" stroke-linejoin="round"/>
        <circle cx="0" cy="-388" r="6" fill="#C9332B" stroke="${STROKE}" stroke-width="2"/>
        <rect x="-70" y="-344" width="140" height="14" rx="4" fill="#E5AF44" stroke="${STROKE}" stroke-width="2.8"/>
      `;
    }
    if (hg === "song_general_helmet") {
      return `
        <path d="M -68 -324 Q -62 -354 0 -354 Q 62 -354 68 -324 Z" fill="${hair}"/>
        <line x1="0" y1="-392" x2="0" y2="-414" stroke="#B8332A" stroke-width="5" stroke-linecap="round"/>
        <path d="M -71 -328 Q -70 -392 0 -394 Q 70 -392 71 -328 Z" fill="#9A9EA4" stroke="${STROKE}" stroke-width="${SW}"/>
        <path d="M -71 -328 Q 0 -344 71 -328" fill="none" stroke="${STROKE}" stroke-width="5"/>
        <polygon points="0,-362 -13,-336 13,-336" fill="#E5AF44" stroke="${STROKE}" stroke-width="2.6"/>
      `;
    }
    if (hg === "jurchen_fur_helmet") {
      return `
        <path d="M 10 -392 Q 52 -424 82 -396 Q 48 -404 14 -384" fill="none" stroke="#C93A2B" stroke-width="5" stroke-linecap="round"/>
        <path d="M -68 -334 Q -66 -394 0 -396 Q 66 -394 68 -334 Z" fill="${acc}" stroke="${STROKE}" stroke-width="${SW}"/>
        <circle cx="0" cy="-366" r="8" fill="#E5AF44" stroke="${STROKE}" stroke-width="2.4"/>
        <rect x="-75" y="-344" width="150" height="22" rx="11" fill="#EDE7DF" stroke="${STROKE}" stroke-width="${SW}"/>
      `;
    }
    if (hg === "song_official_osa_hat") {
      return `
        <rect x="-126" y="-364" width="62" height="12" rx="6" fill="#232226" stroke="${STROKE}" stroke-width="${SW}"/>
        <rect x="64" y="-364" width="62" height="12" rx="6" fill="#232226" stroke="${STROKE}" stroke-width="${SW}"/>
        <path d="M -66 -334 Q -66 -388 0 -388 Q 66 -388 66 -334 Z" fill="#232226" stroke="${STROKE}" stroke-width="${SW}"/>
      `;
    }
    if (hg === "scholar_square_hat") {
      return `
        <path d="M -67 -330 Q 0 -344 67 -330 L 60 -404 Q 0 -412 -60 -404 Z" fill="#25262B" stroke="${STROKE}" stroke-width="${SW}" stroke-linejoin="round"/>
        <rect x="-66" y="-342" width="132" height="12" rx="3" fill="${acc}" stroke="${STROKE}" stroke-width="2.6"/>
      `;
    }
    if (hg === "imperial_mien_luu_crown") {
      let beads = "";
      for (let x = -48; x <= 48; x += 16) {
        beads += `<line x1="${x}" y1="-386" x2="${x}" y2="-354" stroke="#E5AF44" stroke-width="2.2"/>
                  <circle cx="${x}" cy="-354" r="3" fill="#D9453A"/>`;
      }
      return `
        <path d="M -66 -332 Q -60 -374 0 -374 Q 60 -374 66 -332 Z" fill="#232226" stroke="${STROKE}" stroke-width="${SW}"/>
        <rect x="-78" y="-396" width="156" height="12" rx="3" fill="#232226" stroke="#E5AF44" stroke-width="3"/>
        ${beads}
      `;
    }
    if (hg === "qing_tassel_cap") {
      return `
        <path d="M -68 -334 Q -64 -384 0 -386 Q 64 -384 68 -334 Z" fill="#2B2D35" stroke="${STROKE}" stroke-width="${SW}"/>
        <path d="M 0 -388 L -42 -344 M 0 -388 L 0 -342 M 0 -388 L 42 -344" stroke="#D1382E" stroke-width="4" stroke-linecap="round"/>
        <circle cx="0" cy="-392" r="8" fill="#E5AF44" stroke="${STROKE}" stroke-width="2.5"/>
        <rect x="-72" y="-344" width="144" height="16" rx="6" fill="#1E2026" stroke="${STROKE}" stroke-width="${SW}"/>
      `;
    }
    if (hg === "conical_straw_hat") {
      return `
        <polygon points="0,-412 -106,-334 106,-334" fill="#D6B075" stroke="${STROKE}" stroke-width="${SW}" stroke-linejoin="round"/>
        <line x1="0" y1="-412" x2="-52" y2="-334" stroke="${STROKE}" stroke-width="2"/>
        <line x1="0" y1="-412" x2="52" y2="-334" stroke="${STROKE}" stroke-width="2"/>
      `;
    }
    if (hg === "female_flower_bun" || hg === "female_white_ribbon_hair") {
      const flower = hg === "female_white_ribbon_hair"
        ? `<path d="M 18 -384 Q 56 -372 68 -320" fill="none" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round"/>
           <path d="M 18 -384 Q 56 -372 68 -320" fill="none" stroke="${STROKE}" stroke-width="2.4" stroke-linecap="round"/>`
        : `<g transform="translate(-26,-378)">
             <circle cx="0" cy="-7" r="6" fill="${acc}" stroke="${STROKE}" stroke-width="2"/>
             <circle cx="7" cy="-2" r="6" fill="${acc}" stroke="${STROKE}" stroke-width="2"/>
             <circle cx="4" cy="6" r="6" fill="${acc}" stroke="${STROKE}" stroke-width="2"/>
             <circle cx="-4" cy="6" r="6" fill="${acc}" stroke="${STROKE}" stroke-width="2"/>
             <circle cx="-7" cy="-2" r="6" fill="${acc}" stroke="${STROKE}" stroke-width="2"/>
             <circle cx="0" cy="0" r="4" fill="#F6D55C"/>
           </g>`;
      return `
        <path d="M -68 -310 L -74 -244 L -50 -252 Z" fill="${hair}" stroke="${STROKE}" stroke-width="2.6"/>
        <path d="M 68 -310 L 74 -244 L 50 -252 Z" fill="${hair}" stroke="${STROKE}" stroke-width="2.6"/>
        <circle cx="0" cy="-386" r="24" fill="${hair}" stroke="${STROKE}" stroke-width="${SW}"/>
        <path d="M -70 -316 Q -68 -374 0 -374 Q 68 -374 70 -316 Q 34 -342 0 -326 Q -34 -342 -70 -316 Z" fill="${hair}" stroke="${STROKE}" stroke-width="${SW}"/>
        ${flower}
      `;
    }
    if (hg === "taoist_hairpin_bun") {
      return `
        <circle cx="0" cy="-388" r="22" fill="${hair}" stroke="${STROKE}" stroke-width="${SW}"/>
        <line x1="-38" y1="-388" x2="38" y2="-388" stroke="${acc}" stroke-width="5" stroke-linecap="round"/>
        <path d="M -69 -322 Q -66 -372 0 -372 Q 66 -372 69 -322 Q 28 -342 0 -332 Q -28 -342 -69 -322 Z" fill="${hair}" stroke="${STROKE}" stroke-width="${SW}"/>
      `;
    }
    if (hg === "bald_monk_dots") {
      return `
        <circle cx="-12" cy="-348" r="2.5" fill="#8C6239"/>
        <circle cx="0" cy="-348" r="2.5" fill="#8C6239"/>
        <circle cx="12" cy="-348" r="2.5" fill="#8C6239"/>
        <circle cx="-12" cy="-338" r="2.5" fill="#8C6239"/>
        <circle cx="0" cy="-338" r="2.5" fill="#8C6239"/>
        <circle cx="12" cy="-338" r="2.5" fill="#8C6239"/>
      `;
    }
    if (hg === "beggar_ragged_hair") {
      return `
        <circle cx="0" cy="-384" r="21" fill="${hair}" stroke="${STROKE}" stroke-width="${SW}"/>
        <polygon points="-72,-320 -82,-344 -60,-346 -64,-368 -38,-362 -22,-380 0,-368 24,-380 42,-362 66,-368 62,-346 82,-342 72,-320 32,-338 0,-332 -32,-338" fill="${hair}" stroke="${STROKE}" stroke-width="2.8" stroke-linejoin="round"/>
      `;
    }
    if (hg === "disheveled_long_hair") {
      return `
        <path d="M -70 -314 L -78 -226 L -50 -234 Z" fill="${hair}" stroke="${STROKE}" stroke-width="2.6"/>
        <path d="M 70 -314 L 78 -226 L 50 -234 Z" fill="${hair}" stroke="${STROKE}" stroke-width="2.6"/>
        <path d="M -70 -316 Q -68 -374 0 -374 Q 68 -374 70 -316 Q 40 -340 12 -322 Q -22 -342 -70 -316 Z" fill="${hair}" stroke="${STROKE}" stroke-width="${SW}"/>
      `;
    }
    return `
      <path d="M -68 -342 L -96 -324 L -88 -314 L -66 -332 Z" fill="${acc}" stroke="${STROKE}" stroke-width="2.4"/>
      <circle cx="0" cy="-386" r="22" fill="${hair}" stroke="${STROKE}" stroke-width="${SW}"/>
      <path d="M -69 -322 Q -68 -372 0 -372 Q 68 -372 69 -322 Z" fill="${hair}" stroke="${STROKE}" stroke-width="${SW}"/>
      <rect x="-69" y="-344" width="138" height="14" rx="4" fill="${acc}" stroke="${STROKE}" stroke-width="2.8"/>
    `;
  }

  function drawProp(dna) {
    const prop = dna.signature_prop || "none";
    const skin = dna.skin_hex || "#FCE6D4";
    if (!prop || prop === "none") return "";

    const handR = `<circle cx="68" cy="-148" r="14" fill="${skin}" stroke="${STROKE}" stroke-width="${SW}"/>`;

    if (prop === "phuong_thien_hoa_kich") {
      return `
        <line x1="68" y1="-414" x2="68" y2="0" stroke="#5A3921" stroke-width="6.5" stroke-linecap="round"/>
        <path d="M 68 -398 L 54 -372 L 82 -372 Z" fill="#C9332B"/>
        <polygon points="68,-456 60,-404 76,-404" fill="#E2E7EE" stroke="${STROKE}" stroke-width="2.8"/>
        <path d="M 74 -412 Q 112 -428 110 -372 Q 108 -326 74 -344 L 84 -374 Z" fill="#E2E7EE" stroke="${STROKE}" stroke-width="2.8" stroke-linejoin="round"/>
        ${handR}
      `;
    }
    if (prop === "thanh_long_dao") {
      return `
        <line x1="68" y1="-348" x2="68" y2="0" stroke="#2F6B43" stroke-width="7" stroke-linecap="round"/>
        <rect x="56" y="-356" width="24" height="14" rx="3" fill="#E5AF44" stroke="${STROKE}" stroke-width="2.5"/>
        <path d="M 64 -356 L 62 -454 Q 112 -432 96 -356 Z" fill="#E4E9F0" stroke="${STROKE}" stroke-width="3" stroke-linejoin="round"/>
        ${handR}
      `;
    }
    if (prop === "bat_xa_mau") {
      return `
        <line x1="68" y1="-386" x2="68" y2="0" stroke="#2D2B2A" stroke-width="6.5" stroke-linecap="round"/>
        <path d="M 68 -386 Q 55 -404 76 -420 Q 58 -436 70 -456" fill="none" stroke="#DCE2EA" stroke-width="8" stroke-linecap="round"/>
        <path d="M 68 -386 Q 55 -404 76 -420 Q 58 -436 70 -456" fill="none" stroke="${STROKE}" stroke-width="2.4" stroke-linecap="round"/>
        ${handR}
      `;
    }
    if (prop === "twin_swords") {
      return `
        <polygon points="68,-368 61,-166 75,-166" fill="#E2E7ED" stroke="${STROKE}" stroke-width="2.8"/>
        <rect x="53" y="-166" width="30" height="8" rx="3" fill="#D9A84E" stroke="${STROKE}" stroke-width="2.4"/>
        <circle cx="68" cy="-148" r="13.5" fill="${skin}" stroke="${STROKE}" stroke-width="${SW}"/>
        <polygon points="-68,-368 -75,-166 -61,-166" fill="#E2E7ED" stroke="${STROKE}" stroke-width="2.8"/>
        <rect x="-83" y="-166" width="30" height="8" rx="3" fill="#D9A84E" stroke="${STROKE}" stroke-width="2.4"/>
        <circle cx="-68" cy="-148" r="13.5" fill="${skin}" stroke="${STROKE}" stroke-width="${SW}"/>
      `;
    }
    if (prop === "white_feather_fan") {
      return `
        <path d="M 66 -152 C 34 -188 38 -244 70 -252 C 102 -244 106 -188 66 -152 Z" fill="#FAF9F5" stroke="${STROKE}" stroke-width="2.8"/>
        <line x1="68" y1="-154" x2="68" y2="-234" stroke="#D8D2C5" stroke-width="2.2"/>
        <line x1="66" y1="-152" x2="66" y2="-118" stroke="#6E4E2E" stroke-width="5"/>
        ${handR}
      `;
    }
    if (prop === "red_tassel_spear") {
      return `
        <line x1="68" y1="-408" x2="68" y2="0" stroke="#6E4726" stroke-width="6" stroke-linecap="round"/>
        <path d="M 68 -408 L 55 -384 L 81 -384 Z" fill="#B8332A"/>
        <polygon points="68,-446 59,-406 77,-406" fill="#DCE0E6" stroke="${STROKE}" stroke-width="2.8"/>
        ${handR}
      `;
    }
    if (prop === "twin_spears") {
      return `
        <line x1="68" y1="-404" x2="68" y2="0" stroke="#6E4726" stroke-width="5.5"/>
        <polygon points="68,-440 60,-402 76,-402" fill="#DCE0E6" stroke="${STROKE}" stroke-width="2.6"/>
        <circle cx="68" cy="-148" r="13.5" fill="${skin}" stroke="${STROKE}" stroke-width="${SW}"/>
        <line x1="-68" y1="-404" x2="-68" y2="0" stroke="#6E4726" stroke-width="5.5"/>
        <polygon points="-68,-440 -76,-402 -60,-402" fill="#DCE0E6" stroke="${STROKE}" stroke-width="2.6"/>
        <circle cx="-68" cy="-148" r="13.5" fill="${skin}" stroke="${STROKE}" stroke-width="${SW}"/>
      `;
    }
    if (prop === "twin_iron_maces") {
      return `
        <rect x="56" y="-360" width="10" height="225" fill="#6D7278" stroke="${STROKE}" stroke-width="2.6"/>
        <rect x="70" y="-360" width="10" height="225" fill="#6D7278" stroke="${STROKE}" stroke-width="2.6"/>
        ${handR}
      `;
    }
    if (prop === "crescent_battle_axe") {
      return `
        <line x1="-70" y1="-395" x2="-70" y2="0" stroke="#6E4726" stroke-width="6.5"/>
        <path d="M -70 -376 Q -118 -394 -116 -336 Q -108 -296 -70 -318 Z" fill="#C4C9D0" stroke="${STROKE}" stroke-width="3"/>
        <circle cx="-70" cy="-148" r="14" fill="${skin}" stroke="${STROKE}" stroke-width="${SW}"/>
      `;
    }
    if (prop === "green_bamboo_staff") {
      return `
        <line x1="68" y1="-388" x2="68" y2="0" stroke="#4F9D69" stroke-width="8" stroke-linecap="round"/>
        <line x1="63" y1="-310" x2="73" y2="-310" stroke="#28593A" stroke-width="3"/>
        <line x1="63" y1="-220" x2="73" y2="-220" stroke="#28593A" stroke-width="3"/>
        <line x1="63" y1="-120" x2="73" y2="-120" stroke="#28593A" stroke-width="3"/>
        ${handR}
      `;
    }
    if (prop === "white_fly_whisk") {
      return `
        <line x1="66" y1="-295" x2="66" y2="-120" stroke="#7A5230" stroke-width="5.5" stroke-linecap="round"/>
        <path d="M 66 -295 L 44 -384 Q 68 -396 92 -380 Z" fill="#FAF8F5" stroke="${STROKE}" stroke-width="2.6"/>
        ${handR}
      `;
    }
    if (prop === "twin_snake_staff") {
      return `
        <line x1="68" y1="-386" x2="68" y2="0" stroke="#5C4028" stroke-width="6.5"/>
        <path d="M 68 -290 Q 42 -320 76 -350 Q 96 -372 56 -394" fill="none" stroke="#52A447" stroke-width="6" stroke-linecap="round"/>
        <path d="M 68 -270 Q 94 -304 58 -338 Q 42 -362 84 -388" fill="none" stroke="#E0A82E" stroke-width="5.5" stroke-linecap="round"/>
        ${handR}
      `;
    }
    if (prop === "heavy_iron_sword") {
      return `
        <rect x="61" y="-368" width="16" height="205" rx="3" fill="#3B3E45" stroke="${STROKE}" stroke-width="3"/>
        <rect x="51" y="-164" width="36" height="9" rx="3" fill="#6E5838" stroke="${STROKE}" stroke-width="2.4"/>
        ${handR}
      `;
    }
    if (prop === "broad_saber_dao") {
      return `
        <path d="M 66 -165 L 66 -368 Q 96 -344 88 -165 Z" fill="#D4DAE2" stroke="${STROKE}" stroke-width="2.8"/>
        <rect x="54" y="-166" width="30" height="8" rx="3" fill="#D9A13B" stroke="${STROKE}" stroke-width="2.4"/>
        <line x1="68" y1="-158" x2="68" y2="-115" stroke="#5C3A21" stroke-width="6"/>
        ${handR}
      `;
    }
    if (prop === "folding_fan") {
      return `
        <path d="M 64 -154 L 30 -214 Q 68 -238 104 -206 Z" fill="#FAF3E3" stroke="${STROKE}" stroke-width="2.8"/>
        <line x1="64" y1="-154" x2="52" y2="-218" stroke="#B89B72" stroke-width="1.8"/>
        <line x1="64" y1="-154" x2="78" y2="-218" stroke="#B89B72" stroke-width="1.8"/>
        ${handR}
      `;
    }
    if (prop === "iron_crutch") {
      return `
        <line x1="68" y1="-375" x2="68" y2="0" stroke="#3A3A3D" stroke-width="6"/>
        <circle cx="68" cy="-380" r="8" fill="#252528" stroke="${STROKE}" stroke-width="2.5"/>
        ${handR}
      `;
    }
    if (prop === "guqin_zither") {
      return `
        <rect x="-66" y="-158" width="132" height="24" rx="6" fill="#7A4928" stroke="${STROKE}" stroke-width="2.8"/>
        <line x1="-56" y1="-149" x2="56" y2="-149" stroke="#F0E6D2" stroke-width="1.6"/>
        <line x1="-56" y1="-143" x2="56" y2="-143" stroke="#F0E6D2" stroke-width="1.6"/>
      `;
    }
    if (prop === "bamboo_flute") {
      return `
        <line x1="48" y1="-215" x2="96" y2="-125" stroke="#7CB368" stroke-width="7" stroke-linecap="round"/>
        ${handR}
      `;
    }
    if (prop === "embroidery_needle") {
      return `
        <line x1="56" y1="-235" x2="92" y2="-185" stroke="#E8EDF2" stroke-width="3"/>
        <path d="M 56 -235 Q 25 -260 40 -210" fill="none" stroke="#E03E36" stroke-width="2.4"/>
        ${handR}
      `;
    }
    if (prop === "bow_and_arrow") {
      return `
        <path d="M 62 -345 Q 112 -250 62 -145" fill="none" stroke="#7A4924" stroke-width="6.5" stroke-linecap="round"/>
        <line x1="62" y1="-345" x2="62" y2="-145" stroke="#EFEAD8" stroke-width="2.2"/>
        ${handR}
      `;
    }
    if (prop === "imperial_gold_token" || prop === "dagger_and_dice") {
      return `
        <rect x="54" y="-212" width="28" height="52" rx="4" fill="#E5B546" stroke="${STROKE}" stroke-width="2.6"/>
        <line x1="68" y1="-200" x2="68" y2="-172" stroke="#9E2A22" stroke-width="3"/>
        ${handR}
      `;
    }
    let extra = "";
    if (prop === "jian_sword_and_gourd") {
      extra = `
        <circle cx="-66" cy="-164" r="13" fill="#D98A36" stroke="${STROKE}" stroke-width="2.6"/>
        <circle cx="-66" cy="-142" r="18" fill="#D98A36" stroke="${STROKE}" stroke-width="2.6"/>
      `;
    }
    return `
      ${extra}
      <polygon points="68,-376 61,-166 75,-166" fill="#E2E7ED" stroke="${STROKE}" stroke-width="2.8"/>
      <rect x="53" y="-166" width="30" height="8" rx="3" fill="#D9A84E" stroke="${STROKE}" stroke-width="2.4"/>
      <line x1="68" y1="-158" x2="68" y2="-122" stroke="#5C3A21" stroke-width="5.5"/>
      ${handR}
    `;
  }

  function drawNameplate(name) {
    if (!name) return "";
    const text = String(name);
    const w = Math.max(138, text.length * 15 + 38);
    const x = -w / 2;
    return `
      <g transform="translate(0, -448)">
        <rect x="${x - 7}" y="-22" width="8" height="40" rx="3" fill="#B88736" stroke="${STROKE}" stroke-width="2.4"/>
        <rect x="${x + w - 1}" y="-22" width="8" height="40" rx="3" fill="#B88736" stroke="${STROKE}" stroke-width="2.4"/>
        <rect x="${x}" y="-19" width="${w}" height="34" rx="4" fill="#E2BA64" stroke="${STROKE}" stroke-width="2.6"/>
        <text x="0" y="5" text-anchor="middle" font-family="'Segoe UI','Be Vietnam Pro',Arial,sans-serif" font-size="22" font-weight="900" fill="#FFFFFF" stroke="${STROKE}" stroke-width="5" paint-order="stroke fill">${esc(text)}</text>
      </g>
    `;
  }

  function easeInOutCubic(p) {
    return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
  }

  function resolveKeyframeState(actor, t, scStart, ctx) {
    let state = {
      x: Number(actor.x !== undefined ? actor.x : 960),
      y: Number(actor.y !== undefined ? actor.y : 1025),
      scale: Number(actor.scale !== undefined ? actor.scale : 1.24),
      rotOffset: Number(actor.rot || 0),
      flip: actor.flip ? -1 : 1,
      opacity: actor.opacity !== undefined ? Number(actor.opacity) : 1.0,
      expression: actor.expression || "neutral",
      action: actor.action || "idle",
      speaking: actor.speaking,
      movingHop: 0,
      movingTilt: 0,
      actionStart: scStart
    };
    const kfs = Array.isArray(actor.keyframes) ? actor.keyframes : [];
    if (!kfs.length) return state;

    for (let i = 0; i < kfs.length; i++) {
      const kf = kfs[i];
      const kt = kf.at !== undefined ? (ctx.resolveCue(kf.at, scStart) - ctx.visualLead) : scStart;
      if (t < kt) break;
      const dur = Number(kf.duration !== undefined ? kf.duration : 0.42);
      const rawP = dur <= 0.01 ? 1.0 : Math.min(1.0, Math.max(0.0, (t - kt) / dur));
      const p = easeInOutCubic(rawP);

      const prevX = state.x;
      const prevY = state.y;
      const prevScale = state.scale;
      const prevRot = state.rotOffset;
      const prevOp = state.opacity;

      if (kf.x !== undefined) state.x = prevX + (Number(kf.x) - prevX) * p;
      if (kf.y !== undefined) state.y = prevY + (Number(kf.y) - prevY) * p;
      if (kf.scale !== undefined) state.scale = prevScale + (Number(kf.scale) - prevScale) * p;
      if (kf.rot !== undefined) state.rotOffset = prevRot + (Number(kf.rot) - prevRot) * p;
      if (kf.opacity !== undefined) state.opacity = prevOp + (Number(kf.opacity) - prevOp) * p;
      if (kf.flip !== undefined) state.flip = kf.flip ? -1 : 1;
      if (kf.expression !== undefined) state.expression = kf.expression;
      if (kf.speaking !== undefined) state.speaking = kf.speaking;
      if (kf.action !== undefined) {
        if (state.action !== kf.action) state.actionStart = kt;
        state.action = kf.action;
      }

      if (rawP > 0 && rawP < 1 && kf.x !== undefined && Math.abs(Number(kf.x) - prevX) > 25) {
        const dir = Number(kf.x) > prevX ? 1 : -1;
        state.movingHop = -Math.abs(Math.sin(rawP * Math.PI * 3)) * 18;
        state.movingTilt = Math.sin(rawP * Math.PI * 3) * 8.5 * dir;
      }
    }
    return state;
  }

  function computeMotion(act, charId, t, actStart, isSpeaking) {
    const dt = Math.max(0, t - actStart);
    const ph = hashPhase(charId);
    let dx = 0, dy = 0, rot = 0, opacityMul = 1.0;

    if ((act === "enter_left" || act === "hop_in_left") && dt < 0.55) {
      const p = 1 - Math.pow(1 - dt / 0.55, 3);
      dx = -340 * (1 - p);
      dy = -Math.abs(Math.sin(p * Math.PI * 2.5)) * 18 * (1 - p);
      rot = Math.sin(p * Math.PI * 2.5) * 11 * (1 - p);
    } else if ((act === "enter_right" || act === "hop_in_right") && dt < 0.55) {
      const p = 1 - Math.pow(1 - dt / 0.55, 3);
      dx = 340 * (1 - p);
      dy = -Math.abs(Math.sin(p * Math.PI * 2.5)) * 18 * (1 - p);
      rot = -Math.sin(p * Math.PI * 2.5) * 11 * (1 - p);
    } else if (act === "ghost_fade") {
      opacityMul = Math.min(0.55, dt / 0.65 * 0.55);
    } else if (act === "fade_in") {
      opacityMul = Math.min(1.0, dt / 0.45);
    }

    if (act === "knockdown_90deg" || act === "knockdown_right_90deg") {
      const p = easeInOutCubic(Math.min(1.0, dt / 0.36));
      rot = 88 * p;
      dy = -78 * p;
    } else if (act === "knockdown_left_90deg") {
      const p = easeInOutCubic(Math.min(1.0, dt / 0.36));
      rot = -88 * p;
      dy = -78 * p;
    } else if (act === "tilt_ko_left") {
      const p = easeInOutCubic(Math.min(1.0, dt / 0.32));
      rot = -38 * p;
      dy = -8 * p;
    } else if (act === "tilt_ko_right") {
      const p = easeInOutCubic(Math.min(1.0, dt / 0.32));
      rot = 38 * p;
      dy = -8 * p;
    } else if (act === "tremble") {
      dx += Math.sin(t * 42 + ph * 9) * 5.5;
      rot += Math.cos(t * 36 + ph * 5) * 3.0;
    } else if (act === "duel_lunge_right") {
      const wave = Math.sin(t * 7.8 + ph * 4);
      dx += Math.max(0, wave) * 76;
      rot += wave * 15;
      dy -= Math.abs(wave) * 12;
    } else if (act === "duel_lunge_left") {
      const wave = Math.sin(t * 7.8 + ph * 4 + 1.4);
      dx -= Math.max(0, wave) * 76;
      rot -= wave * 15;
      dy -= Math.abs(wave) * 12;
    } else if (isSpeaking || act === "talk_wobble") {
      rot += Math.sin(t * 6.5 + ph * 6.28) * (isSpeaking ? 6.8 : 2.2);
      dy -= Math.abs(Math.sin(t * 6.5 + ph * 6.28)) * (isSpeaking ? 5.5 : 1.4);
    } else {
      rot += Math.sin(t * 2.2 + ph * 6.28) * 1.4;
    }

    return { dx, dy, rot, opacityMul };
  }

  function renderLatDatActorSVG(actor, t, scStart, ctx) {
    const appearAt = actor.at ? ctx.resolveCue(actor.at, scStart) - ctx.visualLead : scStart;
    if (t < appearAt) return "";
    if (actor.exitAt) {
      const exitT = ctx.resolveCue(actor.exitAt, scStart + 999) - ctx.visualLead;
      if (t >= exitT) return "";
    }

    const dna = resolveCharacterDNA(actor.char_id, actor.variant);
    const st = resolveKeyframeState(actor, t, Math.max(scStart, appearAt), ctx);

    const ph = hashPhase(dna.char_id);
    const blinkCycle = (t + ph * 3.3) % 3.3;
    const isBlink = blinkCycle > 3.14;
    const audioActive = Boolean(ctx.isAudioActiveAt && ctx.isAudioActiveAt(t));
    const wantsSpeak = st.speaking === true || (st.speaking !== false && actor._soloActor === true);
    const isKO = st.action === "knockdown_90deg" || st.action === "knockdown_right_90deg" || st.action === "knockdown_left_90deg" || st.action === "tilt_ko_left" || st.action === "tilt_ko_right";
    const isSpeaking = !isKO && wantsSpeak && audioActive;
    const mouthOpen = isSpeaking ? (0.35 + 0.65 * Math.abs(Math.sin(t * 15.5 + ph * 5))) : 0.0;

    const expr = isKO ? "ko_dead" : st.expression;
    const m = computeMotion(st.action, dna.char_id, t, st.actionStart, isSpeaking);
    // Authentic @VoLamLanLoc: clean stage without floating nameplates unless explicitly requested (e.g., first intro or turnaround sheet)
    const label = actor.showNameplate === true ? (actor.label || dna.display_name) : "";

    const finalX = st.x + m.dx;
    const finalY = st.y + m.dy + st.movingHop;
    const finalRot = st.rotOffset + m.rot + st.movingTilt;
    const finalOp = Math.max(0, Math.min(1, st.opacity * m.opacityMul));

    return `
      <g transform="translate(${finalX.toFixed(1)}, ${finalY.toFixed(1)}) rotate(${finalRot.toFixed(2)}) scale(${(st.scale * st.flip).toFixed(3)}, ${st.scale.toFixed(3)})" opacity="${finalOp.toFixed(2)}">
        ${drawTorso(dna, actor.pouches)}
        ${drawFaceAndBeard(dna, expr, isBlink, mouthOpen)}
        ${drawHeadgear(dna)}
        ${drawProp(dna)}
        <g transform="scale(${st.flip}, 1)">
          ${drawNameplate(label)}
        </g>
      </g>
    `;
  }

  function renderAvatarCircleSVG(charId, cx, cy, r) {
    const dna = resolveCharacterDNA(charId);
    const clipId = `clip_${charId}_${Math.round(cx)}_${Math.round(cy)}`;
    const sc = (r / 76).toFixed(3);
    return `
      <defs><clipPath id="${clipId}"><circle cx="${cx}" cy="${cy}" r="${r - 3}"/></clipPath></defs>
      <circle cx="${cx}" cy="${cy}" r="${r}" fill="#FAF4E8" stroke="#3B6FB6" stroke-width="5"/>
      <g clip-path="url(#${clipId})">
        <g transform="translate(${cx}, ${cy + r * 3.35}) scale(${sc})">
          ${drawTorso(dna, 0)}
          ${drawFaceAndBeard(dna, "neutral", false, 0)}
          ${drawHeadgear(dna)}
        </g>
      </g>
    `;
  }

  window.VLL_RIG = {
    resolveCharacterDNA,
    renderLatDatActorSVG,
    renderAvatarCircleSVG
  };
})();
