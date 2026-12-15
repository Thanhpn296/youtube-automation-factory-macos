// git-anh-chup — Gen 2 Spotlight showcase (strictly follows 5 Motion Principles + bans 5 AI diseases).
// Every single cue is anchored to TIMING (voice = master clock). Zero slow drift on holds.
const T = Explainer.Timing(window.TIMING);
const S = Explainer.create({ duration: T.duration, theme: 'spotlight' });
const P = C.P;
const s = T.s, e = T.e, w = T.ws;
const add = o => S.add(o);

/* ===================== AREA A · HOOK & MYTH (0, 0) ===================== */
const term1 = add({ x: 0, y: -230, html: C.terminal('ghostty', 'git commit -m "fix: login"', { w: 560 }), update: C.terminalUpdate, props: { prog: 0 } });
const mythCard = add({ x: 0, y: 10, html: C.quoteCard('Git chỉ lưu vài dòng mã vừa thay đổi (diff)', { w: 780 }) });
const mythBadge = add({ x: 0, y: 135, html: C.errorPill('Hiểu lầm phổ biến') });

S.cam(0, { x: 0, y: -20, z: 1 }, .01);
term1.show(s('hook.1') + .2, 'pop');
term1.to(w('hook.1', 'git commit') - .3, { prog: 1 }, 1.2, 'out');
mythCard.show(w('hook.1', 'chỉ lưu'), 'up');

// hook.2: strike through the myth!
const t_h2 = s('hook.2');
mythCard.at(t_h2 + .2, n => { n.innerHTML = C.quoteCard('Git chỉ lưu vài dòng mã vừa thay đổi (diff)', { myth: true, w: 780 }); });
mythCard.shake(t_h2 + .2, 8, .4);
mythBadge.show(t_h2 + .45, 'pop');

// hook.3: rack-focus blur the myth, bring in Pro Git + Snapshot concept!
const t_h3 = s('hook.3');
[term1, mythCard, mythBadge].forEach(x => x.to(t_h3, { blur: 7, opacity: .18 }, .55, 'out'));
const gitTile = add({ x: -240, y: -30, html: C.tile(C.logo('git', 86), 132, { accent: P.orange }), z: 25 });
const snapConcept = add({ x: 160, y: -30, html: C.concept('Snapshot', 'chụp nguyên trạng toàn bộ dự án'), z: 25 });
const proGitSrc = add({ x: 0, y: 120, html: C.source('Pro Git Book · Chương 1 — git-scm.com'), z: 25 });
gitTile.show(w('hook.3', 'Pro Git'), 'pop');
snapConcept.show(w('hook.3', 'chụp lại'), 'up');
proGitSrc.show(w('hook.3', 'Pro Git') + .4, 'fade');

// hook.4: worried dev + hard drive warning
const t_h4 = s('hook.4');
[gitTile, snapConcept, proGitSrc].forEach(x => x.hide(t_h4, 'fade', .35));
[term1, mythCard, mythBadge].forEach(x => x.hide(t_h4, 'fade', .35));
const devWarn = add({ x: -160, y: -20, html: C.art('dev_stressed', 140) });
const diskMeter = add({ x: 140, y: -20, html: C.meters([{ label: 'SSD', pct: 98, color: P.red }]) });
devWarn.show(t_h4 + .15, 'pop');
diskMeter.show(w('hook.4', 'ổ cứng'), 'up');
diskMeter.shake(w('hook.4', 'nổ tung'), 8, .4);

// hook.5: Linux kernel real-world proof! (StatCards)
const t_h5 = s('hook.5');
[devWarn, diskMeter].forEach(x => x.hide(t_h5, 'fade', .35));
const linTile = add({ x: -510, y: -20, html: C.tile(C.logo('linux', 86), 132) });
const stLoc = add({ x: -190, y: -20, html: C.statCard('40M+', 'dòng mã · 1M+ commit', { w: 340 }) });
const stGb = add({ x: 240, y: -20, html: C.statCard('2,5–3 GB', 'kho nén .git toàn lịch sử', { w: 380, color: P.green }) });
const linSrc = add({ x: 0, y: 155, html: C.source('torvalds/linux · Linux 6.14+ (20+ năm lịch sử)') });
linTile.show(t_h5 + .2, 'pop');
stLoc.show(w('hook.5', 'bốn mươi triệu'), 'up');
stGb.show(w('hook.5', 'hai phẩy năm'), 'pop');
linSrc.show(w('hook.5', 'bộ phim'), 'fade');

/* ===================== AREA B · SNAPSHOT & BLOB HASH (2800, 0) ===================== */
const BX = 2800;
S.cam(s('snap.1') - .15, { x: BX, y: 0, z: 1 }, 1.2, 'inOut');

const bTitle = add({ x: BX, y: -360, html: C.title('Cách ảnh chụp', 'không tốn chỗ', { size: 54 }) });
bTitle.show(s('snap.1') + .25, 'up');

// snap.2: file -> hash -> blob
const fileCode = add({ x: BX - 460, y: -60, html: C.code('app.js', ['[[k]]export function[[/]] [[f]]login[[/]]() {', '  [[k]]return[[/]] [[s]]"ok"[[/]];', '}'], { w: 420, size: 17 }) });
const wHash = S.wire({ from: [BX - 245, -60], to: [BX - 45, -60], curve: 'straight', color: P.gold });
const blobCell = add({ x: BX + 120, y: -60, html: C.layerStack([{ icon: C.icon('database', 22), label: 'blob · a1f3c9', right: 'SHA-1', accent: P.gold }], { w: 310 }) });
const blobBadge = add({ x: BX + 490, y: -60, html: C.concept('Blob', 'mã băm theo nội dung') });

fileCode.show(w('snap.2', 'mỗi tệp'), 'pop');
wHash.show(w('snap.2', 'băm thành'), 'draw', .65);
blobCell.show(w('snap.2', 'mã định danh'), 'pop');
blobBadge.show(w('snap.2', 'blob'), 'up');

// snap.3 & snap.4: Commit 1 -> Commit 2 (only 1 file changes, 99 files point back!)
const t_s3 = s('snap.3');
[fileCode, wHash, blobCell, blobBadge].forEach(x => x.hide(t_s3, 'fade', .35));

const c1Head = add({ x: BX - 380, y: -210, html: C.datePill('Commit 1', { bg: '#262d3d', color: '#f4f4f5' }) });
const c1Files = [
  add({ x: BX - 380, y: -90, html: C.cell('A1', 'gold', 88) }),
  add({ x: BX - 380, y: 20, html: C.cell('B1', 'blue', 88) }),
  add({ x: BX - 380, y: 130, html: C.cell('C1', 'blue', 88) }),
];
const c2Head = add({ x: BX + 80, y: -210, html: C.datePill('Commit 2', { bg: P.orange, color: '#101116' }) });
const c2A = add({ x: BX + 80, y: -90, html: C.cell('A2', 'green', 88) });
const c2B = add({ x: BX + 80, y: 20, html: C.cell('→', 'dashed', 88) });
const c2C = add({ x: BX + 80, y: 130, html: C.cell('→', 'dashed', 88) });
const wReuseB = S.wire({ from: [BX + 34, 20], to: [BX - 332, 20], curve: 'straight', color: P.blue, dash: '8 6' });
const wReuseC = S.wire({ from: [BX + 34, 130], to: [BX - 332, 130], curve: 'straight', color: P.blue, dash: '8 6' });
const reuseL = add({ x: BX + 420, y: 75, html: C.concept('99 tệp cũ', 'chỉ trỏ lại, không nhân bản', { color: P.blue }) });

c1Head.show(t_s3 + .15, 'pop');
c1Files.forEach((f, i) => f.show(t_s3 + .3 + i * .12, 'pop'));
c2Head.show(w('snap.3', 'chỉ tạo'), 'pop');
c2A.show(w('snap.3', 'bản chụp mới'), 'pop');
c2A.pulse(w('snap.3', 'bản chụp mới') + .3, 1.1);

c2B.show(w('snap.4', 'Chín mươi chín'), 'pop');
c2C.show(w('snap.4', 'Chín mươi chín') + .15, 'pop');
wReuseB.show(w('snap.4', 'trỏ lại'), 'draw', .6);
wReuseC.show(w('snap.4', 'trỏ lại') + .15, 'draw', .6);
reuseL.show(w('snap.4', 'đường dẫn'), 'up');

// snap.5: instant branching & checkout
const t_s5 = s('snap.5');
const fastPill = add({ x: BX + 420, y: -120, html: C.checklist('Nhờ Snapshot', [{ text: 'Rẽ nhánh tức thì', ok: true }, { text: 'Không chạy lại bản vá', ok: true }], { w: 360 }) });
fastPill.show(w('snap.5', 'rẽ nhánh'), 'pop');

/* ===================== AREA C · LOOSE OBJECTS -> PACKFILE (5600, 0) ===================== */
const CX = 5600;
S.cam(s('pack.1') - .15, { x: CX, y: 0, z: 1 }, 1.25, 'inOut');

const devAsk = add({ x: CX - 420, y: 120, html: C.art('dev_neutral', 130) });
const qPack = add({ x: CX - 420, y: -70, html: C.speechBubble('Sửa 1 tệp 100 lần thì lưu 100 bản sao à?', { w: 430 }) });
const looseGrid = add({ x: CX + 220, y: 0, html: C.waffle(10, 5, 50, P.gold, 34, 8) });
const looseLab = add({ x: CX + 220, y: -170, html: C.concept('Loose Objects', 'tệp rời nén zlib trong .git', { color: P.gold }) });

devAsk.show(s('pack.1') + .2, 'pop');
qPack.show(w('pack.1', 'nếu bạn sửa'), 'up');
looseGrid.show(w('pack.2', 'Ban đầu'), 'pop');
looseLab.show(w('pack.2', 'zlib'), 'up');

// pack.3: git gc -> packfile!
const t_p3 = s('pack.3');
[devAsk, qPack].forEach(x => x.hide(t_p3, 'fade', .35));
const termGc = add({ x: CX - 440, y: -140, html: C.terminal('ghostty', 'git gc --aggressive', { w: 420 }), update: C.terminalUpdate, props: { prog: 0 } });
termGc.show(t_p3 + .2, 'pop');
termGc.to(w('pack.3', 'git gc') - .2, { prog: 1 }, 1.0, 'out');
looseGrid.to(w('pack.3', 'packfile'), { scale: .35, opacity: 0 }, .7, 'inOut');
looseLab.hide(w('pack.3', 'packfile'), 'fade', .4);

const packStack = add({ x: CX + 220, y: -10, html: C.layerStack([
  { icon: C.icon('database', 22), label: 'Bản gốc (v100)', right: '100% full', accent: P.gold },
  { icon: C.icon('bolt', 22), label: 'Delta v99 → v98', right: '+42 bytes', accent: P.green },
  { icon: C.icon('bolt', 22), label: 'Delta v98 → v97', right: '+18 bytes', accent: P.green },
  { icon: C.icon('lock', 22), label: 'Nén zlib toàn khối', right: '.pack', dashed: true },
], { w: 480 }) });
const packBadge = add({ x: CX - 440, y: 60, html: C.concept('Packfile', 'bản gốc + các mảnh delta', { color: P.green }) });

packStack.show(w('pack.4', 'bản hoàn chỉnh'), 'up');
packBadge.show(w('pack.4', 'delta'), 'pop');

// pack.5: comparison bar chart
const t_p5 = s('pack.5');
[termGc, packBadge].forEach(x => x.hide(t_p5, 'fade', .35));
packStack.to(t_p5, { x: CX - 380, scale: .88 }, .7, 'inOut');
const cmpBar = add({ x: CX + 260, y: 0, html: C.barChart([
  { icon: C.icon('doc', 24), label: '100 bản rời', pct: 100, val: '100 MB', color: P.red },
  { icon: C.logo('git', 24), label: 'Packfile', pct: 6, val: '≈ 2 MB', color: P.green },
], { w: 560 }), update: C.barChartUpdate, props: { prog: 0 } });
cmpBar.show(t_p5 + .2, 'fade');
cmpBar.to(t_p5 + .35, { prog: 1 }, 1.1, 'out');

/* ===================== AREA D · SOBER LIMITS (8400, 0) ===================== */
const DX = 8400;
S.cam(s('limit.1') - .15, { x: DX, y: 0, z: 1 }, 1.25, 'inOut');

const devDoubt = add({ x: DX - 360, y: 120, html: C.art('dev_stressed', 140) });
const qLimit = add({ x: DX - 360, y: -75, html: C.speechBubble('Ủa, sao repo mình mới vài tháng đã nặng cả chục GB?', { w: 490 }) });
const vBars = add({ x: DX + 280, y: 20, html: C.vBarChart([
  { label: 'T1', h: 55, color: P.blue }, { label: 'T2', h: 95, color: P.gold },
  { label: 'T3', h: 155, color: P.orange }, { label: 'T4', h: 220, color: P.red },
]), update: C.vBarUpdate, props: { prog: 0 } });

devDoubt.show(s('limit.1') + .15, 'pop');
qLimit.show(w('limit.1', 'Ủa'), 'up');
vBars.show(w('limit.1', 'phình lên'), 'fade');
vBars.to(w('limit.1', 'phình lên') + .1, { prog: 1 }, 1.1, 'out');

// limit.3: text code = delta shines; limit.4: binary files break delta -> PHÌNH KHO stamp!
const t_l3 = s('limit.3');
[devDoubt, qLimit, vBars].forEach(x => x.hide(t_l3, 'fade', .35));
const txtGood = add({ x: DX - 240, y: -10, html: C.code('main.py', ['[[k]]def[[/]] [[f]]hello[[/]]():', '  [[k]]return[[/]] [[s]]"text"[[/]]'], { w: 380, size: 18 }) });
const txtOk = add({ x: DX + 200, y: -10, html: C.concept('Văn bản mã nguồn', 'nén delta cực mạnh ✓', { color: P.green }) });
txtGood.show(t_l3 + .2, 'pop');
txtOk.show(w('limit.3', 'văn bản'), 'up');
[txtGood, txtOk].forEach(x => x.hide(s('limit.4'), 'fade', .35));

const binStack = add({ x: DX - 280, y: -10, html: C.layerStack([
  { icon: C.icon('warn', 22), label: 'hero_banner.psd', right: '420 MB', accent: P.red },
  { icon: C.icon('warn', 22), label: 'demo_4k.mp4', right: '1.8 GB', accent: P.red },
  { icon: C.icon('warn', 22), label: 'model_weights.bin', right: '4.2 GB', accent: P.red },
], { w: 460 }) });
const stamp = add({ x: DX - 280, y: -10, html: C.stamp('PHÌNH KHO'), z: 30 });
binStack.show(s('limit.4') + .25, 'up');
stamp.show(w('limit.4', 'vô tác dụng'), 'pop');
binStack.shake(w('limit.4', 'vô tác dụng'), 8, .4);

// limit.5: numbered rules card with Git LFS
const lfsCard = add({ x: DX + 340, y: -10, html: C.numberedCard('Cách giữ kho Git nhẹ', [
  { head: 'Chỉ commit tệp văn bản mã nguồn', sub: 'nơi nén delta đạt hiệu quả cao nhất' },
  { head: 'Tách tệp nhị phân bằng Git LFS', sub: 'ảnh thiết kế, video, trọng số AI' },
  { head: 'Định kỳ dọn rác với git gc', sub: 'gộp tệp rời thành packfile gọn nhẹ' },
], { w: 500 }) });
lfsCard.show(w('limit.5', 'Git LFS') - .6, 'up');

/* ===================== AREA E · CLOSE & OUTRO (11200, 0) ===================== */
const EX = 11200;
S.cam(s('close.1') - .15, { x: EX, y: 0, z: 1 }, 1.3, 'inOut');

const finalQuote = add({ x: EX, y: -60, html: C.title('Đơn giản cho con người ·', 'tối ưu cho máy móc', { size: 54 }) });
const finalSub = add({ x: EX, y: 40, html: C.concept('Snapshot ở bề mặt', 'Packfile & Delta dưới đáy ổ đĩa', { color: P.gold }) });
finalQuote.show(s('close.1') + .35, 'up');
finalSub.show(w('close.1', 'tối ưu'), 'pop');

const t_c2 = s('close.2');
[finalQuote, finalSub].forEach(x => x.hide(t_c2 - .1, 'fade', .4));
const outroEl = add({ x: EX, y: 0, html: C.outro(C.logo('git', 62)) });
outroEl.show(t_c2 + .15, 'pop');

S.ready();
