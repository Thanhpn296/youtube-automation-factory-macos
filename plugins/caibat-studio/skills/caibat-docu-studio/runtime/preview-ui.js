/* caibat-docu-studio · Interactive Preview HUD (active only when URL has ?preview=1) */
(function () {
  window.initCaibatPreview = function (dir) {
    if (!new URLSearchParams(location.search).has('preview')) return;
    document.body.classList.add('preview-mode');

    const stage = document.getElementById('stage');
    const vp = document.createElement('div');
    vp.id = 'preview-viewport';
    stage.parentNode.insertBefore(vp, stage);
    vp.appendChild(stage);

    const safe = document.createElement('div');
    safe.className = 'cb-safe-overlay';
    stage.appendChild(safe);

    const fit = () => {
      const sc = Math.min((window.innerWidth - 36) / 1920, (window.innerHeight - 104) / 1080);
      vp.style.width = '1920px';
      vp.style.height = '1080px';
      vp.style.transform = `scale(${sc.toFixed(4)})`;
    };
    fit();
    window.addEventListener('resize', fit);

    const audio = new Audio('audio_mix.wav');
    audio.preload = 'auto';

    const bar = document.createElement('div');
    bar.id = 'director-bar';
    bar.innerHTML = `
      <button id="db-play">▶ Play</button>
      <span id="db-time" style="min-width:118px">0.00 / ${dir.duration.toFixed(1)}s</span>
      <input id="db-scrub" type="range" min="0" max="${dir.duration.toFixed(2)}" step="0.033" value="0">
      <div id="director-zones"></div>
      <button id="db-safe">Safe Zone</button>
      <button id="db-snap">PNG</button>
    `;
    document.body.appendChild(bar);

    const zWrap = bar.querySelector('#director-zones');
    dir.compiled.forEach((sc, i) => {
      const b = document.createElement('button');
      b.textContent = `${i + 1}.${sc.id}`;
      b.title = `${sc.title} (${sc.tStart.toFixed(1)}s)`;
      b.onclick = () => seek(sc.tStart + 0.25);
      zWrap.appendChild(b);
    });

    const playBtn = bar.querySelector('#db-play');
    const timeEl = bar.querySelector('#db-time');
    const scrub = bar.querySelector('#db-scrub');
    const safeBtn = bar.querySelector('#db-safe');
    let playing = false, rafId = 0, curT = 0, wallStart = 0;

    function updateUI(t) {
      curT = Math.max(0, Math.min(dir.duration, t));
      dir.render(curT);
      scrub.value = curT.toFixed(3);
      timeEl.textContent = `${curT.toFixed(2)} / ${dir.duration.toFixed(1)}s`;
    }
    function seek(t) {
      updateUI(t);
      if (!Number.isNaN(audio.duration)) audio.currentTime = curT;
      if (playing) wallStart = performance.now() / 1000 - curT;
    }
    function tick() {
      if (!playing) return;
      const t = audio.paused ? (performance.now() / 1000 - wallStart) : audio.currentTime;
      if (t >= dir.duration) {
        playing = false;
        playBtn.textContent = '▶ Play';
        audio.pause();
        updateUI(dir.duration);
        return;
      }
      updateUI(t);
      rafId = requestAnimationFrame(tick);
    }
    playBtn.onclick = () => {
      playing = !playing;
      playBtn.textContent = playing ? '⏸ Pause' : '▶ Play';
      if (playing) {
        wallStart = performance.now() / 1000 - curT;
        audio.currentTime = curT;
        audio.play().catch(() => {});
        rafId = requestAnimationFrame(tick);
      } else {
        cancelAnimationFrame(rafId);
        audio.pause();
      }
    };
    scrub.oninput = () => seek(parseFloat(scrub.value));
    safeBtn.onclick = () => {
      safe.classList.toggle('on');
      safeBtn.classList.toggle('active');
    };
    bar.querySelector('#db-snap').onclick = () => alert(`Timestamp hiện tại: ${curT.toFixed(2)}s`);
    window.addEventListener('keydown', e => {
      if (e.code === 'Space') { e.preventDefault(); playBtn.click(); }
      if (e.code === 'ArrowRight') seek(curT + 0.5);
      if (e.code === 'ArrowLeft') seek(curT - 0.5);
    });
  };
})();
