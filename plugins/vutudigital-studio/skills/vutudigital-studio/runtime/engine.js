(function() {
  const spec = window.EPISODE_SPEC || { meta: {}, scenes: [] };
  const meta = spec.meta || {};
  const DK = window.DRAW_KIT || {};
  const VISUAL_LEAD = Number(meta.visualLeadSec ?? 0.08);
  const HARDSUB_ENABLED = Boolean(meta.hardsub === true);
  const TOP_VF_ENABLED = meta.topViewfinder !== false;
  if (typeof document !== "undefined" && document.body) {
    document.body.classList.toggle("no-hardsub", !HARDSUB_ENABLED);
  }
  const timing = window.TIMING_DATA || { duration: 15, sentences: [], words: [] };
  const clipManifest = window.CLIP_MANIFEST || {};

  const clipLookup = {};
  for (const k of Object.keys(clipManifest)) {
    const m = clipManifest[k];
    const sig = `${m.video}|${Number(m.clipStart || 0).toFixed(2)}|${Number(m.clipEnd || 0).toFixed(2)}`;
    clipLookup[sig] = m;
  }

  function resolveMediaSrc(obj, localT) {
    if (!obj) return "";
    if (obj.video) {
      const sig = `${obj.video}|${Number(obj.clipStart || 0).toFixed(2)}|${Number(obj.clipEnd || 0).toFixed(2)}`;
      const m = clipLookup[sig];
      if (m && m.count > 0) {
        const fi = Math.max(1, Math.min(m.count, Math.floor(Math.max(0, localT) * (m.fps || 30)) + 1));
        return `${m.dir}/f_${String(fi).padStart(5, "0")}.jpg`;
      }
    }
    return obj.photo || obj.bgPhoto || obj.character || obj.logo || "";
  }

  const sentMap = {};
  for (const s of (timing.sentences || [])) sentMap[s.id] = s;
  const wordsBySid = {};
  for (const w of (timing.words || [])) {
    if (!wordsBySid[w.sid]) wordsBySid[w.sid] = [];
    wordsBySid[w.sid].push(w);
  }

  function norm(str) {
    return String(str || "").toLowerCase().replace(/[.,!?;:"'()\[\]…–—]/g, "").trim();
  }

  function resolveCue(cue, fallback) {
    if (cue === undefined || cue === null || cue === "") return fallback || 0;
    if (typeof cue === "number") return cue;
    let s = String(cue).trim().replace(/^@/, "");
    let offset = 0;
    const mOff = s.match(/([+-]\d+(?:\.\d+)?)$/);
    if (mOff) {
      offset = parseFloat(mOff[1]);
      s = s.slice(0, -mOff[1].length).trim();
    }
    if (/^\d+(?:\.\d+)?$/.test(s)) return parseFloat(s) + offset;
    const parts = s.split(":");
    const sid = parts[0].trim();
    const sent = sentMap[sid];
    if (!sent) return fallback || 0;
    if (parts.length === 1 || parts[1].trim() === "start") return sent.start + offset;
    const tail = parts[1].trim();
    if (tail === "end") return sent.end + offset;
    if (tail === "mid") return (sent.start + sent.end) * 0.5 + offset;
    const toks = tail.split(/\s+/).map(norm).filter(Boolean);
    const sw = wordsBySid[sid] || [];
    for (let i = 0; i <= sw.length - toks.length; i++) {
      let ok = true;
      for (let k = 0; k < toks.length; k++) {
        const wn = norm(sw[i + k].text);
        if (wn !== toks[k] && !wn.includes(toks[k])) { ok = false; break; }
      }
      if (ok) return sw[i].start + offset;
    }
    return sent.start + offset;
  }

  const scenes = spec.scenes || [];
  let cursor = 0;
  for (let i = 0; i < scenes.length; i++) {
    const sc = scenes[i];
    const nList = sc.narration || [];
    if (sc.start !== undefined) sc._start = resolveCue(sc.start, cursor);
    else if (nList.length && sentMap[nList[0].id]) sc._start = Math.max(0, sentMap[nList[0].id].start - 0.08);
    else sc._start = cursor;

    if (sc.end !== undefined) sc._end = resolveCue(sc.end, sc._start + 4);
    else if (nList.length && sentMap[nList[nList.length - 1].id]) sc._end = sentMap[nList[nList.length - 1].id].end + 0.18;
    else sc._end = sc._start + (sc.duration || 4.0);
    cursor = sc._end;
  }
  for (let i = 0; i < scenes.length - 1; i++) scenes[i]._end = scenes[i + 1]._start;
  const totalDur = Math.max(timing.duration || 0, scenes.length ? scenes[scenes.length - 1]._end : 5.0);
  if (scenes.length) scenes[scenes.length - 1]._end = totalDur;

  const stageEl = document.getElementById("scene-root");
  const dotGridEl = document.getElementById("dot-grid");
  const cTl = document.getElementById("corner-tl");
  const cTr = document.getElementById("corner-tr");
  const cBl = document.getElementById("corner-bl");
  const cBr = document.getElementById("corner-br");
  const headerEl = document.getElementById("vutu-header");
  const brandNameEl = document.getElementById("brand-name-text");
  const brandAiEl = document.getElementById("brand-ai-tag");
  const stepPillEl = document.getElementById("step-counter-pill");
  const topVfWrapEl = document.getElementById("top-viewfinder");
  const topVfTextEl = document.getElementById("top-viewfinder-text");
  const capWrapEl = document.getElementById("caption-layer");
  const capTextEl = document.getElementById("caption-text");
  const marqueeEl = document.getElementById("marquee-layer");
  const marqueeTrackEl = document.getElementById("marquee-track");
  const curtainEl = document.getElementById("diagonal-curtain");

  if (brandNameEl) brandNameEl.textContent = meta.brandName || "MISHA AI";
  if (brandAiEl) brandAiEl.textContent = meta.brandTag || "AI";

  const marqueeRaw = meta.marqueeText || "MISHA AI ♦ CÔNG CỤ AI MỚI ♦ MÃ NGUỒN MỞ MIỄN PHÍ ♦ DỄ HIỂU DÙNG NGAY ♦";
  if (marqueeTrackEl) {
    const formatted = marqueeRaw.split("♦").map(s => s.trim()).filter(Boolean).join('<span class="diamond">♦</span>') + '<span class="diamond">♦</span>';
    marqueeTrackEl.innerHTML = formatted + formatted + formatted;
  }

  const ctx = { resolveCue, resolveMediaSrc, visualLead: VISUAL_LEAD };

  function escHtml(s) {
    return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  const DEFAULT_HIGHLIGHTS = [
    "Claude", "ChatGPT", "Cursor", "GitHub", "repo", "sao", "token", "MP4",
    "VoiceStudio", "ElevenLabs", "HyperFrames", "HeyGen", "Pro", "Max", "Caveman",
    "Windows", "Mac", "miễn", "phí"
  ];

  function isKeywordToken(rawWord, customList) {
    const clean = String(rawWord || "").replace(/[.,!?;:"'()\[\]…]/g, "");
    if (!clean) return false;
    if (/\d/.test(clean)) return true;
    if (clean.length >= 2 && clean === clean.toUpperCase() && /[A-ZÀ-Ỹ]/.test(clean)) return true;
    const lc = clean.toLowerCase();
    for (const kw of (customList || [])) {
      if (lc === String(kw).toLowerCase()) return true;
    }
    return false;
  }

  function buildViewfinderWordsHtml(t, activeScene) {
    const allWords = timing.words || [];
    let activeIdx = -1;
    for (let i = 0; i < allWords.length; i++) {
      if (t + 0.05 >= allWords[i].start) activeIdx = i;
    }
    if (activeIdx < 0 || t > (allWords[activeIdx].end + 0.65)) return "";

    const activeSid = allWords[activeIdx].sid;
    const sentWords = [];
    let localIdx = 0;
    for (let i = 0; i < allWords.length; i++) {
      if (allWords[i].sid === activeSid) {
        if (i === activeIdx) localIdx = sentWords.length;
        sentWords.push(allWords[i]);
      }
    }
    const CHUNK = 7;
    const groupStart = Math.floor(localIdx / CHUNK) * CHUNK;
    const visibleEnd = localIdx + 1;
    const chunk = sentWords.slice(groupStart, Math.min(groupStart + CHUNK, visibleEnd));
    if (!chunk.length) return "";

    const customKw = (activeScene && activeScene.highlightWords) || meta.highlightWords || DEFAULT_HIGHLIGHTS;
    const htmlParts = [];
    let kwBuf = [];
    let kwStart = 0;
    let pillCounter = 0;
    const flushKw = () => {
      if (kwBuf.length) {
        const age = Math.max(0, t - kwStart + 0.05);
        const sp = DK.spring ? DK.spring(age, 10, 0.34) : 1;
        const tilt = (pillCounter % 2 === 0 ? -1.4 : 1.3);
        const cls = pillCounter % 3 === 1 ? "vf-kw-pill lavender" : "vf-kw-pill";
        pillCounter++;
        htmlParts.push(`<span class="${cls}" style="transform:scale(${sp.toFixed(3)}) rotate(${tilt}deg);">${escHtml(kwBuf.join(" "))}</span>`);
        kwBuf = [];
      }
    };
    for (const w of chunk) {
      if (isKeywordToken(w.text, customKw)) {
        if (!kwBuf.length) kwStart = w.start;
        kwBuf.push(w.text);
      } else {
        flushKw();
        const wAge = Math.max(0, t - w.start + 0.05);
        const op = Math.min(1, wAge / 0.12).toFixed(2);
        htmlParts.push(`<span style="opacity:${op};">${escHtml(w.text)}</span>`);
      }
    }
    flushKw();
    return htmlParts.join(" ");
  }

  function renderTopViewfinderAt(t, activeScene) {
    if (!topVfWrapEl || !topVfTextEl) return;
    const skipTypes = { vutuHookStack: 1, vutuRepoSearchCta: 1, vutuFollowCommentCta: 1, vutuSeriesDayIntro: 1 };
    const shouldShow = TOP_VF_ENABLED && !HARDSUB_ENABLED && activeScene && !activeScene.hideHeader && !activeScene.hideTopViewfinder && !skipTypes[activeScene.type];
    if (!shouldShow) {
      topVfWrapEl.style.display = "none";
      if (document.body) document.body.classList.remove("has-top-vf");
      return;
    }
    const html = buildViewfinderWordsHtml(t, activeScene);
    if (!html) {
      topVfWrapEl.style.display = "none";
      if (document.body) document.body.classList.remove("has-top-vf");
      return;
    }
    if (document.body) document.body.classList.add("has-top-vf");
    topVfWrapEl.style.display = "flex";
    topVfTextEl.innerHTML = html;
  }

  function renderCaptionAt(t, activeScene) {
    if (!HARDSUB_ENABLED || !capWrapEl || !capTextEl || (activeScene && activeScene.hideCaption)) {
      if (capWrapEl) capWrapEl.style.display = "none";
      return;
    }
    const html = buildViewfinderWordsHtml(t, activeScene);
    if (!html) {
      capWrapEl.style.display = "none";
      return;
    }
    capWrapEl.style.display = "flex";
    capTextEl.innerHTML = html;
  }

  function animateLivingBackdropAt(t, activeScene) {
    const dtScene = activeScene ? Math.max(0, t - activeScene._start) : 1;
    const kick = (dtScene < 0.45 && DK.spring) ? (1 + 0.08 * Math.sin((dtScene / 0.45) * Math.PI)) : 1;
    if (cTl) cTl.style.transform = `translate(${(Math.sin(t * 1.1) * 7).toFixed(1)}px, ${(Math.cos(t * 0.9) * 6).toFixed(1)}px) scale(${kick.toFixed(3)})`;
    if (cTr) cTr.style.transform = `translate(${(Math.cos(t * 1.25 + 1) * 6).toFixed(1)}px, ${(Math.sin(t * 1.05 + 1) * 7).toFixed(1)}px) scale(${kick.toFixed(3)})`;
    if (cBl) cBl.style.transform = `translate(${(Math.sin(t * 1.3 + 2.2) * 6).toFixed(1)}px, ${(Math.cos(t * 1.15 + 2) * 5).toFixed(1)}px) scale(${kick.toFixed(3)})`;
    if (cBr) cBr.style.transform = `translate(${(Math.cos(t * 1.0 + 3.1) * 7).toFixed(1)}px, ${(Math.sin(t * 1.2 + 3) * 6).toFixed(1)}px) scale(${kick.toFixed(3)})`;
    if (dotGridEl) {
      const gx = (t * 7.5) % 26;
      const gy = (Math.sin(t * 0.7) * 8);
      dotGridEl.style.backgroundPosition = `${gx.toFixed(1)}px ${gy.toFixed(1)}px`;
    }
  }

  function renderDiagonalWipeAt(t) {
    if (!curtainEl) return;
    const WIPE_PRE = 0.12;
    const WIPE_POST = 0.16;
    const WIPE_TOTAL = WIPE_PRE + WIPE_POST;
    let wipingScene = null;
    let wipeIdx = 0;
    for (let i = 1; i < scenes.length; i++) {
      const sc = scenes[i];
      if (sc.transition === "wipe" || sc.transition === "flash") {
        if (t >= sc._start - WIPE_PRE && t <= sc._start + WIPE_POST) {
          wipingScene = sc;
          wipeIdx = i;
          break;
        }
      }
    }
    if (!wipingScene) {
      curtainEl.style.transform = "translateX(1500px) skewX(-13deg)";
      return;
    }
    const p = (t - (wipingScene._start - WIPE_PRE)) / WIPE_TOTAL;
    const colors = ["#F7DF4B", "#B9AEFA", "#98E4CC", "#F6AFA2"];
    curtainEl.style.background = wipingScene.wipeColor || colors[(wipeIdx - 1) % colors.length];
    const xPx = 1320 - p * 3080;
    curtainEl.style.transform = `translateX(${xPx.toFixed(1)}px) skewX(-13deg)`;
  }

  window.setTime = function(t) {
    let active = scenes[0];
    for (const sc of scenes) {
      if (t >= sc._start) active = sc;
    }
    if (!active) return;

    animateLivingBackdropAt(t, active);

    if (headerEl) {
      headerEl.style.display = active.hideHeader ? "none" : "flex";
    }
    if (stepPillEl) {
      if (active.stepBadge) {
        stepPillEl.style.display = "inline-block";
        stepPillEl.textContent = active.stepBadge;
      } else {
        stepPillEl.style.display = "none";
      }
    }

    if (marqueeEl && marqueeTrackEl) {
      if (meta.showMarquee || active.showMarquee) {
        marqueeEl.classList.add("visible");
        const shift = -((t * 110) % 920);
        marqueeTrackEl.style.transform = `translateX(${shift.toFixed(1)}px)`;
      } else {
        marqueeEl.classList.remove("visible");
      }
    }

    renderTopViewfinderAt(t, active);
    const renderer = window.SCENE_RENDERERS[active.type] || window.SCENE_RENDERERS.vutuHookStack;
    stageEl.innerHTML = renderer(active, t, ctx);
    renderCaptionAt(t, active);
    renderDiagonalWipeAt(t);
  };

  window.__duration = totalDur;
  window.__scenes = scenes;
  window.__resolveCue = resolveCue;
  window.setTime(0.05);
  window.__ready = true;
})();
