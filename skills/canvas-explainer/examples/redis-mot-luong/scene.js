// Redis 1 luồng — demo of the canvas-explainer skill. Voice = master clock (timing.js).
const T = Explainer.Timing(window.TIMING);
const S = Explainer.create({ duration: T.duration });
const P = C.P;
const s = T.s, e = T.e, w = T.ws;
const add = o => S.add(o);

/* ============ AREA A · HOOK (0,0) — architecture with the small red box ============ */
const app = add({ x: -620, y: 0, html: C.art('laptop', 170) });
const appL = add({ x: -620, y: 120, html: C.label('ứng dụng', { size: 30, color: P.muted }) });
const db = add({ x: 620, y: 0, html: C.tile(C.logo('postgresql', 74), 120) });
const dbL = add({ x: 620, y: 120, html: C.label('cơ sở dữ liệu', { size: 30, color: P.muted }) });
const slot = add({ x: 0, y: 0, html: C.tile('', 120, { accent: P.red }) });
const redisLogo = add({ x: 0, y: 0, html: C.logo('redis', 76), z: 12 });
const redisL = add({ x: 0, y: 118, html: C.label('Redis', { size: 40 }) });
const w1 = S.wire({ from: [-520, 0], to: [-62, 0], curve: 'straight' });
const w2 = S.wire({ from: [62, 0], to: [558, 0], curve: 'straight' });
// incoming traffic (requests) — flowing dots on 3 lanes into the app
const lanes = [-70, 0, 70].map((y, i) => add({ x: -1080, y, html: C.conveyor(C.dotsLine(10, 40, i === 1 ? P.gold : '#6b5a33'), { w: 360, h: 30 }), update: C.conveyorUpdate({ t0: 0, speed: 90 + i * 25, dir: 1 }) }));

const t_h1 = s('hook.1');
app.show(t_h1 + .3, 'pop'); appL.show(t_h1 + .6, 'fade');
db.show(w('hook.1', 'cơ sở dữ liệu') - .2, 'pop'); dbL.show(w('hook.1', 'cơ sở dữ liệu'), 'fade');
slot.show(w('hook.1', 'ô nhỏ'), 'pop');
w1.show(w('hook.1', 'nằm giữa'), 'draw', .6); w2.show(w('hook.1', 'nằm giữa') + .3, 'draw', .6);
redisLogo.show(w('hook.2', 'Redis'), 'pop'); redisL.show(w('hook.2', 'Redis') + .15, 'up');
lanes.forEach((l, i) => l.show(w('hook.2', 'hàng triệu') + i * .15, 'fade'));
slot.pulse(w('hook.2', 'bộ nhớ đệm'), 1.08);
S.cam(0, { x: 0, y: 0, z: 1.08 }, .01); S.drift(0, s('hook.3'), { dz: .05 });
// hook.3 paradox: push in, dim the rest
S.cam(s('hook.3'), { x: 0, y: 30, z: 1.45 }, 1.6);
[app, appL, db, dbL, w1, w2, ...lanes].forEach(x => x.dim(s('hook.3'), .22, .8));
// hook.4 one single thread
const lane1 = S.wire({ from: [-260, 250], to: [260, 250], curve: 'straight', color: P.gold, width: 4 });
const one = add({ x: -330, y: 250, html: C.bigNumber('1', { size: 84 }) });
const oneL = add({ x: 0, y: 300, html: C.label('luồng duy nhất', { size: 32, color: P.gold }) });
one.show(w('hook.4', 'một luồng'), 'pop'); lane1.show(w('hook.4', 'một luồng') + .1, 'draw', .9); oneL.show(w('hook.4', 'duy nhất'), 'up');
// hook.5 servers with many cores — 8×8 core grid, only one lit
const coreHtml = lit => { const a = []; for (let i = 0; i < 64; i++) a.push(i === lit ? '<i style="background:#3b3223;border-color:#c9a14a"></i>' : '<i></i>'); return `<div class="cores">${a.join('')}</div>`; };
const cores = add({ x: 1150, y: 40, html: coreHtml(-1), cls: 'coresWrap' });
const coresL = add({ x: 1150, y: -270, html: C.label('hàng trăm nhân CPU', { size: 34, color: P.muted }) });
S.cam(s('hook.5'), { x: 600, y: 40, z: .95 }, 1.4);
cores.show(w('hook.5', 'hàng chục'), 'fade', .4); coresL.show(w('hook.5', 'hàng trăm'), 'fade');
cores.at(w('hook.5', 'một nhân'), n => n.innerHTML = coreHtml(27));
const fast = add({ x: 0, y: -170, html: C.tile(C.icon('gauge', 48), 78) });
const fastL = add({ x: 0, y: -245, html: C.label('nhanh nhất', { size: 32 }) });
fast.show(w('hook.5', 'nhanh nhất'), 'pop'); fastL.show(w('hook.5', 'nhanh nhất') + .15, 'up');
[slot, redisLogo, redisL].forEach(x => x.pulse(w('hook.5', 'nhanh nhất'), 1.06));

/* ============ AREA B · LOCK (3000,0) — threads queue for one lock ============ */
const BX = 3000;
S.cam(s('lock.1') - .3, { x: BX, y: 0, z: 1 }, 1.5);
const dataCell = add({ x: BX + 420, y: 60, html: C.cell('42', 'gold', 84) });
const lockI = add({ x: BX + 420, y: -80, html: C.art('lock', 96) });
const devs = [-260, -130, 0, 130, 260].map((y, i) => add({ x: BX - 380, y, html: C.art('dev_neutral', 104) }));
const devWires = [-260, -130, 0, 130, 260].map(y => S.wire({ from: [BX - 320, y], to: [BX + 365, -80], color: '#4a4f58', width: 2 }));
const t_l1 = w('lock.1', 'đa luồng');
devs.forEach((d, i) => d.show(t_l1 + i * .18, 'pop'));
lockI.show(w('lock.2', 'chiếc khóa'), 'drop'); dataCell.show(w('lock.2', 'mẩu dữ liệu'), 'pop');
devWires.forEach((wr, i) => wr.show(w('lock.2', 'xếp hàng') + i * .12, 'draw', .7));
// lock.3 one holds the lock
const t_hold = w('lock.3', 'giữ khóa');
devs[2].to(t_hold, { x: BX + 230, y: 40 }, .9, 'inOut'); devWires[2].hide(t_hold, 'fade', .3);
const ok = add({ x: BX + 290, y: -40, html: C.checkBadge(42) }); ok.show(t_hold + .9, 'pop');
const t_wait = w('lock.3', 'đứng chờ');
[0, 1, 3, 4].forEach(i => devs[i].at(t_wait + i * .08, n => n.innerHTML = C.art('dev_stressed', 104)));
const clk = add({ x: BX - 560, y: 0, html: C.tile(C.icon('clock', 44), 74) }); clk.show(t_wait + .3, 'pop');
// lock.4 longer queue + context switching
const more = [-195, -65, 65, 195].map(y => add({ x: BX - 520, y, html: C.art('dev_stressed', 92) }));
clk.to(w('lock.4', 'càng nhiều'), { x: BX - 700 }, .6);
more.forEach((d, i) => d.show(w('lock.4', 'càng nhiều') + i * .15, 'pop'));
const qL = add({ x: BX - 450, y: 360, html: C.label('hàng chờ', { size: 34, color: P.red }) }); qL.show(w('lock.4', 'hàng chờ'), 'up');
const cpu = add({ x: BX + 120, y: 330, html: C.chip(C.icon('gear', 40), 110) });
const cs = add({ x: BX + 330, y: 330, html: C.token('context switch', P.red) });
const t_sw = w('lock.4', 'chuyển qua');
cpu.show(t_sw - .3, 'pop'); cs.show(t_sw, 'pop');
for (let k = 0; k < 5; k++) { cpu.to(t_sw + .1 + k * .5, { rot: k % 2 ? 0 : 18 }, .25, 'inOut'); }
S.drift(s('lock.1') + 1.2, e('lock.4'), { dx: -80, dz: -.04 });

/* ============ AREA C · REDIS (6000,0) — one worker that never waits ============ */
const CX = 6000;
S.cam(s('redis.1') - .2, { x: CX, y: 0, z: 1 }, 1.5);
const rChip = add({ x: CX - 420, y: 0, html: C.chip(`<img src="${window.ASSET_BASE}/logos/redis.svg" class="keep" style="width:62%;height:62%">`, 150) });
const rChipL = add({ x: CX - 420, y: 120, html: C.label('Redis', { size: 38 }) });
rChip.show(s('redis.1') + .2, 'pop'); rChipL.show(s('redis.1') + .4, 'up');
const lockSm = add({ x: CX - 60, y: -250, html: C.art('lock', 70) });
const lockX = add({ x: CX - 20, y: -215, html: C.xBadge(38), z: 20 });
lockSm.show(w('redis.2', 'chiếc khóa') - .2, 'pop'); lockX.show(w('redis.2', 'chiếc khóa') + .2, 'pop');
const worker = add({ x: CX - 220, y: 10, html: C.art('dev_happy', 120) });
worker.show(w('redis.2', 'một người làm'), 'pop');
const cmdCells = [1, 2, 3, 4, 5, 6, 7, 8].map(i => C.cell(['GET', 'SET', 'INCR', 'GET', 'HSET', 'GET', 'LPUSH', 'SET'][i - 1], 'gold', 76)).join('');
const queue = add({ x: CX + 230, y: 10, html: C.conveyor(cmdCells, { w: 620, h: 90 }), update: C.conveyorUpdate({ t0: w('redis.2', 'không bao giờ'), speed: 120, dir: -1 }) });
queue.show(w('redis.2', 'không bao giờ') - .3, 'fade');
// secret #1: RAM
const sec1 = add({ x: CX - 420, y: -300, html: C.tile(C.icon('ram', 52), 82) });
const sec1L = add({ x: CX - 330, y: -300, html: C.label('RAM', { size: 34 }), anchor: 'left' });
sec1.show(w('redis.3', 'thứ nhất'), 'pop'); sec1L.show(w('redis.3', 'RAM'), 'up');
// latency ladder (literal scale!) at y = 700 : RAM bar 4px vs SSD 6000px
const LY = 1500, LX = CX - 600;
const ramL = add({ x: LX - 30, y: LY - 60, html: C.label('RAM', { size: 30 }), anchor: 'right' });
const ramB = add({ x: LX, y: LY - 60, html: '<div style="width:6px;height:34px;border-radius:3px;background:#86d07a"></div>', anchor: 'left' });
const ramV = add({ x: LX + 30, y: LY - 60, html: C.label('~100 ns', { size: 28, color: P.green, mono: true }), anchor: 'left' });
const ssdL = add({ x: LX - 30, y: LY + 30, html: C.label('SSD', { size: 30 }), anchor: 'right' });
const ssdB = add({ x: LX, y: LY + 30, html: '<div style="width:6000px;height:34px;border-radius:4px;background:linear-gradient(90deg,#e5575f,#b8444b)"></div>', anchor: 'left', origin: 'left center', props: { sx: 0 } });
const ssdV = add({ x: LX + 6040, y: LY + 30, html: C.label('~150 µs', { size: 28, color: P.red, mono: true }), anchor: 'left' });
const t_r4 = s('redis.4');
S.cam(t_r4 - .2, { x: LX + 500, y: LY - 20, z: 1.15 }, 1.2);
ramL.show(t_r4 + .2, 'fade'); ramB.show(w('redis.4', 'một trăm nano'), 'grow'); ramV.show(w('redis.4', 'nano giây'), 'up');
ssdL.show(w('redis.4', 'SSD') - .3, 'fade'); ssdB.show(w('redis.4', 'SSD'), 'fade', .2);
const t_grow0 = w('redis.4', 'SSD'), t_grow1 = w('redis.4', 'chậm hơn');
ssdB.to(t_grow0, { sx: 1 }, t_grow1 - t_grow0, 'inOut');
S.cam(t_grow0 + .2, { x: LX + 5200, y: LY - 20, z: 1.0 }, t_grow1 - t_grow0, 'inOut');
ssdV.show(t_grow1 - .3, 'up');
const xk = add({ x: LX + 3000, y: LY - 260, html: C.title('chậm hơn', '≈ 1.000 lần', { size: 150 }) });
S.cam(t_grow1, { x: LX + 3000, y: LY - 60, z: .3 }, 1.4, 'inOut');
xk.show(w('redis.4', 'một nghìn'), 'pop');
const ladSrc = add({ x: LX + 3000, y: LY + 210, html: C.source('Latency numbers every programmer should know — Jeff Dean / Peter Norvig'), scale: 2.6 });
ladSrc.show(w('redis.4', 'một nghìn') + .4, 'fade');
[ramL, ramB, ramV, ssdL, ssdB, ssdV, xk, ladSrc].forEach(x => x.hide(s('redis.5') + 1.2, 'fade', .4));

/* ============ AREA D · I/O MULTIPLEXING (8800,0) ============ */
const DX = 8800;
S.cam(s('redis.5') - .1, { x: DX, y: -20, z: .95 }, 1.6);
const ioL = add({ x: DX, y: -390, html: C.label('I/O multiplexing', { size: 46, color: P.blue }) });
const sec2 = add({ x: DX - 330, y: -390, html: C.tile(C.icon('loop', 48), 78) });
sec2.show(w('redis.5', 'thứ hai'), 'pop'); ioL.show(w('redis.5', 'multiplexing') - .3, 'up');
const os = add({ x: DX - 60, y: 0, html: C.card(`<div style="display:flex;flex-direction:column;align-items:center;gap:12px">${C.logo('linux', 64)}${C.token('epoll', P.blue)}</div>`, { w: 170, pad: 22 }) });
const osL = add({ x: DX - 60, y: 140, html: C.label('hệ điều hành', { size: 28, color: P.muted }) });
const icons = ['phone', 'laptop', 'phone', 'laptop', 'phone', 'laptop', 'phone', 'laptop', 'phone', 'laptop'];
const clients = icons.map((ic, i) => { const y = -330 + i * 73, x = DX - 760 + (i % 2) * 70; return add({ x, y, html: C.tile(C.art(ic, 40), 60) }); });
const cWires = clients.map((c, i) => S.wire({ from: [c.tracks.x.base + 32, c.tracks.y.base], to: [DX - 148, 0], color: '#3d424b', width: 1.8 }));
const t_r6 = w('redis.6', 'hàng nghìn');
os.show(s('redis.6'), 'pop'); osL.show(s('redis.6') + .2, 'fade');
clients.forEach((c, i) => c.show(t_r6 - .4 + i * .07, 'pop'));
cWires.forEach((c, i) => c.show(t_r6 + i * .07, 'draw', .5));
const ready = [1, 4, 8];
const t_ready = w('redis.6', 'sẵn sàng');
ready.forEach(i => clients[i].at(t_ready - .6, n => n.innerHTML = C.tile(C.art(icons[i], 40), 60, { accent: P.gold })));
// Redis worker on the right of the OS box
const rChip2 = add({ x: DX + 330, y: 0, html: C.chip(`<img src="${window.ASSET_BASE}/logos/redis.svg" class="keep" style="width:62%;height:62%">`, 130) });
const worker2 = add({ x: DX + 330, y: -150, html: C.art('dev_happy', 104) });
const rdW = [0, 1, 2].map(k => S.wire({ from: [DX + 26, -30 + k * 30], to: [DX + 262, -20 + k * 20], color: P.gold, width: 2.6 }));
rChip2.show(w('redis.6', 'báo cho Redis'), 'pop'); worker2.show(w('redis.6', 'báo cho Redis') + .2, 'pop');
rdW.forEach((r, k) => r.show(t_ready + k * .15, 'draw', .5));
// redis.7 conveyor of commands — never waits
const cmds2 = ['GET', 'SET', 'GET', 'INCR', 'SET', 'GET', 'HGET', 'SET'].map(c => C.cell(c, 'gold', 68)).join('');
const t_r7 = s('redis.7');
const q2 = add({ x: DX + 760, y: 0, html: C.conveyor(cmds2, { w: 560, h: 84 }), update: C.conveyorUpdate({ t0: t_r7, speed: 150, dir: -1, stop: w('limit.2', 'lệnh nặng') + .8 }) });
S.cam(t_r7, { x: DX + 330, y: -20, z: .95 }, 1.4);
q2.show(t_r7 + .2, 'fade');
const usL = add({ x: DX + 760, y: 90, html: C.label('vài µs / lệnh', { size: 30, color: P.muted }) }); usL.show(w('redis.7', 'vài micro'), 'up');
// redis.8 no lock, atomic
const lock3 = add({ x: DX + 330, y: 230, html: C.art('lock', 70) }); const lock3X = add({ x: DX + 370, y: 262, html: C.xBadge(36), z: 20 });
lock3.show(w('redis.8', 'chiếc khóa'), 'pop'); lock3X.show(w('redis.8', 'chiếc khóa') + .3, 'pop');
const atomic = add({ x: DX + 560, y: 230, html: C.token('atomic', P.green) }); const atomicOK = add({ x: DX + 660, y: 230, html: C.checkBadge(36) });
atomic.show(w('redis.8', 'trọn vẹn'), 'pop'); atomicOK.show(w('redis.8', 'chen ngang'), 'pop');

/* ============ AREA E · EVIDENCE (11400,0) ============ */
const EX = 11400;
S.cam(s('redis.9') - .1, { x: EX, y: 0, z: 1 }, 1.6);
const doc = add({ x: EX - 520, y: -40, html: C.tile(C.icon('doc', 56), 96) }); const docB = add({ x: EX - 485, y: -75, html: C.tile(C.logo('redis', 26), 40), z: 12 });
doc.show(w('redis.9', 'tài liệu'), 'pop'); docB.show(w('redis.9', 'tài liệu') + .2, 'pop');
const lin = add({ x: EX - 520, y: 110, html: C.tile(C.logo('linux', 50), 80) }); lin.show(w('redis.9', 'Linux'), 'pop');
const big = add({ x: EX + 120, y: -40, html: C.bigNumber('1.000.000', { size: 130 }) });
const bigL = add({ x: EX + 120, y: 70, html: C.label('yêu cầu / giây', { size: 40 }) });
const src = add({ x: EX + 120, y: 150, html: C.source('redis.io · FAQ — với pipelining, máy Linux phổ thông') });
big.show(w('redis.9', 'một triệu'), 'pop'); bigL.show(w('redis.9', 'yêu cầu'), 'up'); src.show(w('redis.9', 'mỗi giây'), 'fade');
const bw = [S.wire({ from: [EX - 465, -40], to: [EX - 260, -40], color: '#4a4f58', width: 2 }), S.wire({ from: [EX - 475, 110], to: [EX - 260, -10], color: '#4a4f58', width: 2 })];
bw.forEach((b, i) => b.show(w('redis.9', 'một triệu') - .4 + i * .15, 'draw', .5));
S.drift(s('redis.9') + 1.6, e('redis.9'), { dz: .05 });

/* ============ LIMITS — back to the conveyor (area D) ============ */
S.cam(s('limit.1'), { x: DX + 480, y: 40, z: 1.05 }, 1.6);
const heavy = add({ x: DX + 1080, y: 0, html: `<div class="cell red" style="width:190px;height:84px;font-size:24px">KEYS *</div>`, z: 30 });
const t_heavy = w('limit.2', 'lệnh nặng');
heavy.show(t_heavy, 'pop'); heavy.to(t_heavy + .3, { x: DX + 545 }, .8, 'inOut'); heavy.shake(t_heavy + 1.15, 6);
q2.at(t_heavy + 1.1, n => n.querySelectorAll('.cell').forEach(c => { c.className = 'cell dashed'; c.style.color = '#8d939c'; }));
worker2.at(t_heavy + .9, n => n.innerHTML = C.art('dev_stressed', 104));
const lat = add({ x: DX + 600, y: 330, html: C.chart([.08, .08, .09, .08, .08, .08, .09, .9, .92, .9, .1, .08, .08], { w: 460, h: 140 }), update: C.chartUpdate, props: { prog: 0 } });
lat.show(w('limit.2', 'hàng đợi'), 'fade'); lat.to(w('limit.2', 'hàng đợi'), { prog: 1 }, 1.6, 'linear');
[lock3, lock3X, atomic, atomicOK, usL].forEach(x => x.hide(t_heavy - .3, 'fade', .4));
// limit.3 network 10Gbps → Redis 6 I/O threads
const t_l3 = s('limit.3');
S.cam(t_l3 + .3, { x: DX + 60, y: 0, z: .9 }, 1.6);
const gbps = add({ x: DX - 420, y: 330, html: C.label('10+ Gbps', { size: 40, color: P.gold, mono: true }) }); gbps.show(w('limit.3', 'gigabit'), 'pop');
const helpers = [[DX + 120, -260], [DX + 120, 250]].map(([x, y]) => add({ x, y, html: C.art('crowd_dev_blue', 92) }));
helpers.forEach((h, i) => h.show(w('limit.3', 'luồng phụ') + i * .2, 'pop'));
const ioT = add({ x: DX + 120, y: -360, html: C.label('I/O threads', { size: 30, color: P.blue }) }); ioT.show(w('limit.3', 'luồng phụ') + .3, 'up');
const r6 = add({ x: DX - 60, y: -150, html: C.token('Redis 6', P.gold) }); r6.show(w('limit.3', 'phiên bản sáu'), 'pop');
heavy.hide(w('limit.3', 'phiên bản sáu'), 'fade', .5); lat.hide(w('limit.3', 'phiên bản sáu'), 'fade', .5);
worker2.at(w('limit.3', 'phiên bản sáu'), n => n.innerHTML = C.art('dev_happy', 104));
const oneExec = add({ x: DX + 330, y: 110, html: C.label('1 luồng thực thi', { size: 30, color: P.gold }) });
oneExec.show(w('limit.3', 'một luồng'), 'up'); worker2.pulse(w('limit.3', 'một luồng'), 1.1);

/* ============ CLOSE — zoom out over the whole trail, then back to the single worker ============ */
const t_c1 = s('close.1');
[ioL, sec2].forEach(x => x.hide(t_l3, 'fade', .4));
[sec1, sec1L, lockSm, lockX].forEach(x => x.hide(t_c1, 'fade', .4));
S.cam(t_c1, { x: 5600, y: 250, z: .135 }, 2.4, 'inOut');
const finalT = add({ x: CX - 220, y: -330, html: C.title('loại bỏ mọi lý do phải', 'chờ đợi', { size: 60 }), z: 40 });
const t_c2 = s('close.2');
S.cam(t_c2 - .2, { x: CX - 120, y: -60, z: 1.25 }, 2.0, 'inOut');
S.drift(t_c2 + 1.8, T.duration, { dz: .05 });
queue.at(t_c2, n => n);  // keep flowing
finalT.show(w('close.2', 'loại bỏ'), 'up', .8);

S.ready();
