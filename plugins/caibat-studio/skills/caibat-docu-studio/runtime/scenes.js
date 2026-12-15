/* caibat-docu-studio v3.0 · 21 Authentic @cáibát5.0 Scene Renderers (100% Deterministic)
 * Calibrated directly to 1080p frames of ARGEYs1TFbY, d1xw-fiMq1w, ZqVeAc7WxeA, FooL44bws08:
 *   1. recFootage      (photo OR extracted MP4 frame clip + selective ● REC + B&W/sepia/redTint + pill)
 *   2. rapidMontage    (v3.0 fast 2.0-3.5s multi-shot opener/sequence with opposing Ken Burns & pills)
 *   3. newsCard        (serif print body, red/blue teardrop photo pin, masthead, translucent marker, [[zoom]], shallow-DOF $)
 *   4. verticalChain   (sharp pills, thin 2.2px open-V ↓ arrows, optional browserFrame photos)
 *   5. typewriterBeat  (letter-by-letter chapter question / date bar over blurred B&W footage)
 *   6. chapterBumper   (isometric dark blurred hero default + classic oblique wedge option)
 *   7. diagramFlow     (freeform blurred-photo/paper diagram: sharp pills, browserFrame/tornPhoto, flat icons, thin arrows, mascot)
 *   8. streetStrip     (borderless architectural storefronts + B&W sidewalk curb + camera pan)
 *   9. mascotIntercut  (sharp 2-3s glassless Mascot reaction on Red-Black curved arc or paper)
 *  10. orgCut          (executive navy-suit arm + silver scissors slicing borderless employee medallions)
 *  11. pieSplit        (animated SVG pie chart + centered percentage labels)
 *  12. pinMap          (real stitched dark Web-Mercator map with lat/lon yellow teardrop pins + radar pulse)
 *  13. phoneShowcase   (v3.0 3D isometric tilted iPhone over shallow-DOF $ ledger)
 *  14. mugSpin         (3D rotating ceramic mug wrapping promo/brand photo)
 *  15. laptopShowcase  (angled MacBook studio showcase)
 *  16. vsSplit         (split-screen battle with date pill & vertical divider)
 *  17. darkChart       (deep navy bokeh stage: 3D faceted bars + animated white dashed trendline OR statFlow)
 *  18. priceTable      (newsprint table OR crimson scam course table with strikethrough + optional red X)
 *  19. photoCompare    (two torn-edge Polaroids with < / > / VS operator)
 *  20. funnelLadder    (horizontal upsell funnel)
 *  21. expertQuote / socialProof / noticeDoc (with optional browser chrome) / comicSkit / montageOutro / outroCard
 */
(function () {
  const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const easeOut = p => 1 - Math.pow(1 - clamp(p, 0, 1), 3);
  const easeBack = p => {
    const x = clamp(p, 0, 1), c1 = 1.35, c3 = c1 + 1;
    return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
  };

  function photoUrl(ref) {
    if (!ref) return '';
    if (/^(https?:|assets\/|runtime\/)/.test(ref)) return ref;
    return 'assets/media/' + ref;
  }

  function resolveClipMeta(vref, cs, ce, legacyId) {
    const cm = window.CLIP_MANIFEST || {};
    if (vref) {
      const csNum = Number(cs || 0);
      const ceStr = (ce === undefined || ce === null) ? 'end' : Number(ce).toFixed(2);
      const key = `${vref}@${csNum.toFixed(2)}-${ceStr}`;
      if (cm[key] && cm[key].count > 0) return { dir: cm[key].dir || key, fps: cm[key].fps || 30, count: cm[key].count, vref, focalX: cm[key].focalX, focalY: cm[key].focalY };
      if (cm[vref] && cm[vref].count > 0) return { dir: cm[vref].dir || vref, fps: cm[vref].fps || 30, count: cm[vref].count, vref, focalX: cm[vref].focalX, focalY: cm[vref].focalY };
    }
    if (legacyId && cm[legacyId] && cm[legacyId].count > 0) {
      return { dir: cm[legacyId].dir || legacyId, fps: cm[legacyId].fps || 30, count: cm[legacyId].count, vref: vref || legacyId };
    }
    return null;
  }

  function getVisionFocal(ref, customFocal) {
    if (Array.isArray(customFocal) && customFocal.length >= 2) {
      return [Number(customFocal[0]), Number(customFocal[1])];
    }
    if (!ref) return [50, 48];
    const base = String(ref).split('/').pop().split('@')[0];
    const vm = (window.VISION_MANIFEST || {})[base];
    if (vm && vm.focalX !== undefined && vm.focalY !== undefined) {
      return [Number(vm.focalX), Number(vm.focalY)];
    }
    return [50, 48];
  }

  function applyImgFocal(img, ref, customFocal) {
    if (!img) return;
    const [fx, fy] = getVisionFocal(ref, customFocal);
    img.style.objectPosition = `${fx.toFixed(1)}% ${fy.toFixed(1)}%`;
    img.style.transformOrigin = `${fx.toFixed(1)}% ${fy.toFixed(1)}%`;
    if (ref) img.setAttribute('data-vref', String(ref).split('/').pop().split('@')[0]);
  }

  function mediaInitSrc(photo, video, cs, ce, legacyId) {
    const meta = resolveClipMeta(video, cs, ce, legacyId);
    if (meta && meta.count > 0) return `assets/clip_frames/${meta.dir}/f_00001.jpg`;
    return photoUrl(photo);
  }

  function clipFrameSrc(meta, subT) {
    const fps = meta.fps || 30;
    const rawIdx = Math.max(0, Math.floor(subT * fps));
    // v6.5 ZERO-BOOMERANG: strictly linear forward playback (never reverse/ping-pong!)
    const fi = Math.min(Math.max(1, meta.count), rawIdx + 1);
    const overSec = Math.max(0, subT - meta.count / fps);
    return { fi, overSec, src: `assets/clip_frames/${meta.dir}/f_${String(fi).padStart(5, '0')}.jpg` };
  }

  function applyVideoOrPhoto(img, meta, subT, segDur, motion = 'zoomIn', photoRef = '', customFocal = null) {
    if (!img) return;
    if (meta && meta.count > 0) {
      if (!img.__focalSet || img.__lastVref !== meta.vref) {
        img.__focalSet = true;
        img.__lastVref = meta.vref;
        const fx = meta.focalX !== undefined ? meta.focalX : getVisionFocal(meta.vref, customFocal)[0];
        const fy = meta.focalY !== undefined ? meta.focalY : getVisionFocal(meta.vref, customFocal)[1];
        img.style.objectPosition = `${Number(fx).toFixed(1)}% ${Number(fy).toFixed(1)}%`;
        img.style.transformOrigin = `${Number(fx).toFixed(1)}% ${Number(fy).toFixed(1)}%`;
        if (meta.vref) img.setAttribute('data-vref', String(meta.vref));
      }
      const cf = clipFrameSrc(meta, subT);
      if (img.__lastFi !== cf.fi || img.__lastDir !== meta.dir) {
        img.__lastFi = cf.fi;
        img.__lastDir = meta.dir;
        img.src = cf.src;
      }
      const drift = cf.overSec > 0 ? (1.01 + Math.min(0.05, cf.overSec * 0.012)) : 1.01;
      img.style.transform = `scale(${drift.toFixed(4)})`;
    } else {
      if (photoRef && img.__lastPref !== photoRef) {
        img.__lastPref = photoRef;
        applyImgFocal(img, photoRef, customFocal);
      }
      applyKenBurns(img, clamp(subT / Math.max(0.5, segDur), 0, 1), motion);
    }
  }

  function sourceTagHtml(tag) {
    return tag ? `<div class="cb-source-tag" data-bg-decor="1">${esc(tag)}</div>` : '';
  }

  function makeBackdrop(sc) {
    if (sc.darkGrid) {
      return `<div class="cb-dark-stage">${darkBokehSvg()}${darkGridSvg()}</div>`;
    }
    if (sc.paperStyle === 'vintage') {
      return `<div class="cb-paper-vintage"></div>`;
    }
    if (sc.paperDollar) {
      return `<div class="cb-paper-bg"></div>${dollarDriftHtml(sc)}`;
    }
    if (sc.bgPhoto) {
      const darkCls = sc.bgWash === 'dark' ? ' dark' : '';
      const bwCls = sc.bgBw ? ' bw' : '';
      return `<div class="cb-blur-bg${bwCls}" style="background-image:url('${photoUrl(sc.bgPhoto)}')"></div><div class="cb-blur-wash${darkCls}"></div>`;
    }
    return `<div class="cb-paper-bg"></div>`;
  }

  function dollarDriftHtml(sc) {
    if (sc && Array.isArray(sc.watermarkTerms) && sc.watermarkTerms.length) {
      const row = sc.watermarkTerms.map(x => esc(x)).join('    ') + '    ';
      let rows = '';
      for (let i = 0; i < 12; i++) {
        const pad = (i % 3) * 140;
        rows += `<div style="padding-left:${pad}px">${row}${row}</div>`;
      }
      return `<div class="cb-dollar-drift" data-role="drift" data-bg-decor="1">${rows}</div>`;
    }
    return `<div class="cb-ledger-grid" data-role="drift" data-bg-decor="1"></div>`;
  }

  function darkGridSvg() {
    let paths = '';
    for (let i = 0; i <= 14; i++) {
      const y = 70 + i * 70;
      const sag = Math.sin((i / 14) * Math.PI) * 55;
      paths += `<path d="M-40 ${y} Q960 ${y + sag} 1960 ${y}" fill="none" stroke="#3b82f6" stroke-width="1.2"/>`;
    }
    for (let j = 0; j <= 20; j++) {
      const x = j * 96;
      const bow = (j - 10) * 16;
      paths += `<path d="M${x} -40 Q${x + bow} 540 ${x} 1120" fill="none" stroke="#3b82f6" stroke-width="1.2"/>`;
    }
    return `<svg class="cb-dark-grid-svg" viewBox="0 0 1920 1080" preserveAspectRatio="none">${paths}</svg>`;
  }

  function darkBokehSvg() {
    return `<svg viewBox="0 0 1920 1080" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;opacity:0.22">
      <circle cx="240" cy="240" r="140" fill="#ea580c" opacity="0.22"/>
      <circle cx="1640" cy="220" r="110" fill="#2563eb" opacity="0.24"/>
      <circle cx="1520" cy="820" r="160" fill="#dc2626" opacity="0.16"/>
      <polygon points="340,740 420,620 500,740" fill="#94a3b8" opacity="0.18"/>
      <polygon points="1220,160 1280,80 1340,160" fill="#cbd5e1" opacity="0.16"/>
      <rect x="280" y="420" width="76" height="76" rx="8" transform="rotate(18 280 420)" fill="#64748b" opacity="0.14"/>
    </svg>`;
  }

  function mastheadHtml(sc) {
    const m = String(sc.masthead || '').trim();
    if (!m) return '';
    const ml = m.toLowerCase();
    if (ml.includes('market')) {
      return `<div class="cb-news-masthead"><div class="cb-mast-mt">Market<span>times</span></div><div class="cb-mast-mt-sub">NHỊP SỐNG THỊ TRƯỜNG<i></i></div></div>`;
    }
    let cls = '';
    if (ml.includes('cafef')) cls = 'cafef';
    else if (ml.includes('vnexpress')) cls = 'vnexpress';
    else if (ml.includes('dân trí') || ml.includes('dantri')) cls = 'dantri';
    else if (ml.includes('vietnamnet')) cls = 'vietnamnet';
    return `<div class="cb-news-masthead"><div class="cb-mast-badge ${cls}">${esc(m)}</div></div>`;
  }

  function renderNewsMarkup(raw) {
    let s = esc(raw);
    let hlAuto = 0, hlbAuto = 0, ovAuto = 0, zmAuto = 0;
    s = s.replace(/\[\[hlb(?::(\d+))?\]\]([\s\S]*?)\[\[\/\]\]/g, (_, idx, inner) =>
      `<mark class="cb-hl blue" data-hl="${idx || String(++hlbAuto)}">${inner}</mark>`
    );
    s = s.replace(/\[\[hl(?::(\d+))?\]\]([\s\S]*?)\[\[\/\]\]/g, (_, idx, inner) =>
      `<mark class="cb-hl" data-hl="${idx || String(++hlAuto)}">${inner}</mark>`
    );
    s = s.replace(/\[\[oval(?::(\d+))?\]\]([\s\S]*?)\[\[\/\]\]/g, (_, idx, inner) =>
      `<span class="cb-oval" data-oval="${idx || String(++ovAuto)}">${inner}<svg viewBox="0 0 220 68" preserveAspectRatio="none"><rect x="4" y="6" width="212" height="56" rx="28" ry="26" fill="none" stroke="#dc2626" stroke-width="5.0" stroke-linecap="round" stroke-dasharray="560" stroke-dashoffset="560"/></svg></span>`
    );
    s = s.replace(/\[\[zoom(?::(\d+))?\]\]([\s\S]*?)\[\[\/\]\]/g, (_, idx, inner) =>
      `<span class="cb-zoom-pill" data-zoom="${idx || String(++zmAuto)}">${inner}</span>`
    );
    s = s.replace(/\[\[b\]\]([\s\S]*?)\[\[\/\]\]/g, '<strong>$1</strong>');
    // Support colon shorthand [[hl:text]], [[hlb:text]], [[oval:text]], [[zoom:text]], [[b:text]]
    s = s.replace(/\[\[hlb:([^\]]+)\]\]/g, (_, inner) =>
      `<mark class="cb-hl blue" data-hl="${String(++hlbAuto)}">${inner}</mark>`
    );
    s = s.replace(/\[\[hl:([^\]]+)\]\]/g, (_, inner) =>
      `<mark class="cb-hl" data-hl="${String(++hlAuto)}">${inner}</mark>`
    );
    s = s.replace(/\[\[oval:([^\]]+)\]\]/g, (_, inner) =>
      `<span class="cb-oval" data-oval="${String(++ovAuto)}">${inner}<svg viewBox="0 0 220 68" preserveAspectRatio="none"><rect x="4" y="6" width="212" height="56" rx="28" ry="26" fill="none" stroke="#dc2626" stroke-width="5.0" stroke-linecap="round" stroke-dasharray="560" stroke-dashoffset="560"/></svg></span>`
    );
    s = s.replace(/\[\[zoom:([^\]]+)\]\]/g, (_, inner) =>
      `<span class="cb-zoom-pill" data-zoom="${String(++zmAuto)}">${inner}</span>`
    );
    s = s.replace(/\[\[b:([^\]]+)\]\]/g, '<strong>$1</strong>');
    return s;
  }

  function applyKenBurns(img, p, motion = 'zoomIn') {
    if (!img) return;
    if (motion === 'zoomOut') img.style.transform = `scale(${(1.13 - p * 0.11).toFixed(4)})`;
    else if (motion === 'panLeft') img.style.transform = `scale(1.12) translateX(${(46 - p * 92).toFixed(1)}px)`;
    else if (motion === 'panRight') img.style.transform = `scale(1.12) translateX(${(-46 + p * 92).toFixed(1)}px)`;
    else img.style.transform = `scale(${(1.0 + p * 0.12).toFixed(4)})`;
  }

  function animInStyle(p, anim = 'pop', extraTransform = '') {
    const k = clamp(p, 0, 1);
    if (k <= 0) return { opacity: 0, transform: `${extraTransform} scale(0.84)` };
    if (anim === 'up') {
      const e = easeOut(k);
      return { opacity: e, transform: `${extraTransform} translateY(${(1 - e) * 30}px)` };
    }
    if (anim === 'left') {
      const e = easeOut(k);
      return { opacity: e, transform: `${extraTransform} translateX(${-(1 - e) * 56}px)` };
    }
    if (anim === 'right') {
      const e = easeOut(k);
      return { opacity: e, transform: `${extraTransform} translateX(${(1 - e) * 56}px)` };
    }
    if (anim === 'fade') return { opacity: easeOut(k), transform: extraTransform };
    const s = 0.78 + 0.22 * easeBack(k);
    return { opacity: Math.min(1, k * 2.4), transform: `${extraTransform} scale(${s.toFixed(4)})` };
  }

  /** Web Mercator pixel offset relative to mapCenter {lat, lon, zoom} on a 1920x1080 stitched image */
  function projectLonLat(lon, lat, center) {
    const z = Number(center.zoom ?? 6);
    const tilePx = Number(center.tilePx ?? 256);
    const scale = Math.pow(2, z) * tilePx;
    const toWorld = (lo, la) => {
      const x = (lo + 180) / 360 * scale;
      const sr = Math.max(-0.9999, Math.min(0.9999, Math.sin(la * Math.PI / 180)));
      const y = (0.5 - Math.log((1 + sr) / (1 - sr)) / (4 * Math.PI)) * scale;
      return [x, y];
    };
    const [cx, cy] = toWorld(Number(center.lon ?? 107.5), Number(center.lat ?? 16.0));
    const [px, py] = toWorld(lon, lat);
    return [960 + (px - cx), 540 + (py - cy)];
  }

  const Scenes = {
    /** 1. Documentary Footage — Photo OR deterministic MP4 frame clip + selective ● REC */
    recFootage(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const tone = sc.tone || 'natural';
      const rec = sc.rec === true;
      const dateHtml = sc.dateStamp ? `<div class="cb-rec-date${sc.pill ? ' has-pill' : ''}">${esc(sc.dateStamp)}</div>` : '';
      const pillHtml = sc.pill ? `<div class="cb-rec-pill" data-role="pill">${esc(sc.pill)}</div>` : '';
      const badgeHtml = rec
        ? `<div class="cb-vf"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i></div>
           <div class="cb-rec-badge"><span class="cb-rec-dot" data-role="dot"></span>REC</div>`
        : '';

      const clipMeta = resolveClipMeta(sc.video, sc.clipStart, sc.clipEnd, sc.id);
      const initSrc = mediaInitSrc(sc.photo, sc.video, sc.clipStart, sc.clipEnd, sc.id);

      node.innerHTML = `
        <img class="cb-rec-img ${tone}" data-role="img" src="${initSrc}" alt="">
        <div class="cb-rec-vignette"></div>
        ${badgeHtml}${dateHtml}${pillHtml}${sourceTagHtml(sc.sourceTag)}`;

      const img = node.querySelector('[data-role="img"]');
      const dot = node.querySelector('[data-role="dot"]');
      const pill = node.querySelector('[data-role="pill"]');
      const motion = sc.motion || 'zoomIn';

      return {
        node,
        render(t, localT, dur, cues) {
          applyVideoOrPhoto(img, clipMeta, localT, dur, motion);
          if (dot) dot.style.opacity = Math.floor(t * 2) % 2 === 0 ? '1' : '0.28';
          if (pill) {
            const tp = sc.pillAt ? cues.resolve(sc.pillAt, sc._tStart + 0.45) : sc._tStart + 0.35;
            const st = animInStyle((t - tp) / 0.32, 'up', 'translateX(-50%)');
            pill.style.opacity = st.opacity;
            pill.style.transform = st.transform;
          }
        },
      };
    },

    /** 2. v3.0 Rapid Multi-Shot Montage (2.2-3.5s/shot matching real @cáibát5.0 open90s!) */
    rapidMontage(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const shots = sc.shots || [];
      const shMetas = shots.map(sh => resolveClipMeta(sh.video, sh.clipStart, sh.clipEnd));
      const motions = ['zoomIn', 'panLeft', 'zoomOut', 'panRight'];

      node.innerHTML = shots.map((sh, i) => `
        <div data-rm="${i}" style="position:absolute;inset:0;display:none">
          <img class="cb-rec-img ${sh.tone || 'natural'}" data-rmimg="${i}" src="${mediaInitSrc(sh.photo, sh.video, sh.clipStart, sh.clipEnd)}" alt="">
          <div class="cb-rec-vignette"></div>
          ${sh.rec ? `<div class="cb-vf"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i></div>
            <div class="cb-rec-badge"><span class="cb-rec-dot" data-rmdot="${i}"></span>REC</div>` : ''}
          ${sh.dateStamp ? `<div class="cb-rec-date${sh.pill ? ' has-pill' : ''}">${esc(sh.dateStamp)}</div>` : ''}
          ${sh.pill ? `<div class="cb-rec-pill" data-rmpill="${i}">${esc(sh.pill)}</div>` : ''}
          ${sourceTagHtml(sh.sourceTag)}
        </div>`).join('');

      const panels = Array.from(node.querySelectorAll('[data-rm]'));
      return {
        node,
        render(t, localT, dur, cues) {
          if (!panels.length) return;
          const times = shots.map((sh, i) =>
            sh.at !== undefined ? cues.resolve(sh.at, sc._tStart + (i * dur) / shots.length) : (sc._tStart + (i * dur) / shots.length)
          );
          let curIdx = 0;
          for (let i = 0; i < times.length; i++) {
            if (t >= times[i]) curIdx = i;
          }
          const t0 = times[curIdx];
          const t1 = curIdx + 1 < times.length ? times[curIdx + 1] : sc._tEnd;
          const segDur = Math.max(0.4, t1 - t0);
          const subT = Math.max(0, t - t0);

          panels.forEach((p, i) => {
            if (i === curIdx) {
              p.style.display = 'block';
              const im = p.querySelector(`[data-rmimg="${i}"]`);
              applyVideoOrPhoto(im, shMetas[i], subT, segDur, shots[i].motion || motions[i % motions.length]);
              const dot = p.querySelector(`[data-rmdot="${i}"]`);
              if (dot) dot.style.opacity = Math.floor(t * 2) % 2 === 0 ? '1' : '0.28';
              const pil = p.querySelector(`[data-rmpill="${i}"]`);
              if (pil) {
                const tp = shots[i].pillAt ? cues.resolve(shots[i].pillAt, t0 + 0.22) : (t0 + 0.18);
                const st = animInStyle((t - tp) / 0.28, 'up', 'translateX(-50%)');
                pil.style.opacity = st.opacity;
                pil.style.transform = st.transform;
              }
            } else {
              p.style.display = 'none';
            }
          });
        },
      };
    },

    /** 3. Authentic Full-Bleed Newspaper Evidence (Serif body, real photo pin, masthead, [[zoom]]) */
    newsCard(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const avatarInner = sc.avatarPhoto
        ? `<img src="${photoUrl(sc.avatarPhoto)}" alt="">`
        : esc((sc.outlet || 'NEWS').slice(0, 2).toUpperCase());
      const pinCls = sc.pinColor === 'blue' ? ' blue' : '';
      const rawParas = (sc.paragraphs && sc.paragraphs.length)
        ? sc.paragraphs
        : String(sc.excerpt || sc.body || '').split(/\n+/).map(p => p.trim()).filter(Boolean);
      const paras = rawParas.map(p => `<p>${renderNewsMarkup(p)}</p>`).join('');
      const metaLine = sc.meta || [sc.outlet, sc.date].filter(Boolean).join(' · ');
      const boxed = sc.boxed === true;

      let bgHtml = '';
      if (sc.paperStyle === 'vintage') {
        bgHtml = `<div class="cb-paper-vintage"></div>`;
      } else if (sc.watermarkPhoto) {
        bgHtml = `<div class="cb-paper-bg"></div><div class="cb-news-watermark" style="background-image:url('${photoUrl(sc.watermarkPhoto)}')"></div>${sc.dollarDrift !== false ? dollarDriftHtml(sc) : ''}`;
      } else if (boxed && sc.bgPhoto) {
        bgHtml = makeBackdrop(sc);
      } else {
        bgHtml = `<div class="cb-paper-bg"></div>${dollarDriftHtml(sc)}`;
      }

      const innerCls = boxed ? 'cb-news-sheet' : 'cb-news-full';
      const figHtml = sc.articlePhoto
        ? `<div class="cb-news-fig" data-role="fig"><img src="${photoUrl(sc.articlePhoto)}" alt="">${sc.articleCaption ? `<div class="cb-news-figcap">${esc(sc.articleCaption)}</div>` : ''}</div>`
        : '';
      const bodyBlock = sc.articlePhoto
        ? `<div class="cb-news-grid"><div class="cb-news-body">${paras}</div>${figHtml}</div>`
        : `<div class="cb-news-body">${paras}</div>`;

      node.innerHTML = `
        ${bgHtml}
        <div class="cb-news-wrap">
          <div class="${innerCls}" data-role="sheet" style="${sc.articlePhoto && !boxed ? 'width:1580px' : ''}">
            ${mastheadHtml(sc)}
            <div class="cb-news-head">
              <div class="cb-news-pin${pinCls}">${avatarInner}</div>
              <div>
                <div class="cb-news-title">${esc(sc.headline)}</div>
                ${metaLine ? `<div class="cb-news-meta">${esc(metaLine)}</div>` : ''}
              </div>
            </div>
            ${bodyBlock}
            ${sc.source ? `<div class="cb-news-outlet">${esc(sc.source)}</div>` : ''}
          </div>
        </div>
        ${sc.footerPill ? `<div class="cb-node" data-role="foot" style="left:960px;top:986px;z-index:30"><div class="cb-pill lg ${sc.footerTone || 'yellow'}">${esc(sc.footerPill)}</div></div>` : ''}`;

      const sheet = node.querySelector('[data-role="sheet"]');
      const fig = node.querySelector('[data-role="fig"]');
      const drift = node.querySelector('[data-role="drift"]');
      const foot = node.querySelector('[data-role="foot"]');
      const hls = Array.from(node.querySelectorAll('.cb-hl'));
      const ovals = Array.from(node.querySelectorAll('.cb-oval'));
      const zooms = Array.from(node.querySelectorAll('.cb-zoom-pill'));

      return {
        node,
        render(t, localT, dur, cues) {
          const pIn = easeOut(localT / 0.36);
          const pDur = clamp(localT / Math.max(1, dur), 0, 1);
          const zoom = 1.0 + pDur * 0.038;
          const rotY = -1.2 + pDur * 2.4;
          sheet.style.opacity = pIn;
          sheet.style.transform = `translateY(${((1 - pIn) * 20).toFixed(1)}px) rotateX(1.2deg) rotateY(${rotY.toFixed(2)}deg) scale(${zoom.toFixed(4)})`;
          if (fig) {
            const tf = sc.photoAt ? cues.resolve(sc.photoAt, sc._tStart + 0.3) : (sc._tStart + 0.3);
            const sf = animInStyle((t - tf) / 0.38, 'right');
            fig.style.opacity = sf.opacity;
            fig.style.transform = `${sf.transform} rotate(1.2deg)`;
          }
          if (foot) {
            const sf2 = animInStyle((localT - 0.55) / 0.34, 'up', 'translate(-50%, -50%)');
            foot.style.opacity = sf2.opacity;
            foot.style.transform = sf2.transform;
          }

          if (drift) {
            if (drift.classList.contains('cb-ledger-grid')) {
              const dx = -(localT * 14) % 72;
              const dy = -(localT * 8) % 72;
              drift.style.transform = `translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px)`;
            } else {
              const dx = -(localT * 26) % 420;
              const dy = -(localT * 10) % 240;
              drift.style.transform = `rotate(22deg) translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px)`;
            }
          }

          const hlCues = sc.highlights || [];
          hls.forEach((el, idx) => {
            const key = el.getAttribute('data-hl');
            const cfg = hlCues.find(h => String(h.id) === String(key)) || hlCues[idx];
            const t0 = cfg && cfg.at ? cues.resolve(cfg.at, sc._tStart + 0.9 + idx * 1.4) : (sc._tStart + 0.9 + idx * 1.4);
            const hd = (cfg && cfg.dur) || 0.85;
            el.style.backgroundSize = `${(easeOut((t - t0) / hd) * 100).toFixed(1)}% 90%`;
          });

          const ovCues = sc.ovals || [];
          ovals.forEach((el, idx) => {
            const key = el.getAttribute('data-oval');
            const cfg = ovCues.find(o => String(o.id) === String(key)) || ovCues[idx];
            const t0 = cfg && cfg.at ? cues.resolve(cfg.at, sc._tStart + 1.5 + idx * 1.4) : (sc._tStart + 1.5 + idx * 1.4);
            const od = (cfg && cfg.dur) || 0.65;
            const ell = el.querySelector('rect, ellipse');
            if (ell) ell.style.strokeDashoffset = (560 * (1 - easeOut((t - t0) / od))).toFixed(1);
          });

          const zmCues = sc.zooms || [];
          zooms.forEach((el, idx) => {
            const key = el.getAttribute('data-zoom');
            const cfg = zmCues.find(z => String(z.id) === String(key)) || zmCues[idx];
            const t0 = cfg && cfg.at ? cues.resolve(cfg.at, sc._tStart + 1.3 + idx * 1.2) : (sc._tStart + 1.3 + idx * 1.2);
            const p = easeBack((t - t0) / 0.34);
            el.style.transform = `scale(${(1.0 + p * 0.08).toFixed(3)})`;
          });
        },
      };
    },

    /** 4. Vertical Step-by-Step Pill Chain (thin 2.2px open-V ↓ arrows + optional browserFrame) */
    verticalChain(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const steps = sc.steps || [];
      const arrColor = sc.darkGrid ? '#ffffff' : '#1e293b';

      const rowsHtml = steps.map((st, i) => {
        let content = '';
        if (st.photo) {
          const w = st.w || 360, h = st.h || 205;
          if (st.browserFrame) {
            content = `<div class="cb-browser" style="width:${w}px;height:${h}px"><div class="cb-browser-bar"><i></i><i></i><i></i><span></span></div><img src="${photoUrl(st.photo)}" alt="">${st.caption ? `<div class="cb-browser-cap">${esc(st.caption)}</div>` : ''}</div>`;
          } else {
            content = `<div class="cb-torn" style="width:${w}px;height:${h}px;transform:rotate(${i % 2 ? 1.4 : -1.4}deg)"><img src="${photoUrl(st.photo)}" alt="">${st.caption ? `<div class="cb-torn-cap">${esc(st.caption)}</div>` : ''}</div>`;
          }
        } else if (st.icon) {
          content = window.CaibatArt.iconSvg(st.icon, st.size || 110, st.tag || '');
        } else {
          const tone = st.tone ? ' ' + st.tone : '';
          content = `<div class="cb-pill${tone}">${esc(st.text)}</div>`;
        }
        const arrow = i > 0
          ? `<div class="cb-vchain-arrow" data-va="${i}"><svg width="24" height="42" viewBox="0 0 24 42"><line x1="12" y1="2" x2="12" y2="35" stroke="${arrColor}" stroke-width="2.2" stroke-linecap="round"/><path d="M5 28 L12 37 L19 28" fill="none" stroke="${arrColor}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></div>`
          : '';
        return `${arrow}<div data-vs="${i}">${content}</div>`;
      }).join('');

      node.innerHTML = `${makeBackdrop(sc)}<div class="cb-vchain">${rowsHtml}</div>`;
      const drift = node.querySelector('[data-role="drift"]');
      const vsEls = Array.from(node.querySelectorAll('[data-vs]'));
      const vaEls = Array.from(node.querySelectorAll('[data-va]'));

      return {
        node,
        render(t, localT, dur, cues) {
          if (drift) drift.style.transform = `rotate(22deg) translate(${(-(localT * 24) % 420).toFixed(1)}px, 0px)`;
          const stepDur = Math.max(0.75, (dur - 0.8) / Math.max(1, steps.length));
          vsEls.forEach((el, i) => {
            const st = steps[i];
            const t0 = st.at ? cues.resolve(st.at, sc._tStart + i * stepDur) : (sc._tStart + 0.12 + i * stepDur);
            const a = animInStyle((t - t0) / 0.30, 'up');
            el.style.opacity = a.opacity;
            el.style.transform = a.transform;
          });
          vaEls.forEach((el, idx) => {
            const i = idx + 1;
            const st = steps[i];
            const t0 = (st.at ? cues.resolve(st.at, sc._tStart + i * stepDur) : (sc._tStart + 0.12 + i * stepDur)) - 0.18;
            const p = easeOut((t - t0) / 0.24);
            el.style.opacity = p;
            el.style.transform = `scaleY(${p.toFixed(3)})`;
          });
        },
      };
    },

    /** 5. Typewriter Interstitial Beat (supports optional bgVideo moving B-roll!) */
    typewriterBeat(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const tone = sc.tone ? ' ' + sc.tone : '';
      const bgMeta = resolveClipMeta(sc.bgVideo || sc.video, sc.clipStart, sc.clipEnd);
      const bgHtml = bgMeta
        ? `<img class="cb-stmt-bg-img blurred" data-role="bgv" src="${mediaInitSrc(sc.bgPhoto, sc.bgVideo || sc.video, sc.clipStart, sc.clipEnd)}" alt=""><div class="cb-stmt-wash"></div>`
        : makeBackdrop(Object.assign({ bgBw: sc.bgBw !== false, bgWash: sc.bgWash || 'dark' }, sc));
      node.innerHTML = `
        ${bgHtml}
        <div class="cb-tw-wrap">
          <div class="cb-tw-bar${tone}"><span data-role="txt"></span><span class="cb-tw-cursor" data-role="cur"></span></div>
          ${sc.sub ? `<div class="cb-pill sm" data-role="sub">${esc(sc.sub)}</div>` : ''}
        </div>
        ${sourceTagHtml(sc.sourceTag)}`;

      const fullText = String(sc.text || '');
      const txtEl = node.querySelector('[data-role="txt"]');
      const curEl = node.querySelector('[data-role="cur"]');
      const subEl = node.querySelector('[data-role="sub"]');
      const bgvEl = node.querySelector('[data-role="bgv"]');
      const bgBlur = node.querySelector('.cb-blur-bg');
      const typeDur = sc.typeDur || Math.min(1.8, Math.max(0.65, fullText.length * 0.036));

      return {
        node,
        render(t, localT, dur) {
          if (bgvEl && bgMeta) applyVideoOrPhoto(bgvEl, bgMeta, localT, Math.max(1, dur), 'zoomIn');
          else if (bgBlur) bgBlur.style.transform = `scale(${(1.08 + clamp(localT / Math.max(1, dur), 0, 1) * 0.08).toFixed(4)})`;
          const p = clamp((localT - 0.15) / typeDur, 0, 1);
          txtEl.textContent = fullText.slice(0, Math.round(fullText.length * p));
          curEl.style.opacity = Math.floor(t * 4) % 2 === 0 ? '1' : '0';
          if (subEl) {
            const ps = animInStyle((localT - typeDur - 0.2) / 0.35, 'up');
            subEl.style.opacity = ps.opacity;
            subEl.style.transform = ps.transform;
          }
        },
      };
    },

    /** 6. Chapter Bumper — PopCurve (2026 @cáibát5.0), Isometric Darkened Blurred Stage, OR Wedge */
    chapterBumper(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';

      if (sc.style === 'popCurve') {
        const heroMeta = resolveClipMeta(sc.heroVideo, sc.clipStart, sc.clipEnd);
        const vis = (sc.heroVideo || sc.heroPhoto)
          ? `<div class="cb-bumper-hero-photo" style="border-color:#ffd400"><img data-role="heroImg" src="${mediaInitSrc(sc.heroPhoto, sc.heroVideo, sc.clipStart, sc.clipEnd)}" alt="">${sc.badgeText ? `<div class="cb-bumper-hero-tag">${esc(sc.badgeText)}</div>` : ''}</div>`
          : (sc.icon
            ? window.CaibatArt.iconSvg(sc.icon, 360, sc.iconTag || sc.badgeText || '')
            : window.CaibatArt.isometricStoreSvg(sc.tag || sc.iconTag || '', sc.badgeText || '', 430));
        node.innerHTML = `
          <div class="cb-pop-bumper ${sc.palette === 'crimson' ? 'crimson' : ''}">
            ${sc.bgPhoto ? `<div class="cb-blur-bg" style="background-image:url('${photoUrl(sc.bgPhoto)}');opacity:0.16;filter:blur(18px)"></div>` : ''}
            <div class="cb-pop-arc" data-role="arc"></div>
            <div class="cb-pop-arc2"></div>
          </div>
          <div class="cb-bumper" style="z-index:10">
            <div class="cb-bumper-visual" data-role="vis">${vis}</div>
            <div class="cb-bumper-copy" data-role="copy">
              ${sc.kicker ? `<div class="cb-bumper-kicker">${esc(sc.kicker)}</div>` : ''}
              <div class="cb-bumper-title light">${esc(sc.title)} ${sc.accent ? `<span>${esc(sc.accent)}</span>` : ''}</div>
              ${sc.subtitle ? `<div class="cb-bumper-sub light">${esc(sc.subtitle)}</div>` : ''}
            </div>
          </div>`;
        const arcEl = node.querySelector('[data-role="arc"]');
        const visEl = node.querySelector('[data-role="vis"]');
        const heroImg = node.querySelector('[data-role="heroImg"]');
        const copyEl = node.querySelector('[data-role="copy"]');
        return {
          node,
          render(t, localT, dur) {
            if (arcEl) arcEl.style.transform = `scale(${(0.86 + 0.14 * easeOut(localT / 0.50)).toFixed(4)})`;
            if (heroImg) applyVideoOrPhoto(heroImg, heroMeta, localT, dur || 5, 'zoomIn', sc.heroPhoto, sc.focal);
            const pv = animInStyle((localT - 0.08) / 0.40, 'pop');
            visEl.style.opacity = pv.opacity;
            visEl.style.transform = `${pv.transform} translateY(${(Math.sin(localT * 2.4) * 5).toFixed(1)}px)`;
            const pc = animInStyle((localT - 0.20) / 0.40, 'right');
            copyEl.style.opacity = pc.opacity;
            copyEl.style.transform = pc.transform;
          },
        };
      }

      const isIso = sc.style === 'isometric' || (!sc.style && !sc.palette);

      if (isIso) {
        const heroMeta = resolveClipMeta(sc.heroVideo, sc.clipStart, sc.clipEnd);
        const vis = (sc.heroVideo || sc.heroPhoto)
          ? `<div class="cb-bumper-hero-photo"><img data-role="heroImg" src="${mediaInitSrc(sc.heroPhoto, sc.heroVideo, sc.clipStart, sc.clipEnd)}" alt="">${sc.badgeText ? `<div class="cb-bumper-hero-tag">${esc(sc.badgeText)}</div>` : ''}</div>`
          : (sc.mascot
            ? window.CaibatArt.mascotSvg(sc.mascot, 360)
            : window.CaibatArt.isometricStoreSvg(sc.tag || sc.iconTag || '', sc.badgeText || '', 430));
        node.innerHTML = `
          <div class="cb-bumper-bg" style="background:#0f172a">
            ${sc.bgPhoto ? `<div class="cb-blur-bg" style="background-image:url('${photoUrl(sc.bgPhoto)}');filter:blur(20px) brightness(0.42)"></div>` : ''}
            <div class="cb-blur-wash dark"></div>
          </div>
          <div class="cb-bumper">
            <div class="cb-bumper-visual" data-role="vis">${vis}</div>
            <div class="cb-bumper-copy" data-role="copy">
              ${sc.kicker ? `<div class="cb-bumper-kicker">${esc(sc.kicker)}</div>` : ''}
              <div class="cb-bumper-title light">${esc(sc.title)} ${sc.accent ? `<span>${esc(sc.accent)}</span>` : ''}</div>
              ${sc.subtitle ? `<div class="cb-bumper-sub light">${esc(sc.subtitle)}</div>` : ''}
            </div>
          </div>`;
        const visEl = node.querySelector('[data-role="vis"]');
        const heroImg = node.querySelector('[data-role="heroImg"]');
        const copyEl = node.querySelector('[data-role="copy"]');
        return {
          node,
          render(t, localT, dur) {
            if (heroImg && heroMeta) applyVideoOrPhoto(heroImg, heroMeta, localT, dur || 5, 'zoomIn');
            const pv = animInStyle((localT - 0.08) / 0.40, 'pop');
            visEl.style.opacity = pv.opacity;
            visEl.style.transform = `${pv.transform} translateY(${(Math.sin(localT * 2.2) * 5).toFixed(1)}px)`;
            const pc = animInStyle((localT - 0.22) / 0.40, 'right');
            copyEl.style.opacity = pc.opacity;
            copyEl.style.transform = pc.transform;
          },
        };
      }

      const pal = {
        olive: { bg: '#f3f0e8', wedge: '#9a8a1c', light: false },
        crimson: { bg: '#161116', wedge: '#b91c1c', light: true },
        navy: { bg: '#0f172a', wedge: '#1d4ed8', light: true },
        amber: { bg: '#f7f3e6', wedge: '#d97706', light: false },
      }[sc.palette || 'olive'] || { bg: '#f3f0e8', wedge: '#9a8a1c', light: false };

      const visual = sc.mascot
        ? window.CaibatArt.mascotSvg(sc.mascot, 360)
        : window.CaibatArt.iconSvg(sc.icon || 'storefront', 270, sc.iconTag || '');
      const lcls = pal.light ? ' light' : '';

      node.innerHTML = `
        <div class="cb-bumper-bg" style="background:${pal.bg}">
          ${sc.bgPhoto ? `<div class="cb-blur-bg" style="background-image:url('${photoUrl(sc.bgPhoto)}');opacity:0.42"></div>` : ''}
          <div class="cb-bumper-wedge" data-role="wedge" style="background:${pal.wedge}"></div>
        </div>
        <div class="cb-bumper">
          <div class="cb-bumper-visual" data-role="vis">${visual}</div>
          <div class="cb-bumper-copy" data-role="copy">
            ${sc.kicker ? `<div class="cb-bumper-kicker">${esc(sc.kicker)}</div>` : ''}
            <div class="cb-bumper-title${lcls}">${esc(sc.title)} ${sc.accent ? `<span>${esc(sc.accent)}</span>` : ''}</div>
            ${sc.subtitle ? `<div class="cb-bumper-sub${lcls}">${esc(sc.subtitle)}</div>` : ''}
          </div>
        </div>`;

      const wedge = node.querySelector('[data-role="wedge"]');
      const vis = node.querySelector('[data-role="vis"]');
      const copy = node.querySelector('[data-role="copy"]');
      return {
        node,
        render(t, localT) {
          wedge.style.transform = `translateX(${((easeOut(localT / 0.45) - 1) * 260).toFixed(1)}px)`;
          const pv = animInStyle((localT - 0.12) / 0.42, 'pop');
          vis.style.opacity = pv.opacity; vis.style.transform = pv.transform;
          const pc = animInStyle((localT - 0.25) / 0.42, 'right');
          copy.style.opacity = pc.opacity; copy.style.transform = pc.transform;
        },
      };
    },

    /** 7. Blurred-Photo Diagram Flow (sharp pills, browserFrame/tornPhoto, thin 2.2px arrows) */
    diagramFlow(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const headerHtml = sc.dateHeader ? `<div class="cb-date-header"><div class="cb-pill" data-role="dateHead">${esc(sc.dateHeader)}</div></div>` : '';
      const items = sc.items || [];
      const arrows = sc.arrows || [];

      const itemsHtml = items.map((it, idx) => {
        const x = it.x ?? 960, y = it.y ?? 540;
        let inner = '';
        if (it.kind === 'pill') {
          inner = `<div class="cb-pill${it.tone ? ' ' + it.tone : ''}${it.size ? ' ' + it.size : ''}">${esc(it.text)}</div>`;
        } else if (it.kind === 'browserPhoto') {
          const w = it.w || 380, h = it.h || 240;
          inner = `<div class="cb-browser" style="width:${w}px;height:${h}px"><div class="cb-browser-bar"><i></i><i></i><i></i><span></span></div><img src="${photoUrl(it.photo)}" alt="">${it.caption ? `<div class="cb-browser-cap">${esc(it.caption)}</div>` : ''}</div>`;
        } else if (it.kind === 'tornPhoto') {
          const w = it.w || 340, h = it.h || 235, rot = it.rotate ?? (idx % 2 === 0 ? -1.8 : 1.8);
          inner = `<div class="cb-torn" style="width:${w}px;height:${h}px;transform:rotate(${rot}deg)"><img class="${it.bw ? 'bw' : ''}" src="${photoUrl(it.photo)}" alt="">${it.caption ? `<div class="cb-torn-cap">${esc(it.caption)}</div>` : ''}</div>`;
        } else if (it.kind === 'icon') {
          const cap = it.label ? `<div class="cb-pill sm" style="margin-top:10px">${esc(it.label)}</div>` : '';
          inner = `<div style="display:flex;flex-direction:column;align-items:center">${window.CaibatArt.iconSvg(it.icon, it.size || 150, it.tag || '')}${cap}</div>`;
        } else if (it.kind === 'mascot') {
          const bub = it.speech ? `<div class="cb-speech left" style="position:relative;margin-bottom:14px;font-size:24px;padding:14px 22px;max-width:420px">${esc(it.speech)}</div>` : '';
          inner = `<div style="display:flex;flex-direction:column;align-items:center">${bub}${window.CaibatArt.mascotSvg(it.pose || 'shrug', it.height || 300, !!it.flip)}</div>`;
        } else if (it.kind === 'symbol') {
          inner = `<div class="cb-symbol${it.red ? ' red' : ''}">${esc(it.text)}</div>`;
        }
        return `<div class="cb-node" data-idx="${idx}" style="left:${x}px;top:${y}px;z-index:${it.z || 10}">${inner}</div>`;
      }).join('');

      const arrowSvg = `<svg viewBox="0 0 1920 1080" style="position:absolute;inset:0;width:1920px;height:1080px;pointer-events:none;z-index:8">
        <defs><marker id="cbArr_${sc.id}" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M1,1 L8,5 L1,9" fill="none" stroke="${sc.arrowColor || '#1e293b'}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
        ${arrows.map((a, idx) => {
          const x1 = a.from[0], y1 = a.from[1], x2 = a.to[0], y2 = a.to[1];
          const len = Math.hypot(x2 - x1, y2 - y1);
          const dash = a.dashed ? `stroke-dasharray="9 7"` : `stroke-dasharray="${len.toFixed(1)}"`;
          return `<line data-arr="${idx}" data-len="${len.toFixed(1)}" data-dashed="${a.dashed ? 1 : 0}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${a.color || sc.arrowColor || '#1e293b'}" stroke-width="${a.width || 2.3}" stroke-linecap="round" ${dash} marker-end="url(#cbArr_${sc.id})" opacity="0"/>`;
        }).join('')}
      </svg>`;

      node.innerHTML = `${makeBackdrop(sc)}${headerHtml}${arrowSvg}${itemsHtml}`;
      const dateHead = node.querySelector('[data-role="dateHead"]');
      const nodeEls = Array.from(node.querySelectorAll('.cb-node'));
      const arrEls = Array.from(node.querySelectorAll('[data-arr]'));

      return {
        node,
        render(t, localT, dur, cues) {
          if (dateHead) {
            const p = easeOut(localT / 0.35);
            dateHead.style.opacity = p; dateHead.style.transform = `translateY(${((1 - p) * -18).toFixed(1)}px)`;
          }
          nodeEls.forEach((el, idx) => {
            const it = items[idx];
            const t0 = it.at ? cues.resolve(it.at, sc._tStart + idx * 0.7) : (sc._tStart + 0.15 + idx * 0.65);
            const tHide = it.hideAt ? cues.resolve(it.hideAt, Infinity) : Infinity;
            if (t >= tHide) { el.style.opacity = (1 - clamp((t - tHide) / 0.25, 0, 1)).toFixed(3); return; }
            const st = animInStyle((t - t0) / 0.36, it.anim || 'pop', 'translate(-50%, -50%)');
            el.style.opacity = st.opacity; el.style.transform = st.transform;
          });
          arrEls.forEach((ln, idx) => {
            const a = arrows[idx];
            const t0 = a.at ? cues.resolve(a.at, sc._tStart + 0.5 + idx * 0.65) : (sc._tStart + 0.5 + idx * 0.65);
            const p = easeOut((t - t0) / (a.dur || 0.40));
            if (p <= 0.01) { ln.setAttribute('opacity', '0'); }
            else {
              ln.setAttribute('opacity', ln.getAttribute('data-dashed') === '1' ? p.toFixed(3) : '1');
              if (ln.getAttribute('data-dashed') === '0') ln.setAttribute('stroke-dashoffset', (parseFloat(ln.getAttribute('data-len')) * (1 - p)).toFixed(1));
            }
          });
        },
      };
    },

    /** 8. Architectural Borderless Street Strip (f_0028.jpg: multi-shop facade + B&W curb + camera pan) */
    streetStrip(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const shops = sc.shops || [];
      let bldgs = '';
      for (let i = 0; i < 18; i++) {
        const h = 260 + ((i * 87) % 260);
        const cols = Math.floor(h / 46);
        let wins = '';
        for (let r = 0; r < cols; r++) {
          wins += `<rect x="${i * 124 + 18}" y="${660 - h + 22 + r * 42}" width="26" height="24" fill="#bae6fd" opacity="0.55"/>`;
          wins += `<rect x="${i * 124 + 62}" y="${660 - h + 22 + r * 42}" width="26" height="24" fill="#bae6fd" opacity="0.55"/>`;
        }
        bldgs += `<rect x="${i * 124}" y="${660 - h}" width="110" height="${h}" fill="#cbd5e1" opacity="0.62"/>${wins}`;
      }
      const shopCards = shops.map((sh, i) => `
        <div data-shop="${i}" style="display:flex;flex-direction:column;align-items:center">
          ${window.CaibatArt.editorialShopSvg(i, sh.name || '', sh.color || '#dc2626', sh.badge || '', 330)}
        </div>`).join('');

      node.innerHTML = `
        <div class="cb-street-sky"></div>
        <svg viewBox="0 0 2200 1080" data-role="sky" style="position:absolute;left:-100px;top:0;width:2200px;height:1080px;pointer-events:none">${bldgs}</svg>
        <div class="cb-street-curb" data-role="curb"></div>
        <div class="cb-street-dash" data-role="dash"></div>
        ${sc.title ? `<div class="cb-date-header"><div class="cb-pill lg">${esc(sc.title)}</div></div>` : ''}
        <div data-role="row" style="position:absolute;left:0;right:0;bottom:256px;display:flex;align-items:flex-end;justify-content:space-evenly;padding:0 110px;z-index:12">${shopCards}</div>
        <div data-role="car1" style="position:absolute;bottom:146px;left:-140px;z-index:20">
          <svg width="170" height="72" viewBox="0 0 170 72"><rect x="12" y="26" width="144" height="30" rx="10" fill="#16a34a"/><path d="M36 26 L56 8 L116 8 L136 26 Z" fill="#86efac"/><circle cx="46" cy="58" r="12" fill="#1f2937"/><circle cx="122" cy="58" r="12" fill="#1f2937"/></svg>
        </div>`;

      const shopEls = Array.from(node.querySelectorAll('[data-shop]'));
      const row = node.querySelector('[data-role="row"]');
      const sky = node.querySelector('[data-role="sky"]');
      const car1 = node.querySelector('[data-role="car1"]');
      const dash = node.querySelector('[data-role="dash"]');
      const curb = node.querySelector('[data-role="curb"]');
      return {
        node,
        render(t, localT, dur) {
          const p = clamp(localT / Math.max(1, dur), 0, 1);
          shopEls.forEach((el, i) => {
            const st = animInStyle((localT - 0.12 - i * 0.22) / 0.36, 'up');
            el.style.opacity = st.opacity; el.style.transform = st.transform;
          });
          row.style.transform = `translateX(${(18 - p * 36).toFixed(1)}px)`;
          sky.style.transform = `translateX(${(10 - p * 24).toFixed(1)}px)`;
          car1.style.transform = `translateX(${(-80 + p * 2180).toFixed(1)}px)`;
          dash.style.backgroundPosition = `${(-(localT * 190) % 170).toFixed(1)}px 0`;
          curb.style.backgroundPosition = `${(-(localT * 18) % 144).toFixed(1)}px 0`;
        },
      };
    },

    /** 9. Glassless Mascot Reaction Intercut (Red-Black curved arc or paper!) */
    mascotIntercut(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const paper = sc.paper === true;
      const bg = paper ? `<div class="cb-paper-bg"></div>` : `<div class="cb-arc-stage"><div class="cb-arc-dark" data-role="arc"></div></div>`;
      const bub = sc.speech ? `<div class="cb-speech left" data-role="speech" style="left:1020px;top:240px;max-width:680px">${esc(sc.speech)}</div>` : '';
      const cap = sc.pill ? `<div class="cb-node" data-role="pill" style="left:960px;top:920px"><div class="cb-pill lg ${sc.pillTone || 'yellow'}">${esc(sc.pill)}</div></div>` : '';
      const mx = sc.speech ? 680 : 960;

      node.innerHTML = `
        ${bg}
        <div class="cb-node" data-role="mascot" style="left:${mx}px;top:560px;z-index:12">
          ${window.CaibatArt.mascotSvg(sc.pose || 'shrug', sc.height || 510, !!sc.flip)}
        </div>
        ${bub}${cap}`;

      const arc = node.querySelector('[data-role="arc"]');
      const mas = node.querySelector('[data-role="mascot"]');
      const sp = node.querySelector('[data-role="speech"]');
      const pil = node.querySelector('[data-role="pill"]');
      return {
        node,
        render(t, localT) {
          if (arc) arc.style.transform = `scale(${(0.92 + easeOut(localT / 0.45) * 0.08).toFixed(4)})`;
          const sm = animInStyle(localT / 0.35, 'pop', 'translate(-50%, -50%)');
          const bob = Math.sin(localT * 4.5) * 2.0;
          mas.style.opacity = sm.opacity;
          mas.style.transform = `${sm.transform} rotate(${bob.toFixed(2)}deg)`;
          if (sp) {
            const ss = animInStyle((localT - 0.22) / 0.32, 'pop');
            sp.style.opacity = ss.opacity; sp.style.transform = ss.transform;
          }
          if (pil) {
            const sp2 = animInStyle((localT - 0.35) / 0.35, 'up', 'translate(-50%, -50%)');
            pil.style.opacity = sp2.opacity; pil.style.transform = sp2.transform;
          }
        },
      };
    },

    /** 10. Org-Chart Executive Arm & Silver Scissors Cut (f_0165.jpg — borderless medallions!) */
    orgCut(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const nodes = [
        [960, 260, 0],
        [720, 445, 1], [960, 445, 1], [1200, 445, 1],
        [570, 650, 2], [765, 650, 2], [960, 650, 2], [1155, 650, 2], [1350, 650, 2],
      ];
      node.innerHTML = `
        <div style="position:absolute;inset:0;background:linear-gradient(150deg,#4d6fa5 0%,#4d6fa5 52%,#3e5d8f 52%,#3e5d8f 100%)"></div>
        ${sc.title ? `<div class="cb-date-header"><div class="cb-pill lg">${esc(sc.title)}</div></div>` : ''}
        <svg viewBox="0 0 1920 1080" style="position:absolute;inset:0;width:1920px;height:1080px">
          <g stroke="#ffffff" stroke-width="3.2" fill="none">
            <path d="M960 305 V365 M720 365 H1200 M720 365 V405 M960 365 V405 M1200 365 V405"/>
            <path data-role="cutLines" d="M720 490 V560 M960 490 V560 M1200 490 V560 M570 560 H1350 M570 560 V610 M765 560 V610 M960 560 V610 M1155 560 V610 M1350 560 V610"/>
          </g>
        </svg>
        ${nodes.map(([x, y, tier], i) => `
          <div class="cb-node" data-tier="${tier}" data-nx="${x}" data-ny="${y}" data-i="${i}" style="left:${x}px;top:${y}px;z-index:12">
            ${window.CaibatArt.employeeMedallionSvg(i, 46)}
          </div>`).join('')}
        <div class="cb-node" data-role="scis" data-noclip="1" style="left:1720px;top:565px;z-index:22">${window.CaibatArt.executiveScissorsArmSvg(660)}</div>
        ${sc.statPill ? `<div class="cb-node" data-role="stat" style="left:960px;top:900px;z-index:25"><div class="cb-pill lg red">${esc(sc.statPill)}</div></div>` : ''}`;

      const scis = node.querySelector('[data-role="scis"]');
      const stat = node.querySelector('[data-role="stat"]');
      const botNodes = Array.from(node.querySelectorAll('[data-tier="2"]'));
      const cutLines = node.querySelector('[data-role="cutLines"]');
      return {
        node,
        render(t, localT, dur, cues) {
          const tCut = sc.cutAt ? cues.resolve(sc.cutAt, sc._tStart + 1.0) : (sc._tStart + 1.0);
          const p = easeOut((t - tCut) / 1.15);
          const sx = 1760 - p * 820;
          scis.style.left = `${sx.toFixed(1)}px`;
          scis.style.opacity = clamp((localT + 0.2) / 0.35, 0, 1);
          cutLines.setAttribute('opacity', (1 - p * 0.72).toFixed(2));
          botNodes.forEach((el, i) => {
            const ny = parseFloat(el.getAttribute('data-ny'));
            const nx = parseFloat(el.getAttribute('data-nx'));
            const tipX = sx - 280;
            const drop = clamp(tipX < nx + 40 ? (nx + 40 - tipX) / 260 : 0, 0, 1);
            el.style.top = `${(ny + drop * 220).toFixed(1)}px`;
            el.style.transform = `translate(-50%, -50%) rotate(${(drop * (i % 2 ? 22 : -22)).toFixed(1)}deg)`;
            el.style.opacity = (1 - drop * 0.76).toFixed(2);
          });
          if (stat) {
            const st = animInStyle((t - tCut - 0.45) / 0.35, 'pop', 'translate(-50%, -50%)');
            stat.style.opacity = st.opacity; stat.style.transform = st.transform;
          }
        },
      };
    },

    /** 11. Animated Pie Split (multi-slice sc.slices OR classic 2-slice percentage split) */
    pieSplit(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      if (Array.isArray(sc.slices) && sc.slices.length >= 2) {
        const slices = sc.slices;
        const tot = Math.max(1, slices.reduce((acc, s) => acc + Math.max(0, Number(s.pct || 0)), 0));
        const toneHex = { gold: '#f59e0b', yellow: '#eab308', red: '#ef4444', white: '#2563eb', slate: '#3b82f6', green: '#16a34a', blue: '#2563eb' };
        const R = 180, C = 2 * Math.PI * (R / 2);
        let acc = 0;
        const segs = slices.map((s, i) => {
          const pct = Math.max(0, Number(s.pct || 0));
          const len = C * (pct / tot);
          const off = -C * (acc / tot);
          const midAng = -Math.PI / 2 + 2 * Math.PI * ((acc + pct / 2) / tot);
          acc += pct;
          return {
            label: s.label || `Mục ${i + 1}`,
            pct,
            color: toneHex[s.tone] || ['#f59e0b', '#ef4444', '#2563eb', '#16a34a'][i % 4],
            len,
            off,
            lx: (230 + Math.cos(midAng) * 124).toFixed(1),
            ly: (230 + Math.sin(midAng) * 124 + 9).toFixed(1),
            at: s.at,
          };
        });
        const overBudget = tot > 100.4;
        node.innerHTML = `
          ${makeBackdrop(sc)}
          ${sc.title ? `<div class="cb-date-header"><div class="cb-pill lg">${esc(sc.title)}</div></div>` : ''}
          <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:76px;padding:120px 100px 110px;z-index:12">
            <svg width="460" height="460" viewBox="0 0 460 460" style="flex-shrink:0">
              <circle cx="230" cy="230" r="${R}" fill="#1e293b" stroke="#ffffff" stroke-width="6"/>
              ${segs.map((sg, i) => `<circle data-psarc="${i}" cx="230" cy="230" r="${R / 2}" fill="none" stroke="${sg.color}" stroke-width="${R}" stroke-dasharray="0 ${C.toFixed(1)}" stroke-dashoffset="${sg.off.toFixed(1)}" transform="rotate(-90 230 230)"/>`).join('')}
              <circle cx="230" cy="230" r="${R}" fill="none" stroke="#ffffff" stroke-width="6"/>
              ${segs.map((sg, i) => sg.pct >= 10 ? `<text data-pstxt="${i}" x="${sg.lx}" y="${sg.ly}" text-anchor="middle" font-family="JBM,monospace" font-weight="900" font-size="25" fill="#ffffff" stroke="#0f172a" stroke-width="4" paint-order="stroke fill" opacity="0">${sg.pct}%</text>` : '').join('')}
              <circle cx="230" cy="230" r="72" fill="#0f172a" stroke="${overBudget ? '#ef4444' : '#ffffff'}" stroke-width="4.5"/>
              <text x="230" y="${overBudget ? '226' : '241'}" text-anchor="middle" font-family="JBM,monospace" font-weight="900" font-size="34" fill="${overBudget ? '#ef4444' : '#ffd400'}">${Math.round(tot)}%</text>
              ${overBudget ? `<text x="230" y="252" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="15" fill="#ffd400">VƯỢT THU</text>` : ''}
            </svg>
            <div style="display:flex;flex-direction:column;gap:18px;max-width:760px;width:100%">
              ${sc.kicker ? `<div style="font-size:21px;font-weight:800;letter-spacing:1.2px;color:#b91c1c">${esc(sc.kicker)}</div>` : ''}
              ${segs.map((sg, i) => `<div data-psleg="${i}" style="display:flex;align-items:center;justify-content:space-between;gap:22px;padding:18px 26px;background:#ffffff;border-radius:10px;box-shadow:0 10px 28px rgba(15,23,42,0.14);border-left:12px solid ${sg.color}">
                <span style="font-size:25px;font-weight:700;color:#111827">${esc(sg.label)}</span>
                <span style="font-family:'JBM',monospace;font-size:32px;font-weight:900;color:${sg.color === '#f59e0b' ? '#b45309' : sg.color}">${sg.pct}%</span>
              </div>`).join('')}
            </div>
          </div>
          ${sc.takeaway ? `<div class="cb-node" data-role="takeaway" style="left:960px;top:982px;z-index:30"><div class="cb-pill lg yellow">${esc(sc.takeaway)}</div></div>` : ''}`;
        const arcEls = Array.from(node.querySelectorAll('[data-psarc]'));
        const txtEls = Array.from(node.querySelectorAll('[data-pstxt]'));
        const legEls = Array.from(node.querySelectorAll('[data-psleg]'));
        const tkEl = node.querySelector('[data-role="takeaway"]');
        const svgEl = node.querySelector('svg');
        const bg = node.querySelector('.cb-blur-bg');
        return {
          node,
          render(t, localT, dur, cues) {
            const stepS = (dur * 0.70) / Math.max(1, segs.length);
            let lastSliceT = sc._tStart + 0.2;
            segs.forEach((sg, i) => {
              const defT = sc._tStart + 0.16 + i * stepS;
              const rawT = sg.at ? cues.resolve(sg.at, defT) : defT;
              const t0 = Math.min(rawT, sc._tEnd - 0.65);
              lastSliceT = Math.max(lastSliceT, t0);
              const dt = t - t0;
              const p = dt <= 0 ? 0 : easeOut(dt / 0.55);
              if (arcEls[i]) arcEls[i].setAttribute('stroke-dasharray', `${(sg.len * p).toFixed(1)} ${C.toFixed(1)}`);
              const txEl = node.querySelector(`[data-pstxt="${i}"]`);
              if (txEl) txEl.setAttribute('opacity', dt <= 0 ? '0' : clamp((p - 0.45) / 0.55, 0, 1).toFixed(2));
              if (legEls[i]) {
                if (dt <= 0) {
                  legEls[i].style.opacity = '0';
                  legEls[i].style.visibility = 'hidden';
                } else {
                  const st = animInStyle(dt / 0.34, 'right');
                  legEls[i].style.visibility = 'visible';
                  legEls[i].style.opacity = st.opacity;
                  legEls[i].style.transform = st.transform;
                }
              }
            });
            if (tkEl) {
              const ttk = sc.takeawayAt ? Math.min(cues.resolve(sc.takeawayAt, lastSliceT + 0.55), sc._tEnd - 0.55) : Math.min(lastSliceT + 0.65, sc._tEnd - 0.55);
              if (t < ttk) {
                tkEl.style.opacity = '0';
                tkEl.style.visibility = 'hidden';
              } else {
                const stT = animInStyle((t - ttk) / 0.36, 'up', 'translate(-50%, -50%)');
                tkEl.style.visibility = 'visible';
                tkEl.style.opacity = stT.opacity;
                tkEl.style.transform = stT.transform;
              }
            }
            if (bg) bg.style.transform = `scale(${(1.08 + clamp(localT / Math.max(1, dur), 0, 1) * 0.10).toFixed(4)})`;
            if (svgEl) svgEl.style.transform = `scale(${(1.0 + 0.022 * Math.sin(localT * 2.2)).toFixed(4)})`;
          },
        };
      }
      const pct = clamp(Number(sc.sharePct ?? 32.5), 1, 99);
      const R = 175, C = 2 * Math.PI * R;
      const a1 = -Math.PI / 2 + Math.PI * (pct / 100);
      const a2 = -Math.PI / 2 + Math.PI * (1 + pct / 100);
      const r1 = pct < 18 ? R * 0.68 : R * 0.56;
      const t1x = (220 + Math.cos(a1) * r1).toFixed(1), t1y = (220 + Math.sin(a1) * r1 + 11).toFixed(1);
      const t2x = (220 + Math.cos(a2) * (R * 0.52)).toFixed(1), t2y = (220 + Math.sin(a2) * (R * 0.52) + 12).toFixed(1);
      node.innerHTML = `
        ${makeBackdrop(sc)}
        ${sc.title ? `<div class="cb-date-header"><div class="cb-pill lg">${esc(sc.title)}</div></div>` : ''}
        <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:70px;z-index:12">
          <div class="cb-pill" data-role="l2">${esc(sc.restLabel || `Phần còn lại: ${(100 - pct).toFixed(0)}%`)}</div>
          <svg width="440" height="440" viewBox="0 0 440 440">
            <circle cx="220" cy="220" r="${R}" fill="#4f46e5" stroke="#ffffff" stroke-width="6"/>
            <circle data-role="arc" cx="220" cy="220" r="${R / 2}" fill="none" stroke="#ffd400" stroke-width="${R}" stroke-dasharray="0 ${C.toFixed(1)}" transform="rotate(-90 220 220)"/>
            <circle cx="220" cy="220" r="${R}" fill="none" stroke="#ffffff" stroke-width="6"/>
            <text x="${t1x}" y="${t1y}" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="${pct < 16 ? 26 : 34}" fill="#141820">${Math.round(pct)}%</text>
            <text x="${t2x}" y="${t2y}" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="36" fill="#ffffff">${Math.round(100 - pct)}%</text>
          </svg>
          <div class="cb-pill yellow" data-role="l1">${esc(sc.shareLabel || `Thị phần: ${pct}%`)}</div>
        </div>`;

      const arc = node.querySelector('[data-role="arc"]');
      const l1 = node.querySelector('[data-role="l1"]');
      const l2 = node.querySelector('[data-role="l2"]');
      const bg = node.querySelector('.cb-blur-bg');
      const svgEl = node.querySelector('svg');
      const halfC = 2 * Math.PI * (R / 2);
      return {
        node,
        render(t, localT, dur) {
          const p = easeOut((localT - 0.25) / 1.4);
          arc.setAttribute('stroke-dasharray', `${(halfC * (pct / 100) * p).toFixed(1)} ${halfC.toFixed(1)}`);
          const s1 = animInStyle((localT - 0.2) / 0.35, 'right');
          l1.style.opacity = s1.opacity; l1.style.transform = s1.transform;
          const s2 = animInStyle((localT - 0.45) / 0.35, 'left');
          l2.style.opacity = s2.opacity; l2.style.transform = s2.transform;
          if (bg) bg.style.transform = `scale(${(1.08 + clamp(localT / Math.max(1, dur), 0, 1) * 0.12).toFixed(4)})`;
          if (svgEl) svgEl.style.transform = `scale(${(1.0 + 0.025 * Math.sin(localT * 2.2)).toFixed(4)})`;
        },
      };
    },

    /** 12. Real Stitched Dark Map + Lat/Lon OR Percentage Yellow Teardrop Pins + Pulsing Radar (f_0189.jpg) */
    pinMap(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const center = sc.mapCenter || { lat: 16.3, lon: 106.8, zoom: 6, tilePx: 256 };
      const rawPins = sc.pins || [
        { lat: 21.0285, lon: 105.8542, label: 'Hà Nội', radar: true },
        { lat: 16.0544, lon: 108.2022, label: 'Đà Nẵng' },
        { lat: 10.7769, lon: 106.7009, label: 'TP.HCM', radar: true },
        { lat: 10.0452, lon: 105.7469, label: 'Cần Thơ' },
      ];
      const tonePinColor = { red: '#ef4444', green: '#22c55e', gold: '#ffd400', yellow: '#ffd400', blue: '#3b82f6' };
      const pins = rawPins.map(pt => {
        let px = 960, py = 540;
        if (pt.lat !== undefined && pt.lon !== undefined) {
          [px, py] = projectLonLat(Number(pt.lon), Number(pt.lat), center);
        } else if (pt.x !== undefined && pt.y !== undefined) {
          const rx = Number(pt.x), ry = Number(pt.y);
          px = rx <= 100 && ry <= 100 ? (rx / 100) * 1920 : rx;
          py = rx <= 100 && ry <= 100 ? (ry / 100) * 1080 : ry;
        }
        px = clamp(Math.round(px), 240, 1680);
        py = clamp(Math.round(py), 195, 875);
        if ((sc.insetPhoto || sc.insetVideo) && px < 570 && py > 660) px = 600;
        return Object.assign({}, pt, {
          x: px,
          y: py,
          _color: pt.color || tonePinColor[pt.tone] || '#ffd400',
          _radar: pt.radar !== false,
        });
      });
      pins.forEach((pt, idx) => {
        const crowded = pins.some((other, j) => idx !== j && Math.abs(pt.x - other.x) < 230 && Math.abs(pt.y - other.y) < 72 && pt.y <= other.y);
        pt._labelAbove = pt.labelAbove === true || crowded;
      });

      const mapImgHtml = sc.mapPhoto
        ? `<img data-role="mapbg" src="${photoUrl(sc.mapPhoto)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform-origin:center center" alt="">`
        : `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 80% 80% at 50% 50%, #243447 0%, #16212e 70%, #0e1620 100%)"></div>`;

      const insetMeta = resolveClipMeta(sc.insetVideo, sc.clipStart, sc.clipEnd);
      const insetHtml = (sc.insetPhoto || sc.insetVideo)
        ? `<div class="cb-map-inset" data-role="inset"><img data-role="insetImg" src="${mediaInitSrc(sc.insetPhoto, sc.insetVideo, sc.clipStart, sc.clipEnd)}" alt="">${sc.insetCaption ? `<div class="cb-map-inset-cap">${esc(sc.insetCaption)}</div>` : ''}</div>`
        : '';
      const headTitle = sc.title || sc.kicker || '';

      node.innerHTML = `
        ${mapImgHtml}
        <div style="position:absolute;inset:0;background:radial-gradient(ellipse 85% 80% at 50% 50%, rgba(10,15,28,0.14) 0%, rgba(8,12,22,0.52) 100%);pointer-events:none;z-index:3"></div>
        <svg viewBox="0 0 1920 1080" style="position:absolute;inset:0;width:1920px;height:1080px;z-index:12">
          ${!sc.mapPhoto ? `<path d="M620 170 Q760 190 830 290 Q910 390 1080 500 Q1200 600 1120 740 Q1010 860 880 920 Q820 840 930 740 Q1010 620 920 500 Q770 400 660 320 Q560 250 620 170 Z" fill="#2d4438" stroke="#64748b" stroke-width="2.5"/>` : ''}
          ${pins.map((pt, i) => {
            const labLen = Math.max((pt.label || '').length * 12.2, (pt.sub || '').length * 9.8);
            const boxW = Math.round(clamp(labLen + 36, 210, 410));
            const boxH = pt.sub ? 58 : 36;
            const rectY = pt._labelAbove ? (-56 - boxH) : 12;
            const l1Y = rectY + 24;
            const l2Y = rectY + 46;
            return `
            <g data-pin="${i}" transform="translate(${pt.x},${pt.y})" opacity="0">
              ${pt._radar ? `<circle data-rad="${i}" cy="-20" r="36" fill="rgba(255,212,0,0.18)" stroke="${pt._color}" stroke-width="2.6"/>` : ''}
              <path d="M0 0 C-15 -19 -22 -32 -22 -45 A22 22 0 1 1 22 -45 C22 -32 15 -19 0 0 Z" fill="${pt._color}" stroke="#0f172a" stroke-width="2.8"/>
              <circle cy="-45" r="8" fill="#0f172a"/>
              ${pt.label ? `<rect x="${-Math.round(boxW / 2)}" y="${rectY}" width="${boxW}" height="${boxH}" rx="6" fill="#0f172a" stroke="${pt._color}" stroke-width="2.4" opacity="0.95"/>
                <text x="0" y="${l1Y}" text-anchor="middle" font-family="BVP,sans-serif" font-weight="800" font-size="18.5" fill="#ffd400">${esc(pt.label)}</text>
                ${pt.sub ? `<text x="0" y="${l2Y}" text-anchor="middle" font-family="BVP,sans-serif" font-weight="600" font-size="15.5" fill="#f1f5f9">${esc(pt.sub)}</text>` : ''}` : ''}
            </g>`;
          }).join('')}
        </svg>
        ${insetHtml}
        ${headTitle ? `<div class="cb-date-header"><div class="cb-pill lg yellow">${esc(headTitle)}</div></div>` : ''}`;

      const mapBg = node.querySelector('[data-role="mapbg"]');
      const insetEl = node.querySelector('[data-role="inset"]');
      const insetImg = node.querySelector('[data-role="insetImg"]');
      const pinEls = Array.from(node.querySelectorAll('[data-pin]'));
      const radEls = Array.from(node.querySelectorAll('[data-rad]'));
      return {
        node,
        render(t, localT, dur, cues) {
          if (mapBg) mapBg.style.transform = `scale(${(1.0 + clamp(localT / Math.max(1, dur), 0, 1) * 0.06).toFixed(4)})`;
          if (insetEl) {
            const tIns = sc.insetAt ? Math.min(cues.resolve(sc.insetAt, sc._tStart + 0.35), sc._tEnd - 0.55) : (sc._tStart + 0.35);
            if (t < tIns) {
              insetEl.style.opacity = '0';
              insetEl.style.visibility = 'hidden';
            } else {
              const si = animInStyle((t - tIns) / 0.38, 'up');
              insetEl.style.visibility = 'visible';
              insetEl.style.opacity = si.opacity;
              insetEl.style.transform = `${si.transform} rotate(-1.5deg)`;
            }
            if (insetImg && insetMeta) applyVideoOrPhoto(insetImg, insetMeta, localT, dur, 'zoomIn');
          }
          pinEls.forEach((g, i) => {
            const pt = pins[i];
            const defT = sc._tStart + 0.14 + i * ((dur * 0.68) / Math.max(1, pins.length));
            const rawT = pt.at ? cues.resolve(pt.at, defT) : defT;
            const t0 = Math.min(rawT, sc._tEnd - 0.55);
            const dt = t - t0;
            if (dt <= 0) {
              g.setAttribute('opacity', '0');
              g.style.display = 'none';
            } else {
              g.style.display = 'inline';
              const k = clamp(dt / 0.28, 0, 1);
              const scP = 0.72 + 0.28 * easeBack(k);
              g.setAttribute('opacity', Math.min(1, k * 2.2).toFixed(2));
              g.setAttribute('transform', `translate(${pt.x},${pt.y}) scale(${scP.toFixed(3)})`);
            }
          });
          radEls.forEach((c, i) => {
            const r = 28 + ((localT * 52 + i * 26) % 78);
            c.setAttribute('r', r.toFixed(1));
            c.setAttribute('opacity', ((1 - (r - 28) / 78) * 0.85).toFixed(2));
          });
        },
      };
    },

    /** 13. v3.0 3D Isometric Smartphone Showcase over shallow-DOF $ Ledger (f_0076.jpg) */
    phoneShowcase(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const photos = sc.photos && sc.photos.length ? sc.photos : [sc.photo];
      node.innerHTML = `
        <div class="cb-paper-bg"></div>${dollarDriftHtml(sc)}
        <div class="cb-phone-wrap">
          <div class="cb-phone-3d" data-role="phone">
            <div class="cb-phone-screen">
              <div class="cb-phone-island"></div>
              <img data-role="scr" src="${photoUrl(photos[0])}" alt="">
            </div>
          </div>
          ${sc.caption ? `<div class="cb-pill lg" data-role="cap" style="margin-top:46px">${esc(sc.caption)}</div>` : ''}
        </div>`;

      const phone = node.querySelector('[data-role="phone"]');
      const scr = node.querySelector('[data-role="scr"]');
      const cap = node.querySelector('[data-role="cap"]');
      const drift = node.querySelector('[data-role="drift"]');
      let lastIdx = 0;

      return {
        node,
        render(t, localT, dur) {
          if (drift) drift.style.transform = `rotate(22deg) translate(${(-(localT * 24) % 420).toFixed(1)}px, 0px)`;
          const pIn = easeOut(localT / 0.45);
          const p = clamp(localT / Math.max(1, dur), 0, 1);
          phone.style.opacity = pIn;
          phone.style.transform = `rotateX(${(22 - p * 4).toFixed(2)}deg) rotateZ(${(-27 + p * 5).toFixed(2)}deg) scale(${(0.95 + p * 0.08).toFixed(4)})`;
          if (photos.length > 1) {
            const idx = clamp(Math.floor(p * photos.length), 0, photos.length - 1);
            if (idx !== lastIdx) {
              lastIdx = idx;
              scr.src = photoUrl(photos[idx]);
            }
          }
          if (cap) {
            const cs = animInStyle((localT - 0.25) / 0.35, 'up');
            cap.style.opacity = cs.opacity; cap.style.transform = cs.transform;
          }
        },
      };
    },

    /** 14. 3D Rotating Ceramic Mug Mockup */
    mugSpin(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      node.innerHTML = `
        <div class="cb-mug-stage">
          ${sc.title ? `<div class="cb-date-header"><div class="cb-pill lg">${esc(sc.title)}</div></div>` : ''}
          <div class="cb-mug-wrap" data-role="wrap">
            <div class="cb-mug-shadow"></div>
            <div class="cb-mug-handle"></div>
            <div class="cb-mug-body">
              <div class="cb-mug-print" data-role="print" style="background-image:url('${photoUrl(sc.photo)}')"></div>
              <div class="cb-mug-gloss"></div>
            </div>
          </div>
          ${sc.caption ? `<div class="cb-pill lg ${sc.tone || 'yellow'}" data-role="cap" style="margin-top:24px">${esc(sc.caption)}</div>` : ''}
        </div>`;

      const wrap = node.querySelector('[data-role="wrap"]');
      const pr = node.querySelector('[data-role="print"]');
      const cap = node.querySelector('[data-role="cap"]');
      return {
        node,
        render(t, localT) {
          const st = animInStyle(localT / 0.45, 'pop');
          wrap.style.opacity = st.opacity; wrap.style.transform = st.transform;
          pr.style.transform = `translateX(${(-((localT * 110) % 520)).toFixed(1)}px)`;
          if (cap) {
            const cs = animInStyle((localT - 0.25) / 0.35, 'up');
            cap.style.opacity = cs.opacity; cap.style.transform = cs.transform;
          }
        },
      };
    },

    /** 15. MacBook Studio Showcase (v6.6 Sunlit Architectural Desk + 3D Turn-In + Moving Video Support) */
    laptopShowcase(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const lMeta = resolveClipMeta(sc.video, sc.clipStart, sc.clipEnd);
      const isDark = sc.theme === 'dark';
      node.innerHTML = `
        <div class="cb-laptop-stage${isDark ? ' dark' : ''}">
          ${isDark ? '' : '<div class="cb-laptop-sunbeam"></div>'}
          <div class="cb-laptop-desk"></div>
          <div class="cb-laptop-shadow" data-role="shd"></div>
          <div class="cb-laptop" data-role="laptop">
            <div class="cb-laptop-lid">
              <div class="cb-laptop-cam"></div>
              <img data-role="limg" src="${mediaInitSrc(sc.photo, sc.video, sc.clipStart, sc.clipEnd)}" alt="">
              ${sourceTagHtml(sc.sourceTag)}
            </div>
            <div class="cb-laptop-base"></div>
          </div>
          ${sc.caption ? `<div class="cb-laptop-cap"><div class="cb-pill" data-role="cap">${esc(sc.caption)}</div></div>` : ''}
        </div>`;
      const lap = node.querySelector('[data-role="laptop"]');
      const shd = node.querySelector('[data-role="shd"]');
      const limg = node.querySelector('[data-role="limg"]');
      const cap = node.querySelector('[data-role="cap"]');
      return {
        node,
        render(t, localT, dur) {
          const pIn = easeOut(localT / 0.62);
          const prog = clamp(localT / Math.max(1, dur), 0, 1);
          const rotY = (1 - pIn) * -22 + prog * 3.2;
          const scL = 0.94 + 0.06 * pIn + prog * 0.04;
          lap.style.opacity = Math.min(1, pIn * 1.4);
          lap.style.transform = `translateY(${((1 - pIn) * 36).toFixed(1)}px) rotateY(${rotY.toFixed(2)}deg) scale(${scL.toFixed(4)})`;
          if (shd) shd.style.transform = `scale(${scL.toFixed(4)})`;
          if (limg) applyVideoOrPhoto(limg, lMeta, localT, Math.max(1, dur), 'zoomIn', sc.photo, sc.focal);
          if (cap) { const pc = easeOut((localT - 0.35) / 0.35); cap.style.opacity = pc; cap.style.transform = `translateY(${((1 - pc) * 18).toFixed(1)}px)`; }
        },
      };
    },

    /** 16. Split VS Battle */
    vsSplit(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const mkList = (arr, side) => (arr || []).map((txt, i) => `<div class="cb-pill" data-side="${side}" data-idx="${i}">${esc(txt)}</div>`).join('');
      node.innerHTML = `
        ${makeBackdrop(Object.assign({ bgWash: 'dark' }, sc))}
        ${sc.dateHeader ? `<div class="cb-date-header"><div class="cb-pill lg">${esc(sc.dateHeader)}</div></div>` : ''}
        <div class="cb-vs-divider" data-role="div"></div>
        <div class="cb-vs-col left">
          ${sc.leftTitle ? `<div class="cb-vs-heading">${esc(sc.leftTitle)}</div>` : ''}
          ${mkList(sc.leftItems, 'L')}
          ${sc.leftIcon ? `<div style="margin-top:12px">${window.CaibatArt.iconSvg(sc.leftIcon, 140)}</div>` : ''}
        </div>
        <div class="cb-vs-col right">
          ${sc.rightTitle ? `<div class="cb-vs-heading">${esc(sc.rightTitle)}</div>` : ''}
          ${mkList(sc.rightItems, 'R')}
          ${sc.rightIcon ? `<div style="margin-top:12px">${window.CaibatArt.iconSvg(sc.rightIcon, 140)}</div>` : ''}
        </div>`;

      const div = node.querySelector('[data-role="div"]');
      const pillsL = Array.from(node.querySelectorAll('[data-side="L"]'));
      const pillsR = Array.from(node.querySelectorAll('[data-side="R"]'));
      return {
        node,
        render(t, localT, dur, cues) {
          div.style.transform = `scaleY(${easeOut(localT / 0.45).toFixed(4)})`;
          const tR = sc.rightAt ? cues.resolve(sc.rightAt, sc._tStart + dur * 0.42) : (sc._tStart + dur * 0.42);
          pillsL.forEach((el, i) => { const st = animInStyle((localT - 0.22 - i * 0.3) / 0.35, 'left'); el.style.opacity = st.opacity; el.style.transform = st.transform; });
          pillsR.forEach((el, i) => { const st = animInStyle((t - tR - i * 0.3) / 0.35, 'right'); el.style.opacity = st.opacity; el.style.transform = st.transform; });
        },
      };
    },

    /** 17. Dark Bokeh Data Chart: 3D Faceted Bars + White Dashed Trendline (f_0009.jpg) OR StatFlow */
    darkChart(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      if (sc.mode === 'statFlow') {
        const steps = sc.steps || [];
        node.innerHTML = `<div class="cb-dark-stage">${darkBokehSvg()}${darkGridSvg()}<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:48px;z-index:10">
          ${sc.icon ? `<div>${window.CaibatArt.iconSvg(sc.icon, 200)}</div>` : ''}
          ${steps.map((s, i) => `<div data-sf="${i}" style="display:flex;align-items:center;gap:36px"><div style="width:96px;border-top:3px dashed #ffd400"></div><div class="cb-pill lg ${s.tone || ''}">${esc(s.text)}</div></div>`).join('')}
        </div></div>`;
        const sfs = Array.from(node.querySelectorAll('[data-sf]'));
        return { node, render(t, localT, dur, cues) { sfs.forEach((el, i) => { const cfg = steps[i]; const t0 = cfg.at ? cues.resolve(cfg.at, sc._tStart + 0.5 + i * 0.9) : (sc._tStart + 0.5 + i * 0.9); const st = animInStyle((t - t0) / 0.4, 'pop'); el.style.opacity = st.opacity; el.style.transform = st.transform; }); } };
      }

      const bars = sc.bars || [];
      const signedVal = b => Number(b.value ?? b.val ?? 0);
      const vals = bars.map(signedVal);
      const hasNeg = vals.some(v => v < 0);
      const footTxt = sc.footnote || sc.source || '';

      if (hasNeg) {
        const PLOT_H = 420;
        const maxPos = Math.max(0, ...vals);
        const minNeg = Math.min(0, ...vals);
        const topRange = Math.max(maxPos * 1.32, Math.abs(minNeg) * 0.24, 1);
        const botRange = Math.max(Math.abs(minNeg) * 1.28, maxPos * 0.20, 1);
        const totRange = topRange + botRange;
        const zeroY = Math.round(PLOT_H * (topRange / totRange));

        const geom = bars.map((b, i) => {
          const v = vals[i];
          const hPx = Math.max(8, Math.round((Math.abs(v) / totRange) * PLOT_H));
          const xSvg = Math.round(1000 * ((i + 0.5) / Math.max(1, bars.length)));
          const yTip = v >= 0 ? (zeroY - hPx) : (zeroY + hPx);
          return { b, v, hPx, xSvg, yTip, isNeg: v < 0 };
        });
        const polyStr = geom.map(g => `${g.xSvg},${g.yTip}`).join(' ');

        node.innerHTML = `<div class="cb-dark-stage">${darkBokehSvg()}${darkGridSvg()}<div class="cb-barchart-box" style="height:710px">
          <div class="cb-bc-head">
            <div>
              <div class="cb-bc-kicker">${esc(sc.kicker || 'BIỂU ĐỒ TÀI CHÍNH')}</div>
              ${sc.title && sc.headlineValue ? `<div style="margin-top:6px;font-size:24px;font-weight:800;color:#f8fafc">${esc(sc.title)}</div>` : ''}
            </div>
            <div class="cb-bc-val">${esc(sc.headlineValue || sc.title || '')}</div>
          </div>
          <div style="position:relative;height:${PLOT_H + 74}px;margin-top:8px;border-bottom:2px solid rgba(255,255,255,0.20)">
            <div style="position:absolute;left:56px;right:56px;top:${16 + zeroY}px;height:2px;background:rgba(255,255,255,0.58);z-index:4">
              <span style="position:absolute;left:-46px;top:-13px;font-family:'JBM',monospace;font-size:19px;font-weight:800;color:#e2e8f0">0</span>
            </div>
            <svg viewBox="0 0 1000 ${PLOT_H}" preserveAspectRatio="none" style="position:absolute;left:56px;right:56px;top:16px;width:calc(100% - 112px);height:${PLOT_H}px;overflow:visible;z-index:6;pointer-events:none">
              <polyline data-role="trend" points="${polyStr}" fill="none" stroke="#ffd400" stroke-width="3.8" stroke-dasharray="11 8" opacity="0"/>
              ${geom.map((g, i) => `<circle data-tdot="${i}" cx="${g.xSvg}" cy="${g.yTip}" r="8.5" fill="#ffffff" stroke="${g.isNeg ? '#ef4444' : '#22c55e'}" stroke-width="3.8" opacity="0"/>`).join('')}
            </svg>
            ${geom.map((g, i) => {
              const leftPct = (((i + 0.5) / Math.max(1, geom.length)) * 100).toFixed(2);
              const toneCls = g.b.tone ? ' ' + g.b.tone : (g.isNeg ? ' red' : ' green');
              const barTop = g.isNeg ? (16 + zeroY) : (16 + zeroY - g.hPx);
              const origin = g.isNeg ? 'top center' : 'bottom center';
              const radius = g.isNeg ? '0 0 6px 6px' : '6px 6px 0 0';
              const valTop = g.isNeg ? (16 + zeroY + g.hPx + 10) : (16 + zeroY - g.hPx - 36);
              const valCol = g.isNeg ? '#fca5a5' : '#86efac';
              return `<div style="position:absolute;left:calc(56px + (100% - 112px) * ${((i + 0.5) / Math.max(1, geom.length)).toFixed(4)});top:0;bottom:0;width:160px;transform:translateX(-50%);z-index:5">
                <div data-bval="${i}" style="position:absolute;left:50%;top:${valTop}px;transform:translateX(-50%);font-family:'JBM',monospace;font-size:23px;font-weight:800;color:${valCol};white-space:nowrap;opacity:0">${esc(g.b.display || g.v)}</div>
                <div class="cb-bc-bar${toneCls}" data-bar="${i}" style="position:absolute;left:50%;margin-left:-44px;width:88px;top:${barTop}px;height:${g.hPx}px;transform-origin:${origin};border-radius:${radius};transform:scaleY(0)"></div>
                <div data-blab="${i}" style="position:absolute;left:50%;bottom:12px;transform:translateX(-50%);font-size:22px;font-weight:700;color:#e2e8f0;white-space:nowrap;opacity:0">${esc(g.b.label)}</div>
              </div>`;
            }).join('')}
          </div>
          ${footTxt ? `<div style="margin-top:22px;text-align:right;font-family:'LoraI',serif;font-style:italic;font-size:21px;color:#9ca3af">${esc(footTxt)}</div>` : ''}
        </div></div>`;
      } else {
        const barVal = b => Math.max(0.01, Number(b.value ?? b.val ?? 1));
        const maxVal = Math.max(1, ...bars.map(barVal));
        const pts = bars.map((b, i) => {
          const x = 1000 * ((i + 0.5) / Math.max(1, bars.length));
          const hPct = (barVal(b) / maxVal) * 0.86;
          const y = 460 * (1 - hPct);
          return [Math.round(x), Math.round(y)];
        });
        const polyStr = pts.map(p => `${p[0]},${p[1]}`).join(' ');

        node.innerHTML = `<div class="cb-dark-stage">${darkBokehSvg()}${darkGridSvg()}<div class="cb-barchart-box">
          <div class="cb-bc-head"><div class="cb-bc-kicker">${esc(sc.kicker || 'BIỂU ĐỒ TÀI CHÍNH')}</div><div class="cb-bc-val">${esc(sc.headlineValue || sc.title || '')}</div></div>
          <div class="cb-bc-plot">
            <svg viewBox="0 0 1000 460" preserveAspectRatio="none" style="position:absolute;left:56px;right:56px;top:20px;bottom:56px;width:calc(100% - 112px);height:calc(100% - 76px);overflow:visible;z-index:5;pointer-events:none">
              <polyline data-role="trend" points="${polyStr}" fill="none" stroke="#ffffff" stroke-width="3.5" stroke-dasharray="10 8" opacity="0"/>
              ${pts.map((pt, i) => `<circle data-tdot="${i}" cx="${pt[0]}" cy="${pt[1]}" r="8" fill="#ffffff" stroke="#f97316" stroke-width="3.5" opacity="0"/>`).join('')}
            </svg>
            ${bars.map((b, i) => `<div class="cb-bc-barwrap"><div class="cb-bc-bval" data-bval="${i}" style="opacity:0">${esc(b.display || b.value || b.val)}</div><div class="cb-bc-bar${b.tone ? ' ' + b.tone : ''}" data-bar="${i}" style="height:${Math.round((barVal(b) / maxVal) * 86)}%"></div><div class="cb-bc-blab" data-blab="${i}" style="opacity:0">${esc(b.label)}</div></div>`).join('')}
          </div>
          ${footTxt ? `<div style="margin-top:62px;text-align:right;font-family:'LoraI',serif;font-style:italic;font-size:22px;color:#9ca3af">${esc(footTxt)}</div>` : ''}
        </div></div>`;
      }

      const barEls = Array.from(node.querySelectorAll('[data-bar]'));
      const valEls = Array.from(node.querySelectorAll('[data-bval]'));
      const labEls = Array.from(node.querySelectorAll('[data-blab]'));
      const trendEl = node.querySelector('[data-role="trend"]');
      const tDots = Array.from(node.querySelectorAll('[data-tdot]'));
      const gridEl = node.querySelector('.cb-dark-grid-svg');
      const boxEl = node.querySelector('.cb-barchart-box');
      return {
        node,
        render(t, localT, dur, cues) {
          const step = (dur * 0.72) / Math.max(1, bars.length);
          let lastBarT = sc._tStart + 0.4;
          barEls.forEach((b, i) => {
            const defStart = sc._tStart + 0.18 + i * step;
            const rawStart = bars[i].at ? cues.resolve(bars[i].at, defStart) : defStart;
            const tStartBar = Math.min(rawStart, sc._tEnd - 0.72);
            lastBarT = Math.max(lastBarT, tStartBar);
            const dt = t - tStartBar;
            if (dt <= 0) {
              b.style.transform = 'scaleY(0)';
              if (valEls[i]) { valEls[i].style.opacity = '0'; valEls[i].style.visibility = 'hidden'; }
              if (labEls[i]) { labEls[i].style.opacity = '0'; labEls[i].style.visibility = 'hidden'; }
              if (tDots[i]) tDots[i].setAttribute('opacity', '0');
            } else {
              const p = easeOut(dt / 0.62);
              const pulse = p > 0.02 ? (1.0 + 0.02 * Math.sin(localT * 3.2 + i * 1.1)) : 0;
              b.style.transform = `scaleY(${(p * pulse).toFixed(4)})`;
              if (labEls[i]) { labEls[i].style.visibility = 'visible'; labEls[i].style.opacity = clamp(dt / 0.26, 0, 1).toFixed(2); }
              if (valEls[i]) { valEls[i].style.visibility = 'visible'; valEls[i].style.opacity = clamp((dt - 0.18) / 0.28, 0, 1).toFixed(2); }
              if (tDots[i]) tDots[i].setAttribute('opacity', clamp((dt - 0.24) / 0.26, 0, 1).toFixed(2));
            }
          });
          if (trendEl) trendEl.setAttribute('opacity', clamp((t - lastBarT - 0.15) / 0.55, 0, 0.94).toFixed(2));
          if (gridEl) {
            const gSc = 1.0 + (localT / Math.max(1, dur)) * 0.10;
            gridEl.style.transform = `scale(${gSc.toFixed(4)}) translateX(${(Math.sin(localT * 0.7) * 28).toFixed(1)}px)`;
          }
          if (boxEl) boxEl.style.transform = `translate(-50%, -50%) scale(${(1.0 + (localT / Math.max(1, dur)) * 0.032).toFixed(4)})`;
        },
      };
    },

    /** 18. Price / Scam Table */
    priceTable(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const cols = sc.headers || sc.columns || [], rows = sc.rows || [];
      const tblCls = sc.style === 'scam' ? 'cb-tbl scam' : 'cb-tbl';
      const bg = sc.bgPhoto ? makeBackdrop(sc) : `<div class="cb-paper-bg"></div>${dollarDriftHtml(sc)}`;
      const isTextStamp = typeof sc.stampX === 'string' && sc.stampX.trim().length > 0;
      const stampHtml = isTextStamp
        ? `<div class="cb-node" data-role="redX" style="left:960px;top:912px;z-index:25"><div class="cb-tbl-stamp">${esc(sc.stampX)}</div></div>`
        : (sc.stampX ? `<div class="cb-node" data-role="redX" style="left:960px;top:540px;z-index:25"><svg width="340" height="340" viewBox="0 0 200 200"><path d="M35 35 L165 165 M165 35 L35 165" stroke="#dc2626" stroke-width="32" stroke-linecap="round"/></svg></div>` : '');
      node.innerHTML = `${bg}<div class="cb-table-wrap">
        ${sc.kicker ? `<div class="cb-pill sm yellow">${esc(sc.kicker)}</div>` : ''}
        ${sc.title ? `<div class="cb-pill lg ${sc.style === 'scam' ? 'yellow' : 'dark'}">${esc(sc.title)}</div>` : ''}
        <table class="${tblCls}">
          ${cols.length ? `<thead><tr>${cols.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead>` : ''}
          <tbody>${rows.map((r, ri) => {
            const rCls = [r.highlight ? 'hl-row' : '', r.tone ? 'tone-' + r.tone : ''].filter(Boolean).join(' ');
            return `<tr data-row="${ri}" class="${rCls}">${(r.cells || []).map(cell => `<td>${esc(cell).replace(/\[\[strike\]\]([\s\S]*?)\[\[\/\]\]/g, '<span class="cb-strike">$1</span>')}</td>`).join('')}</tr>`;
          }).join('')}</tbody>
        </table>
        ${sc.source ? `<div class="cb-pill sm">${esc(sc.source)}</div>` : ''}
      </div>
      ${stampHtml}`;

      const trs = Array.from(node.querySelectorAll('tbody tr'));
      const wrapEl = node.querySelector('.cb-table-wrap');
      const bgBlur = node.querySelector('.cb-blur-bg');
      const drift = node.querySelector('[data-role="drift"]');
      const redX = node.querySelector('[data-role="redX"]');
      return {
        node,
        render(t, localT, dur, cues) {
          const pDur = clamp(localT / Math.max(1, dur), 0, 1);
          if (drift) {
            if (drift.classList.contains('cb-ledger-grid')) {
              drift.style.transform = `translate(${(-(localT * 16) % 72).toFixed(1)}px, ${(-(localT * 9) % 72).toFixed(1)}px)`;
            } else {
              drift.style.transform = `rotate(22deg) translate(${(-(localT * 24) % 420).toFixed(1)}px, 0px)`;
            }
          }
          if (bgBlur) bgBlur.style.transform = `scale(${(1.08 + pDur * 0.08).toFixed(4)})`;
          if (wrapEl) wrapEl.style.transform = `scale(${(0.985 + pDur * 0.038).toFixed(4)})`;
          const rowStep = (dur * 0.72) / Math.max(1, rows.length);
          let lastRowT = sc._tStart + 0.3;
          trs.forEach((tr, i) => {
            const defT = sc._tStart + 0.16 + i * rowStep;
            const rawT = rows[i] && rows[i].at ? cues.resolve(rows[i].at, defT) : defT;
            const t0 = Math.min(rawT, sc._tEnd - 0.55);
            lastRowT = Math.max(lastRowT, t0);
            const dt = t - t0;
            if (dt <= 0) {
              tr.style.opacity = '0';
              tr.style.visibility = 'hidden';
            } else {
              const p = easeOut(dt / 0.34);
              tr.style.visibility = 'visible';
              tr.style.opacity = p;
              tr.style.transform = `translateY(${((1 - p) * 18).toFixed(1)}px)`;
            }
          });
          if (redX) {
            const rawTx = sc.stampAt ? cues.resolve(sc.stampAt, lastRowT + 0.45) : (lastRowT + 0.45);
            const tx = Math.min(rawTx, sc._tEnd - 0.55);
            if (t < tx) {
              redX.style.opacity = '0';
              redX.style.visibility = 'hidden';
            } else {
              const rot = isTextStamp ? ' rotate(-2.2deg)' : '';
              const sx = animInStyle((t - tx) / 0.32, 'pop', `translate(-50%, -50%)${rot}`);
              redX.style.visibility = 'visible';
              redX.style.opacity = sx.opacity;
              redX.style.transform = sx.transform;
            }
          }
        },
      };
    },

    /** 19. Torn-Edge Photo / Video Comparison */
    photoCompare(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const lMeta = resolveClipMeta(sc.leftVideo, sc.clipStart, sc.clipEnd);
      const rMeta = resolveClipMeta(sc.rightVideo, sc.clipStart, sc.clipEnd);
      node.innerHTML = `${makeBackdrop(sc)}
        ${sc.title ? `<div class="cb-date-header"><div class="cb-pill lg">${esc(sc.title)}</div></div>` : ''}
        <div class="cb-node" data-role="left" style="left:500px;top:560px">
          <div class="cb-torn" style="width:520px;height:360px;transform:rotate(-2.2deg)"><img class="${sc.leftBw ? 'bw' : ''}" data-role="limg" src="${mediaInitSrc(sc.leftPhoto, sc.leftVideo, sc.clipStart, sc.clipEnd)}" alt="">${sc.leftCaption ? `<div class="cb-torn-cap">${esc(sc.leftCaption)}</div>` : ''}</div>
          ${sc.leftPill ? `<div class="cb-pill ${sc.leftTone || ''}" style="margin-top:22px">${esc(sc.leftPill)}</div>` : ''}
        </div>
        <div class="cb-node" data-role="op" style="left:960px;top:540px"><div class="cb-symbol${sc.opRed ? ' red' : ''}">${esc(sc.operator || '→')}</div></div>
        <div class="cb-node" data-role="right" style="left:1420px;top:560px">
          <div class="cb-torn" style="width:520px;height:360px;transform:rotate(2.2deg)"><img class="${sc.rightBw ? 'bw' : ''}" data-role="rimg" src="${mediaInitSrc(sc.rightPhoto, sc.rightVideo, sc.clipStart, sc.clipEnd)}" alt="">${sc.rightCaption ? `<div class="cb-torn-cap">${esc(sc.rightCaption)}</div>` : ''}</div>
          ${sc.rightPill ? `<div class="cb-pill ${sc.rightTone || ''}" style="margin-top:22px">${esc(sc.rightPill)}</div>` : ''}
        </div>`;
      const lEl = node.querySelector('[data-role="left"]'), opEl = node.querySelector('[data-role="op"]'), rEl = node.querySelector('[data-role="right"]'), bgEl = node.querySelector('.cb-blur-bg');
      const lImg = node.querySelector('[data-role="limg"]'), rImg = node.querySelector('[data-role="rimg"]');
      return {
        node,
        render(t, localT, dur, cues) {
          const drift = 1.0 + clamp(localT / Math.max(1, dur), 0, 1) * 0.03;
          const sl = animInStyle((localT - 0.1) / 0.4, 'left', 'translate(-50%, -50%)');
          lEl.style.opacity = sl.opacity; lEl.style.transform = `${sl.transform} scale(${drift.toFixed(4)})`;
          if (lImg && lMeta) applyVideoOrPhoto(lImg, lMeta, localT, Math.max(1, dur), 'zoomIn');
          const rawR = sc.rightAt ? cues.resolve(sc.rightAt, sc._tStart + dur * 0.42) : (sc._tStart + dur * 0.38);
          const tR = Math.min(rawR, sc._tEnd - 0.65);
          if (t < tR) {
            rEl.style.opacity = '0'; rEl.style.visibility = 'hidden';
            opEl.style.opacity = '0'; opEl.style.visibility = 'hidden';
          } else {
            rEl.style.visibility = 'visible';
            const sr = animInStyle((t - tR) / 0.38, 'right', 'translate(-50%, -50%)');
            rEl.style.opacity = sr.opacity; rEl.style.transform = `${sr.transform} scale(${drift.toFixed(4)})`;
            if (rImg && rMeta) applyVideoOrPhoto(rImg, rMeta, Math.max(0, t - tR), Math.max(1, dur), 'zoomOut');
            const rawOp = sc.opAt ? cues.resolve(sc.opAt, tR) : tR;
            const tOp = Math.min(rawOp, sc._tEnd - 0.55);
            opEl.style.visibility = 'visible';
            const so = animInStyle((t - tOp) / 0.32, 'pop', 'translate(-50%, -50%)');
            opEl.style.opacity = so.opacity; opEl.style.transform = so.transform;
          }
          if (bgEl) bgEl.style.transform = `scale(${(1.08 + clamp(localT / Math.max(1, dur), 0, 1) * 0.09).toFixed(4)})`;
        },
      };
    },

    /** 20. Horizontal Upsell Funnel Ladder */
    funnelLadder(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const tiers = sc.tiers || [];
      node.innerHTML = `<div class="cb-paper-bg"></div>
        ${sc.title ? `<div class="cb-date-header"><div class="cb-pill lg dark">${esc(sc.title)}</div></div>` : ''}
        <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:42px;z-index:12;padding:0 90px">
          ${tiers.map((tr, i) => `
            ${i > 0 ? `<div data-fa="${i}" style="width:90px;border-top:3px dashed #1e293b"></div>` : ''}
            <div data-ft="${i}" style="display:flex;flex-direction:column;align-items:center;gap:18px">
              <div style="width:260px;height:180px;background:#ffffff;border-radius:10px;box-shadow:0 14px 30px rgba(0,0,0,0.14);display:flex;align-items:center;justify-content:center">
                ${window.CaibatArt.iconSvg(tr.icon || 'moneyStack', 130)}
              </div>
              <div class="cb-pill ${tr.tone || ''}">${esc(tr.label)}</div>
            </div>`).join('')}
        </div>`;
      const fts = Array.from(node.querySelectorAll('[data-ft]'));
      const fas = Array.from(node.querySelectorAll('[data-fa]'));
      return {
        node,
        render(t, localT, dur, cues) {
          const stepD = Math.max(0.9, dur / Math.max(1, tiers.length));
          fts.forEach((el, i) => {
            const t0 = tiers[i].at ? cues.resolve(tiers[i].at, sc._tStart + i * stepD) : (sc._tStart + 0.15 + i * stepD);
            const st = animInStyle((t - t0) / 0.36, 'pop');
            el.style.opacity = st.opacity; el.style.transform = st.transform;
          });
          fas.forEach((el, idx) => {
            const i = idx + 1;
            const t0 = (tiers[i].at ? cues.resolve(tiers[i].at, sc._tStart + i * stepD) : (sc._tStart + 0.15 + i * stepD)) - 0.2;
            el.style.opacity = easeOut((t - t0) / 0.25);
          });
        },
      };
    },

    /** 21a. Expert Quote Card */
    expertQuote(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      node.innerHTML = `${makeBackdrop(sc)}
        <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:64px;padding:0 130px;z-index:12">
          <div data-role="port" class="cb-torn" style="width:420px;height:420px;flex:none;transform:rotate(-2deg)">
            <img src="${photoUrl(sc.photo)}" alt="">
            <div class="cb-torn-cap">${esc(sc.name || 'Chuyên gia')}</div>
          </div>
          <div data-role="q" style="max-width:960px;font-family:Georgia,'Times New Roman',serif;font-size:40px;font-weight:700;line-height:1.45;color:#11151d;background:rgba(255,255,255,0.92);padding:38px 46px;border-radius:10px;box-shadow:0 18px 44px rgba(0,0,0,0.22);border-left:10px solid #ffd400">
            “${renderNewsMarkup(sc.quote || '')}”
            ${sc.role ? `<div style="margin-top:20px;font-family:'BVP',sans-serif;font-size:23px;font-weight:700;color:#4b5563">— ${esc(sc.role)}</div>` : ''}
          </div>
        </div>`;
      const port = node.querySelector('[data-role="port"]');
      const q = node.querySelector('[data-role="q"]');
      const hls = Array.from(node.querySelectorAll('.cb-hl'));
      return {
        node,
        render(t, localT) {
          const sp = animInStyle(localT / 0.4, 'left'); port.style.opacity = sp.opacity; port.style.transform = sp.transform;
          const sq = animInStyle((localT - 0.2) / 0.4, 'right'); q.style.opacity = sq.opacity; q.style.transform = sq.transform;
          hls.forEach((el, i) => { el.style.backgroundSize = `${(easeOut((localT - 0.8 - i * 0.8) / 0.8) * 100).toFixed(1)}% 90%`; });
        },
      };
    },

    /** 21b. Social Proof Comment Stack */
    socialProof(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const comments = sc.comments || [];
      node.innerHTML = `<div class="cb-social-bg"></div><div class="cb-social-f">f</div>
        <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:24px;z-index:10">
          ${sc.title ? `<div class="cb-pill lg blue" style="margin-bottom:8px">${esc(sc.title)}</div>` : ''}
          ${comments.map((cm, i) => `<div class="cb-comment-card" data-cm="${i}">
            <div class="cb-comment-av">${esc((cm.author || 'U').slice(0, 1).toUpperCase())}</div>
            <div><div style="font-size:24px;font-weight:800;color:#1d4ed8">${esc(cm.author)}</div>
            <div style="font-size:26px;font-weight:600;color:#1f2937;margin-top:6px;line-height:1.45">${esc(cm.text)}</div>
            <div style="font-size:18px;color:#64748b;margin-top:8px">Thích · Trả lời · 👍❤️ ${esc(cm.likes || '24')}</div></div>
          </div>`).join('')}
        </div>`;
      const cms = Array.from(node.querySelectorAll('[data-cm]'));
      return {
        node,
        render(t, localT) {
          cms.forEach((el, i) => { const st = animInStyle((localT - 0.15 - i * 0.45) / 0.36, 'up'); el.style.opacity = st.opacity; el.style.transform = st.transform; });
        },
      };
    },

    /** 21c. Official Corporate Notice Document (with optional browser bar frame like d1xw/f_0146) */
    noticeDoc(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      node.innerHTML = `${makeBackdrop(Object.assign({ bgWash: 'dark', bgBw: false }, sc))}
        <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;z-index:12">
          <div class="cb-browser" data-role="doc" style="width:1180px;background:#7f1d1d;border:none">
            <div class="cb-browser-bar"><i></i><i></i><i></i><span></span></div>
            <div class="cb-notice-doc" style="width:100%;border-radius:0;border:none;box-shadow:none">
              <div style="font-size:48px;font-weight:800;letter-spacing:2px;color:#ffd400">${esc(sc.kicker || 'THÔNG BÁO')}</div>
              <div style="font-size:32px;font-weight:800;margin-top:12px;color:#ffffff">${esc(sc.headline || '')}</div>
              <div style="margin-top:30px;font-family:'LoraI',Georgia,serif;font-style:italic;font-size:27px;line-height:1.65;color:#f3f4f6">${esc(sc.body || '')}</div>
              ${sc.sign ? `<div style="margin-top:34px;text-align:right;font-size:24px;font-weight:700;color:#fde68a">${esc(sc.sign)}</div>` : ''}
            </div>
          </div>
        </div>`;
      const doc = node.querySelector('[data-role="doc"]');
      return {
        node,
        render(t, localT, dur) {
          const p = easeOut(localT / 0.42);
          doc.style.opacity = p;
          doc.style.transform = `scale(${(0.95 + p * 0.05 + clamp(localT / Math.max(1, dur), 0, 1) * 0.035).toFixed(4)})`;
        },
      };
    },

    /** 21d. Animated Street Comic Skit */
    comicSkit(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const lines = sc.lines || [];
      node.innerHTML = `<div class="cb-street-sky"></div><div class="cb-street-curb"></div><div class="cb-street-dash"></div>
        <div class="cb-node" data-role="host" style="left:460px;top:700px">${window.CaibatArt.mascotSvg(sc.hostPose || 'think', 380)}</div>
        <div class="cb-node" data-role="guest" style="left:1430px;top:690px">${window.CaibatArt.vendorSvg(sc.guestKind || 'banhmi', 370)}</div>
        ${lines.map((ln, i) => `<div class="cb-speech ${ln.speaker === 'guest' ? 'right' : 'left'}" data-line="${i}" style="${ln.speaker === 'guest' ? 'right:260px' : 'left:300px'};top:170px">${esc(ln.text)}</div>`).join('')}`;
      const host = node.querySelector('[data-role="host"]'), guest = node.querySelector('[data-role="guest"]'), bubs = Array.from(node.querySelectorAll('[data-line]'));
      return {
        node,
        render(t, localT, dur, cues) {
          const sh = animInStyle(localT / 0.4, 'left', 'translate(-50%, -50%)'); host.style.opacity = sh.opacity; host.style.transform = sh.transform;
          const sg = animInStyle((localT - 0.15) / 0.4, 'right', 'translate(-50%, -50%)'); guest.style.opacity = sg.opacity; guest.style.transform = sg.transform;
          bubs.forEach((b, i) => {
            const ln = lines[i];
            const t0 = ln.at ? cues.resolve(ln.at, sc._tStart + i * 2.5) : (sc._tStart + 0.4 + i * 2.5);
            const nextLn = lines[i + 1];
            const t1 = ln.hideAt ? cues.resolve(ln.hideAt, Infinity) : (nextLn && nextLn.at ? cues.resolve(nextLn.at, t0 + 2.5) : Infinity);
            if (t < t0 || t >= t1) { b.style.opacity = '0'; b.style.transform = 'scale(0.86)'; }
            else { const st = animInStyle((t - t0) / 0.3, 'pop'); b.style.opacity = st.opacity; b.style.transform = st.transform; }
          });
        },
      };
    },

    /** 21e. Authentic @cáibát5.0 Montage Outro (4/4 real videos: B&W callback cuts -> color hero -> mug!) */
    montageOutro(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const shots = sc.shots || [];
      const shMetas = shots.map(sh => sh.mug ? null : resolveClipMeta(sh.video, sh.clipStart, sh.clipEnd));
      node.innerHTML = shots.map((sh, i) => {
        if (sh.mug) {
          return `<div data-ms="${i}" style="position:absolute;inset:0;display:none">
            <div class="cb-mug-stage"><div class="cb-mug-wrap"><div class="cb-mug-shadow"></div><div class="cb-mug-handle"></div>
            <div class="cb-mug-body"><div class="cb-mug-print" data-mpr="${i}" style="background-image:url('${photoUrl(sh.photo)}')"></div><div class="cb-mug-gloss"></div></div></div></div>
          </div>`;
        }
        return `<div data-ms="${i}" style="position:absolute;inset:0;display:none">
          <img class="cb-rec-img ${sh.bw ? 'bw' : ''}" data-mimg="${i}" src="${mediaInitSrc(sh.photo, sh.video, sh.clipStart, sh.clipEnd)}" alt="">
          <div class="cb-rec-vignette"></div>
          ${sh.rec ? `<div class="cb-vf"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i></div>
            <div class="cb-rec-badge"><span class="cb-rec-dot"></span>REC</div>` : ''}
          ${sh.caption ? `<div class="cb-rec-date">${esc(sh.caption)}</div>` : ''}
          ${sourceTagHtml(sh.sourceTag)}
        </div>`;
      }).join('');

      const panels = Array.from(node.querySelectorAll('[data-ms]'));
      return {
        node,
        render(t, localT, dur, cues) {
          if (!panels.length) return;
          const segD = dur / Math.max(1, panels.length);
          const times = shots.map((sh, i) =>
            sh.at !== undefined && cues ? cues.resolve(sh.at, sc._tStart + i * segD) : (sc._tStart + i * segD)
          );
          let curIdx = 0;
          for (let i = 0; i < times.length; i++) {
            if (t >= times[i]) curIdx = i;
          }
          const t0 = times[curIdx];
          const t1 = curIdx + 1 < times.length ? times[curIdx + 1] : sc._tEnd;
          const curDur = Math.max(0.5, t1 - t0);
          const subT = Math.max(0, t - t0);
          panels.forEach((p, i) => {
            if (i === curIdx) {
              p.style.display = 'block';
              const im = p.querySelector(`[data-mimg="${i}"]`);
              if (im) applyVideoOrPhoto(im, shMetas[i], subT, curDur, i % 2 ? 'zoomOut' : 'zoomIn');
              const pr = p.querySelector(`[data-mpr="${i}"]`);
              if (pr) pr.style.transform = `translateX(${(-((subT * 115) % 520)).toFixed(1)}px)`;
            } else {
              p.style.display = 'none';
            }
          });
        },
      };
    },

    /** 21f. Optional Comment Outro Card */
    outroCard(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      node.innerHTML = `${makeBackdrop(sc)}<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center">
        <div class="cb-outro-card" data-role="card">
          <div data-role="mascot" style="flex:none;transform-origin:center bottom">${window.CaibatArt.mascotSvg('wave', 310)}</div>
          <div><div class="cb-outro-q">${esc(sc.question || 'Còn các sếp, các sếp nghĩ sao?')}</div>
          <div class="cb-outro-cta" data-role="cta">${esc(sc.cta || 'Để lại bình luận bên dưới nha!')}</div>
          <div class="cb-outro-bye">${esc(sc.bye || 'Bye bye và hẹn gặp lại các sếp trong video lần sau!')}</div></div>
        </div></div>`;
      const card = node.querySelector('[data-role="card"]'), mascot = node.querySelector('[data-role="mascot"]'), cta = node.querySelector('[data-role="cta"]'), bg = node.querySelector('.cb-blur-bg');
      return {
        node,
        render(t, localT, dur) {
          const st = animInStyle(localT / 0.45, 'pop');
          card.style.opacity = st.opacity; card.style.transform = st.transform;
          mascot.style.transform = `rotate(${(Math.sin(localT * 3.4) * 3.2).toFixed(2)}deg)`;
          cta.style.transform = `scale(${(1.0 + 0.035 * Math.sin(localT * 4.2)).toFixed(4)})`;
          if (bg) bg.style.transform = `scale(${(1.08 + clamp(localT / Math.max(1, dur), 0, 1) * 0.07).toFixed(4)})`;
        },
      };
    },

    /** 22. v4.0 Real Photo Collage / Fan Board (d1xw/f_0117.jpg — high visual density) */
    photoCollage(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const cards = sc.cards || [];
      const cMetas = cards.map(c => resolveClipMeta(c.video, c.clipStart, c.clipEnd));
      const isFan = sc.layout === 'fan';
      const n = Math.max(1, cards.length);
      const fanPresets = {
        3: [
          { x: 300, y: 405, w: 500, h: 375, r: -3.2 },
          { x: 874, y: 425, w: 520, h: 385, r: 2.0 },
          { x: 1448, y: 405, w: 500, h: 375, r: -2.4 },
        ],
        4: [
          { x: 390, y: 215, w: 530, h: 340, r: -2.8 },
          { x: 1240, y: 215, w: 530, h: 340, r: 2.4 },
          { x: 540, y: 545, w: 530, h: 340, r: 1.8 },
          { x: 1380, y: 545, w: 530, h: 340, r: -2.5 },
        ],
      };
      const gridW = n >= 4 ? 395 : (n === 3 ? 520 : 660);
      const gridH = n >= 4 ? 480 : 540;

      const cardsHtml = cards.map((c, i) => {
        const badgeHtml = c.badge ? `<div class="cb-pcard-badge ${c.tone || ''}">${esc(c.badge)}</div>` : '';
        const capHtml = c.title ? `<div class="cb-pcard-cap">${esc(c.title)}</div>` : '';
        const subHtml = c.sub ? `<div class="cb-pcard-sub">${esc(c.sub)}</div>` : '';
        const cSrc = mediaInitSrc(c.photo, c.video, c.clipStart, c.clipEnd);
        if (isFan) {
          const pre = (fanPresets[n] && fanPresets[n][i]) || {
            x: 190 + (i % 2) * 760,
            y: 160 + Math.floor(i / 2) * 280,
            w: 520,
            h: 340,
            r: i % 2 ? 2.4 : -2.4,
          };
          return `<div class="cb-pcard" data-pc="${i}" data-rot="${c.rotate ?? pre.r}" style="left:${pre.x}px;top:${pre.y}px;width:${pre.w}px;height:${pre.h}px;transform:translate(-50%,-50%) rotate(${c.rotate ?? pre.r}deg);z-index:${10 + i}">
            <div class="cb-pcard-imgbox"><img class="${c.bw ? 'bw' : ''}" data-pcimg="${i}" src="${cSrc}" alt="">${badgeHtml}${sourceTagHtml(c.sourceTag)}</div>
            ${capHtml}${subHtml}
          </div>`;
        }
        return `<div class="cb-pcard" data-pc="${i}" data-rot="0" style="width:${gridW}px;height:${gridH}px">
          <div class="cb-pcard-imgbox"><img class="${c.bw ? 'bw' : ''}" data-pcimg="${i}" src="${cSrc}" alt="">${badgeHtml}${sourceTagHtml(c.sourceTag)}</div>
          ${capHtml}${subHtml}
        </div>`;
      }).join('');

      node.innerHTML = `
        ${makeBackdrop(Object.assign({ bgWash: sc.bgPhoto ? 'dark' : undefined }, sc))}
        ${sc.title ? `<div class="cb-date-header"><div class="cb-pill lg">${esc(sc.title)}</div></div>` : ''}
        <div class="cb-collage-stage${isFan ? ' fan' : ''}">${cardsHtml}</div>
        ${sc.footerPill ? `<div class="cb-node" data-role="foot" style="left:960px;top:990px;z-index:30"><div class="cb-pill lg ${sc.footerTone || 'yellow'}">${esc(sc.footerPill)}</div></div>` : ''}`;

      const cardEls = Array.from(node.querySelectorAll('[data-pc]'));
      const footEl = node.querySelector('[data-role="foot"]');
      const drift = node.querySelector('[data-role="drift"]');
      const bgEl = node.querySelector('.cb-blur-bg');
      return {
        node,
        render(t, localT, dur, cues) {
          if (drift) drift.style.transform = `rotate(22deg) translate(${(-(localT * 24) % 420).toFixed(1)}px, 0px)`;
          if (bgEl) bgEl.style.transform = `scale(${(1.08 + clamp(localT / Math.max(1, dur), 0, 1) * 0.08).toFixed(4)})`;
          const stepD = (dur * 0.70) / n;
          cardEls.forEach((el, i) => {
            const c = cards[i];
            const rawT0 = c.at ? cues.resolve(c.at, sc._tStart + 0.12 + i * stepD) : (sc._tStart + 0.12 + i * stepD);
            const t0 = Math.min(rawT0, sc._tEnd - 0.55);
            if (t < t0) {
              el.style.opacity = '0';
              el.style.visibility = 'hidden';
              return;
            }
            el.style.visibility = 'visible';
            const rot = parseFloat(el.getAttribute('data-rot') || '0');
            const base = isFan ? `translate(-50%, -50%) rotate(${rot}deg)` : '';
            const st = animInStyle((t - t0) / 0.34, c.anim || 'pop', base);
            el.style.opacity = st.opacity;
            el.style.transform = st.transform;
            const im = el.querySelector(`[data-pcimg="${i}"]`);
            if (im) applyVideoOrPhoto(im, cMetas[i], Math.max(0, t - t0), Math.max(0.8, dur - (t0 - sc._tStart)), i % 2 ? 'zoomOut' : 'zoomIn');
          });
          if (footEl) {
            const rawFt = sc.footerAt ? cues.resolve(sc.footerAt, sc._tStart + dur * 0.74) : (sc._tStart + dur * 0.74);
            const ft = Math.min(rawFt, sc._tEnd - 0.55);
            if (t < ft) {
              footEl.style.opacity = '0';
              footEl.style.visibility = 'hidden';
            } else {
              footEl.style.visibility = 'visible';
              const sf = animInStyle((t - ft) / 0.32, 'up', 'translate(-50%, -50%)');
              footEl.style.opacity = sf.opacity;
              footEl.style.transform = sf.transform;
            }
          }
        },
      };
    },

    /** 23. v4.0 Documentary Split (Real Photo Frame + Financial Analytics Panel — replaces crude mascot SVG) */
    editorialSplit(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const paperTheme = sc.theme === 'paper';
      const photos = sc.photos && sc.photos.length ? sc.photos : (sc.photo ? [sc.photo] : []);
      const mainMeta = resolveClipMeta(sc.video, sc.clipStart, sc.clipEnd);
      const subVid = sc.subVideo || sc.secondVideo;
      const subMeta = resolveClipMeta(subVid, sc.subClipStart || 0, sc.subClipEnd);
      const mainSrc = mainMeta ? mediaInitSrc(photos[0], sc.video, sc.clipStart, sc.clipEnd) : (photos[0] ? photoUrl(photos[0]) : '');
      const subRaw = sc.subPhoto || sc.secondPhoto;
      const subSrc = subMeta ? mediaInitSrc(subRaw, subVid, sc.subClipStart || 0, sc.subClipEnd) : (subRaw ? photoUrl(subRaw) : (photos.length > 1 ? photoUrl(photos[1]) : ''));
      const bullets = sc.bullets || [];
      const meter = sc.meter || null;

      node.innerHTML = `
        ${makeBackdrop(Object.assign({ bgWash: paperTheme ? undefined : 'dark' }, sc))}
        <div class="cb-ed-wrap">
          <div class="cb-ed-left${subSrc ? ' has-sub' : ''}" data-role="left">
            <div class="cb-ed-photo-main">
              <img data-role="mainImg" src="${mainSrc}" alt="">
              ${sc.stamp ? `<div class="cb-ed-stamp" data-role="stamp">${esc(sc.stamp)}</div>` : ''}
              ${sc.photoCaption ? `<div class="cb-ed-capbar">${esc(sc.photoCaption)}</div>` : ''}
              ${sourceTagHtml(sc.sourceTag)}
            </div>
            ${subSrc ? `<div class="cb-ed-photo-sub" data-role="subCard"><img data-role="subImg" src="${subSrc}" alt=""></div>` : ''}
          </div>
          <div class="cb-ed-right${paperTheme ? ' paper' : ''}" data-role="right">
            ${sc.kicker ? `<div class="cb-ed-kicker">${esc(sc.kicker)}</div>` : ''}
            ${sc.metric ? `<div class="cb-ed-metric ${sc.metricTone || ''}">${esc(sc.metric)}</div>` : ''}
            ${sc.metricSub ? `<div class="cb-ed-sub">${esc(sc.metricSub)}</div>` : ''}
            ${meter ? `<div style="margin-top:18px;font-size:20px;font-weight:700;opacity:0.9">${esc(meter.label || '')}</div>
              <div class="cb-ed-meter"><div class="cb-ed-meter-fill ${meter.tone || ''}" data-role="mfill" style="width:${meter.fromPct ?? 100}%"></div></div>` : ''}
            <div class="cb-ed-bullets">
              ${bullets.map((b, i) => `<div class="cb-ed-bullet ${b.tone || ''}" data-eb="${i}"><span>${esc(b.label)}</span>${b.value ? `<span class="cb-ed-bval">${esc(b.value)}</span>` : ''}</div>`).join('')}
            </div>
          </div>
        </div>`;

      const leftEl = node.querySelector('[data-role="left"]');
      const rightEl = node.querySelector('[data-role="right"]');
      const mainImg = node.querySelector('[data-role="mainImg"]');
      const subCard = node.querySelector('[data-role="subCard"]');
      const subImg = node.querySelector('[data-role="subImg"]');
      const stampEl = node.querySelector('[data-role="stamp"]');
      const mfill = node.querySelector('[data-role="mfill"]');
      const bEls = Array.from(node.querySelectorAll('[data-eb]'));
      const drift = node.querySelector('[data-role="drift"]');
      const bgEl = node.querySelector('.cb-blur-bg');

      return {
        node,
        render(t, localT, dur, cues) {
          if (drift) drift.style.transform = `rotate(22deg) translate(${(-(localT * 24) % 420).toFixed(1)}px, 0px)`;
          if (bgEl) bgEl.style.transform = `scale(${(1.08 + clamp(localT / Math.max(1, dur), 0, 1) * 0.08).toFixed(4)})`;
          const sl = animInStyle(localT / 0.36, 'left');
          leftEl.style.opacity = sl.opacity; leftEl.style.transform = sl.transform;
          const sr = animInStyle((localT - 0.14) / 0.36, 'right');
          rightEl.style.opacity = sr.opacity; rightEl.style.transform = sr.transform;
          applyVideoOrPhoto(mainImg, mainMeta, localT, Math.max(1, dur), sc.motion || 'zoomIn');
          if (subCard) {
            const rawTs = sc.secondAt ? cues.resolve(sc.secondAt, sc._tStart + dur * 0.45) : (sc._tStart + dur * 0.42);
            const ts = Math.min(rawTs, sc._tEnd - 0.60);
            if (t < ts) {
              subCard.style.opacity = '0';
              subCard.style.visibility = 'hidden';
            } else {
              subCard.style.visibility = 'visible';
              const ss = animInStyle((t - ts) / 0.34, 'pop');
              subCard.style.opacity = ss.opacity; subCard.style.transform = `${ss.transform} rotate(2.5deg)`;
              if (subImg && subMeta) applyVideoOrPhoto(subImg, subMeta, Math.max(0, t - ts), Math.max(1, dur), 'zoomIn');
            }
          }
          if (stampEl) {
            const rawTst = sc.stampAt ? cues.resolve(sc.stampAt, sc._tStart + 0.32) : (sc._tStart + 0.32);
            const tst = Math.min(rawTst, sc._tEnd - 0.55);
            const st = animInStyle((t - tst) / 0.30, 'pop');
            stampEl.style.opacity = st.opacity; stampEl.style.transform = `${st.transform} rotate(-3deg)`;
          }
          if (mfill && meter) {
            const pm = easeOut((localT - 0.45) / 1.25);
            const f0 = Number(meter.fromPct ?? 100), f1 = Number(meter.toPct ?? 18);
            mfill.style.width = `${(f0 + (f1 - f0) * pm).toFixed(1)}%`;
          }
          const bStep = (dur * 0.68) / Math.max(1, bullets.length);
          bEls.forEach((el, i) => {
            const b = bullets[i];
            const rawTb = b.at ? cues.resolve(b.at, sc._tStart + 0.40 + i * bStep) : (sc._tStart + 0.40 + i * bStep);
            const tb = Math.min(rawTb, sc._tEnd - 0.55);
            if (t < tb) {
              el.style.opacity = '0';
              el.style.visibility = 'hidden';
            } else {
              el.style.visibility = 'visible';
              const sb = animInStyle((t - tb) / 0.32, 'up');
              el.style.opacity = sb.opacity; el.style.transform = sb.transform;
            }
          });
        },
      };
    },

    /** 24. v4.0 Real Brand Photo Duel (2-column VS or 3-column Retail Turf Split) */
    vsPhotoDuel(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const cols = sc.columns || [];
      const colMetas = cols.map(col => resolveClipMeta(col.video, col.clipStart, col.clipEnd));
      const showVs = cols.length === 2 && sc.showVs !== false;
      const photoH = cols.length >= 3 ? 280 : 350;
      const ribHex = { red: '#b91c1c', green: '#15803d', gold: '#b45309', yellow: '#b45309', blue: '#1d4ed8', dark: '#1e293b' };

      node.innerHTML = `
        ${makeBackdrop(Object.assign({ bgWash: 'dark' }, sc))}
        ${sc.title ? `<div class="cb-date-header"><div class="cb-pill lg">${esc(sc.title)}</div></div>` : ''}
        <div class="cb-duel-grid">
          ${cols.map((col, ci) => `
            <div class="cb-duel-card" data-dc="${ci}">
              <div class="cb-duel-ribbon" style="background:${ribHex[col.color] || col.color || '#1e293b'}">
                <span>${esc(col.name)}</span>
                ${col.badge ? `<span class="cb-duel-tag">${esc(col.badge)}</span>` : ''}
              </div>
              <div class="cb-duel-photo" style="height:${photoH}px;position:relative"><img data-dcimg="${ci}" src="${mediaInitSrc(col.photo, col.video, col.clipStart, col.clipEnd)}" alt="">${sourceTagHtml(col.sourceTag)}</div>
              <div class="cb-duel-stats">
                ${(col.stats || []).map((st, si) => `<div class="cb-duel-stat ${st.tone === 'gold' ? 'yellow' : (st.tone || '')}" data-ds="${ci}_${si}">${esc(typeof st === 'string' ? st : st.text)}</div>`).join('')}
              </div>
            </div>`).join('')}
        </div>
        ${showVs ? `<div class="cb-duel-vs" data-role="vs">VS</div>` : ''}`;

      const colEls = Array.from(node.querySelectorAll('[data-dc]'));
      const vsEl = node.querySelector('[data-role="vs"]');
      const bgEl = node.querySelector('.cb-blur-bg');
      return {
        node,
        render(t, localT, dur, cues) {
          if (bgEl) bgEl.style.transform = `scale(${(1.08 + clamp(localT / Math.max(1, dur), 0, 1) * 0.08).toFixed(4)})`;
          const stepC = (dur * 0.56) / Math.max(1, cols.length);
          colEls.forEach((cel, ci) => {
            const col = cols[ci];
            const defTc = sc._tStart + 0.08 + ci * stepC;
            const rawTc = col.at ? cues.resolve(col.at, defTc) : defTc;
            const tc = Math.min(rawTc, sc._tEnd - 0.70);
            if (t < tc) {
              cel.style.opacity = '0';
              cel.style.visibility = 'hidden';
              return;
            }
            cel.style.visibility = 'visible';
            const scAnim = animInStyle((t - tc) / 0.34, ci === 0 ? 'left' : (ci === cols.length - 1 ? 'right' : 'up'));
            cel.style.opacity = scAnim.opacity; cel.style.transform = scAnim.transform;
            const im = cel.querySelector(`[data-dcimg="${ci}"]`);
            if (im) applyVideoOrPhoto(im, colMetas[ci], Math.max(0, t - tc), Math.max(1, dur), ci % 2 ? 'zoomOut' : 'zoomIn');
            const stEls = Array.from(cel.querySelectorAll(`[data-ds^="${ci}_"]`));
            const stStep = Math.max(0.35, ((sc._tEnd - tc) * 0.55) / Math.max(1, stEls.length));
            stEls.forEach((sel, si) => {
              const stObj = (col.stats || [])[si];
              const defTs = tc + 0.24 + si * stStep;
              const rawTs = (stObj && stObj.at) ? cues.resolve(stObj.at, defTs) : defTs;
              const ts = Math.min(rawTs, sc._tEnd - 0.50);
              if (t < ts) {
                sel.style.opacity = '0';
                sel.style.visibility = 'hidden';
              } else {
                sel.style.visibility = 'visible';
                const sa = animInStyle((t - ts) / 0.28, 'up');
                sel.style.opacity = sa.opacity; sel.style.transform = sa.transform;
              }
            });
          });
          if (vsEl) {
            const sv = animInStyle((localT - 0.35) / 0.32, 'pop', 'translate(-50%, -50%)');
            vsEl.style.opacity = sv.opacity; vsEl.style.transform = sv.transform;
          }
        },
      };
    },

    /** 25. v4.0 3D Angled Browser / Website / Banner Deck (d1xw/f_0137, ARGEYs1TFbY/f_0069) */
    browserShowcase(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const slides = sc.slides && sc.slides.length ? sc.slides : [{ photo: sc.photo, video: sc.video, clipStart: sc.clipStart, clipEnd: sc.clipEnd, url: sc.url, badge: sc.badge, caption: sc.caption, sourceTag: sc.sourceTag }];
      const slMetas = slides.map(sl => resolveClipMeta(sl.video, sl.clipStart, sl.clipEnd));
      const defSrcUrl = ((window.EPISODE_SPEC && window.EPISODE_SPEC.sources && window.EPISODE_SPEC.sources[0] && window.EPISODE_SPEC.sources[0].url) || '').replace(/^https?:\/\//, '');

      node.innerHTML = `
        ${makeBackdrop(sc)}
        ${sc.title ? `<div class="cb-date-header"><div class="cb-pill lg">${esc(sc.title)}</div></div>` : ''}
        <div class="cb-bshow-stage" style="padding-top:${sc.title ? '74px' : '0'}">
          <div class="cb-bshow-win" data-role="win">
            <div class="cb-bshow-top"><i></i><i></i><i></i><div class="cb-bshow-url" data-role="url">${esc(slides[0].url || defSrcUrl)}</div></div>
            <div class="cb-bshow-body">
              <img data-role="img" src="${mediaInitSrc(slides[0].photo, slides[0].video, slides[0].clipStart, slides[0].clipEnd)}" alt="">
              <div class="cb-bshow-tag" data-role="tag" style="${slides[0].badge ? '' : 'display:none'}">${esc(slides[0].badge || '')}</div>
              <div class="cb-bshow-cap" data-role="cap" style="${slides[0].caption ? '' : 'display:none'}">${esc(slides[0].caption || '')}</div>
              <div class="cb-source-tag" data-role="stag" data-bg-decor="1" style="${slides[0].sourceTag ? '' : 'display:none'}">${esc(slides[0].sourceTag || '')}</div>
            </div>
          </div>
        </div>`;

      const win = node.querySelector('[data-role="win"]');
      const img = node.querySelector('[data-role="img"]');
      const urlEl = node.querySelector('[data-role="url"]');
      const tagEl = node.querySelector('[data-role="tag"]');
      const capEl = node.querySelector('[data-role="cap"]');
      const stagEl = node.querySelector('[data-role="stag"]');
      const drift = node.querySelector('[data-role="drift"]');
      const bgEl = node.querySelector('.cb-blur-bg');
      let lastIdx = -1;

      return {
        node,
        render(t, localT, dur, cues) {
          if (drift) drift.style.transform = `rotate(22deg) translate(${(-(localT * 24) % 420).toFixed(1)}px, 0px)`;
          if (bgEl) bgEl.style.transform = `scale(${(1.08 + clamp(localT / Math.max(1, dur), 0, 1) * 0.08).toFixed(4)})`;
          const times = slides.map((sl, i) =>
            sl.at !== undefined ? cues.resolve(sl.at, sc._tStart + (i * dur) / slides.length) : (sc._tStart + (i * dur) / slides.length)
          );
          let curIdx = 0;
          for (let i = 0; i < times.length; i++) {
            if (t >= times[i]) curIdx = i;
          }
          const sl = slides[curIdx];
          if (curIdx !== lastIdx) {
            lastIdx = curIdx;
            img.__lastFi = -1;
            img.__lastDir = '';
            if (!slMetas[curIdx]) img.src = photoUrl(sl.photo);
            urlEl.textContent = sl.url || defSrcUrl;
            if (sl.badge) { tagEl.textContent = sl.badge; tagEl.style.display = 'block'; } else { tagEl.style.display = 'none'; }
            if (sl.caption) { capEl.textContent = sl.caption; capEl.style.display = 'block'; } else { capEl.style.display = 'none'; }
            if (sl.sourceTag) { stagEl.textContent = sl.sourceTag; stagEl.style.display = 'block'; } else { stagEl.style.display = 'none'; }
          }
          const t0 = times[curIdx];
          const t1 = curIdx + 1 < times.length ? times[curIdx + 1] : sc._tEnd;
          const segDur = Math.max(0.5, t1 - t0);
          const subT = Math.max(0, t - t0);
          const subP = clamp(subT / segDur, 0, 1);
          const pIn = easeOut(subT / 0.34);
          const rotY = curIdx % 2 === 0 ? (-6.5 + subP * 8.0) : (6.5 - subP * 8.0);
          const scaleW = 0.94 + 0.06 * pIn + subP * 0.03;
          win.style.opacity = Math.min(1, pIn * 1.4);
          win.style.transform = `rotateX(3deg) rotateY(${rotY.toFixed(2)}deg) scale(${scaleW.toFixed(4)})`;
          applyVideoOrPhoto(img, slMetas[curIdx], subT, segDur, curIdx % 2 ? 'zoomOut' : 'zoomIn');
        },
      };
    },

    /** 26. v4.1 Kinetic Hook Sequence (5 Broadcast Effects: recHero, triptych, splitClash, counterCrash, crisisStamp) */
    kineticHook(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const beats = sc.beats || [];
      const btMetas = beats.map(bt => ({
        hero: resolveClipMeta(bt.video, bt.clipStart, bt.clipEnd),
        cols: (bt.cols || []).map(c => resolveClipMeta(c.video, c.clipStart, c.clipEnd)),
        left: resolveClipMeta(bt.leftVideo, bt.clipStart, bt.clipEnd),
        right: resolveClipMeta(bt.rightVideo, bt.clipStart, bt.clipEnd),
        bg: resolveClipMeta(bt.bgVideo, bt.clipStart, bt.clipEnd),
      }));

      node.innerHTML = beats.map((bt, bi) => {
        const mode = bt.mode || 'recHero';
        if (mode === 'triptych') {
          const cols = bt.cols || [];
          const c0 = cols[0] || {};
          const rest = cols.slice(1, 3);
          return `<div class="cb-kh-beat" data-kh="${bi}">
            <div class="cb-kh-bento">
              <div class="cb-kh-bento-left" data-khtc="${bi}_0">
                <img data-khti="${bi}_0" src="${mediaInitSrc(c0.photo, c0.video, c0.clipStart, c0.clipEnd)}" alt="">
                ${c0.label ? `<div class="cb-kh-tcol-lab">${esc(c0.label)}</div>` : ''}
                ${sourceTagHtml(c0.sourceTag || bt.sourceTag)}
                ${bt.badge ? `<div class="cb-kh-bento-badge" data-khcc="${bi}">
                  <div class="cb-kh-center-title">${esc(bt.badge)}</div>
                  ${bt.subBadge ? `<div class="cb-kh-center-sub">${esc(bt.subBadge)}</div>` : ''}
                </div>` : ''}
              </div>
              <div class="cb-kh-bento-right">
                ${rest.map((c, idx) => {
                  const ci = idx + 1;
                  return `<div class="cb-kh-bento-card" data-khtc="${bi}_${ci}">
                    <img data-khti="${bi}_${ci}" src="${mediaInitSrc(c.photo, c.video, c.clipStart, c.clipEnd)}" alt="">
                    ${c.label ? `<div class="cb-kh-tcol-lab">${esc(c.label)}</div>` : ''}
                    ${sourceTagHtml(c.sourceTag)}
                  </div>`;
                }).join('')}
              </div>
            </div>
          </div>`;
        }
        if (mode === 'splitClash') {
          return `<div class="cb-kh-beat" data-kh="${bi}">
            <img class="cb-rec-img" data-khs1="${bi}" src="${mediaInitSrc(bt.leftPhoto, bt.leftVideo, bt.clipStart, bt.clipEnd)}" alt="">
            <div class="cb-rec-vignette"></div>
            <div class="cb-kh-split-r" data-khsr="${bi}"><img data-khs2="${bi}" src="${mediaInitSrc(bt.rightPhoto, bt.rightVideo, bt.clipStart, bt.clipEnd)}" alt=""></div>
            <svg viewBox="0 0 1920 1080" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:16" data-khslash="${bi}">
              <line x1="1037" y1="-20" x2="806" y2="1100" stroke="#ffd400" stroke-width="10"/>
            </svg>
            ${bt.leftLabel ? `<div class="cb-kh-split-lab" data-khsl="${bi}" style="left:82px;bottom:86px">${esc(bt.leftLabel)}</div>` : ''}
            ${bt.rightLabel ? `<div class="cb-kh-split-lab" data-khsrl="${bi}" style="right:82px;top:86px;border-left-color:#dc2626">${esc(bt.rightLabel)}</div>` : ''}
            ${bt.centerPill ? `<div class="cb-kh-center-card" data-khcc="${bi}">
              <div class="cb-kh-center-title">${esc(bt.centerPill)}</div>
              ${bt.subBadge ? `<div class="cb-kh-center-sub">${esc(bt.subBadge)}</div>` : ''}
            </div>` : ''}
            ${sourceTagHtml(bt.sourceTag)}
          </div>`;
        }
        if (mode === 'counterCrash') {
          return `<div class="cb-kh-beat" data-kh="${bi}">
            <div class="cb-dark-stage">
              ${bt.bgVideo ? `<img class="cb-blur-bg" data-khbgv="${bi}" src="${mediaInitSrc(bt.bgPhoto, bt.bgVideo, bt.clipStart, bt.clipEnd)}" style="width:100%;height:100%;object-fit:cover;opacity:0.24;filter:blur(10px) grayscale(0.5)" alt="">` : (bt.bgPhoto ? `<div class="cb-blur-bg" style="background-image:url('${photoUrl(bt.bgPhoto)}');opacity:0.20;filter:blur(12px) grayscale(0.6)"></div>` : '')}
              ${darkBokehSvg()}${darkGridSvg()}
            </div>
            <div class="cb-kh-crash-stage">
              <div>
                <div class="cb-ed-kicker">${esc(bt.kicker || 'BIẾN ĐỘNG GIÁ TRỊ')}</div>
                <div class="cb-kh-crash-num" data-khnum="${bi}" style="margin-top:16px;color:#4ade80">${esc(bt.fromVal ?? 200)} ${esc(bt.unit || 'TRIỆU USD')}</div>
                <div data-khbadge="${bi}" style="margin-top:16px;display:inline-block" class="cb-pill lg red">${esc(bt.crashPill || 'BỐC HƠI GIÁ TRỊ!')}</div>
              </div>
              <svg viewBox="0 0 1680 420" style="width:100%;height:420px;overflow:visible">
                <line x1="40" y1="380" x2="1640" y2="380" stroke="rgba(255,255,255,0.22)" stroke-width="2"/>
                <path data-khpath="${bi}" d="M60 44 L440 72 L860 175 L1260 285 L1580 358" fill="none" stroke="#ef4444" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1720" stroke-dashoffset="1720"/>
                <circle data-khdot="${bi}" cx="1580" cy="358" r="18" fill="#ffd400" stroke="#dc2626" stroke-width="6" opacity="0"/>
              </svg>
            </div>
          </div>`;
        }
        if (mode === 'crisisStamp') {
          return `<div class="cb-kh-beat" data-kh="${bi}">
            <div data-khshake="${bi}" style="position:absolute;inset:0">
              <img class="cb-rec-img bw" data-khero="${bi}" src="${mediaInitSrc(bt.photo, bt.video, bt.clipStart, bt.clipEnd)}" alt="">
              <div class="cb-rec-vignette"></div>
              <div class="cb-kh-letterbox top"></div>
              <div class="cb-kh-letterbox bot"></div>
              ${bt.stamp ? `<div class="cb-kh-stamp" data-khstamp="${bi}">${esc(bt.stamp)}</div>` : ''}
              ${bt.sub ? `<div class="cb-node" data-khsub="${bi}" style="left:960px;top:675px;z-index:35"><div class="cb-pill lg dark">${esc(bt.sub)}</div></div>` : ''}
              ${sourceTagHtml(bt.sourceTag)}
            </div>
          </div>`;
        }
        return `<div class="cb-kh-beat" data-kh="${bi}">
          <img class="cb-rec-img ${bt.tone || 'natural'}" data-khero="${bi}" src="${mediaInitSrc(bt.photo, bt.video, bt.clipStart, bt.clipEnd)}" alt="">
          <div class="cb-rec-vignette"></div>
          ${bt.rec !== false ? `<div class="cb-vf"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i></div>
            <div class="cb-rec-badge"><span class="cb-rec-dot" data-khdot="${bi}"></span>${esc(bt.recLabel || 'REC · ARCHIVE')}</div>` : ''}
          ${bt.headline ? `<div class="cb-kh-ribbon" data-khrib="${bi}">
            ${bt.kicker ? `<div class="cb-kh-kicker">${esc(bt.kicker)}</div>` : ''}
            <div class="cb-kh-headline">${esc(bt.headline)}</div>
          </div>` : ''}
          ${sourceTagHtml(bt.sourceTag)}
        </div>`;
      }).join('');

      const panels = Array.from(node.querySelectorAll('[data-kh]'));
      return {
        node,
        render(t, localT, dur, cues) {
          if (!panels.length) return;
          const times = beats.map((bt, i) =>
            bt.at !== undefined ? cues.resolve(bt.at, sc._tStart + (i * dur) / beats.length) : (sc._tStart + (i * dur) / beats.length)
          );
          let curIdx = 0;
          for (let i = 0; i < times.length; i++) {
            if (t >= times[i]) curIdx = i;
          }
          const t0 = times[curIdx];
          const t1 = curIdx + 1 < times.length ? times[curIdx + 1] : sc._tEnd;
          const segDur = Math.max(0.5, t1 - t0);
          const subT = Math.max(0, t - t0);
          const subP = clamp(subT / segDur, 0, 1);

          panels.forEach((p, bi) => {
            if (bi !== curIdx) { p.style.display = 'none'; return; }
            p.style.display = 'block';
            const bt = beats[bi];
            const bm = btMetas[bi];
            const mode = bt.mode || 'recHero';

            if (mode === 'recHero') {
              const im = p.querySelector(`[data-khero="${bi}"]`);
              const focusP = easeOut(subT / 0.28);
              const bl = ((1 - focusP) * 5.0).toFixed(2);
              const scF = bm.hero ? (focusP < 1 ? (1.06 - 0.05 * focusP) : 1.01) : (focusP < 1 ? (1.09 - 0.08 * focusP) : (1.01 + subP * 0.05));
              if (im) {
                if (bm.hero && bm.hero.count > 0) {
                  const cf = clipFrameSrc(bm.hero, subT);
                  if (im.__lastFi !== cf.fi || im.__lastDir !== bm.hero.dir) {
                    im.__lastFi = cf.fi;
                    im.__lastDir = bm.hero.dir;
                    im.src = cf.src;
                  }
                }
                im.style.filter = `blur(${bl}px) contrast(1.06) saturate(1.08)`;
                im.style.transform = `scale(${scF.toFixed(4)})`;
              }
              const rdot = p.querySelector(`[data-khdot="${bi}"]`);
              if (rdot) rdot.style.opacity = Math.floor(t * 2) % 2 === 0 ? '1' : '0.28';
              const rib = p.querySelector(`[data-khrib="${bi}"]`);
              if (rib) {
                const sr = animInStyle((subT - 0.14) / 0.34, 'left');
                rib.style.opacity = sr.opacity; rib.style.transform = sr.transform;
              }
            } else if (mode === 'triptych') {
              const cols = bt.cols || [];
              const anims = ['left', 'right', 'up'];
              cols.forEach((_, ci) => {
                const tc = p.querySelector(`[data-khtc="${bi}_${ci}"]`);
                const ti = p.querySelector(`[data-khti="${bi}_${ci}"]`);
                const st = animInStyle((subT - ci * 0.12) / 0.34, anims[ci % 3]);
                if (tc) {
                  tc.style.opacity = st.opacity;
                  tc.style.transform = st.transform;
                }
                if (ti) applyVideoOrPhoto(ti, bm.cols[ci], subT, segDur, ci % 2 ? 'zoomOut' : 'zoomIn');
              });
              const cc = p.querySelector(`[data-khcc="${bi}"]`);
              if (cc) {
                const scCc = animInStyle((subT - 0.32) / 0.32, 'up');
                cc.style.opacity = scCc.opacity; cc.style.transform = scCc.transform;
              }
            } else if (mode === 'splitClash') {
              const s1 = p.querySelector(`[data-khs1="${bi}"]`);
              const s2 = p.querySelector(`[data-khs2="${bi}"]`);
              const srEl = p.querySelector(`[data-khsr="${bi}"]`);
              const slsh = p.querySelector(`[data-khslash="${bi}"]`);
              const tWipe = bt.wipeAt ? cues.resolve(bt.wipeAt, t0 + 0.32) : (t0 + 0.22);
              const wp = easeOut((t - tWipe) / 0.38);
              const shiftX = ((1 - wp) * 1050).toFixed(1);
              if (srEl) srEl.style.transform = `translateX(${shiftX}px)`;
              if (slsh) slsh.style.transform = `translateX(${shiftX}px)`;
              if (s1) applyVideoOrPhoto(s1, bm.left, subT, segDur, 'panRight');
              if (s2) applyVideoOrPhoto(s2, bm.right, subT, segDur, 'zoomIn');
              const ll = p.querySelector(`[data-khsl="${bi}"]`);
              const rl = p.querySelector(`[data-khsrl="${bi}"]`);
              if (ll) { const aL = animInStyle(subT / 0.30, 'left'); ll.style.opacity = aL.opacity; ll.style.transform = aL.transform; }
              if (rl) { const aR = animInStyle((t - tWipe - 0.1) / 0.30, 'right'); rl.style.opacity = aR.opacity; rl.style.transform = aR.transform; }
              const cc = p.querySelector(`[data-khcc="${bi}"]`);
              if (cc) { const aC = animInStyle((t - tWipe - 0.25) / 0.30, 'pop', 'translate(-50%, -50%)'); cc.style.opacity = aC.opacity; cc.style.transform = aC.transform; }
            } else if (mode === 'counterCrash') {
              const numEl = p.querySelector(`[data-khnum="${bi}"]`);
              const bdgEl = p.querySelector(`[data-khbadge="${bi}"]`);
              const pathEl = p.querySelector(`[data-khpath="${bi}"]`);
              const dotEl = p.querySelector(`[data-khdot="${bi}"]`);
              const gridEl = p.querySelector('.cb-dark-grid-svg');
              const bgEl = p.querySelector('.cb-blur-bg');
              const bgV = p.querySelector(`[data-khbgv="${bi}"]`);
              if (bgV && bm.bg) applyVideoOrPhoto(bgV, bm.bg, subT, segDur, 'zoomIn');
              const cp = easeOut((subT - 0.10) / Math.max(0.8, segDur * 0.72));
              const v0 = Number(bt.fromVal ?? 200), v1 = Number(bt.toVal ?? 36);
              const rawNum = v0 + (v1 - v0) * cp;
              const signPrefix = (v0 > 0 && v1 < 0 && rawNum > 0.05) ? '+' : '';
              const curV = signPrefix + rawNum.toFixed(Math.abs(v1) < 200 ? 1 : 0).replace('.', ',');
              if (numEl) {
                numEl.textContent = `${curV} ${bt.unit || 'TRIỆU USD'}`;
                numEl.style.color = cp < 0.35 ? '#4ade80' : (cp < 0.72 ? '#f59e0b' : '#ef4444');
              }
              if (pathEl) pathEl.setAttribute('stroke-dashoffset', (1720 * (1 - cp)).toFixed(1));
              if (dotEl) {
                dotEl.setAttribute('opacity', clamp((cp - 0.80) / 0.20, 0, 1).toFixed(2));
                dotEl.setAttribute('r', (18 + 5 * Math.abs(Math.sin(subT * 4.5))).toFixed(1));
              }
              if (bdgEl) {
                const sb = animInStyle((cp - 0.55) / 0.32, 'pop');
                const pulse = cp >= 0.9 ? (1.0 + 0.03 * Math.sin(subT * 5.0)) : 1.0;
                bdgEl.style.opacity = sb.opacity;
                bdgEl.style.transform = `${sb.transform} scale(${pulse.toFixed(4)})`;
              }
              if (gridEl) gridEl.style.transform = `scale(${(1.02 + subP * 0.12).toFixed(4)}) translateX(${(Math.sin(subT * 0.9) * 32).toFixed(1)}px)`;
              if (bgEl && !bgV) bgEl.style.transform = `scale(${(1.06 + subP * 0.10).toFixed(4)})`;
            } else if (mode === 'crisisStamp') {
              const im = p.querySelector(`[data-khero="${bi}"]`);
              if (im) applyVideoOrPhoto(im, bm.hero, subT, segDur, 'zoomIn');
              const tSt = bt.stampAt ? cues.resolve(bt.stampAt, t0 + 0.12) : (t0 + 0.10);
              const dtSt = t - tSt;
              const stampEl = p.querySelector(`[data-khstamp="${bi}"]`);
              const shakeEl = p.querySelector(`[data-khshake="${bi}"]`);
              const subEl = p.querySelector(`[data-khsub="${bi}"]`);
              if (stampEl) {
                const sp = clamp(dtSt / 0.24, 0, 1);
                if (sp <= 0) { stampEl.style.opacity = '0'; }
                else {
                  const scS = 2.1 - 1.1 * easeOut(sp);
                  stampEl.style.opacity = Math.min(1, sp * 3).toFixed(2);
                  stampEl.style.transform = `translate(-50%, -50%) rotate(-5deg) scale(${scS.toFixed(3)})`;
                }
              }
              if (shakeEl && dtSt > 0.16 && dtSt < 0.42) {
                const k = 1 - (dtSt - 0.16) / 0.26;
                const sx = Math.sin(dtSt * 95) * 9 * k;
                const sy = Math.cos(dtSt * 110) * 6 * k;
                shakeEl.style.transform = `translate(${sx.toFixed(1)}px, ${sy.toFixed(1)}px)`;
              } else if (shakeEl) {
                shakeEl.style.transform = '';
              }
              if (subEl) {
                const ss = animInStyle((dtSt - 0.22) / 0.28, 'up', 'translate(-50%, -50%)');
                subEl.style.opacity = ss.opacity; subEl.style.transform = ss.transform;
              }
            }
          });
        },
      };
    },

    /** 27. v6.2 Main Thesis / Key Statement & Quote Scene (Y4HSdGsWi20 32.0s & 56.5s — 'hiển thị câu chính lên') */
    statementCard(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const isPortrait = sc.mode === 'portrait' || (!sc.mode && Boolean(sc.photo || (sc.video && sc.bgPhoto)));
      const bgVidRef = sc.bgVideo || (!isPortrait ? sc.video : null);
      const bgMeta = resolveClipMeta(bgVidRef, sc.bgClipStart ?? sc.clipStart, sc.bgClipEnd ?? sc.clipEnd);
      const portMeta = isPortrait ? resolveClipMeta(sc.video, sc.clipStart, sc.clipEnd) : null;
      const boxCls = ['cb-stmt-box', sc.theme === 'paper' ? 'paper' : '', sc.tone || ''].filter(Boolean).join(' ');
      const blurCls = (sc.bgBlur || isPortrait) ? ' blurred' : '';

      let bgHtml = '';
      if (bgMeta || sc.bgPhoto || (!isPortrait && sc.photo)) {
        const bSrc = mediaInitSrc(sc.bgPhoto || sc.photo, bgVidRef, sc.bgClipStart ?? sc.clipStart, sc.bgClipEnd ?? sc.clipEnd);
        bgHtml = `<img class="cb-stmt-bg-img${blurCls}" data-role="bgImg" src="${bSrc}" alt=""><div class="cb-stmt-wash"></div>`;
      } else {
        bgHtml = `<div class="cb-dark-stage">${darkBokehSvg()}${darkGridSvg()}</div>`;
      }

      const portHtml = isPortrait
        ? `<div class="cb-stmt-portrait" data-role="port">
            <img data-role="portImg" src="${mediaInitSrc(sc.photo || sc.bgPhoto, sc.video, sc.clipStart, sc.clipEnd)}" alt="">
            ${sc.photoCaption ? `<div class="cb-ed-capbar">${esc(sc.photoCaption)}</div>` : ''}
            ${sourceTagHtml(sc.sourceTag)}
          </div>`
        : '';

      node.innerHTML = `
        ${bgHtml}
        <div class="cb-stmt-stage${isPortrait ? ' portrait' : ''}">
          ${portHtml}
          <div class="${boxCls}" data-role="box">
            ${sc.kicker ? `<div class="cb-stmt-kicker">${esc(sc.kicker)}</div>` : ''}
            ${sc.quoteStyle ? `<div class="cb-stmt-qmark" data-bg-decor="1">“</div>` : ''}
            <div class="cb-stmt-text">${renderNewsMarkup(sc.text || sc.headline || '')}</div>
            ${sc.sub ? `<div class="cb-stmt-sub" data-role="sub">${esc(sc.sub)}</div>` : ''}
          </div>
        </div>
        ${!isPortrait ? sourceTagHtml(sc.sourceTag) : ''}`;

      const bgImg = node.querySelector('[data-role="bgImg"]');
      const portEl = node.querySelector('[data-role="port"]');
      const portImg = node.querySelector('[data-role="portImg"]');
      const boxEl = node.querySelector('[data-role="box"]');
      const subEl = node.querySelector('[data-role="sub"]');
      const hls = Array.from(node.querySelectorAll('.cb-hl'));
      const ovals = Array.from(node.querySelectorAll('.cb-oval'));
      const zooms = Array.from(node.querySelectorAll('.cb-zoom-pill'));

      return {
        node,
        render(t, localT, dur, cues) {
          const pDur = clamp(localT / Math.max(1, dur), 0, 1);
          if (bgImg) {
            if (bgMeta) applyVideoOrPhoto(bgImg, bgMeta, localT, Math.max(1, dur), 'zoomIn');
            else bgImg.style.transform = `scale(${(1.04 + pDur * 0.08).toFixed(4)})`;
          }
          if (portEl) {
            const sp = animInStyle(localT / 0.36, 'left');
            portEl.style.opacity = sp.opacity;
            portEl.style.transform = sp.transform;
            if (portImg) applyVideoOrPhoto(portImg, portMeta, localT, Math.max(1, dur), 'zoomIn');
          }
          const sb = animInStyle((localT - (isPortrait ? 0.14 : 0.06)) / 0.38, isPortrait ? 'right' : 'up');
          boxEl.style.opacity = sb.opacity;
          boxEl.style.transform = `${sb.transform} scale(${(0.992 + pDur * 0.022).toFixed(4)})`;

          if (subEl) {
            const rawTs = sc.subAt ? cues.resolve(sc.subAt, sc._tStart + Math.min(1.2, dur * 0.30)) : (sc._tStart + Math.min(0.85, dur * 0.24));
            const ts = Math.min(rawTs, sc._tStart + dur * 0.42);
            const ss = animInStyle((t - ts) / 0.34, 'up');
            subEl.style.opacity = ss.opacity;
            subEl.style.transform = ss.transform;
          }

          hls.forEach((el, idx) => {
            const t0 = sc._tStart + 0.55 + idx * 0.95;
            el.style.backgroundSize = `${(easeOut((t - t0) / 0.72) * 100).toFixed(1)}% 92%`;
          });
          ovals.forEach((el, idx) => {
            const t0 = sc._tStart + 0.85 + idx * 0.95;
            const ell = el.querySelector('rect, ellipse');
            if (ell) ell.style.strokeDashoffset = (560 * (1 - easeOut((t - t0) / 0.62))).toFixed(1);
          });
          zooms.forEach((el, idx) => {
            const t0 = sc._tStart + 0.85 + idx * 0.95;
            const pz = easeBack((t - t0) / 0.34);
            el.style.transform = `scale(${(1.0 + pz * 0.06).toFixed(3)})`;
          });
        },
      };
    },

    /** 28. v6.5 StoryCanvas — Illustrated Cold-Open Deck, Multi-Sentence Progressive Flow & Blueprint Anatomy */
    storyCanvas(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const mode = sc.mode || 'stageSwitch';
      const theme = sc.theme || 'warmPaper';

      const bgHtml = theme === 'blueprint'
        ? `<div class="cb-sc-blueprint"></div>`
        : (theme === 'darkStage'
          ? `<div class="cb-dark-stage">${darkBokehSvg()}${darkGridSvg()}</div>`
          : makeBackdrop(Object.assign({ paperDollar: theme === 'warmPaper' && !sc.bgPhoto }, sc)));

      function renderVisualSlot(cfg, slotCls, imgAttr) {
        if (!cfg) return '';
        if (cfg.icon) {
          return `<div class="${slotCls}">${window.CaibatArt.iconSvg(cfg.icon, cfg.iconSize || 235, cfg.iconTag || '')}</div>`;
        }
        if (cfg.photo || cfg.video) {
          const [fx, fy] = getVisionFocal(cfg.video || cfg.photo, cfg.focal);
          const vref = String(cfg.video || cfg.photo).split('/').pop();
          return `<div class="${slotCls}"><img ${imgAttr} data-vref="${esc(vref)}" style="object-position:${fx}% ${fy}%;transform-origin:${fx}% ${fy}%" src="${mediaInitSrc(cfg.photo, cfg.video, cfg.clipStart, cfg.clipEnd)}" alt="">${sourceTagHtml(cfg.sourceTag)}</div>`;
        }
        return '';
      }

      // --- MODE A: stageSwitch (Kinetic Multi-Stage Illustrated & Photographic Storyboard) ---
      if (mode === 'stageSwitch') {
        const stages = sc.stages || [];
        const stMetas = stages.map(sg => ({
          left: resolveClipMeta(sg.leftVideo, sg.leftClipStart, sg.leftClipEnd),
          right: resolveClipMeta(sg.rightVideo, sg.rightClipStart, sg.rightClipEnd),
          main: resolveClipMeta(sg.video, sg.clipStart, sg.clipEnd),
        }));

        const topBar = sc.header
          ? `<div class="cb-sc-topbar">
              <div class="cb-sc-kicker-pill">${esc(sc.header)}</div>
              <div class="cb-sc-dots">${stages.map((_, i) => `<div class="cb-sc-dot" data-scdot="${i}"></div>`).join('')}</div>
            </div>`
          : '';

        const stagesHtml = stages.map((sg, si) => {
          const lay = sg.layout || 'duel';
          const cardTheme = (theme === 'blueprint' || theme === 'darkStage' || sg.darkCards) ? ' dark' : '';
          if (lay === 'counter') {
            const leftCfg = { icon: sg.icon, iconSize: sg.iconSize || 270, iconTag: sg.iconTag, photo: sg.photo, video: sg.video, clipStart: sg.clipStart, clipEnd: sg.clipEnd, sourceTag: sg.sourceTag, focal: sg.focal };
            const initNum = sg.displayVal !== undefined
              ? String(sg.displayVal)
              : (sg.toVal !== undefined
                ? (sg.decimals ? Number(sg.toVal).toFixed(sg.decimals).replace('.', ',') : Math.round(Number(sg.toVal)).toLocaleString('vi-VN'))
                : '');
            return `<div class="cb-sc-stage" data-scstg="${si}" style="display:none">
              <div class="cb-sc-counter-row">
                <div class="cb-sc-vcard${cardTheme} ${sg.tone || 'gold'}" data-scvc="${si}_0" style="width:520px;height:460px">
                  ${renderVisualSlot(leftCfg, 'cb-sc-vmedia', `data-scimg="${si}_m"`)}
                  ${sg.leftLabel ? `<div class="cb-sc-vtag">${esc(sg.leftLabel)}</div>` : ''}
                </div>
                <div class="cb-sc-counter-box" data-scbox="${si}">
                  ${sg.kicker ? `<div class="cb-sc-rib-kick">${esc(sg.kicker)}</div>` : ''}
                  <div class="cb-sc-big-num ${sg.numTone || ''}" data-scnum="${si}">${esc(sg.prefix || '')}${esc(initNum)} ${esc(sg.unit || '')}</div>
                  <div class="cb-sc-rib-head">${renderNewsMarkup(sg.headline || '')}</div>
                  ${sg.sub ? `<div style="margin-top:14px;font-size:22px;font-weight:600;color:#cbd5e1">${esc(sg.sub)}</div>` : ''}
                </div>
              </div>
            </div>`;
          }
          if (lay === 'stamp') {
            const mainCfg = { icon: sg.icon, iconSize: sg.iconSize || 260, iconTag: sg.iconTag, photo: sg.photo, video: sg.video, clipStart: sg.clipStart, clipEnd: sg.clipEnd, sourceTag: sg.sourceTag, focal: sg.focal };
            return `<div class="cb-sc-stage" data-scstg="${si}" style="display:none">
              <div class="cb-sc-counter-row" data-scshake="${si}">
                <div class="cb-sc-vcard${cardTheme} ${sg.tone || 'red'}" data-scvc="${si}_0" style="width:580px;height:470px">
                  ${renderVisualSlot(mainCfg, 'cb-sc-vmedia', `data-scimg="${si}_m"`)}
                  ${sg.photoCaption ? `<div class="cb-sc-vtag">${esc(sg.photoCaption)}</div>` : ''}
                </div>
                <div class="cb-sc-counter-box" data-scbox="${si}" style="border-left-color:#ef4444;position:relative">
                  ${sg.kicker ? `<div class="cb-sc-rib-kick">${esc(sg.kicker)}</div>` : ''}
                  <div class="cb-sc-rib-head" style="font-size:38px">${renderNewsMarkup(sg.headline || '')}</div>
                  ${sg.sub ? `<div style="margin-top:16px;font-size:23px;font-weight:600;color:#e2e8f0">${esc(sg.sub)}</div>` : ''}
                  ${sg.stamp ? `<div class="cb-tbl-stamp" data-scstamp="${si}" style="margin-top:24px;display:inline-block;background:#dc2626;color:#ffffff;border-color:#ffd400">${esc(sg.stamp)}</div>` : ''}
                </div>
              </div>
            </div>`;
          }
          // Default: 'duel' (Left Illustrated/Photo Card [op] Right Illustrated/Photo Card + Bottom Ribbon)
          const lCfg = { icon: sg.leftIcon, iconSize: sg.leftIconSize || 235, iconTag: sg.leftIconTag, photo: sg.leftPhoto, video: sg.leftVideo, clipStart: sg.leftClipStart, clipEnd: sg.leftClipEnd, sourceTag: sg.leftSourceTag, focal: sg.leftFocal };
          const rCfg = { icon: sg.rightIcon, iconSize: sg.rightIconSize || 235, iconTag: sg.rightIconTag, photo: sg.rightPhoto, video: sg.rightVideo, clipStart: sg.rightClipStart, clipEnd: sg.rightClipEnd, sourceTag: sg.rightSourceTag, focal: sg.rightFocal };
          return `<div class="cb-sc-stage" data-scstg="${si}" style="display:none">
            <div class="cb-sc-duel-row">
              <div class="cb-sc-vcard${cardTheme} ${sg.leftTone || 'gold'}" data-scvc="${si}_L">
                ${renderVisualSlot(lCfg, 'cb-sc-vmedia', `data-scimg="${si}_L"`)}
                ${sg.leftLabel ? `<div class="cb-sc-vtag">${esc(sg.leftLabel)}</div>` : ''}
                ${sg.leftSub ? `<div class="cb-sc-vsub">${esc(sg.leftSub)}</div>` : ''}
              </div>
              <div class="cb-sc-op ${sg.opTone || ''}" data-scop="${si}">${esc(sg.operator || '→')}</div>
              <div class="cb-sc-vcard${cardTheme} ${sg.rightTone || 'blue'}" data-scvc="${si}_R">
                ${renderVisualSlot(rCfg, 'cb-sc-vmedia', `data-scimg="${si}_R"`)}
                ${sg.rightLabel ? `<div class="cb-sc-vtag">${esc(sg.rightLabel)}</div>` : ''}
                ${sg.rightSub ? `<div class="cb-sc-vsub">${esc(sg.rightSub)}</div>` : ''}
              </div>
            </div>
            ${sg.headline ? `<div class="cb-sc-ribbon ${sg.ribbonTone || ''}" data-scrib="${si}">
              ${sg.kicker ? `<div class="cb-sc-rib-kick">${esc(sg.kicker)}</div>` : ''}
              <div class="cb-sc-rib-head">${renderNewsMarkup(sg.headline)}</div>
            </div>` : ''}
          </div>`;
        }).join('');

        node.innerHTML = `${bgHtml}${topBar}${stagesHtml}`;
        const stgEls = Array.from(node.querySelectorAll('[data-scstg]'));
        const dotEls = Array.from(node.querySelectorAll('[data-scdot]'));
        const drift = node.querySelector('[data-role="drift"]');

        return {
          node,
          render(t, localT, dur, cues) {
            if (drift) drift.style.transform = `rotate(22deg) translate(${(-(localT * 24) % 420).toFixed(1)}px, 0px)`;
            if (!stgEls.length) return;
            const times = stages.map((sg, i) =>
              sg.at !== undefined ? cues.resolve(sg.at, sc._tStart + (i * dur) / stages.length) : (sc._tStart + (i * dur) / stages.length)
            );
            let curIdx = 0;
            for (let i = 0; i < times.length; i++) {
              if (t >= times[i]) curIdx = i;
            }
            dotEls.forEach((d, i) => {
              d.className = 'cb-sc-dot' + (i === curIdx ? ' active' : (i < curIdx ? ' done' : ' future'));
            });
            const t0 = times[curIdx];
            const t1 = curIdx + 1 < times.length ? times[curIdx + 1] : sc._tEnd;
            const segDur = Math.max(0.5, t1 - t0);
            const subT = Math.max(0, t - t0);

            stgEls.forEach((el, si) => {
              if (si !== curIdx) { el.style.display = 'none'; return; }
              el.style.display = 'flex';
              const sg = stages[si];
              const sm = stMetas[si];
              const lay = sg.layout || 'duel';

              if (lay === 'counter') {
                const vc = el.querySelector(`[data-scvc="${si}_0"]`);
                const bx = el.querySelector(`[data-scbox="${si}"]`);
                const nm = el.querySelector(`[data-scnum="${si}"]`);
                const im = el.querySelector(`[data-scimg="${si}_m"]`);
                if (vc) { const s1 = animInStyle(subT / 0.34, 'left'); vc.style.opacity = s1.opacity; vc.style.transform = `${s1.transform} translateY(${(Math.sin(subT * 2.8) * 5).toFixed(1)}px)`; }
                if (bx) { const s2 = animInStyle((subT - 0.12) / 0.36, 'right'); bx.style.opacity = s2.opacity; bx.style.transform = s2.transform; }
                if (im) applyVideoOrPhoto(im, sm.main, subT, segDur, 'zoomIn', sg.photo, sg.focal);
                if (nm && sg.fromVal !== undefined && sg.toVal !== undefined) {
                  const cp = easeOut((subT - 0.12) / Math.max(0.75, Math.min(1.8, segDur * 0.62)));
                  const v0 = Number(sg.fromVal), v1 = Number(sg.toVal);
                  const val = v0 + (v1 - v0) * cp;
                  const fmt = sg.decimals ? val.toFixed(sg.decimals).replace('.', ',') : Math.round(val).toLocaleString('vi-VN');
                  nm.textContent = `${sg.prefix || ''}${fmt} ${sg.unit || ''}`.trim();
                }
              } else if (lay === 'stamp') {
                const vc = el.querySelector(`[data-scvc="${si}_0"]`);
                const bx = el.querySelector(`[data-scbox="${si}"]`);
                const stp = el.querySelector(`[data-scstamp="${si}"]`);
                const shk = el.querySelector(`[data-scshake="${si}"]`);
                const im = el.querySelector(`[data-scimg="${si}_m"]`);
                if (vc) { const s1 = animInStyle(subT / 0.32, 'left'); vc.style.opacity = s1.opacity; vc.style.transform = s1.transform; }
                if (bx) { const s2 = animInStyle((subT - 0.10) / 0.34, 'right'); bx.style.opacity = s2.opacity; bx.style.transform = s2.transform; }
                if (im) applyVideoOrPhoto(im, sm.main, subT, segDur, 'zoomIn', sg.photo, sg.focal);
                const dtSt = subT - (sg.stampDelay ?? 0.32);
                if (stp) {
                  const sp = clamp(dtSt / 0.24, 0, 1);
                  stp.style.opacity = sp <= 0 ? '0' : Math.min(1, sp * 3).toFixed(2);
                  stp.style.transform = `rotate(-4deg) scale(${(2.0 - 1.0 * easeOut(sp)).toFixed(3)})`;
                }
                if (shk && dtSt > 0.14 && dtSt < 0.38) {
                  const k = 1 - (dtSt - 0.14) / 0.24;
                  shk.style.transform = `translate(${(Math.sin(dtSt * 95) * 8 * k).toFixed(1)}px, ${(Math.cos(dtSt * 110) * 5 * k).toFixed(1)}px)`;
                } else if (shk) {
                  shk.style.transform = '';
                }
              } else {
                const vL = el.querySelector(`[data-scvc="${si}_L"]`);
                const vR = el.querySelector(`[data-scvc="${si}_R"]`);
                const op = el.querySelector(`[data-scop="${si}"]`);
                const rb = el.querySelector(`[data-scrib="${si}"]`);
                const imL = el.querySelector(`[data-scimg="${si}_L"]`);
                const imR = el.querySelector(`[data-scimg="${si}_R"]`);
                if (vL) { const sL = animInStyle(subT / 0.32, 'left'); vL.style.opacity = sL.opacity; vL.style.transform = `${sL.transform} translateY(${(Math.sin(subT * 2.6) * 4).toFixed(1)}px)`; }
                const rCueT = sg.rightAt ? Math.min(cues.resolve(sg.rightAt, t0 + Math.min(1.0, segDur * 0.36)), t1 - 0.50) : (t0 + Math.min(0.95, segDur * 0.34));
                const dtR = t - rCueT;
                if (dtR <= 0) {
                  if (op) { op.style.opacity = '0'; op.style.visibility = 'hidden'; }
                  if (vR) { vR.style.opacity = '0'; vR.style.visibility = 'hidden'; }
                } else {
                  if (op) { op.style.visibility = 'visible'; const sO = animInStyle(dtR / 0.26, 'pop'); op.style.opacity = sO.opacity; op.style.transform = sO.transform; }
                  if (vR) { vR.style.visibility = 'visible'; const sR = animInStyle((dtR - 0.08) / 0.32, 'right'); vR.style.opacity = sR.opacity; vR.style.transform = `${sR.transform} translateY(${(Math.cos(subT * 2.6) * 4).toFixed(1)}px)`; }
                }
                const rbDelay = Math.max(0.32, rCueT - t0 + 0.14);
                if (rb) {
                  if (subT < rbDelay) { rb.style.opacity = '0'; rb.style.visibility = 'hidden'; }
                  else { rb.style.visibility = 'visible'; const sB = animInStyle((subT - rbDelay) / 0.32, 'up'); rb.style.opacity = sB.opacity; rb.style.transform = sB.transform; }
                }
                if (imL) applyVideoOrPhoto(imL, sm.left, subT, segDur, 'zoomIn', sg.leftPhoto, sg.leftFocal);
                if (imR && dtR > 0) applyVideoOrPhoto(imR, sm.right, dtR, segDur, 'zoomOut', sg.rightPhoto, sg.rightFocal);
              }

              // Animate inline [[hl:...]] & [[oval:...]] inside active stage
              el.querySelectorAll('.cb-hl').forEach((hl, hi) => {
                hl.style.backgroundSize = `${(easeOut((subT - 0.35 - hi * 0.35) / 0.55) * 100).toFixed(1)}% 92%`;
              });
              el.querySelectorAll('.cb-oval rect, .cb-oval ellipse').forEach((ov, oi) => {
                ov.style.strokeDashoffset = (560 * (1 - easeOut((subT - 0.45 - oi * 0.35) / 0.52))).toFixed(1);
              });
            });
          },
        };
      }

      // --- MODE B: anatomyBoard (Technical Blueprint Centerpiece + 4 Timed Callouts Across Multiple Sentences) ---
      if (mode === 'anatomyBoard') {
        const callouts = (sc.callouts || []).slice(0, 4);
        const cMeta = resolveClipMeta(sc.centerVideo, sc.clipStart, sc.clipEnd);
        const centerCfg = { icon: sc.centerIcon, iconSize: sc.centerIconSize || 275, iconTag: sc.centerIconTag, photo: sc.centerPhoto, video: sc.centerVideo, clipStart: sc.clipStart, clipEnd: sc.clipEnd, sourceTag: sc.sourceTag, focal: sc.focal };
        const leftCalls = callouts.slice(0, 2);
        const rightCalls = callouts.slice(2, 4);

        const renderCall = (c, idx) => `
          <div class="cb-sc-callout ${c.tone || ''}" data-sccall="${idx}">
            ${c.badge ? `<div class="cb-sc-pbadge" style="margin-bottom:10px">${esc(c.badge)}</div>` : ''}
            <div class="cb-sc-ptitle" style="font-size:25px">${esc(c.title || '')}</div>
            <div class="cb-sc-pdesc">${renderNewsMarkup(c.detail || '')}</div>
          </div>`;

        node.innerHTML = `
          ${bgHtml}
          ${sc.title ? `<div class="cb-date-header"><div class="cb-pill lg yellow">${esc(sc.title)}</div></div>` : ''}
          <div class="cb-sc-anat-grid">
            <div class="cb-sc-anat-col">${leftCalls.map((c, i) => renderCall(c, i)).join('')}</div>
            <div class="cb-sc-anat-center" data-role="center">
              ${sc.centerKicker ? `<div class="cb-sc-rib-kick">${esc(sc.centerKicker)}</div>` : ''}
              ${renderVisualSlot(centerCfg, 'cb-sc-vmedia', 'data-role="cimg"')}
              ${sc.centerTitle ? `<div class="cb-sc-vtag" style="font-size:27px;color:#ffd400">${esc(sc.centerTitle)}</div>` : ''}
              ${sc.centerSub ? `<div class="cb-sc-vsub" style="color:#cbd5e1">${esc(sc.centerSub)}</div>` : ''}
            </div>
            <div class="cb-sc-anat-col">${rightCalls.map((c, i) => renderCall(c, i + 2)).join('')}</div>
          </div>
          ${sc.takeaway ? `<div class="cb-node" data-role="tk" style="left:960px;top:996px;z-index:28"><div class="cb-pill lg yellow">${esc(sc.takeaway)}</div></div>` : ''}`;

        const centerEl = node.querySelector('[data-role="center"]');
        const cImg = node.querySelector('[data-role="cimg"]');
        const callEls = Array.from(node.querySelectorAll('[data-sccall]'));
        const tkEl = node.querySelector('[data-role="tk"]');

        return {
          node,
          render(t, localT, dur, cues) {
            const scIn = animInStyle(localT / 0.42, 'pop');
            centerEl.style.opacity = scIn.opacity;
            centerEl.style.transform = `${scIn.transform} translateY(${(Math.sin(localT * 2.0) * 4).toFixed(1)}px)`;
            if (cImg) applyVideoOrPhoto(cImg, cMeta, localT, dur, 'zoomIn', sc.centerPhoto, sc.focal);

            const times = callouts.map((c, i) => {
              const defT = sc._tStart + 0.35 + i * ((dur * 0.72) / Math.max(1, callouts.length));
              const rawT = c.at ? cues.resolve(c.at, defT) : defT;
              return Math.min(rawT, sc._tEnd - 0.55);
            });
            let activeIdx = -1;
            for (let i = 0; i < times.length; i++) {
              if (t >= times[i]) activeIdx = i;
            }
            callEls.forEach((el, i) => {
              const dt = t - times[i];
              if (dt < 0) {
                el.style.opacity = '0';
                el.style.visibility = 'hidden';
                el.style.transform = 'scale(0.94)';
                el.classList.remove('is-active');
              } else {
                el.style.visibility = 'visible';
                const st = animInStyle(dt / 0.36, i < 2 ? 'left' : 'right');
                el.style.opacity = st.opacity;
                el.style.transform = `${st.transform} scale(${i === activeIdx ? '1.03' : '1.00'})`;
                if (i === activeIdx) el.classList.add('is-active'); else el.classList.remove('is-active');
                el.querySelectorAll('.cb-hl').forEach(hl => {
                  hl.style.backgroundSize = `${(easeOut((dt - 0.25) / 0.55) * 100).toFixed(1)}% 92%`;
                });
                el.querySelectorAll('.cb-oval rect').forEach(ov => {
                  ov.style.strokeDashoffset = (560 * (1 - easeOut((dt - 0.35) / 0.52))).toFixed(1);
                });
              }
            });
            if (tkEl) {
              const lastC = times.length ? times[times.length - 1] : sc._tStart;
              const rawTk = sc.takeawayAt ? cues.resolve(sc.takeawayAt, lastC + 0.55) : Math.max(lastC + 0.55, sc._tStart + dur * 0.78);
              const ttk = Math.min(rawTk, sc._tEnd - 0.50);
              if (t < ttk) {
                tkEl.style.opacity = '0';
                tkEl.style.visibility = 'hidden';
              } else {
                tkEl.style.visibility = 'visible';
                const stk = animInStyle((t - ttk) / 0.36, 'up', 'translate(-50%, -50%)');
                tkEl.style.opacity = stk.opacity; tkEl.style.transform = stk.transform;
              }
            }
          },
        };
      }

      // --- MODE C: progressiveFlow (Multi-Sentence Living Board Building Left-to-Right Across 3-5 Sentences!) ---
      const phases = (sc.phases || []).slice(0, 4);
      const pMetas = phases.map(ph => resolveClipMeta(ph.video, ph.clipStart, ph.clipEnd));
      const darkCls = (theme === 'blueprint' || theme === 'darkStage' || sc.darkCards) ? ' dark' : '';

      const flowHtml = phases.map((ph, i) => {
        const pCfg = { icon: ph.icon, iconSize: ph.iconSize || 175, iconTag: ph.iconTag, photo: ph.photo, video: ph.video, clipStart: ph.clipStart, clipEnd: ph.clipEnd, sourceTag: ph.sourceTag, focal: ph.focal };
        const arr = i < phases.length - 1 ? `<div class="cb-sc-farrow" data-scfarr="${i}">→</div>` : '';
        return `
          <div class="cb-sc-phase${darkCls} ${ph.tone || ''}" data-scph="${i}">
            ${ph.badge ? `<div class="cb-sc-pbadge">${esc(ph.badge)}</div>` : ''}
            ${renderVisualSlot(pCfg, 'cb-sc-pvis', `data-scpimg="${i}"`)}
            <div class="cb-sc-ptitle">${esc(ph.title || '')}</div>
            <div class="cb-sc-pdesc">${renderNewsMarkup(ph.detail || '')}</div>
          </div>${arr}`;
      }).join('');

      node.innerHTML = `
        ${bgHtml}
        ${sc.title ? `<div class="cb-date-header"><div class="cb-pill lg ${theme === 'warmPaper' ? '' : 'yellow'}">${esc(sc.title)}</div></div>` : ''}
        <div class="cb-sc-flow-wrap">${flowHtml}</div>
        ${sc.takeaway ? `<div class="cb-node" data-role="tk" style="left:960px;top:996px;z-index:28"><div class="cb-pill lg ${sc.takeawayTone || 'yellow'}">${esc(sc.takeaway)}</div></div>` : ''}`;

      const phEls = Array.from(node.querySelectorAll('[data-scph]'));
      const arrEls = Array.from(node.querySelectorAll('[data-scfarr]'));
      const tkEl = node.querySelector('[data-role="tk"]');
      const drift = node.querySelector('[data-role="drift"]');

      return {
        node,
        render(t, localT, dur, cues) {
          if (drift) drift.style.transform = `rotate(22deg) translate(${(-(localT * 24) % 420).toFixed(1)}px, 0px)`;
          const times = phases.map((ph, i) => {
            const defT = sc._tStart + i * ((dur * 0.72) / Math.max(1, phases.length));
            const rawT = ph.at ? cues.resolve(ph.at, defT) : defT;
            return i === 0 ? sc._tStart : Math.min(rawT, sc._tEnd - 0.55);
          });
          let activeIdx = 0;
          for (let i = 0; i < times.length; i++) {
            if (t >= times[i]) activeIdx = i;
          }
          phEls.forEach((el, i) => {
            const dt = t - times[i];
            const im = el.querySelector(`[data-scpimg="${i}"]`);
            if (dt < 0) {
              // v6.7 ZERO-SPOILER: Unspoken future phases stay 100% unrendered (never pre-listed or ghosted!)
              el.style.display = 'none';
              el.style.opacity = '0';
              el.classList.remove('is-active');
            } else {
              el.style.display = 'flex';
              const st = animInStyle(dt / 0.36, i === 0 ? 'up' : 'right');
              const lift = i === activeIdx ? ` scale(1.025) translateY(${(Math.sin(localT * 2.5) * 3.5).toFixed(1)}px)` : ' scale(0.995)';
              el.style.opacity = st.opacity;
              el.style.transform = st.transform + lift;
              if (i === activeIdx) el.classList.add('is-active'); else el.classList.remove('is-active');
              if (im) applyVideoOrPhoto(im, pMetas[i], Math.max(0, dt), Math.max(1.5, dur / phases.length), 'zoomIn', phases[i].photo, phases[i].focal);
              el.querySelectorAll('.cb-hl').forEach(hl => {
                hl.style.backgroundSize = `${(easeOut((dt - 0.25) / 0.55) * 100).toFixed(1)}% 92%`;
              });
              el.querySelectorAll('.cb-oval rect').forEach(ov => {
                ov.style.strokeDashoffset = (560 * (1 - easeOut((dt - 0.35) / 0.52))).toFixed(1);
              });
            }
          });
          arrEls.forEach((ar, i) => {
            const dt = t - times[i + 1];
            if (dt < 0) {
              ar.style.display = 'none';
              ar.style.opacity = '0';
            } else {
              ar.style.display = 'block';
              ar.style.opacity = clamp(dt / 0.26, 0, 1).toFixed(2);
              ar.style.transform = `scale(${(0.88 + 0.12 * easeBack(clamp(dt / 0.3, 0, 1))).toFixed(3)})`;
            }
          });
          if (tkEl) {
            const lastP = times.length ? times[times.length - 1] : sc._tStart;
            const rawTk = sc.takeawayAt ? cues.resolve(sc.takeawayAt, lastP + 0.60) : Math.max(lastP + 0.60, sc._tStart + dur * 0.78);
            const ttk = Math.min(rawTk, sc._tEnd - 0.50);
            if (t < ttk) {
              tkEl.style.opacity = '0';
              tkEl.style.visibility = 'hidden';
            } else {
              tkEl.style.visibility = 'visible';
              const stk = animInStyle((t - ttk) / 0.36, 'up', 'translate(-50%, -50%)');
              tkEl.style.opacity = stk.opacity; tkEl.style.transform = stk.transform;
            }
          }
        },
      };
    },

    /** 29. v6.6 Authentic @cáibát5.0 Multi-Texture Cold-Open Montage (Calibrated to Y4HSdGsWi20, lyaSmk5zVFk, uZCXKerw_EQ, d1xw-fiMq1w, ARGEYs1TFbY) */
    caibatColdOpen(sc) {
      const node = document.createElement('div');
      node.className = 'cb-scene';
      const beats = sc.beats || [];
      const btMetas = beats.map(bt => ({
        main: resolveClipMeta(bt.video, bt.clipStart, bt.clipEnd),
        bg: resolveClipMeta(bt.bgVideo, bt.clipStart, bt.clipEnd),
        left: resolveClipMeta(bt.leftVideo, bt.clipStart, bt.clipEnd),
        right: resolveClipMeta(bt.rightVideo, bt.clipStart, bt.clipEnd),
      }));

      function buildCompItem(cfg, sideAttr, rotDeg) {
        if (!cfg) return '';
        if (cfg.icon) {
          return `<div class="cb-co-float-item" ${sideAttr}>
            ${window.CaibatArt.iconSvg(cfg.icon, cfg.size || 275, cfg.tag || '')}
            ${cfg.label ? `<div class="cb-co-item-pill">${esc(cfg.label)}</div>` : ''}
          </div>`;
        }
        if (cfg.photo || cfg.video) {
          const [fx, fy] = getVisionFocal(cfg.video || cfg.photo, cfg.focal);
          const vref = String(cfg.video || cfg.photo).split('/').pop();
          return `<div class="cb-co-float-item" ${sideAttr}>
            <div class="cb-co-polaroid" style="transform:rotate(${rotDeg}deg)">
              <img data-coimg="${sideAttr}" data-vref="${esc(vref)}" style="object-position:${fx}% ${fy}%;transform-origin:${fx}% ${fy}%" src="${mediaInitSrc(cfg.photo, cfg.video, cfg.clipStart, cfg.clipEnd)}" alt="">
              ${cfg.label ? `<div class="cb-co-polaroid-cap">${esc(cfg.label)}</div>` : ''}
            </div>
          </div>`;
        }
        return '';
      }

      const beatsHtml = beats.map((bt, bi) => {
        const mode = bt.mode || 'recShot';

        // 1. Full-Bleed Clean Documentary Shot (● REC + viewfinder + optional center metric pop pill, ZERO heavy bottom banner!)
        if (mode === 'recShot') {
          const [fx, fy] = getVisionFocal(bt.video || bt.photo, bt.focal);
          const vref = String(bt.video || bt.photo || '').split('/').pop();
          return `<div class="cb-co-beat" data-cob="${bi}">
            <img class="cb-rec-img ${bt.tone || 'natural'}" data-cohero="${bi}" data-vref="${esc(vref)}" style="object-position:${fx}% ${fy}%;transform-origin:${fx}% ${fy}%" src="${mediaInitSrc(bt.photo, bt.video, bt.clipStart, bt.clipEnd)}" alt="">
            <div class="cb-rec-vignette"></div>
            ${bt.rec !== false ? `<div class="cb-vf"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i></div>
              <div class="cb-rec-badge"><span class="cb-rec-dot" data-codot="${bi}"></span>REC</div>` : ''}
            ${bt.dateStamp ? `<div class="cb-rec-date">${esc(bt.dateStamp)}</div>` : ''}
            ${bt.metricPill ? `<div class="cb-co-metric-pill ${bt.metricTone || ''}" data-cometric="${bi}">${esc(bt.metricPill)}</div>` : ''}
            ${bt.metricSub ? `<div class="cb-co-metric-sub" data-comsub="${bi}">${esc(bt.metricSub)}</div>` : ''}
            ${sourceTagHtml(bt.sourceTag)}
          </div>`;
        }

        // 2. Soft-Blurred Real Photo Composite Stage (Borderless editorial vector + framed Polaroid pop!)
        if (mode === 'blurComposite') {
          const hasRight = Boolean(bt.rightIcon || bt.rightPhoto || bt.rightVideo);
          const leftCfg = { icon: bt.leftIcon || bt.icon, size: bt.leftSize || 280, tag: bt.leftIconTag || bt.iconTag, photo: bt.leftPhoto || bt.photo, video: bt.leftVideo, clipStart: bt.clipStart, clipEnd: bt.clipEnd, label: bt.leftLabel, focal: bt.leftFocal || bt.focal };
          const rightCfg = hasRight ? { icon: bt.rightIcon, size: bt.rightSize || 280, tag: bt.rightIconTag, photo: bt.rightPhoto, video: bt.rightVideo, clipStart: bt.clipStart, clipEnd: bt.clipEnd, label: bt.rightLabel, focal: bt.rightFocal } : null;
          return `<div class="cb-co-beat" data-cob="${bi}">
            <img class="cb-co-blur-img" data-cobg="${bi}" src="${mediaInitSrc(bt.bgPhoto || bt.leftPhoto || bt.rightPhoto, bt.bgVideo, bt.clipStart, bt.clipEnd)}" alt="">
            <div class="cb-co-blur-wash"></div>
            ${bt.topPill ? `<div class="cb-co-top-float" data-cotop="${bi}">${esc(bt.topPill)}</div>` : ''}
            <div class="cb-co-comp-row">
              ${buildCompItem(leftCfg, `data-coleft="${bi}"`, -2.0)}
              ${hasRight ? `<div class="cb-co-conn ${bt.opTone || ''}" data-coconn="${bi}">${esc(bt.operator || '→')}</div>` : ''}
              ${hasRight ? buildCompItem(rightCfg, `data-coright="${bi}"`, 2.0) : ''}
            </div>
            ${bt.pill ? `<div class="cb-co-bot-pill" data-cobot="${bi}">${renderNewsMarkup(bt.pill)}</div>` : ''}
          </div>`;
        }

        // 3. Dark Curved-Grid 3D Financial Stage (ARGEYs1TFbY 0:20 rising 3D bars + glowing counter)
        if (mode === 'darkMetric') {
          const bars = bt.bars && bt.bars.length ? bt.bars : [
            { h: 24, label: '2019' }, { h: 32, label: '2020' }, { h: 38, label: '2021' },
            { h: 52, label: '2022' }, { h: 61, label: '2023' }, { h: 76, label: '2024' },
            { h: 94, label: '2025' },
          ];
          const initFmt = bt.toVal !== undefined ? Math.round(Number(bt.toVal)).toLocaleString('vi-VN') : '';
          return `<div class="cb-co-beat" data-cob="${bi}">
            <div class="cb-dark-stage">${darkBokehSvg()}${darkGridSvg()}</div>
            <div class="cb-co-dark-wrap">
              <div class="cb-co-dark-head">
                <div class="cb-co-dark-kick">${esc(bt.kicker || 'DOANH THU KỶ LỤC')}</div>
                <div class="cb-co-dark-numrow">
                  <div class="cb-co-dark-num" data-codnum="${bi}">${esc(bt.prefix || '')}${esc(initFmt)} ${esc(bt.unit || '')}</div>
                  <div class="cb-co-dark-up">▲</div>
                </div>
                ${bt.sub ? `<div class="cb-co-dark-sub">${renderNewsMarkup(bt.sub)}</div>` : ''}
              </div>
              <div class="cb-co-bars-row">
                ${bars.map((b, j) => `<div class="cb-co-bar3d-col">
                  <div class="cb-co-bar3d" data-cobar="${bi}_${j}" style="height:${Math.max(12, Math.min(96, Number(b.h || 50)))}%"></div>
                  ${b.label ? `<div class="cb-co-bar3d-lab" data-bg-decor="1">${esc(b.label)}</div>` : ''}
                </div>`).join('')}
              </div>
            </div>
          </div>`;
        }

        // 4. Full-Screen Market-Share Donut Report with Progressive Red Ovals (uZCXKerw_EQ 0:22-0:30)
        if (mode === 'marketReport') {
          const pct = clamp(Number(bt.mainPct ?? 60), 1, 99);
          const R = 185, C = 2 * Math.PI * R;
          const mainLen = C * (pct / 100);
          const restLen = C - mainLen;
          const rows = bt.rows || [];
          return `<div class="cb-co-beat" data-cob="${bi}">
            <div class="cb-co-mkt-stage">
              <div class="cb-co-mkt-head">
                <div class="cb-co-mkt-num" data-bg-decor="1">1</div>
                <div>
                  <div class="cb-co-mkt-title">${esc(bt.title || 'Bức tranh thị phần & độ phủ thị trường')}</div>
                  ${bt.subtitle ? `<div class="cb-co-mkt-sub">${esc(bt.subtitle)}</div>` : ''}
                </div>
              </div>
              <div class="cb-co-mkt-body">
                <div class="cb-co-donut-wrap" data-codonut="${bi}">
                  <svg width="500" height="500" viewBox="0 0 500 500">
                    <circle cx="250" cy="250" r="${R}" fill="none" stroke="#84cc16" stroke-width="88" transform="rotate(-90 250 250)"/>
                    <circle data-coarc="${bi}" cx="250" cy="250" r="${R}" fill="none" stroke="#0284c7" stroke-width="88" stroke-dasharray="${mainLen.toFixed(1)} ${C.toFixed(1)}" stroke-dashoffset="${mainLen.toFixed(1)}" transform="rotate(-90 250 250)"/>
                  </svg>
                  <div class="cb-co-donut-center">
                    <div style="font-size:18px;font-weight:700;color:#64748b">${esc(bt.centerTop || 'THỊ PHẦN SỐ 1')}</div>
                    <div style="font-family:'JBM',monospace;font-size:48px;font-weight:900;color:#0284c7;line-height:1.1">${esc(pct)}%</div>
                    ${bt.centerSub ? `<div style="font-size:18px;font-weight:800;color:#0f172a;margin-top:4px">${esc(bt.centerSub)}</div>` : ''}
                  </div>
                </div>
                <div class="cb-co-mkt-rows">
                  ${rows.map((r, ri) => `<div class="cb-co-mkt-row${ri === 0 ? ' lead' : ''}" data-comrow="${bi}_${ri}">
                    <div class="cb-co-mkt-rleft">
                      <div class="cb-co-mkt-dot" style="background:${r.color || (ri === 0 ? '#0284c7' : (ri === 1 ? '#16a34a' : '#d97706'))}"></div>
                      <div class="cb-co-mkt-rlab">${esc(r.label)}</div>
                    </div>
                    <div class="cb-co-mkt-rval" style="color:${r.color || '#0284c7'}">${r.oval ? renderNewsMarkup(`[[oval:${r.value}]]`) : esc(r.value)}</div>
                  </div>`).join('')}
                </div>
              </div>
              ${bt.source ? `<div style="text-align:right;font-size:19px;font-weight:700;color:#64748b">${esc(bt.source)}</div>` : ''}
            </div>
          </div>`;
        }

        // 5. Tilted Ledger Financial Audit Table OR Full-Bleed Press Lead (lyaSmk5zVFk 0:04 & uZCXKerw_EQ 0:36)
        if (mode === 'ledgerSnap') {
          const drift = dollarDriftHtml({ watermarkTerms: bt.watermarkTerms || sc.watermarkTerms });
          if (bt.subMode === 'auditTable') {
            const cols = bt.columns || ['Chỉ tiêu kiểm toán', 'Đơn vị', 'Số liệu ghi nhận'];
            const rows = bt.rows || [];
            return `<div class="cb-co-beat" data-cob="${bi}" style="display:none;align-items:center;justify-content:center">
              <div class="cb-paper-bg"></div>${drift}
              <div class="cb-co-audit-card" data-coaud="${bi}">
                <div class="cb-co-audit-title">${esc(bt.tableTitle || 'Báo cáo Tài chính Kiểm toán')}</div>
                ${bt.tableMeta ? `<div class="cb-co-audit-meta">${esc(bt.tableMeta)}</div>` : ''}
                <table class="cb-co-audit-tbl">
                  <thead><tr>${cols.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead>
                  <tbody>
                    ${rows.map((r, ri) => `<tr class="${r.boxed ? 'boxed-row' : ''}" data-coarow="${bi}_${ri}">
                      ${(r.cells || []).map(c => `<td>${renderNewsMarkup(c)}</td>`).join('')}
                    </tr>`).join('')}
                  </tbody>
                </table>
              </div>
            </div>`;
          }
          // Default ledgerSnap: Full-bleed press headline lead
          const avInner = bt.avatarPhoto ? `<img src="${photoUrl(bt.avatarPhoto)}" alt="">` : esc((bt.outlet || 'NEWS').slice(0, 2).toUpperCase());
          return `<div class="cb-co-beat" data-cob="${bi}">
            <div class="cb-paper-bg"></div>${drift}
            <div class="cb-news-wrap">
              <div class="cb-news-full" data-conews="${bi}">
                ${mastheadHtml({ masthead: bt.masthead || bt.outlet })}
                <div class="cb-news-head">
                  <div class="cb-news-pin">${avInner}</div>
                  <div>
                    <div class="cb-news-title">${esc(bt.headline || '')}</div>
                    ${bt.meta ? `<div class="cb-news-meta">${esc(bt.meta)}</div>` : ''}
                  </div>
                </div>
                <div class="cb-news-body"><p>${renderNewsMarkup(bt.excerpt || '')}</p></div>
                ${bt.source ? `<div class="cb-news-outlet">${esc(bt.source)}</div>` : ''}
              </div>
            </div>
          </div>`;
        }

        // 6. Typewriter Date / Turning-Point Stamp over Tilted Ledger or Blurred Footage (lyaSmk5zVFk 0:08 & d1xw 0:21)
        const drift = dollarDriftHtml({ watermarkTerms: bt.watermarkTerms || sc.watermarkTerms });
        const bgTw = bt.bgPhoto
          ? `<div class="cb-blur-bg bw" style="background-image:url('${photoUrl(bt.bgPhoto)}')"></div><div class="cb-blur-wash"></div>`
          : `<div class="cb-paper-bg"></div>${drift}`;
        return `<div class="cb-co-beat" data-cob="${bi}">
          ${bgTw}
          <div class="cb-tw-wrap">
            <div class="cb-tw-bar ${bt.tone || ''}" style="${bt.bgPhoto ? '' : 'color:#1d4ed8;text-shadow:none'}"><span data-cotw="${bi}" data-full="${esc(bt.text || '')}">${esc(bt.text || '')}</span><span class="cb-tw-cursor" data-cocur="${bi}"></span></div>
            ${bt.sub ? `<div class="cb-pill sm" data-cotwsub="${bi}">${esc(bt.sub)}</div>` : ''}
          </div>
        </div>`;
      }).join('');

      node.innerHTML = `${beatsHtml}<div class="cb-co-flash" data-role="flash"></div>`;
      const panels = Array.from(node.querySelectorAll('[data-cob]'));
      const flashEl = node.querySelector('[data-role="flash"]');

      return {
        node,
        render(t, localT, dur, cues) {
          if (!panels.length) return;
          const times = beats.map((bt, i) =>
            bt.at !== undefined ? cues.resolve(bt.at, sc._tStart + (i * dur) / beats.length) : (sc._tStart + (i * dur) / beats.length)
          );
          let curIdx = 0;
          for (let i = 0; i < times.length; i++) {
            if (t >= times[i]) curIdx = i;
          }
          const t0 = times[curIdx];
          const t1 = curIdx + 1 < times.length ? times[curIdx + 1] : sc._tEnd;
          const segDur = Math.max(0.45, t1 - t0);
          const subT = Math.max(0, t - t0);

          // Crisp @cáibát5.0 0.18s camera white flash on opening frame or beats marked flash:true
          const curBt = beats[curIdx];
          if (flashEl) {
            const shouldFlash = (curIdx === 0 && sc.openFlash !== false) || curBt.flash === true;
            flashEl.style.opacity = (shouldFlash && subT < 0.18) ? ((1 - subT / 0.18) * 0.92).toFixed(3) : '0';
          }

          panels.forEach((p, bi) => {
            if (bi !== curIdx) { p.style.display = 'none'; return; }
            const bt = beats[bi];
            const bm = btMetas[bi];
            const mode = bt.mode || 'recShot';
            p.style.display = (mode === 'ledgerSnap' && bt.subMode === 'auditTable') ? 'flex' : 'block';

            const drift = p.querySelector('[data-role="drift"]');
            if (drift) drift.style.transform = `rotate(22deg) translate(${(-(localT * 24) % 420).toFixed(1)}px, 0px)`;

            if (mode === 'recShot') {
              const im = p.querySelector(`[data-cohero="${bi}"]`);
              const motions = ['zoomIn', 'zoomOut', 'panLeft', 'panRight'];
              if (im) applyVideoOrPhoto(im, bm.main, subT, segDur, bt.motion || motions[bi % 4], bt.photo, bt.focal);
              const rdot = p.querySelector(`[data-codot="${bi}"]`);
              if (rdot) rdot.style.opacity = Math.floor(t * 2.2) % 2 === 0 ? '1' : '0.25';

              const mp = p.querySelector(`[data-cometric="${bi}"]`);
              const ms = p.querySelector(`[data-comsub="${bi}"]`);
              if (mp) {
                const tM = bt.metricAt ? cues.resolve(bt.metricAt, t0 + 0.24) : (t0 + (bt.metricDelay ?? 0.24));
                const dtM = t - tM;
                const stM = animInStyle(dtM / 0.28, 'pop', 'translate(-50%, -50%)');
                mp.style.opacity = stM.opacity;
                mp.style.transform = stM.transform;
                if (im && bt.metricBlur !== false) {
                  const bl = clamp(dtM / 0.30, 0, 1) * 4.5;
                  const baseTone = bt.tone === 'sepia' ? 'sepia(0.55) contrast(1.08) ' : (bt.tone === 'bw' ? 'grayscale(1) contrast(1.14) ' : '');
                  im.style.filter = `${baseTone}blur(${bl.toFixed(2)}px) brightness(${(1 - bl * 0.03).toFixed(2)})`;
                }
                if (ms) {
                  const stS = animInStyle((dtM - 0.14) / 0.28, 'up', 'translate(-50%, -50%)');
                  ms.style.opacity = stS.opacity;
                  ms.style.transform = stS.transform;
                }
              }
            } else if (mode === 'blurComposite') {
              const bg = p.querySelector(`[data-cobg="${bi}"]`);
              if (bg) {
                if (bm.bg) applyVideoOrPhoto(bg, bm.bg, subT, segDur, 'zoomIn');
                else bg.style.transform = `scale(${(1.04 + clamp(subT / segDur, 0, 1) * 0.08).toFixed(4)})`;
              }
              const topEl = p.querySelector(`[data-cotop="${bi}"]`);
              if (topEl) {
                const stT = animInStyle(subT / 0.30, 'up', 'translateX(-50%)');
                topEl.style.opacity = stT.opacity; topEl.style.transform = stT.transform;
              }
              const lEl = p.querySelector(`[data-coleft="${bi}"]`);
              const cEl = p.querySelector(`[data-coconn="${bi}"]`);
              const rEl = p.querySelector(`[data-coright="${bi}"]`);
              const bEl = p.querySelector(`[data-cobot="${bi}"]`);
              if (lEl) {
                const sL = animInStyle(subT / 0.32, rEl ? 'left' : 'pop');
                lEl.style.opacity = sL.opacity;
                lEl.style.transform = `${sL.transform} translateY(${(Math.sin(subT * 2.8) * 4).toFixed(1)}px)`;
              }
              const rDelay = bt.rightDelay ?? 0.38;
              if (cEl) { const sC = animInStyle((subT - rDelay * 0.6) / 0.26, 'pop'); cEl.style.opacity = sC.opacity; cEl.style.transform = sC.transform; }
              if (rEl) {
                const sR = animInStyle((subT - rDelay) / 0.34, 'right');
                rEl.style.opacity = sR.opacity;
                rEl.style.transform = `${sR.transform} translateY(${(Math.cos(subT * 2.8) * 4).toFixed(1)}px)`;
              }
              if (bEl) {
                const sB = animInStyle((subT - 0.25) / 0.32, 'up', 'translateX(-50%)');
                bEl.style.opacity = sB.opacity; bEl.style.transform = sB.transform;
              }
            } else if (mode === 'darkMetric') {
              const nm = p.querySelector(`[data-codnum="${bi}"]`);
              if (nm && bt.fromVal !== undefined && bt.toVal !== undefined) {
                const cp = easeOut(subT / Math.max(0.75, Math.min(1.6, segDur * 0.65)));
                const val = Number(bt.fromVal) + (Number(bt.toVal) - Number(bt.fromVal)) * cp;
                const fmt = bt.decimals ? val.toFixed(bt.decimals).replace('.', ',') : Math.round(val).toLocaleString('vi-VN');
                nm.textContent = `${bt.prefix || ''}${fmt} ${bt.unit || ''}`.trim();
              }
              p.querySelectorAll(`[data-cobar^="${bi}_"]`).forEach((bEl, j) => {
                const bp = easeBack(clamp((subT - j * 0.07) / 0.42, 0, 1));
                bEl.style.transform = `scaleY(${Math.max(0, bp).toFixed(4)})`;
              });
            } else if (mode === 'marketReport') {
              const arc = p.querySelector(`[data-coarc="${bi}"]`);
              if (arc) {
                const pct = clamp(Number(bt.mainPct ?? 60), 1, 99);
                const mainLen = 2 * Math.PI * 185 * (pct / 100);
                const ap = easeOut(subT / 0.72);
                arc.setAttribute('stroke-dashoffset', (mainLen * (1 - ap)).toFixed(1));
              }
              const mRows = bt.rows || [];
              const rStep = (segDur * 0.66) / Math.max(1, mRows.length);
              p.querySelectorAll(`[data-comrow^="${bi}_"]`).forEach((rEl, ri) => {
                const rCfg = mRows[ri] || {};
                const rT0 = rCfg.at ? Math.min(cues.resolve(rCfg.at, t0 + 0.16 + ri * rStep), t1 - 0.42) : (t0 + 0.16 + ri * rStep);
                const dtR = t - rT0;
                if (dtR <= 0) {
                  rEl.style.opacity = '0';
                  rEl.style.visibility = 'hidden';
                } else {
                  rEl.style.visibility = 'visible';
                  const sr = animInStyle(dtR / 0.32, 'right');
                  rEl.style.opacity = sr.opacity; rEl.style.transform = sr.transform;
                }
              });
            } else if (mode === 'ledgerSnap') {
              const card = p.querySelector(`[data-coaud="${bi}"], [data-conews="${bi}"]`);
              if (card) {
                const scIn = animInStyle(subT / 0.34, 'up');
                card.style.opacity = scIn.opacity;
                card.style.transform = `${scIn.transform} scale(${(0.99 + clamp(subT / segDur, 0, 1) * 0.025).toFixed(4)})`;
              }
              if (bt.subMode === 'auditTable') {
                const aRows = bt.rows || [];
                const aStep = (segDur * 0.65) / Math.max(1, aRows.length);
                p.querySelectorAll(`[data-coarow^="${bi}_"]`).forEach((trEl, ri) => {
                  const rCfg = aRows[ri] || {};
                  const rT0 = rCfg.at ? Math.min(cues.resolve(rCfg.at, t0 + 0.16 + ri * aStep), t1 - 0.42) : (t0 + 0.16 + ri * aStep);
                  const dtR = t - rT0;
                  if (dtR <= 0) {
                    trEl.style.opacity = '0';
                    trEl.style.visibility = 'hidden';
                  } else {
                    trEl.style.visibility = 'visible';
                    const pR = easeOut(dtR / 0.30);
                    trEl.style.opacity = pR;
                    trEl.style.transform = `translateY(${((1 - pR) * 14).toFixed(1)}px)`;
                  }
                });
              }
            } else if (mode === 'typewriterStamp') {
              const tw = p.querySelector(`[data-cotw="${bi}"]`);
              const cur = p.querySelector(`[data-cocur="${bi}"]`);
              const twSub = p.querySelector(`[data-cotwsub="${bi}"]`);
              if (tw) {
                const full = tw.getAttribute('data-full') || '';
                const td = Math.min(1.3, Math.max(0.55, full.length * 0.042));
                const tp = clamp((subT - 0.08) / td, 0, 1);
                tw.textContent = full.slice(0, Math.max(1, Math.round(full.length * tp)));
                if (cur) cur.style.opacity = Math.floor(t * 4.5) % 2 === 0 ? '1' : '0';
                if (twSub) {
                  const ss = animInStyle((subT - td - 0.12) / 0.30, 'up');
                  twSub.style.opacity = ss.opacity; twSub.style.transform = ss.transform;
                }
              }
            }

            // Animate inline [[hl:...]] and [[oval:...]] markers inside active beat
            p.querySelectorAll('.cb-hl').forEach((hl, hi) => {
              hl.style.backgroundSize = `${(easeOut((subT - 0.28 - hi * 0.28) / 0.50) * 100).toFixed(1)}% 92%`;
            });
            p.querySelectorAll('.cb-oval rect, .cb-oval ellipse').forEach((ov, oi) => {
              ov.style.strokeDashoffset = (560 * (1 - easeOut((subT - 0.36 - oi * 0.32) / 0.48))).toFixed(1);
            });
          });
        },
      };
    },
  };

  window.CaibatScenes = Scenes;
})();
