# Visual grammar — beat patterns (copy these, don't invent slides)

Each pattern = what the original does, when it uses it, and the engine recipe. A video is a chain of
these patterns on ONE canvas, connected by camera moves. Rule of thumb: **one pattern per 1–3 sentences,
one micro-event every 2–4 s inside a pattern.**

Notation: `T.s('id')` sentence start, `T.ws('id','phrase')` word time, `S.cam(t,{x,y,z},dur)`.

---

## P1 · Growing list card → collapse into a chip  (hook: "phenomenon everywhere")
Original 0:00–0:18: a dark card gets one row (logo + skeleton line + gold pill) per tool the narrator names,
card grows taller, camera eases back; then rows' pills turn into small Rust badges, a wire draws to an empty
chip, the chip receives the Rust logo, label "Rust" appears.
```js
const rows = ['python','javascript','linux','windows11'];
const card = S.add({x:0,y:0,html:C.card(rows.map(r=>C.listRow(C.logo(r))).join(''),{w:360})});
// simplest: one element per row so each can appear on its word
rows.forEach((r,i)=>S.add({x:-10,y:-90+i*54,html:C.listRow(C.logo(r)),z:12}).show(T.ws('hook.1',WORDS[i]),'up'));
```
Tip: build rows as separate elements over an empty card and animate the card `sy`/height via `to()`.

## P2 · Hub & spokes (ecosystem / "it is everywhere")
Original 0:18–0:45: a chip in the centre, logo strips (Python tools, JS tools, CLI, Windows/Linux) arrive one
group at a time, each connected by an orange curved wire drawn from the strip to the chip. Then three muted
adjectives fade in under the label ("khô khan · khó học · kén người dùng").
```js
const hub = S.add({x:0,y:0,html:C.chip(C.logo('rust'),150)}).show(t0,'pop');
const g1 = S.add({x:-420,y:-260,html:C.strip([C.logo('python',48),C.logo('javascript',48)],56)}).show(t1,'pop');
S.wire({from:[-420,-225],to:[-30,-80],curve:'v'}).show(t1+.2);
```

## P3 · Actor + target + connector (who does what)
Developer bust at a monitor; AI robot above with blue label "AI agent", vertical blue wire robot→monitor;
then a wire from the chip to the monitor (grey→orange). Red X badges fly along a wire = rejected attempts.
```js
S.add({x:300,y:120,html:C.monitor(210)}).show(t,'pop');
S.add({x:440,y:150,html:C.art('dev_neutral',130)}).show(t+.3,'pop');
S.add({x:300,y:-200,html:C.robot(100)}).show(t2,'drop');
S.add({x:420,y:-205,html:C.label('AI agent',{size:34,color:P.blue}),anchor:'left'}).show(t2+.2,'fade');
```

## P4 · Balance scale = the trade-off spine prop  (introduce early, return at the end)
Original 1:09–1:27: post rises (grow), beam appears, gauge icon drops in left pan + "Tốc độ", shield into right
pan + "An toàn"; later tilts to show which side wins; final scene: Rust+AI badge above a level scale.
```js
const sc = S.add({x:0,y:40,html:C.scale(C.tile(C.icon('gauge'),64),C.tile(C.icon('shield'),64),'Tốc độ','An toàn'),update:C.scaleUpdate,props:{tilt:0}});
sc.show(t,'fade'); sc.to(T.ws('x.3','an toàn'),{tilt:1},1.2,'outBack');   // tilt -1..1
```

## P5 · Memory cells + cursor click = mechanism made literal
Original 1:33–2:20: chip → row of 12 empty cells; numbers appear in gold (13, 99); a dashed cell = freed;
white cursor flies in and clicks a cell → it becomes red "42" → `Segmentation fault (core dumped)` pill below;
hooded hacker with red line appears top-right.
```js
const cells = S.add({x:0,y:0,html:C.cells(['empty','empty',{v:13,s:'gold'},'dashed',{v:99,s:'gold'},'empty','empty'],60)});
cells.at(tClick, n=> n.innerHTML = C.cells(['empty','empty',{v:13,s:'gold'},{v:42,s:'red'},{v:99,s:'gold'},'empty','empty'],60));
const cur = S.add({x:300,y:200,html:C.cursor(),z:50}).show(tClick-1,'fade').to(tClick-1,{x:40,y:30},.9,'inOut');
cur.pulse(tClick,.85,.25);
S.add({x:0,y:110,html:C.errorPill('Segmentation fault (core dumped)')}).show(tClick+.3,'pop');
```

## P6 · Literal metaphor action (car → wall, janitor → sweep)
Car "01" drives slowly along a road line while narrator explains control, then accelerates and crashes into
a brick wall (rotate −12°, shake, X badge pops). Janitor with broom appears over the cell row and cells
become dashed one by one; a latency panel shows red spikes each time he sweeps.
```js
const car = S.add({x:-500,y:200,html:C.art('f1_car',230)}).show(t,'fade');
car.to(t, {x:-150}, 6, 'linear');                 // cruising
car.to(tCrash-0.8,{x:330},.8,'in');                // accelerate
car.to(tCrash,{rot:-12,y:215},.15,'out'); car.shake(tCrash,8);
S.add({x:470,y:140,html:C.bricks(3,7)}).show(t+1,'grow');
S.add({x:430,y:150,html:C.xBadge()}).show(tCrash+.05,'pop');
```

## P7 · Gate / checkpoint (rules enforced before shipping)
Barrier gate (Rust logo on header, red lights), engineer with hard hat next to it ("borrow checker" blue label),
code window on the left connected by a wire. Bad code → arm stays down, X; fixed code → lights turn green,
arm lifts (prog 0→1), a cardboard box slides through to a chip, latency chart turns flat green.
```js
const gate = S.add({x:400,y:0,html:C.gate(C.logo('rust')),update:C.gateUpdate,props:{prog:0},scale:.8}).show(t,'pop');
gate.to(tOpen,{prog:1},.7,'outBack');
const box = S.add({x:150,y:60,html:C.art('cardboard_box',80)}).show(tOpen,'pop'); box.to(tOpen+.4,{x:900},1.6,'inOut');
```

## P8 · Evidence card: big number + waffle + citation
Original 2:40–2:55: two report documents (Microsoft / Google logos on doc icons) connect with thin wires to
a 10×10 waffle grid filling red to 70 %, gold `70%` on top, red label "lỗi bộ nhớ", tiny citation line
"Microsoft MSRC 2019 · Google Chromium 2020". **Always show the source caption for a number.**
```js
const wf = S.add({x:300,y:40,html:C.waffle(10,10,0)}).show(t,'fade');
for (let k=1;k<=7;k++) wf.at(t+k*.25, n=> n.innerHTML = C.waffle(10,10,k*10));
S.add({x:300,y:-260,html:C.bigNumber('70%')}).show(T.ws('id','70%'),'pop');
S.add({x:300,y:330,html:C.source('Microsoft MSRC 2019 · Google Chromium 2020')}).show(t+1,'fade');
```

## P9 · Before / after case study (company logo + metric)
Cloudflare logo tile, dotted request line into a server rack, then "Pingora" label + Rust tile; CPU ▮▮▮▮▮▮ /
RAM ▮▮▮▮▮▮ block bars shrink (−70 %, −2/3). Discord logo + latency chart with periodic red spikes → after
switch the line becomes flat. Use `C.blocks`, `C.chart` + `C.chartUpdate` (prog draws the line).

## P10 · Code window + real compiler error, highlighted
Real `main.rs`, then the full rustc error panel (red border) with yellow highlight boxes on spans, the `help:`
line highlighted green, then the fixed code with `move` boxed. Text must be real and correct.

## P11 · Numbered reasons ("Thứ nhất / Thứ hai / Thứ ba")
Each reason gets its own area + icon (∞ patience, 📖 guide book, 🛡 shield) shown first as three tiles in a row,
then the camera visits each. Keep the three tiles visible somewhere for the recap zoom-out.

## P12 · Zones (who uses what) / VS
Rounded outline zones titled "Web", "Dữ liệu", "Hệ thống" with a person + logos inside; a brick wall between
zones = barrier; AI robot jumps the wall. `C.zone(title,w,h,color)`, `C.vs()`.

## P13 · Recap zoom-out & callback (end)
Zoom out (z 0.25–0.35) over the whole trail; the current element stays bright, others dim 0.35; then push in
to the spine prop (scale) with the final badge and a slow zoom while the last sentence plays.
```js
S.cam(T.s('close.1'),{x:4200,y:300,z:.28},2.2);
others.forEach(e=>e.dim(T.s('close.1'),.35,1));
```

---
## Gen-2 Patterns (Python · Linus · Load Balancer · Docker 12/2026)

## P14 · Concept badge card (English term + italic Vietnamese subtitle)
Used in Docker (`Namespace / không gian tên`, `cgroup / nhóm kiểm soát`) and Load Balancer (`Round Robin / xoay vòng`).
```js
S.add({x:260,y:-120,html:C.concept('Namespace','không gian tên')}).show(t,'pop');
```

## P15 · Horizontal benchmark bar chart (dramatic speed contrast)
From Python `0:22` (`≈ 7 giờ` → `0,41 giây`). Animate all bars extending from left with `C.barChartUpdate`.
```js
const bc = S.add({x:0,y:0,html:C.barChart([
  {icon:C.logo('python',28),label:'Python',pct:100,val:'≈ 7 giờ',color:P.gold},
  {icon:C.logo('c',28),label:'C',pct:8,val:'≈ 9 phút',color:P.blue},
]),update:C.barChartUpdate,props:{prog:0}}).show(t,'fade');
bc.to(t+.2,{prog:1},1.2,'out');
```

## P16 · Stacked architecture layers (image layers / OS stack)
From Docker `0:44`, `2:34`, `8:48`. Stack horizontal bars bottom-up, top layer dashed when writable.
```js
S.add({x:0,y:0,html:C.layerStack([
  {label:'lớp ghi',dashed:true},
  {icon:C.logo('nodejs',24),label:'Node.js 24',right:'157MB',accent:P.green},
  {icon:C.logo('debian',24),label:'Debian bookworm',right:'85.3MB',accent:P.blue},
])}).show(t,'up');
```

## P17 · Terminal command typing
From Docker `3:18`. Use `C.terminal` + `C.terminalUpdate` (`prog: 0→1`) to type the command on voice cue.
```js
const tm = S.add({x:0,y:0,html:C.terminal('ghostty','docker run -p 3000:3000 hits'),update:C.terminalUpdate,props:{prog:0}}).show(t,'pop');
tm.to(t+.3,{prog:1},1.6,'linear');
```

## P18 · Rack-focus blur transition (depth of field)
From Docker `4:46`, `7:42` & Load Balancer `4:46`. Instead of hard hiding, blur the old layer and slide in the new focus:
```js
oldGroup.forEach(e => e.to(t,{blur:8,opacity:.32},.6));
focusCard.show(t+.15,'pop');
```

## P19 · Code highlight band + glowing vertical side-bar
From Docker `5:52`, `6:36`, `7:20`. Highlight the exact lines being narrated inside a multi-stage Dockerfile/YAML:
```js
S.add({x:0,y:0,html:C.code('Dockerfile',lines,{w:620,highlight:[7,8],bracket:[7,14,P.green]})}).show(t,'fade');
```

## P20 · Resource meters & 4-item checklist & bio portrait
* `C.meters([{label:'CPU',pct:92},{label:'RAM',pct:85}])` (Load Balancer `1:06`, `6:14`).
* `C.checklist('Vì sao chậm',[{text:'Thông dịch từng dòng',ok:false},{text:'Khóa vào một luồng',ok:false}])` (Python `3:40`, Linus `1:50`) — **max 4 short rows**, never paragraphs.
* `C.portrait(imgPath,'Linus · 21 tuổi',180)` + `C.datePill('25 · 8 · 1991')` (Linus `0:22–1:06`).

---
### Choosing patterns for a new topic
1. Write the **metaphor bible** first: 2–3 physical metaphors + 1 spine prop for the whole video (e.g. lock
   queue, single worker conveyor, latency ladder; spine = balance or gate). Reuse them, don't add new ones per sentence.
2. Map every sentence to: pattern + the 1–3 nouns that must appear (logos/props) + the word that triggers each.
3. Place areas on the world canvas so related ideas are neighbours (≈1 900–2 400 px apart); plan the camera path.
4. Count events: ≥ 1 per 4 s. If a sentence > 6 s has no event, add a micro-beat (row added, colour change,
   wire drawn, cursor click, number tick).
