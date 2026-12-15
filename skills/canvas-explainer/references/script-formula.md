# Script formula — how the channel writes (and how to research first)

## 0. Topic test (do this before anything)
The channel's views follow the *topic shape*, not the graphics: paradox topics got 129k / 51k views,
a textbook topic with fancier graphics got 2.1k. Accept a topic only if you can fill this sentence:

> "Ai cũng thấy **[hiện tượng]**, nhưng trớ trêu là **[điều tưởng như mâu thuẫn]**."

Examples: "Rust khó học nhất lại bùng nổ đúng lúc AI mạnh nhất" · "Python chậm hơn C 62.806 lần nhưng cả giới AI
vẫn dùng" · "Redis chỉ chạy 1 luồng mà là thứ nhanh nhất hệ thống". If there is no paradox, reframe or reject.

## 1. Source dossier (Gate 1) — `sources.md`
Tiers, use at least 3 of 4:
1. Paper / official report (MSRC, Chromium security, Science/ACM papers).
2. Engineering blog of the company itself (Cloudflare, Discord, Anthropic, Meta…).
3. Official docs / release notes / FAQ (redis.io, python.org PEPs, Rust blog).
4. Real artefacts: actual compiler errors, real code, real CLI output — run them if you can.
Every number, year, name or benchmark that will appear **on screen or in voice** gets a row:
`| claim | exact figure | source URL | quote / location | checked (date) |`. No row → cut the claim.
Round only as the source allows ("khoảng 70%", "gần 2/3"). Put the citation caption on screen for hero numbers.

## 2. Structure & proportions (measured on the 15:44 Rust video)
| Part | % | Content | Signature phrases |
|---|---|---|---|
| Hook | 7 | everyday phenomenon → paradox | "Nếu bạn có thói quen…", "Điều thú vị hơn nữa là…", "Và trớ trêu thay…" |
| Frame + mechanism + evidence | 43 | classic trade-off / how it works / named cases with numbers | "Để hiểu vì sao…, chúng ta cần nhìn lại…", "Bạn có thể hình dung … giống như …" |
| Counter / pain | 7 | why it did not happen before | "Tuy nhiên, nếu nhìn lại…" |
| Twist, numbered | 21 | "Có ba lý do…" Thứ nhất/Thứ hai/Thứ ba (the third = most important) | "Và lý do thứ ba cũng là lý do quan trọng nhất…" |
| Sober limits + close | 21 | where it does NOT apply, real downsides, then lift to human value + callback | "Dĩ nhiên, nói như vậy không có nghĩa là…", "Sự tỉnh táo trong kỹ thuật luôn nhắc chúng ta…", "Nhìn lại bức tranh toàn cảnh…" |
For a 3-min video scale proportionally (≈ 12 s hook, 75 s mechanism, 12 s counter, 40 s twist, 40 s limits/close).

## 3. Sentence style
* Calm, explanatory, second person "bạn", "chúng ta". No hype words, no clickbait inside the script.
* One metaphor per concept, physical and everyday (xe số sàn không dây an toàn, nhân viên dọn vệ sinh,
  kỹ sư giám sát thi công khó tính, người gác cổng). Introduce with "giống như…/hình dung…". Keep using it.
* Introduce the English term once: "bộ thu gom rác, tiếng Anh gọi là garbage collector".
* Sentences 15–35 syllables; ~223 syllables/min → 3 min ≈ 650 syllables, 15 min ≈ 3 500.
* Each sentence should name a *visible noun* (logo, prop, number) so it can be drawn. Abstract sentences need a metaphor.
* End = one-line value statement about engineers/people, mirroring the opening tension.

## 4. TTS-safe writing (edge-tts)
* Write numbers as you want them read in `say` when ambiguous ("150 µs" → "một trăm năm mươi micro giây").
* Avoid `/`, `→`, emoji, brackets in `say`. Acronyms read letter by letter unless common (CPU, RAM ok).
* `text` = what is shown/stored, `say` = what is spoken.

## 5. Editorial gate (Gate 2) before visuals
- [ ] Paradox sentence present in first 20 s
- [ ] ≥ 3 named real-world evidence items with sources
- [ ] Numbered twist (if > 5 min)
- [ ] ≥ 18 % sober limits / when NOT to use
- [ ] Callback to the opening prop in the last 20 s
- [ ] Metaphor bible: 2–3 metaphors + 1 spine prop, listed in `beats.md`
