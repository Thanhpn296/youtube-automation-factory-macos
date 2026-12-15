(function() {
  const DK = window.DRAW_KIT || {};
  function esc(s) {
    return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }
  const clamp01 = DK.clamp || ((x) => Math.max(0, Math.min(1, x)));
  const easeOutCubic = DK.eo || ((x) => { const c = clamp01(x); return 1 - Math.pow(1 - c, 3); });
  const spring = DK.spring || ((dt) => easeOutCubic(dt / 0.28));
  const squash = DK.squash || (() => ({ sx: 1, sy: 1 }));
  const floatY = DK.floatY || (() => 0);
  const floatRot = DK.floatRot || (() => 0);

  /** Rich title markup: `[[oval:skill]]` -> serif italic yellow oval pill, `[[pill:lavender:30 giây]]` -> pastel pill */
  function richTitle(raw) {
    let s = esc(raw);
    s = s.replace(/\[\[oval:([^\]]+)\]\]/g, '<span class="oval-accent">$1</span>');
    s = s.replace(/\[\[pill:([a-z]+):([^\]]+)\]\]/g, '<span class="nb-pill $1" style="padding:4px 20px;font-size:0.92em;">$2</span>');
    s = s.replace(/\[\[hl:([^\]]+)\]\]/g, '<span class="nb-pill yellow" style="padding:4px 18px;font-size:0.92em;">$1</span>');
    return s;
  }

  const PASTEL_CYCLE = ["yellow", "lavender", "mint", "coral"];
  const HEX_BY_COLOR = {
    yellow: "#F7DF4B",
    lavender: "#B9AEFA",
    mint: "#98E4CC",
    coral: "#F6AFA2",
    red: "#EB6A50",
    blue: "#5263F3",
    white: "#FFFDF8"
  };

  const R = {
    /**
     * 1. vutuHookStack — Spring-Bouncing Kinetic Words + Squash/Stretch Pastel Pills + Hand-Drawn Arrow + Optional SVG Illustration
     */
    vutuHookStack(sc, t, ctx) {
      const dtScene = Math.max(0, t - sc._start);
      const items = sc.items || sc.beats || [
        { kind: "word", text: sc.headline || sc.title || "", at: sc._start }
      ];
      let burstHtml = "";
      const rows = items.map((it, idx) => {
        const dt = t - (ctx.resolveCue(it.at, sc._start + idx * 0.42) - ctx.visualLead);
        if (dt < 0) return "";
        const sp = spring(dt, 9.2, 0.34);
        const sq = squash(dt, 0.36, 0.14);
        const op = clamp01(dt / 0.12);
        const kind = it.kind || (idx % 2 === 1 ? "pill" : "word");

        if (kind === "arrow") {
          const ap = clamp01(dt / 0.30);
          return `<div style="opacity:${op};margin:4px 0;transform:translateY(${floatY(t, 2.6, 3.5, idx).toFixed(1)}px);">
            <svg width="92" height="72" viewBox="0 0 92 72" style="overflow:visible;">
              ${DK.handArrow ? DK.handArrow(46, 6, 46, 62, ap, { color: "#5263F3", width: 8, bend: 0, headLen: 22 }) : `<path d="M32 6 H60 V34 H76 L46 66 L16 34 H32 Z" fill="#5263F3" stroke="#1A1A1A" stroke-width="4"/>`}
            </svg>
          </div>`;
        }
        if (kind === "illust") {
          return `<div style="width:420px;transform:scale(${sp.toFixed(3)});margin:6px 0;">
            ${DK.illust ? DK.illust(it.illust || "mic_wave", t, dt) : ""}
          </div>`;
        }
        if (kind === "pill") {
          const col = it.color || PASTEL_CYCLE[idx % PASTEL_CYCLE.length];
          const baseTilt = it.tilt !== undefined ? it.tilt : (idx % 2 === 1 ? -1.8 : 1.6);
          const liveTilt = baseTilt + floatRot(t, 1.5, 0.45, idx);
          const fsz = it.size || 64;
          const serifCls = it.serif ? "serif-italic" : "";
          if (idx === items.length - 1 && DK.confettiBurst && dt < 0.75) {
            burstHtml = DK.confettiBurst(dt / 0.75, 17 + idx, 12, 220);
          }
          return `<div style="position:relative;opacity:${op};transform:translateY(${floatY(t, 1.8, 3, idx).toFixed(1)}px) scale(${(sp * sq.sx).toFixed(3)}, ${(sp * sq.sy).toFixed(3)}) rotate(${liveTilt.toFixed(2)}deg);margin:7px 0;">
            <span class="nb-pill ${col} ${serifCls}" style="font-size:${fsz}px;padding:14px 42px;border-radius:26px;border-width:3.5px;box-shadow:7px 7px 0 #1A1A1A;">${esc(it.text || it.headline || "")}</span>
          </div>`;
        }
        const fsz = it.size || 68;
        const slideY = (1 - easeOutCubic(dt / 0.22)) * 24;
        return `<div style="opacity:${op};transform:translateY(${slideY.toFixed(1)}px) scale(${(0.92 + 0.08 * sp).toFixed(3)});font-family:var(--font-head);font-weight:900;font-size:${fsz}px;line-height:1.14;letter-spacing:-0.02em;margin:4px 0;">${richTitle(it.text || it.headline || "")}</div>`;
      }).join("");

      const topIllust = sc.illust && DK.illust
        ? `<div style="width:430px;margin-bottom:8px;transform:scale(${spring(dtScene, 8.5, 0.36).toFixed(3)});">${DK.illust(sc.illust, t, dtScene)}</div>`
        : (sc.mascot !== false && !sc.character && DK.mascotBot && sc.showMascot
            ? `<div style="margin-bottom:6px;transform:scale(${spring(dtScene, 8.5, 0.35).toFixed(3)});">${DK.mascotBot(t, { size: 112 })}</div>`
            : "");

      return `<div class="scene-layer" style="align-items:center;justify-content:center;text-align:center;gap:12px;">
        ${sc.character ? `<img src="${esc(sc.character)}" style="height:240px;object-fit:contain;margin-bottom:8px;transform:translateY(${floatY(t, 1.8, 5).toFixed(1)}px);">` : topIllust}
        ${rows}
        ${burstHtml}
      </div>`;
    },

    /**
     * 2. vutuPainStrike — Progressive Hand-Drawn Red Cross-Outs + Confetti Payoff Pill
     */
    vutuPainStrike(sc, t, ctx) {
      const pills = sc.pills || [];
      const pillsHtml = pills.map((p, idx) => {
        const dt = t - (ctx.resolveCue(p.at, sc._start + idx * 0.5) - ctx.visualLead);
        if (dt < 0) return "";
        const sp = spring(dt, 8.8, 0.35);
        const col = p.color || ["coral", "mint", "lavender"][idx % 3];
        const tilt = (p.tilt !== undefined ? p.tilt : (idx % 2 === 0 ? 1.3 : -1.3)) + floatRot(t, 1.3, 0.35, idx);
        const strikeCue = p.strikeAt !== undefined ? ctx.resolveCue(p.strikeAt, sc._start + 1.7 + idx * 0.22) : (sc._start + 1.8 + idx * 0.22);
        const stProg = clamp01((t - (strikeCue - ctx.visualLead)) / 0.24);
        const strikeSvg = stProg > 0
          ? `<svg viewBox="0 0 500 84" preserveAspectRatio="none" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible;">
              ${DK.strokePath ? DK.strokePath("M 18 46 Q 250 32 482 40", stProg, { color: "#D93829", width: 9 }) : `<line x1="22" y1="43" x2="${22 + 456 * stProg}" y2="38" stroke="#D93829" stroke-width="8"/>`}
             </svg>`
          : "";
        return `<div style="position:relative;display:inline-block;transform:scale(${sp.toFixed(3)}) rotate(${tilt.toFixed(2)}deg);margin:9px 0;">
          <span class="nb-pill ${col}" style="font-size:44px;padding:13px 46px;min-width:450px;border-radius:22px;">${esc(p.text)}</span>
          ${strikeSvg}
        </div>`;
      }).join("");

      let payoffHtml = "";
      if (sc.payoff) {
        const pdt = t - (ctx.resolveCue(sc.payoff.at, sc._end - 1.1) - ctx.visualLead);
        if (pdt >= 0) {
          const pp = spring(pdt, 9.5, 0.32);
          payoffHtml = `<div style="position:relative;margin-top:22px;transform:scale(${pp.toFixed(3)}) rotate(-1.5deg);">
            <span class="nb-pill ${sc.payoff.color || 'yellow'}" style="font-size:48px;padding:15px 52px;border-radius:24px;border-width:3.5px;box-shadow:7px 7px 0 #1A1A1A;">${esc(sc.payoff.text)}</span>
            ${DK.confettiBurst ? DK.confettiBurst(pdt / 0.75, 31, 10, 190) : ""}
          </div>`;
        }
      }

      return `<div class="scene-layer" style="align-items:center;justify-content:center;text-align:center;">
        <div class="vutu-title" style="font-size:52px;margin-bottom:20px;">${richTitle(sc.title || "không cần:")}</div>
        <div style="display:flex;flex-direction:column;align-items:center;">${pillsHtml}</div>
        ${payoffHtml}
      </div>`;
    },

    /**
     * 3. vutuPromptBox — Interactive Chat Window + Mascot Starburst + Gliding Cursor Clicking Send
     */
    vutuPromptBox(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const cardE = spring(dt, 8.2, 0.36);
      const t0 = ctx.resolveCue(sc.typeStartAt, sc._start + 0.30) - ctx.visualLead;
      const typeDur = Number(sc.typeDuration || 2.0);
      const rawPrompt = String(sc.promptText || sc.text || "");
      const charsShown = Math.max(0, Math.min(rawPrompt.length, Math.floor(clamp01((t - t0) / typeDur) * rawPrompt.length)));
      const typed = rawPrompt.slice(0, charsShown);
      const sendT = t0 + typeDur + 0.08;
      const clickAge = t - sendT;
      const doneTyping = t >= sendT;
      const btnBg = doneTyping ? "#98E4CC" : "#F7DF4B";
      const btnPress = (clickAge >= 0 && clickAge < 0.22) ? (1 - 0.12 * Math.sin((clickAge / 0.22) * Math.PI)) : 1;

      // Gliding cursor moves from center-right down to the [gửi] button
      const curProg = clamp01((t - (sendT - 0.55)) / 0.55);
      const curX = 520 + 265 * easeOutCubic(curProg);
      const curY = 180 + 145 * easeOutCubic(curProg);

      const chipsHtml = (sc.specChips || []).map((c, idx) => {
        const cdt = t - (ctx.resolveCue(c.at, t0 + typeDur * 0.4 + idx * 0.26) - ctx.visualLead);
        if (cdt < 0) return "";
        const ce = spring(cdt, 9.0, 0.35);
        const col = c.color || PASTEL_CYCLE[idx % PASTEL_CYCLE.length];
        return `<span class="nb-pill round ${col}" style="font-size:25px;padding:8px 22px;transform:scale(${ce.toFixed(3)});box-shadow:3px 3px 0 #1A1A1A;">${esc(c.text)}</span>`;
      }).join("");

      return `<div class="scene-layer" style="align-items:center;justify-content:center;gap:22px;">
        <div class="vutu-title" style="font-size:50px;">${richTitle(sc.title || "gõ 1 câu yêu cầu AI")}</div>
        <div class="nb-card" style="position:relative;width:100%;padding:28px 34px;transform:translateY(${floatY(t, 1.5, 4).toFixed(1)}px) scale(${cardE.toFixed(3)}) rotate(${(-0.7 + floatRot(t, 1.1, 0.35)).toFixed(2)}deg);min-height:340px;display:flex;flex-direction:column;justify-content:space-between;">
          <div>
            <div style="display:flex;align-items:center;gap:12px;padding-bottom:16px;border-bottom:2px solid rgba(26,26,26,0.16);">
              <span style="font-family:var(--font-head);font-weight:900;font-size:29px;">${esc(sc.appName || "Claude")}</span>
              <span style="padding:4px 16px;border-radius:999px;background:#98E4CC;border:2px solid #1A1A1A;font-weight:800;font-size:20px;">${esc(sc.tagText || "chat")}</span>
            </div>
            <div style="margin-top:20px;font-size:31px;font-weight:700;line-height:1.42;color:#1A1A1A;min-height:136px;white-space:pre-line;">
              ${esc(typed)}<span style="display:inline-block;width:4px;height:31px;background:#EB6A50;margin-left:3px;vertical-align:middle;opacity:${Math.sin(t * 9) > -0.2 ? 1 : 0.15};"></span>
            </div>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;margin-top:16px;">
            <span style="width:42px;height:42px;border-radius:50%;border:2.5px solid #1A1A1A;display:inline-flex;align-items:center;justify-content:center;font-weight:900;font-size:26px;background:#F2EDE2;">+</span>
            <span style="padding:10px 34px;border-radius:999px;background:${btnBg};border:2.5px solid #1A1A1A;box-shadow:3px 3px 0 #1A1A1A;font-weight:900;font-size:25px;transform:scale(${btnPress.toFixed(3)});">${esc(sc.sendLabel || "gửi ↑")}</span>
          </div>
          ${(t >= sendT - 0.55 && DK.cursorOverlay) ? DK.cursorOverlay(curX, curY, clickAge, 0.92) : ""}
        </div>
        ${chipsHtml ? `<div style="display:flex;gap:12px;flex-wrap:wrap;justify-content:center;">${chipsHtml}</div>` : ""}
      </div>`;
    },

    /**
     * 4. vutuCodeTimeline — Code Card + Playhead Scrubber Sweeping Across 5-Segment Timeline Bar
     */
    vutuCodeTimeline(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const cardE = spring(dt, 8.2, 0.36);
      const lines = sc.codeLines || [
        "scenes = [",
        "  hook(0, 7),",
        "  buoc_1(7, 20),",
        "  buoc_2(20, 35),",
        "  cta(35, 50),",
        "]"
      ];
      const codeHtml = lines.map((ln, i) => {
        const ldt = dt - (0.14 + i * 0.15);
        if (ldt < 0) return "";
        const colored = esc(ln)
          .replace(/\b(scenes|const|let|def|return)\b/g, '<span style="color:#5263F3;font-weight:900;">$1</span>')
          .replace(/\b(\d+)\b/g, '<span style="color:#D94832;font-weight:800;">$1</span>');
        return `<div style="opacity:${clamp01(ldt / 0.14)};transform:translateX(${((1 - clamp01(ldt / 0.18)) * 16).toFixed(1)}px);">${colored}</div>`;
      }).join("");

      const segs = sc.segments || [
        { label: "hook", color: "yellow" },
        { label: "bước 1", color: "lavender" },
        { label: "bước 2", color: "mint" },
        { label: "bước 3", color: "coral" },
        { label: "cta", color: "blue" }
      ];
      const segHtml = segs.map((sg, idx) => {
        const sdt = t - (ctx.resolveCue(sg.at, sc._start + 1.0 + idx * 0.22) - ctx.visualLead);
        if (sdt < 0) return `<div style="flex:${idx === 0 ? 0.75 : 1};height:56px;"></div>`;
        const se = spring(sdt, 9.0, 0.34);
        return `<div class="nb-pill ${sg.color || PASTEL_CYCLE[idx % 4]}" style="flex:${idx === 0 ? 0.75 : 1};height:56px;padding:0 10px;font-size:23px;border-radius:14px;box-shadow:3px 3px 0 #1A1A1A;transform:scale(${se.toFixed(3)});">${esc(sg.label)}</div>`;
      }).join("");

      const playheadPct = clamp01((dt - 0.9) / Math.max(1.8, (sc._end - sc._start) - 1.1)) * 100;

      return `<div class="scene-layer" style="align-items:center;justify-content:center;gap:22px;">
        <div class="vutu-title" style="font-size:48px;">${richTitle(sc.title || "AI viết kịch bản + code")}</div>
        <div class="nb-card" style="width:100%;padding:30px 36px;transform:translateY(${floatY(t, 1.6, 4).toFixed(1)}px) scale(${cardE.toFixed(3)}) rotate(0.5deg);font-family:var(--font-mono);font-size:30px;line-height:1.5;white-space:pre;">${codeHtml}</div>
        <div style="width:100%;margin-top:6px;position:relative;">
          <div style="display:flex;gap:10px;width:100%;align-items:center;">${segHtml}</div>
          <div style="position:absolute;top:-10px;bottom:24px;left:${playheadPct.toFixed(1)}%;width:5px;background:#EB6A50;border-radius:3px;box-shadow:2px 0 0 #1A1A1A;"></div>
          <div style="display:flex;justify-content:space-between;margin-top:10px;font-weight:900;font-size:22px;color:var(--ink);">
            <span>0s</span><span>${esc(sc.totalLabel || "50s")}</span>
          </div>
        </div>
      </div>`;
    },

    /**
     * 5. vutuCounterProgress — Rolling Giant Counter + Striped Progress Bar + Starburst File Badge
     */
    vutuCounterProgress(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const countDur = Number(sc.countDuration || 2.1);
      const prog = easeOutCubic(clamp01((dt - 0.12) / countDur));
      const targetVal = Number(sc.to ?? 900);
      const startVal = Number(sc.from ?? 0);
      const curVal = Math.round(startVal + (targetVal - startVal) * prog);

      const doneCue = sc.doneAt !== undefined ? ctx.resolveCue(sc.doneAt, sc._start + countDur + 0.1) : (sc._start + countDur + 0.1);
      const doneDt = t - (doneCue - ctx.visualLead);
      let badgeHtml = "";
      if (doneDt >= 0 && sc.badgeText) {
        const bp = spring(doneDt, 9.5, 0.32);
        badgeHtml = `<div style="position:relative;margin-top:26px;display:flex;align-items:center;justify-content:center;">
          ${DK.confettiBurst ? DK.confettiBurst(doneDt / 0.85, 43, 14, 210) : ""}
          <span class="nb-pill mint" style="position:relative;font-size:44px;padding:14px 48px;border-radius:20px;transform:scale(${bp.toFixed(3)}) rotate(-1.5deg);">${esc(sc.badgeText)}</span>
        </div>`;
      }

      return `<div class="scene-layer" style="align-items:center;justify-content:center;text-align:center;">
        <div class="vutu-title" style="font-size:50px;margin-bottom:20px;">${richTitle(sc.title || "xuất thẳng MP4")}</div>
        <div style="font-family:var(--font-head);font-weight:900;font-size:146px;line-height:1.0;letter-spacing:-0.03em;">${curVal.toLocaleString("vi-VN")}</div>
        <div style="margin-top:12px;">
          <span class="nb-pill round lavender" style="font-size:30px;padding:8px 32px;box-shadow:4px 4px 0 #1A1A1A;">${esc(sc.unitPill || "khung hình")}</span>
        </div>
        <div style="width:88%;height:34px;margin-top:32px;background:#FFFDF8;border:3px solid #1A1A1A;border-radius:999px;overflow:hidden;padding:3px;">
          <div style="width:${(prog * 100).toFixed(1)}%;height:100%;background:#F7DF4B;border-radius:999px;"></div>
        </div>
        ${sc.formula ? `<div style="margin-top:14px;font-weight:800;font-size:27px;color:#1A1A1A;">${esc(sc.formula)}</div>` : ""}
        ${badgeHtml}
      </div>`;
    },

    /**
     * 6. vutuRepoSkillCard — Living 2.5D GitHub Screencast + Camera Push-In + Hand-Drawn Red Circle + Gliding Cursor + Bursting Star Sticker
     */
    vutuRepoSkillCard(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const cardE = spring(dt - 0.06, 8.2, 0.36);
      const shotSrc = sc.screenshot || sc.photo || ctx.resolveMediaSrc(sc, dt);
      const tagsHtml = (sc.tags || []).map((tg, idx) => {
        const tdt = tg.at !== undefined ? (t - (ctx.resolveCue(tg.at, sc._start + 0.35 + idx * 0.22) - ctx.visualLead)) : (dt - (0.35 + idx * 0.22));
        if (tdt < 0) return "";
        const te = spring(tdt, 9.0, 0.35);
        const tilt = idx % 2 === 0 ? -1.1 : 1.2;
        return `<span class="nb-pill round ${tg.color || 'mint'}" style="font-size:24px;padding:8px 24px;box-shadow:4px 4px 0 #1A1A1A;transform:scale(${te.toFixed(3)}) rotate(${tilt}deg);">${esc(tg.text)}</span>`;
      }).join("");

      if (shotSrc) {
        const starCue = sc.starAt !== undefined ? ctx.resolveCue(sc.starAt, sc._start + 0.48) : (sc._start + 0.48);
        const starDt = t - (starCue - ctx.visualLead);
        const starPop = starDt >= 0 ? spring(starDt, 9.2, 0.33) : 0;
        const circleProg = clamp01(starDt / 0.38);
        // Screen-Studio style smooth push-in toward top-right Star button!
        const camZoom = 1 + 0.11 * easeOutCubic(clamp01(starDt / 1.1));
        const liveTilt = -1.3 + floatRot(t, 1.3, 0.55);
        const liveY = floatY(t, 1.5, 4.5);
        const browserTitle = sc.browserUrl || (sc.repo ? `github.com/${String(sc.repo).replace(/\s+/g, "")}` : "github.com");

        // Gliding cursor moves onto the Star button and clicks at starDt = 0.28s
        const curMove = easeOutCubic(clamp01((starDt + 0.25) / 0.50));
        const curX = 560 + 275 * curMove;
        const curY = 190 - 118 * curMove;

        return `<div class="scene-layer" style="align-items:center;justify-content:center;gap:18px;">
          ${sc.title ? `<div class="vutu-title" style="font-size:46px;">${richTitle(sc.title)}</div>` : ""}
          <div style="position:relative;width:100%;transform:translateY(${liveY.toFixed(1)}px) scale(${cardE.toFixed(3)}) rotate(${liveTilt.toFixed(2)}deg);">
            <div class="nb-card" style="width:100%;overflow:hidden;box-shadow:10px 10px 0 #1A1A1A;">
              <div style="background:#1A1A1A;color:#FFF;padding:12px 20px;display:flex;align-items:center;gap:10px;">
                <span style="width:13px;height:13px;border-radius:50%;background:#EB6A50;"></span>
                <span style="width:13px;height:13px;border-radius:50%;background:#F7DF4B;"></span>
                <span style="width:13px;height:13px;border-radius:50%;background:#98E4CC;"></span>
                <span style="margin-left:8px;font-family:var(--font-mono);font-weight:800;font-size:21px;color:#F2EDE2;">🔒 ${esc(browserTitle)}</span>
              </div>
              <div style="position:relative;background:#FFFFFF;border-bottom:3px solid #1A1A1A;overflow:hidden;">
                <img src="${esc(shotSrc)}" style="width:100%;display:block;max-height:455px;object-fit:contain;background:#FFFFFF;transform-origin:92% 14%;transform:scale(${camZoom.toFixed(3)});">
                ${starDt >= 0 ? `
                <svg viewBox="0 0 950 455" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible;">
                  ${DK.handCircle ? DK.handCircle(878, 62, 66, 26, circleProg, "#EB6A50", 5.5) : ""}
                  ${DK.strokePath ? DK.strokePath("M 848 88 Q 815 210 790 315", clamp01((starDt - 0.12) / 0.30), { color: "#EB6A50", width: 4.5 }) : ""}
                </svg>
                <div style="position:absolute;bottom:14px;right:14px;width:274px;height:84px;border:3.5px solid #1A1A1A;border-radius:16px;box-shadow:6px 6px 0 #1A1A1A;background-color:#FFFFFF;background-image:url('${esc(shotSrc)}');background-size:1960px auto;background-position:98.7% ${Number(sc.starBgYPct ?? 11.4)}%;background-repeat:no-repeat;transform:scale(${starPop.toFixed(3)}) rotate(1.5deg);pointer-events:none;"></div>` : ""}
                ${(starDt >= -0.25 && DK.cursorOverlay) ? DK.cursorOverlay(curX, curY, starDt - 0.25, 0.88) : ""}
              </div>
              ${sc.desc ? `<div style="padding:15px 24px;font-size:25px;line-height:1.34;font-weight:700;color:#1A1A1A;background:#FFFDF8;">${esc(sc.desc)}</div>` : ""}
            </div>
          </div>
          ${(starDt >= 0 && sc.starBadge) ? `<div style="position:relative;transform:scale(${starPop.toFixed(3)}) rotate(-1.5deg);margin-top:2px;">
            ${DK.confettiBurst ? DK.confettiBurst(starDt / 0.85, 23, 12, 215) : ""}
            <span class="nb-pill yellow" style="font-size:41px;padding:12px 38px;border-radius:22px;border-width:3.5px;box-shadow:7px 7px 0 #1A1A1A;">${esc(sc.starBadge)}</span>
          </div>` : ""}
          ${tagsHtml ? `<div style="display:flex;gap:12px;flex-wrap:wrap;justify-content:center;">${tagsHtml}</div>` : ""}
        </div>`;
      }

      return `<div class="scene-layer" style="align-items:center;justify-content:center;gap:22px;">
        <div class="vutu-title" style="font-size:50px;">${richTitle(sc.title || "")}</div>
        <div class="nb-card" style="width:100%;padding:32px 36px;transform:scale(${cardE.toFixed(3)}) rotate(-0.8deg);">
          <div style="font-family:var(--font-mono);font-weight:900;font-size:32px;">⌘ ${esc(sc.repo || "misha-ai/toolkit")}</div>
          <div style="margin-top:14px;font-size:28px;line-height:1.38;font-weight:600;">${esc(sc.desc || "")}</div>
          <div style="margin-top:20px;display:flex;gap:12px;flex-wrap:wrap;">${tagsHtml}</div>
        </div>
      </div>`;
    },

    /**
     * 6b. vutuRepoMediaShowcase — Living Product Walkthrough + Perched Misha Mascot + Ken-Burns Zoom/Whip + Cursor + Drawn-Check Badges
     */
    vutuRepoMediaShowcase(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const cardE = spring(dt, 8.2, 0.36);
      const rawSlides = (Array.isArray(sc.slides) && sc.slides.length)
        ? sc.slides
        : [{ photo: sc.photo || sc.screenshot || ctx.resolveMediaSrc(sc, dt), label: sc.caption || "", color: "yellow", at: sc._start }];

      let activeIdx = 0;
      rawSlides.forEach((sl, idx) => {
        const cueT = ctx.resolveCue(sl.at, sc._start + idx * 1.6) - ctx.visualLead;
        if (t >= cueT) activeIdx = idx;
      });
      const curSlide = rawSlides[activeIdx] || rawSlides[0];
      const slideCueT = ctx.resolveCue(curSlide.at, sc._start) - ctx.visualLead;
      const slideAge = Math.max(0, t - slideCueT);
      const slideSp = spring(slideAge, 8.6, 0.36);
      const whipX = activeIdx > 0 ? (1 - clamp01(slideAge / 0.28)) * 85 : 0;
      // Smooth continuous Ken-Burns push-in inside the product window
      const kbScale = 1.0 + 0.08 * clamp01(slideAge / 3.2);
      const kbOrigin = activeIdx % 2 === 0 ? "55% 42%" : "45% 48%";
      const liveTilt = 1.1 + floatRot(t, 1.25, 0.5);
      const liveY = floatY(t, 1.55, 4.5);

      // Cursor smoothly glides across the UI screenshot to point at key area
      const curX = 310 + Math.sin(t * 1.4) * 155 + activeIdx * 110;
      const curY = 175 + Math.cos(t * 1.1) * 55;

      const slideBadgesHtml = rawSlides.map((sl, idx) => {
        if (!sl.label) return "";
        const sdt = t - (ctx.resolveCue(sl.at, sc._start + idx * 0.45) - ctx.visualLead);
        if (sdt < 0) return "";
        const se = spring(sdt, 9.0, 0.35);
        const isAct = idx === activeIdx;
        const col = sl.color || PASTEL_CYCLE[idx % 4];
        const rowTilt = isAct ? -0.7 : 0.4;
        return `<div style="transform:scale(${se.toFixed(3)}) rotate(${rowTilt}deg);width:100%;">
          <div class="nb-card" style="padding:13px 20px;background:${isAct ? (HEX_BY_COLOR[col] || '#F7DF4B') : '#FFFDF8'};border-width:${isAct ? '3.5px' : '2.5px'};display:flex;align-items:center;gap:14px;">
            <span style="width:36px;height:36px;border-radius:10px;border:2.5px solid #1A1A1A;background:#FFFDF8;display:inline-flex;align-items:center;justify-content:center;font-weight:900;font-size:20px;flex-shrink:0;">
              ${isAct && DK.handCheckSvg ? DK.handCheckSvg(clamp01(sdt / 0.32)) : (idx + 1)}
            </span>
            <span style="font-family:var(--font-head);font-weight:800;font-size:26px;line-height:1.26;color:#1A1A1A;">${esc(sl.label)}</span>
          </div>
        </div>`;
      }).join("");

      const extraPillsHtml = (sc.pills || sc.tags || []).map((p, idx) => {
        const pdt = t - (ctx.resolveCue(p.at, sc._start + 0.35 + idx * 0.3) - ctx.visualLead);
        if (pdt < 0) return "";
        const pe = spring(pdt, 9.2, 0.34);
        const col = p.color || PASTEL_CYCLE[(idx + 1) % 4];
        return `<span class="nb-pill round ${col}" style="font-size:25px;padding:9px 24px;box-shadow:4px 4px 0 #1A1A1A;transform:scale(${pe.toFixed(3)}) rotate(${idx % 2 === 0 ? -1.2 : 1.2}deg);">${esc(p.text)}</span>`;
      }).join("");

      return `<div class="scene-layer" style="align-items:center;justify-content:center;gap:16px;">
        ${sc.title ? `<div class="vutu-title" style="font-size:44px;">${richTitle(sc.title)}</div>` : ""}
        <div style="position:relative;width:100%;margin-top:${DK.mascotBot ? '26px' : '0'};transform:translateY(${liveY.toFixed(1)}px) scale(${cardE.toFixed(3)}) rotate(${liveTilt.toFixed(2)}deg);">
          ${DK.mascotBot ? `<div style="position:absolute;right:24px;top:-68px;z-index:30;pointer-events:none;">${DK.mascotBot(t, { size: 84, lookX: -2.5 })}</div>` : ""}
          <div class="nb-card" style="width:100%;overflow:hidden;box-shadow:10px 10px 0 #1A1A1A;">
            <div style="background:#1A1A1A;color:#FFF;padding:12px 20px;display:flex;align-items:center;justify-content:space-between;">
              <div style="display:flex;align-items:center;gap:10px;">
                <span style="width:13px;height:13px;border-radius:50%;background:#EB6A50;"></span>
                <span style="width:13px;height:13px;border-radius:50%;background:#F7DF4B;"></span>
                <span style="width:13px;height:13px;border-radius:50%;background:#98E4CC;"></span>
                <span style="margin-left:8px;font-family:var(--font-mono);font-weight:800;font-size:20px;color:#F2EDE2;">${esc(sc.windowTitle || sc.repo || "Giao diện thực tế")}</span>
              </div>
              ${rawSlides.length > 1 ? `<span style="padding:3px 14px;border-radius:999px;background:#F7DF4B;color:#1A1A1A;font-weight:900;font-size:18px;margin-right:76px;">${activeIdx + 1}/${rawSlides.length}</span>` : ""}
            </div>
            <div style="position:relative;background:#FFFFFF;padding:8px;overflow:hidden;display:flex;align-items:center;justify-content:center;">
              ${curSlide && curSlide.photo ? `<img src="${esc(curSlide.photo)}" style="width:100%;max-height:445px;object-fit:contain;border-radius:10px;display:block;transform-origin:${kbOrigin};transform:translateX(${whipX.toFixed(1)}px) scale(${(kbScale * (0.94 + 0.06 * slideSp)).toFixed(3)});">` : ""}
              ${DK.cursorOverlay ? DK.cursorOverlay(curX, curY, slideAge - 0.35, 0.84) : ""}
            </div>
          </div>
        </div>
        ${slideBadgesHtml ? `<div style="display:flex;flex-direction:column;gap:10px;width:100%;">${slideBadgesHtml}</div>` : ""}
        ${extraPillsHtml ? `<div style="display:flex;gap:12px;flex-wrap:wrap;justify-content:center;">${extraPillsHtml}</div>` : ""}
      </div>`;
    },

    /**
     * 6c. NEW vutuSvgFlowDiagram — Bespoke Stroke-by-Stroke Vector Architecture / Transformation Diagram
     * { title, nodes: [{ illust: "mic_wave"|"local_pc"|..., badge, label, color, at }], payoff: { text, color, at } }
     */
    vutuSvgFlowDiagram(sc, t, ctx) {
      const nodes = sc.nodes || [];
      const parts = [];
      nodes.forEach((nd, idx) => {
        const ndt = t - (ctx.resolveCue(nd.at, sc._start + idx * 0.75) - ctx.visualLead);
        if (ndt < 0) return;
        if (idx > 0) {
          const arrowP = clamp01(ndt / 0.32);
          parts.push(`<div style="height:56px;display:flex;align-items:center;justify-content:center;">
            <svg width="84" height="56" viewBox="0 0 84 56" style="overflow:visible;">
              ${DK.handArrow ? DK.handArrow(42, 4, 42, 50, arrowP, { color: "#5263F3", width: 7, bend: 0, headLen: 18 }) : ""}
            </svg>
          </div>`);
        }
        const sp = spring(ndt, 8.8, 0.34);
        const col = nd.color || PASTEL_CYCLE[idx % 4];
        const tilt = (idx % 2 === 0 ? -1.1 : 1.1) + floatRot(t, 1.3, 0.4, idx);
        parts.push(`<div class="nb-card" style="width:96%;padding:18px 26px;transform:scale(${sp.toFixed(3)}) rotate(${tilt.toFixed(2)}deg);display:flex;align-items:center;gap:22px;box-shadow:8px 8px 0 #1A1A1A;">
          <div style="width:220px;flex-shrink:0;background:#F2EDE2;border:2.5px solid #1A1A1A;border-radius:16px;padding:6px;">
            ${DK.illust ? DK.illust(nd.illust || "mic_wave", t, ndt) : ""}
          </div>
          <div style="flex:1;">
            ${nd.badge ? `<span class="nb-pill round ${col}" style="font-size:21px;padding:5px 18px;box-shadow:3px 3px 0 #1A1A1A;">${esc(nd.badge)}</span>` : ""}
            <div style="margin-top:10px;font-family:var(--font-head);font-weight:900;font-size:29px;line-height:1.28;">${esc(nd.label || "")}</div>
          </div>
        </div>`);
      });

      let payoffHtml = "";
      if (sc.payoff) {
        const pdt = t - (ctx.resolveCue(sc.payoff.at, sc._end - 1.1) - ctx.visualLead);
        if (pdt >= 0) {
          const pp = spring(pdt, 9.4, 0.32);
          payoffHtml = `<div style="position:relative;margin-top:10px;transform:scale(${pp.toFixed(3)}) rotate(-1.3deg);">
            ${DK.confettiBurst ? DK.confettiBurst(pdt / 0.8, 53, 10, 190) : ""}
            <span class="nb-pill ${sc.payoff.color || 'yellow'}" style="font-size:34px;padding:12px 38px;border-radius:20px;">${esc(sc.payoff.text)}</span>
          </div>`;
        }
      }

      return `<div class="scene-layer" style="align-items:center;justify-content:center;gap:8px;">
        ${sc.title ? `<div class="vutu-title" style="font-size:46px;margin-bottom:8px;">${richTitle(sc.title)}</div>` : ""}
        ${parts.join("")}
        ${payoffHtml}
      </div>`;
    },

    /**
     * 6d. NEW vutuFilmstripTimeline — Sliding Horizontal Illustrated Frame Conveyor + Rolling Counter (109K Viral Shot!)
     * { title, frames: [{ illust, tag, label, color, at }], terminalText }
     */
    vutuFilmstripTimeline(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const frames = sc.frames || [];
      let activeIdx = 0;
      frames.forEach((fr, idx) => {
        const cueT = ctx.resolveCue(fr.at, sc._start + idx * 1.1) - ctx.visualLead;
        if (t >= cueT) activeIdx = idx;
      });
      const slideOffset = -activeIdx * 340 + Math.sin(t * 1.4) * 10;
      const cardsHtml = frames.map((fr, idx) => {
        const isAct = idx === activeIdx;
        const col = fr.color || PASTEL_CYCLE[idx % 4];
        const scFactor = isAct ? 1.05 : 0.91;
        const rot = idx % 2 === 0 ? -1.4 : 1.4;
        return `<div class="nb-card" style="width:320px;flex-shrink:0;padding:18px;background:${isAct ? '#FFFDF8' : '#F6F2E9'};border-width:${isAct ? '4px' : '3px'};border-color:${isAct ? '#EB6A50' : '#1A1A1A'};transform:scale(${scFactor}) rotate(${rot}deg);display:flex;flex-direction:column;gap:14px;">
          <span class="nb-pill round ${col}" style="align-self:flex-start;font-size:21px;padding:5px 18px;box-shadow:3px 3px 0 #1A1A1A;">${esc(fr.tag || `0${idx + 1}`)}</span>
          <div style="background:#F2EDE2;border:2.5px solid #1A1A1A;border-radius:14px;padding:10px;">
            ${DK.illust ? DK.illust(fr.illust || "mic_wave", t, dt) : ""}
          </div>
          <div style="font-family:var(--font-head);font-weight:800;font-size:25px;line-height:1.28;">${esc(fr.label || "")}</div>
        </div>`;
      }).join("");

      const span = Math.max(1.5, sc._end - sc._start);
      const frameNum = Math.min(900, Math.max(12, Math.round(clamp01(dt / (span * 0.85)) * 900)));

      return `<div class="scene-layer" style="align-items:center;justify-content:center;gap:24px;">
        ${sc.title ? `<div class="vutu-title" style="font-size:48px;">${richTitle(sc.title)}</div>` : ""}
        <div style="width:100%;overflow:visible;display:flex;justify-content:center;">
          <div style="display:flex;gap:24px;transform:translateX(${(slideOffset + ((frames.length - 1) * 170)).toFixed(1)}px);">
            ${cardsHtml}
          </div>
        </div>
        <div style="display:flex;flex-direction:column;align-items:center;gap:12px;margin-top:8px;">
          <span class="nb-pill round dark" style="font-family:var(--font-mono);font-size:24px;padding:10px 30px;">${esc(sc.counterLabel || `Bước ${activeIdx + 1}/${Math.max(1, frames.length)} · Khung ${String(frameNum).padStart(4, "0")}/0900`)}</span>
          ${sc.terminalText ? `<span class="nb-pill round yellow" style="font-family:var(--font-mono);font-size:23px;padding:9px 28px;">&gt;_ ${esc(sc.terminalText)}</span>` : ""}
        </div>
      </div>`;
    },

    /**
     * 7. vutuStyleBentoGrid — 2x2 Animated Illustrated Bento Cards + Gliding Cursor Selection
     */
    vutuStyleBentoGrid(sc, t, ctx) {
      const cards = sc.cards || [];
      const defaultIllusts = ["mic_wave", "local_pc", "video_dub", "ui_palette_magic"];
      let selIdx = -1;
      let selAge = -1;
      const cardsHtml = cards.map((c, idx) => {
        const cdt = t - (ctx.resolveCue(c.at, sc._start + 0.12 + idx * 0.24) - ctx.visualLead);
        if (cdt < 0) return `<div style="min-height:220px;"></div>`;
        const ce = spring(cdt, 8.8, 0.35);
        const col = c.color || PASTEL_CYCLE[idx % 4];
        const selCue = c.selectAt ? ctx.resolveCue(c.selectAt, sc._start + 1.3) : (c.selected ? sc._start + 0.9 : 99999);
        const isSel = t >= (selCue - ctx.visualLead);
        if (isSel) { selIdx = idx; selAge = t - (selCue - ctx.visualLead); }
        const borderCol = isSel ? "#EB6A50" : "#1A1A1A";
        const barPct = Number(c.barPct || 0);
        const barAnim = Math.round(barPct * easeOutCubic(clamp01(cdt / 0.55)));
        const tilt = (idx % 2 === 0 ? -0.9 : 0.9) + floatRot(t, 1.3, 0.35, idx);
        const illustHtml = c.illust && DK.illust
          ? `<div style="margin:8px 0 4px 0;background:#F2EDE2;border:2px solid #1A1A1A;border-radius:12px;padding:4px;">${DK.illust(c.illust || defaultIllusts[idx % 4], t, cdt)}</div>`
          : "";
        return `<div class="nb-card" style="padding:20px;transform:scale(${ce.toFixed(3)}) rotate(${tilt.toFixed(2)}deg);border-color:${borderCol};border-width:${isSel ? '4.5px' : '3px'};display:flex;flex-direction:column;justify-content:space-between;min-height:220px;position:relative;">
          ${isSel ? `<div style="position:absolute;top:14px;right:14px;width:40px;height:40px;border-radius:50%;background:#98E4CC;border:2.5px solid #1A1A1A;display:flex;align-items:center;justify-content:center;">${DK.handCheckSvg ? DK.handCheckSvg(clamp01(selAge / 0.28)) : "✓"}</div>` : ""}
          <div>
            <span class="nb-pill round ${col}" style="font-size:23px;padding:5px 18px;box-shadow:3px 3px 0 #1A1A1A;">${esc(c.tag || c.title)}</span>
            ${illustHtml}
            <div style="margin-top:12px;font-size:24px;font-weight:700;line-height:1.32;color:#2B2823;">${esc(c.desc || c.sub || "")}</div>
          </div>
          ${barPct > 0 ? `<div style="margin-top:12px;"><div style="height:11px;background:#EAE3D5;border-radius:99px;border:1.5px solid #1A1A1A;overflow:hidden;"><div style="width:${barAnim}%;height:100%;background:${HEX_BY_COLOR[col] || '#EB6A50'};"></div></div></div>` : ""}
        </div>`;
      }).join("");

      return `<div class="scene-layer" style="justify-content:center;gap:18px;">
        <div style="text-align:center;">
          ${sc.bigStat ? `<div style="font-family:var(--font-head);font-weight:900;font-size:92px;line-height:1.0;">${esc(sc.bigStat)}</div>` : ""}
          ${sc.title ? `<div class="vutu-title" style="font-size:42px;margin-top:4px;">${richTitle(sc.title)}</div>` : ""}
        </div>
        <div style="position:relative;display:grid;grid-template-columns:1fr 1fr;gap:18px;width:100%;">
          ${cardsHtml}
          ${(selIdx >= 0 && DK.cursorOverlay) ? DK.cursorOverlay((selIdx % 2) * 470 + 340, Math.floor(selIdx / 2) * 240 + 160, selAge, 0.85) : ""}
        </div>
      </div>`;
    },

    /**
     * 8. vutuChecklistCard — Progressive Hand-Inked Checkmarks + Tracking Cursor
     */
    vutuChecklistCard(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const cardE = spring(dt, 8.2, 0.36);
      const items = sc.items || [];
      let lastChkIdx = -1;
      let lastChkAge = -1;
      const rows = items.map((it, idx) => {
        const idt = t - (ctx.resolveCue(it.at, sc._start + 0.18 + idx * 0.34) - ctx.visualLead);
        if (idt < 0) return "";
        const ie = easeOutCubic(clamp01(idt / 0.2));
        const chkCue = it.checkAt !== undefined ? ctx.resolveCue(it.checkAt, sc._start + 0.42 + idx * 0.38) : (sc._start + 0.42 + idx * 0.38);
        const chkAge = t - (chkCue - ctx.visualLead);
        const checked = chkAge >= 0;
        if (checked) { lastChkIdx = idx; lastChkAge = chkAge; }
        const chkSp = checked ? spring(chkAge, 10, 0.32) : 1;
        const boxBg = checked ? (HEX_BY_COLOR[it.color] || "#F7DF4B") : "#FFFDF8";
        return `<div style="display:flex;align-items:center;gap:18px;padding:14px 18px;border-radius:16px;background:${checked ? 'rgba(247,223,75,0.18)' : 'transparent'};opacity:${ie};transform:translateX(${((1 - ie) * 24).toFixed(1)}px);">
          <span style="width:42px;height:42px;border-radius:11px;border:3px solid #1A1A1A;background:${boxBg};display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;transform:scale(${chkSp.toFixed(3)});">
            ${checked ? (DK.handCheckSvg ? DK.handCheckSvg(clamp01(chkAge / 0.25)) : "✓") : ""}
          </span>
          <span style="font-family:var(--font-head);font-weight:800;font-size:31px;line-height:1.28;color:#1A1A1A;">${esc(it.text)}</span>
        </div>`;
      }).join("");

      return `<div class="scene-layer" style="align-items:center;justify-content:center;gap:20px;">
        <div class="vutu-title" style="font-size:48px;">${richTitle(sc.title || "3 bước [[oval:thực hiện]]")}</div>
        <div class="nb-card" style="position:relative;width:100%;padding:28px 32px;transform:translateY(${floatY(t, 1.5, 4).toFixed(1)}px) scale(${cardE.toFixed(3)}) rotate(${floatRot(t, 1.2, 0.35).toFixed(2)}deg);">
          ${sc.headerLabel ? `<div style="font-size:20px;font-weight:900;letter-spacing:0.06em;color:var(--text-muted);text-transform:uppercase;margin-bottom:12px;">${esc(sc.headerLabel)}</div>` : ""}
          <div style="display:flex;flex-direction:column;gap:8px;">${rows}</div>
          ${(lastChkIdx >= 0 && DK.cursorOverlay) ? DK.cursorOverlay(52, 74 + lastChkIdx * 86, lastChkAge, 0.82) : ""}
        </div>
      </div>`;
    },

    /**
     * 9. vutuPromptAnatomy4Part — Before/After Card Duel + Hand-Drawn Connecting Arrow + Rubber-Stamp Slam
     */
    vutuPromptAnatomy4Part(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const badE = spring(dt, 8.4, 0.36);
      const parts = sc.parts || ["bối cảnh", "việc cần làm", "định dạng", "ví dụ"];
      const cols = ["lavender", "yellow", "mint", "coral"];
      const pills = parts.map((p, i) => {
        const pe = spring(dt - i * 0.08, 9.0, 0.35);
        return `<span class="nb-pill round ${cols[i % 4]}" style="font-size:22px;padding:6px 18px;box-shadow:3px 3px 0 #1A1A1A;transform:scale(${pe.toFixed(3)});">${esc(p)}</span>`;
      }).join("");

      const goodAt = ctx.resolveCue(sc.goodAt, sc._start + 1.3) - ctx.visualLead;
      const goodAge = t - goodAt;
      const showGood = goodAge >= 0;
      const goodE = showGood ? spring(goodAge, 8.8, 0.34) : 0;
      const stampAge = goodAge - 0.25;
      const stampScale = stampAge >= 0 ? (1 + 0.65 * Math.exp(-stampAge * 10) * Math.cos(stampAge * 14)) : 0;
      const segsHtml = (sc.goodSegments || []).map((sg, i) => {
        const bg = HEX_BY_COLOR[sg.color || cols[i % 4]] || "#F7DF4B";
        return `<span style="background:${bg};padding:3px 10px;border-radius:8px;font-weight:700;">${esc(sg.text)}</span> `;
      }).join("");

      return `<div class="scene-layer" style="justify-content:center;gap:16px;">
        <div class="vutu-title" style="font-size:45px;">${richTitle(sc.title || "so sánh [[hl:trước & sau]]")}</div>
        <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;">${pills}</div>
        <div class="nb-card" style="padding:22px 26px;position:relative;transform:scale(${badE.toFixed(3)}) rotate(-0.8deg);">
          <span class="nb-pill round dark" style="font-size:19px;padding:4px 16px;margin-right:10px;">${esc(sc.badBadge || "lúc trước")}</span>
          <span style="font-size:27px;font-weight:700;">${esc(sc.badPrompt || "")}</span>
          <span style="position:absolute;right:20px;bottom:-16px;padding:5px 18px;border-radius:10px;background:#FFFDF8;border:2.5px solid #EB6A50;color:#EB6A50;font-weight:900;font-size:21px;transform:rotate(-3deg);">${esc(sc.badStamp || "dài dòng")}</span>
        </div>
        ${showGood ? `
        <div style="display:flex;justify-content:center;height:42px;">
          <svg width="70" height="42" viewBox="0 0 70 42" style="overflow:visible;">
            ${DK.handArrow ? DK.handArrow(35, 2, 35, 38, clamp01(goodAge / 0.28), { color: "#98E4CC", width: 6, bend: 0, headLen: 16 }) : ""}
          </svg>
        </div>
        <div class="nb-card" style="padding:24px 26px;transform:scale(${goodE.toFixed(3)}) rotate(0.7deg);position:relative;border-width:3.5px;">
          <div style="margin-bottom:10px;"><span class="nb-pill round dark" style="font-size:19px;padding:4px 16px;">${esc(sc.goodBadge || "sau khi bật")}</span></div>
          <div style="font-size:27px;line-height:1.45;">${segsHtml}</div>
          ${stampAge >= 0 ? `<span class="nb-pill round mint" style="position:absolute;right:20px;bottom:-20px;font-size:23px;padding:6px 22px;transform:scale(${stampScale.toFixed(3)}) rotate(-2.5deg);">✓ ${esc(sc.goodStamp || "dùng ngay")}</span>` : ""}
          ${(stampAge >= 0 && DK.confettiBurst) ? DK.confettiBurst(stampAge / 0.75, 61, 10, 180) : ""}
        </div>` : ""}
      </div>`;
    },

    /**
     * 10. vutu3dBarChart — Extruding Isometric 3D Pastel Bars + Cursor Clicking Toggle Switch
     */
    vutu3dBarChart(sc, t, ctx) {
      const bars = sc.bars || [];
      const maxV = Math.max(1, ...bars.map(b => Number(b.value || 10)));
      const nBars = Math.max(1, bars.length);
      const bw = nBars <= 2 ? 176 : (nBars === 3 ? 148 : 122);
      const gap = nBars <= 2 ? 96 : (nBars === 3 ? 64 : 44);
      const totalW = nBars * bw + (nBars - 1) * gap + 24;
      const startX = Math.max(36, Math.round((920 - totalW) / 2));
      const svgBars = bars.map((b, idx) => {
        const bdt = t - (ctx.resolveCue(b.at, sc._start + 0.22 + idx * 0.24) - ctx.visualLead);
        const p = bdt >= 0 ? spring(bdt, 8.0, 0.38) : 0;
        const colHex = HEX_BY_COLOR[b.color || PASTEL_CYCLE[idx % 4]] || "#F7DF4B";
        const x = startX + idx * (bw + gap);
        const fullH = Math.round((Number(b.value || 10) / maxV) * 245);
        const h = Math.max(12, Math.round(fullH * Math.max(0.04, p)));
        const y = 338 - h;
        const dx = 22, dy = -16;
        const valLbl = b.valueLabel || "";
        return `<g opacity="${bdt >= 0 ? 1 : 0}">
          <rect x="${x}" y="${y}" width="${bw}" height="${h}" fill="${colHex}" stroke="#1A1A1A" stroke-width="3.5"/>
          <polygon points="${x},${y} ${x+dx},${y+dy} ${x+bw+dx},${y+dy} ${x+bw},${y}" fill="${colHex}" stroke="#1A1A1A" stroke-width="3.5" filter="brightness(1.08)"/>
          <polygon points="${x+bw},${y} ${x+bw+dx},${y+dy} ${x+bw+dx},${y+h+dy} ${x+bw},${y+h}" fill="${colHex}" stroke="#1A1A1A" stroke-width="3.5" filter="brightness(0.84)"/>
          ${valLbl ? `<text x="${x + bw/2 + 10}" y="${y - 26}" text-anchor="middle" font-family="Be Vietnam Pro, Segoe UI, sans-serif" font-weight="900" font-size="27" fill="#1A1A1A">${esc(valLbl)}</text>` : ""}
          <text x="${x + bw/2}" y="380" text-anchor="middle" font-family="Be Vietnam Pro, Segoe UI, sans-serif" font-weight="800" font-size="25" fill="#1A1A1A">${esc(b.label)}</text>
        </g>`;
      }).join("");

      const togAt = sc._start + 1.15;
      const togAge = t - togAt;
      const togOn = togAge >= 0;
      return `<div class="scene-layer" style="align-items:center;justify-content:center;gap:16px;">
        ${sc.kickerPill ? `<span class="nb-pill round white" style="font-size:25px;padding:8px 26px;">${esc(sc.kickerPill)}</span>` : ""}
        ${sc.highlightPill ? `<span class="nb-pill round yellow" style="font-size:30px;padding:10px 30px;transform:rotate(-1deg);">${esc(sc.highlightPill)}</span>` : ""}
        <svg viewBox="0 0 920 405" style="width:100%;height:395px;overflow:visible;">${svgBars}</svg>
        ${sc.bottomToggleText ? `<div class="nb-card" style="position:relative;width:84%;padding:16px 28px;display:flex;align-items:center;justify-content:space-between;">
          <span style="font-weight:900;font-size:28px;">▶ ${esc(sc.bottomToggleText)}</span>
          <span style="width:86px;height:44px;border-radius:999px;background:${togOn ? '#98E4CC' : '#DDD'};border:3px solid #1A1A1A;display:inline-flex;align-items:center;padding:4px;justify-content:${togOn ? 'flex-end' : 'flex-start'};">
            <span style="width:30px;height:30px;border-radius:50%;background:#FFFDF8;border:2.5px solid #1A1A1A;"></span>
          </span>
          ${(t >= togAt - 0.35 && DK.cursorOverlay) ? DK.cursorOverlay(690, 26, togAge, 0.85) : ""}
        </div>` : ""}
      </div>`;
    },

    /**
     * 11. vutuRevenueCalc — Math Formula Card + Confetti-Bursting Giant Money/Metric Banner
     */
    vutuRevenueCalc(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const cardE = spring(dt, 8.2, 0.36);
      const amtDt = t - (ctx.resolveCue(sc.amountAt, sc._start + 0.55) - ctx.visualLead);
      const amtE = amtDt >= 0 ? spring(amtDt, 9.5, 0.32) : 0;
      const linesHtml = (sc.formulaLines || []).map(l =>
        `<div style="font-family:var(--font-head);font-weight:900;font-size:36px;line-height:1.3;">${esc(l)}</div>`
      ).join("");

      return `<div class="scene-layer" style="align-items:center;justify-content:center;gap:22px;">
        <div class="nb-card" style="width:94%;padding:28px 36px;transform:scale(${cardE.toFixed(3)});">
          ${sc.label ? `<div style="font-size:23px;font-weight:700;color:var(--text-muted);margin-bottom:8px;">${esc(sc.label)}</div>` : ""}
          ${linesHtml}
        </div>
        ${amtDt >= 0 ? `<div style="position:relative;width:94%;display:flex;justify-content:center;">
          ${DK.confettiBurst ? DK.confettiBurst(amtDt / 0.85, 71, 14, 240) : ""}
          <div class="nb-pill yellow" style="width:100%;padding:22px 34px;border-radius:26px;border-width:4px;box-shadow:9px 9px 0 #1A1A1A;font-size:98px;transform:scale(${amtE.toFixed(3)}) rotate(-1.6deg);">${esc(sc.bigAmount || "")}</div>
        </div>` : ""}
        ${sc.footnote ? `<div style="margin-top:12px;font-size:21px;color:var(--text-muted);font-weight:700;">${esc(sc.footnote)}</div>` : ""}
      </div>`;
    },

    /**
     * 12. vutuStepBootstrapper — Horizontal 3-Step Pill Bar + Animated Showcase Window
     */
    vutuStepBootstrapper(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const cardE = spring(dt, 8.2, 0.36);
      const activeIdx = Math.max(1, Number(sc.activeStep || 1)) - 1;
      const stepLabels = sc.stepLabels || ["① bước 1", "② bước 2", "③ bước 3"];
      const stepperHtml = stepLabels.map((lbl, i) => {
        let cls = "white";
        if (i < activeIdx) cls = "mint";
        else if (i === activeIdx) cls = "dark";
        return `<span class="nb-pill round ${cls}" style="flex:1;font-size:22px;padding:10px 14px;box-shadow:${i === activeIdx ? 'none' : '3px 3px 0 #1A1A1A'};">${esc(lbl)}</span>`;
      }).join("");

      const mediaSrc = ctx.resolveMediaSrc(sc, dt);
      return `<div class="scene-layer" style="justify-content:center;gap:20px;">
        <div style="display:flex;gap:12px;width:100%;">${stepperHtml}</div>
        <div class="nb-card" style="width:100%;overflow:hidden;transform:translateY(${floatY(t, 1.5, 4).toFixed(1)}px) scale(${cardE.toFixed(3)});">
          <div style="background:#1A1A1A;color:#FFF;padding:14px 22px;display:flex;align-items:center;gap:10px;">
            <span style="width:13px;height:13px;border-radius:50%;background:#EB6A50;"></span>
            <span style="width:13px;height:13px;border-radius:50%;background:#F7DF4B;"></span>
            <span style="width:13px;height:13px;border-radius:50%;background:#98E4CC;"></span>
            <span style="margin-left:10px;font-weight:800;font-size:23px;">${esc(sc.windowTitle || "Misha AI")}</span>
          </div>
          <div style="padding:28px;min-height:300px;display:flex;flex-direction:column;justify-content:space-between;gap:20px;">
            ${sc.chatBubble ? `<div style="align-self:flex-end;max-width:88%;padding:18px 24px;border-radius:20px;background:#DCD6FF;border:2.5px solid #1A1A1A;font-size:27px;font-weight:700;line-height:1.38;">${esc(sc.chatBubble)}</div>` : ""}
            ${sc.illust && DK.illust ? `<div>${DK.illust(sc.illust, t, dt)}</div>` : ""}
            ${mediaSrc ? `<img src="${esc(mediaSrc)}" style="width:100%;max-height:260px;object-fit:contain;border-radius:14px;border:2px solid #1A1A1A;">` : ""}
            ${sc.resultBanner ? `<div class="nb-pill round yellow" style="width:100%;font-size:25px;padding:12px 22px;">✓ ${esc(sc.resultBanner)}</div>` : ""}
          </div>
        </div>
      </div>`;
    },

    /**
     * 13. vutuSeriesDayIntro — Numbered Series Intro Card + Cheering Mascot
     */
    vutuSeriesDayIntro(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const pop = spring(dt, 8.6, 0.34);
      const dayNum = Number(sc.dayNumber || 1);
      const totalDays = Number(sc.totalDays || 15);
      const squares = Array.from({ length: totalDays }, (_, i) =>
        `<span style="width:24px;height:24px;border-radius:5px;border:2.5px solid #1A1A1A;background:${i < dayNum ? '#F7DF4B' : '#FFFDF8'};display:inline-block;"></span>`
      ).join("");

      return `<div class="scene-layer" style="align-items:center;justify-content:center;gap:24px;text-align:center;">
        <span class="nb-pill round lavender serif-italic" style="font-size:30px;padding:10px 30px;">${esc(sc.seriesName || "series AI thực chiến từ số 0")}</span>
        <div style="display:flex;align-items:center;justify-content:center;gap:32px;margin-top:8px;">
          <div style="text-align:left;">
            <div class="serif-italic" style="font-size:48px;margin-bottom:8px;">tập</div>
            <div class="nb-pill yellow" style="width:236px;height:236px;font-size:142px;border-radius:34px;border-width:4px;box-shadow:9px 9px 0 #1A1A1A;transform:scale(${pop.toFixed(3)}) rotate(-2deg);">${dayNum}</div>
          </div>
          ${sc.character ? `<img src="${esc(sc.character)}" style="height:300px;object-fit:contain;">` : (DK.mascotBot ? DK.mascotBot(t, { size: 190, mood: "cheer" }) : "")}
        </div>
        <div class="vutu-title" style="font-size:48px;margin-top:12px;">${richTitle(sc.title || "")}</div>
        <div style="margin-top:10px;">
          <div style="font-weight:800;font-size:23px;margin-bottom:10px;">tập ${dayNum}/${totalDays}</div>
          <div style="display:flex;gap:8px;justify-content:center;">${squares}</div>
        </div>
      </div>`;
    },

    /**
     * 14. vutuStatementStack — Bold Spring-Bouncing Statement Banners + Confetti Accent
     */
    vutuStatementStack(sc, t, ctx) {
      const lines = sc.lines || [
        { kind: "text", text: sc.title || "kết quả nhận được", at: sc._start },
        { kind: "pill", text: sc.pill1 || "nhanh & chính xác 100%", color: "yellow", tilt: -1.2, at: sc._start + 0.35 }
      ];
      const html = lines.map((ln, idx) => {
        const ldt = t - (ctx.resolveCue(ln.at, sc._start + idx * 0.38) - ctx.visualLead);
        if (ldt < 0) return "";
        const pop = spring(ldt, 9.0, 0.34);
        if (ln.kind === "pill") {
          const liveTilt = (ln.tilt || 0) + floatRot(t, 1.4, 0.4, idx);
          return `<div style="position:relative;transform:scale(${pop.toFixed(3)}) rotate(${liveTilt.toFixed(2)}deg);margin:10px 0;">
            ${(idx === lines.length - 1 && DK.confettiBurst) ? DK.confettiBurst(ldt / 0.8, 83, 10, 200) : ""}
            <span class="nb-pill ${ln.color || 'yellow'}" style="font-size:48px;padding:15px 44px;border-radius:22px;border-width:3.5px;box-shadow:7px 7px 0 #1A1A1A;">${esc(ln.text)}</span>
          </div>`;
        }
        return `<div class="vutu-title" style="font-size:52px;transform:scale(${pop.toFixed(3)});margin:6px 0;">${richTitle(ln.text)}</div>`;
      }).join("");
      return `<div class="scene-layer" style="align-items:center;justify-content:center;text-align:center;gap:12px;">${html}</div>`;
    },

    /**
     * 15. vutuFollowCommentCta — Redirects to Open Repo-Search CTA whenever repoSearch is provided
     */
    vutuFollowCommentCta(sc, t, ctx) {
      return R.vutuRepoSearchCta(sc, t, ctx);
    },

    /**
     * 15b. vutuRepoSearchCta — Cheering Misha Bot Mascot + Live GitHub Search Typing + Gliding Cursor Clicking Like/Comment/Follow with Confetti!
     */
    vutuRepoSearchCta(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const headE = spring(dt, 8.6, 0.35);
      const repoStr = String(sc.repoSearch || sc.repo || "misha-ai/toolkit").trim();
      const typeStart = 0.16;
      const typeDur = 0.92;
      const typedLen = Math.max(0, Math.min(repoStr.length, Math.floor(clamp01((dt - typeStart) / typeDur) * repoStr.length)));
      const typedRepo = repoStr.slice(0, typedLen);
      const openClickAt = typeStart + typeDur + 0.08;
      const typeDone = dt >= openClickAt;
      const repoFontPx = repoStr.length > 30 ? 27 : (repoStr.length > 23 ? 31 : 35);

      const engageCue = sc.engageAt !== undefined ? (ctx.resolveCue(sc.engageAt, sc._start + 1.35) - ctx.visualLead) : (sc._start + 1.35);
      const engDt = t - engageCue;
      const actions = [
        { icon: "👍", label: sc.likeLabel || "THẢ 1 LIKE", color: "yellow", delay: 0.0 },
        { icon: "💬", label: sc.commentLabel || "BÌNH LUẬN", color: "lavender", delay: 0.16 },
        { icon: "✓", label: sc.followLabel || "THEO DÕI", color: "mint", delay: 0.32 }
      ];
      const actionsHtml = actions.map((ac, idx) => {
        const adt = engDt - ac.delay;
        if (adt < 0) return "";
        const ae = spring(adt, 9.4, 0.32);
        const tilt = (idx - 1) * 1.1 + floatRot(t, 1.5, 0.35, idx);
        return `<span class="nb-pill ${ac.color}" style="font-size:27px;padding:13px 22px;border-radius:18px;box-shadow:5px 5px 0 #1A1A1A;transform:scale(${ae.toFixed(3)}) rotate(${tilt.toFixed(2)}deg);">${ac.icon} ${esc(ac.label)}</span>`;
      }).join("");

      const recDt = engDt - 0.46;
      const recHtml = recDt >= 0
        ? `<div style="position:relative;transform:scale(${spring(recDt, 8.8, 0.35).toFixed(3)}) rotate(-0.8deg);width:94%;">
            ${DK.confettiBurst ? DK.confettiBurst(engDt / 0.9, 97, 14, 240) : ""}
            <div class="nb-card" style="padding:18px 26px;background:#FFFDF8;text-align:center;font-family:var(--font-head);font-weight:800;font-size:28px;line-height:1.34;color:#1A1A1A;">
              ✨ ${esc(sc.recommendText || "để được đề xuất thêm nhiều mẹo AI hay mỗi ngày")}
            </div>
           </div>`
        : "";

      // Cursor trajectory: clicks [✓ Mở ngay] at openClickAt, then glides down to click [👍 THẢ 1 LIKE] at engageCue!
      let cursorHtml = "";
      if (DK.cursorOverlay && dt >= 0.6) {
        if (engDt < -0.15) {
          const p1 = easeOutCubic(clamp01((dt - 0.6) / Math.max(0.2, openClickAt - 0.6)));
          cursorHtml = DK.cursorOverlay(520 + 255 * p1, 490 + 108 * p1, dt - openClickAt, 0.9);
        } else {
          const p2 = easeOutCubic(clamp01((engDt + 0.15) / 0.32));
          cursorHtml = DK.cursorOverlay(775 - 535 * p2, 598 + 182 * p2, engDt - 0.15, 0.9);
        }
      }

      return `<div class="scene-layer" style="align-items:center;justify-content:center;gap:20px;">
        <div style="display:flex;align-items:center;gap:18px;width:94%;transform:scale(${headE.toFixed(3)});">
          ${DK.mascotBot ? `<div style="flex-shrink:0;">${DK.mascotBot(t, { size: 104, mood: "cheer" })}</div>` : ""}
          <div class="nb-card" style="flex:1;padding:18px 24px;">
            <div style="font-family:var(--font-head);font-weight:900;font-size:33px;">${esc(sc.handle || "Misha AI")}</div>
            <div style="font-size:22px;color:var(--text-muted);font-weight:700;margin-top:2px;">${esc(sc.sub || "Khám phá repo & công cụ AI miễn phí mỗi ngày")}</div>
          </div>
        </div>

        <div class="nb-card" style="width:94%;padding:24px 28px;background:#FFFDF8;box-shadow:9px 9px 0 #1A1A1A;transform:translateY(${floatY(t, 1.5, 3.5).toFixed(1)}px);">
          <div style="font-size:23px;font-weight:900;color:#5263F3;margin-bottom:12px;text-transform:uppercase;letter-spacing:0.03em;">
            🔍 ${esc(sc.searchPrompt || "Lên GitHub tìm đúng tên repo:")}
          </div>
          <div style="padding:18px 22px;border-radius:18px;background:#F2EDE2;border:3px solid #1A1A1A;display:flex;align-items:center;justify-content:space-between;gap:12px;">
            <span style="font-family:var(--font-mono);font-weight:900;font-size:${repoFontPx}px;color:#1A1A1A;word-break:break-all;">
              ${esc(typedRepo)}<span style="color:#EB6A50;">${typeDone ? "" : "|"}</span>
            </span>
            <span style="padding:6px 16px;border-radius:999px;background:${typeDone ? '#98E4CC' : '#F7DF4B'};border:2.5px solid #1A1A1A;font-weight:900;font-size:21px;flex-shrink:0;">${typeDone ? "✓ Mở ngay" : "Tìm"}</span>
          </div>
          ${typeDone ? `<div style="margin-top:14px;font-size:23px;font-weight:800;color:#2E5B48;">✓ ${esc(sc.searchBadge || "Tải về dùng miễn phí ngay · Không cần chờ gửi link")}</div>` : ""}
        </div>

        ${actionsHtml ? `<div style="display:flex;gap:14px;flex-wrap:wrap;justify-content:center;width:96%;">${actionsHtml}</div>` : ""}
        ${recHtml}
        ${cursorHtml}
      </div>`;
    },

    /**
     * 16. vutuDailyNewsStack — Fast News Cards with Spring Pop
     */
    vutuDailyNewsStack(sc, t, ctx) {
      const items = sc.newsItems || [];
      const rows = items.map((n, idx) => {
        const ndt = t - (ctx.resolveCue(n.at, sc._start + idx * 0.48) - ctx.visualLead);
        if (ndt < 0) return "";
        const ne = spring(ndt, 8.8, 0.35);
        const col = PASTEL_CYCLE[idx % 4];
        return `<div class="nb-card" style="padding:18px 24px;transform:scale(${ne.toFixed(3)}) rotate(${idx % 2 === 0 ? -0.5 : 0.5}deg);display:flex;gap:18px;align-items:flex-start;">
          <span class="nb-pill ${col}" style="font-size:25px;padding:6px 15px;border-radius:12px;flex-shrink:0;">0${idx + 1}</span>
          <div>
            <div style="font-weight:900;font-size:27px;line-height:1.28;">${esc(n.headline)}</div>
            <div style="margin-top:8px;font-size:22px;font-weight:700;color:#2E5B48;">→ ${esc(n.action)}</div>
          </div>
        </div>`;
      }).join("");
      return `<div class="scene-layer" style="justify-content:center;gap:15px;">
        <div class="vutu-title" style="font-size:44px;margin-bottom:6px;">${richTitle(sc.title || "tin AI [[hl:đáng chú ý]]")}</div>
        ${rows}
      </div>`;
    }
  };

  // Standard aliases
  R.kineticHook = R.vutuHookStack;
  R.codeCanvasDiagram = R.vutuRepoSkillCard;
  R.dataChart = R.vutu3dBarChart;
  R.timelineChain = R.vutuCodeTimeline;
  R.browserShowcase = R.vutuStepBootstrapper;
  R.bentoCollage = R.vutuStyleBentoGrid;
  R.vutuIconBentoGrid = R.vutuStyleBentoGrid;
  R.quoteHighlight = R.vutuStatementStack;
  R.montageOutro = R.vutuRepoSearchCta;
  R.vsDuel = R.vutuPromptAnatomy4Part;

  window.SCENE_RENDERERS = R;
})();
