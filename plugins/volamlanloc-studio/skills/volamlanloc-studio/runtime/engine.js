(function() {
  const VISUAL_LEAD = 0.165;
  const spec = window.EPISODE_SPEC || { scenes: [] };
  const timing = window.TIMING_DATA || { duration: 15, sentences: [], words: [] };

  const sentMap = {};
  for (const s of (timing.sentences || [])) sentMap[s.id] = s;
  const wordsBySid = {};
  const allWords = timing.words || [];
  for (const w of allWords) {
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

  function isAudioActiveAt(t) {
    for (let i = 0; i < allWords.length; i++) {
      if (t >= allWords[i].start && t <= allWords[i].end + 0.04) return true;
    }
    return false;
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
  const flashEl = document.getElementById("flash-overlay");
  const ctx = { resolveCue, isAudioActiveAt, visualLead: VISUAL_LEAD };

  window.setTime = function(t) {
    let active = scenes[0];
    for (const sc of scenes) { if (t >= sc._start) active = sc; }
    if (!active) return;
    const renderer = window.SCENE_RENDERERS[active.type] || window.SCENE_RENDERERS.parchmentFocusStage;
    stageEl.innerHTML = renderer(active, t, ctx);

    const dt = t - active._start;
    if (active.transition === "fade" && dt >= 0 && dt < 0.25) {
      flashEl.style.opacity = String((1 - dt / 0.25) * 0.65);
    } else {
      flashEl.style.opacity = "0";
    }
  };

  window.__duration = totalDur;
  window.__scenes = scenes;
  window.__resolveCue = resolveCue;
  window.setTime(0.05);
  window.__ready = true;
})();
