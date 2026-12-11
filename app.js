// ===== ตั้งค่าหลัก (แก้ตรงนี้ได้) =====
const JOIN_URL = 'https://linktr.ee/GreenCyclone26';
const EVENT_START = new Date('2027-01-16T12:00:00+07:00');
const VR_START = new Date('2026-12-01T00:00:00+07:00');
const VR_END = new Date('2027-01-12T23:59:59+07:00');
// ซ่อนหน้า VIRTUAL RUN ทั้งหมด (เหลือแค่ ONE SPIRIT GAMES DAY) · เปิดคืน = false
const HIDE_VR = true;

// นัดวิ่ง Upcoming · ซ่อนเองอัตโนมัติเมื่อเลยเวลา end
const UPCOMING = [
  { start: '2026-12-02T17:45:00+07:00', end: '2026-12-02T20:00:00+07:00', icon: '🌳',
    title: '#กิจกรรมมีแรงก็วิ่งไป~มีใจก็ทักมา', when: 'รวมพล 17:45 น. · ออกวิ่ง 18:00 น.',
    place: 'สวนเบญจกิตติ · Meeting Point [Benjakitti]',
    detail: 'จุดนัดริมทะเลสาบฝั่งใต้ ตรงข้ามศูนย์ฯ สิริกิติ์ (ฝั่ง Plenary Hall)',
    dress: 'Dress code: ใส่อะไรก็ได้ ที่มีสีเขียว 💚',
    link: 'https://www.google.com/maps/search/?api=1&query=Meeting+Point+Benjakitti', linkText: 'เปิดแผนที่' },
  { start: '2026-12-03T00:00:00+07:00', end: '2026-12-03T23:59:59+07:00', icon: '🚶',
    title: 'เดินยังไงให้ได้ 2 โล', when: 'ทั้งวัน · เช้า กลางวัน เย็น',
    detail: 'เช้า กลางวัน เย็น ขอคนละ 2 km จุ๊บจิ๊บ 💚',
    link: JOIN_URL, linkText: 'เข้าห้องทีมเขียว' },
];

// กิจกรรมวิ่งสุดสัปดาห์ (Cyclone Weekend) สร้างให้เองทุกเสาร์–อาทิตย์ในช่วง Virtual Run
// โชว์ล่วงหน้าตั้งแต่วันจันทร์ก่อนสุดสัปดาห์นั้น (WEEKEND_LEAD_DAYS วันก่อนเสาร์) และซ่อนเองหลังอาทิตย์ 23:59
const WEEKEND_FIRST = '2026-12-05', WEEKEND_LAST = '2027-01-10', WEEKEND_KM = 5, WEEKEND_LEAD_DAYS = 5;
function weekendEvents() {
  const out = [], d = new Date(WEEKEND_FIRST + 'T00:00:00+07:00'), last = new Date(WEEKEND_LAST + 'T23:59:59+07:00');
  for (let n = 1; d <= last; n++, d.setTime(d.getTime() + 7 * 864e5)) {
    const sat = new Date(d), sun = new Date(d.getTime() + 864e5);
    const day = x => x.toLocaleDateString('th-TH', { day: 'numeric', timeZone: 'Asia/Bangkok' });
    const mo = sun.toLocaleDateString('th-TH', { month: 'short', timeZone: 'Asia/Bangkok' });
    out.push({ start: sat.toISOString(), end: new Date(sun.getTime() + 864e5 - 1000).toISOString(),
      show: new Date(sat.getTime() - WEEKEND_LEAD_DAYS * 864e5).toISOString(),
      dateBox: ['ส.–อา.', `${day(sat)}–${day(sun)}`, mo], icon: '🌪️',
      title: `Cyclone Weekend #${n}`, when: `เสาร์–อาทิตย์ ${day(sat)}–${day(sun)} ${mo} · เวลาไหนก็ได้`,
      detail: `เดินหรือวิ่ง "ครั้งเดียว" ให้ถึง ${WEEKEND_KM} km ในวันหยุดนี้ รับ Badge Weekend #${n} 🌪️ ชวนเพื่อนไปด้วยกันได้นะ`,
      img: `weekend-${n}`, link: '#badge', linkText: `ดู Badge Weekend #${n}` });
  }
  return out;
}

// Mission วิ่งสู่ชีวิตใหม่ · ศุกร์ = 5K, เสาร์–อาทิตย์ = 10K · โชว์ล่วงหน้า FRIDAY_LEAD_DAYS วัน
const FRIDAY_FIRST = '2026-12-04', FRIDAY_LEAD_DAYS = 2;
const FRIDAY_PLAN_URL = 'https://www.pacedee.com/training-plans/5k-first';
const WEEKEND10K_PLAN_URL = 'https://www.pacedee.com/training-plans/10k-sub-60';
function fridayEvents() {
  const out = [];
  for (let d = new Date(FRIDAY_FIRST + 'T00:00:00+07:00'); d <= VR_END; d = new Date(d.getTime() + 7 * 864e5)) {
    out.push({ start: d.toISOString(), end: new Date(d.getTime() + 864e5 - 1000).toISOString(),
      show: new Date(d.getTime() - FRIDAY_LEAD_DAYS * 864e5).toISOString(), icon: '🏃',
      title: 'วิ่งสู่ชีวิตใหม่ 5K', img: 'first-5k', when: 'Mission ทุกวันศุกร์ · ทั้งวัน',
      detail: 'ใครยังวิ่งไม่ไหว เดินกับเราก่อนก็ได้นะ 💚',
      link: FRIDAY_PLAN_URL, linkText: 'ดูแผนซ้อม 5K แรก' });
    const sat = new Date(d.getTime() + 864e5), sun = new Date(d.getTime() + 2 * 864e5);
    if (sat > VR_END) continue;
    const dd = x => x.toLocaleDateString('th-TH', { day: 'numeric', timeZone: 'Asia/Bangkok' });
    out.push({ start: sat.toISOString(), end: new Date(sun.getTime() + 864e5 - 1000).toISOString(),
      show: new Date(sat.getTime() - FRIDAY_LEAD_DAYS * 864e5).toISOString(), icon: '🏃',
      dateBox: ['ส.–อา.', `${dd(sat)}–${dd(sun)}`, sun.toLocaleDateString('th-TH', { month: 'short', timeZone: 'Asia/Bangkok' })],
      title: 'วิ่งสู่ชีวิตใหม่ 10K', img: 'first-10k', when: 'Mission วันหยุดเสาร์–อาทิตย์ · ทั้งวัน',
      detail: 'วันหยุดนี้ลองขยับเป็น 10K กัน ค่อยๆ ไปก็ถึงนะ 💚',
      link: WEEKEND10K_PLAN_URL, linkText: 'ดูแผนซ้อม 10K Sub 60' });
  }
  return out;
}

// Lunch Walker ทุกวันทำงาน (จ.–ศ. ยกเว้นวันหยุดราชการ) · โชว์ตั้งแต่ 00:00 ของวันนั้น ซ่อนเองหลัง 13:00 น.
const LUNCH_HOLIDAYS = new Set(['2026-12-07', '2026-12-10', '2026-12-31', '2027-01-01']);
function lunchEvents() {
  const out = [];
  for (let d = new Date(VR_START); d <= VR_END; d = new Date(d.getTime() + 864e5)) {
    const ymd = d.toLocaleDateString('en-CA', { timeZone: 'Asia/Bangkok' });
    const wd = new Date(ymd + 'T12:00:00+07:00').getUTCDay();
    if (wd === 0 || wd === 6 || LUNCH_HOLIDAYS.has(ymd)) continue;
    out.push({ start: `${ymd}T12:00:00+07:00`, end: `${ymd}T13:00:00+07:00`, show: `${ymd}T00:00:00+07:00`,
      icon: '🍚', title: 'Lunch Walker', img: 'lunch-walker', when: 'วันทำงาน · เริ่มเดิน 12:00–12:59 น.',
      detail: 'เดินไปกินข้าวเที่ยงครั้งเดียว ≥ 500 m ก็ได้ Badge Lunch Walker แล้ว ชวนเพื่อนโต๊ะข้างๆ ไปด้วยกันนะ 🍚👟',
      link: '#badge', linkText: 'ดู Badge Lunch Walker' });
  }
  return out;
}

const TEAM_COLOR = { air: 'var(--air)', aqua: 'var(--aqua)', earth: 'var(--earth)', fire: 'var(--fire)' };

// ตารางวันแข่ง · key ตรงกับ athletes ใน data.json
const SCHEDULE = [
  { t: '12:00–12:30', n: 'พิธีเปิด + ขบวนพาเหรด', th: 'Parade', need: 25, key: 'parade', line: 'https://line.me/ti/g/WcKdjXJDdD',
    rules: ['ถือธง 1', 'ป้ายสี 2', 'ขบวน 22', 'นักกีฬาร่วมเดินได้'] },
  { br: '12:30–12:40 · Warm Up' },
  { t: '12:40–14:00', n: 'GIANT VOLLEYBALL', th: 'วอลเลย์บอลลูกยักษ์', need: 32, key: 'volleyball', line: 'https://line.me/R/ti/g/VxQPxhteaS',
    rules: ['16 คน × 2 แมตช์', '15 แต้ม (ต้องนำ 2)', 'ตีข้ามไม่เกิน 3 ครั้ง', 'ห้ามแตะตาข่าย ห้ามล้ำแดน', 'หมดเวลาเสมอ = Golden Point'] },
  { br: '14:00–14:20 · พักเบรก' },
  { t: '14:20–14:35', n: 'LIGHT MISSION CHALLENGE', th: 'ไฟเขียว ไฟแดง ไฟส้ม', need: 20, sub: 3, key: 'light', line: 'https://line.me/ti/g/JJ4LaShFJ5',
    rules: ['🟢 เดิน ห้ามวิ่ง', '🔴 หยุดนิ่ง', '🟠 ทำ Mission ใน 10 วิ', 'เข้าเส้นชัยครบ 10 คนก่อนชนะ'] },
  { t: '14:35–14:55', n: 'TEAM TUG OF WAR', th: 'ชักเย่อ', need: 24, sub: 3, key: 'tug', line: 'https://line.me/R/ti/g/nNDWa_6Z_H',
    rules: ['แมตช์ละ 12 คน ชาย 6 หญิง 6', 'ชนะ 2 ใน 3 ยก', 'ห้ามพันเชือกรอบตัว/ข้อมือ', 'ห้ามนั่งหรือนอนดึง'] },
  { t: '14:55–15:25', n: '5 SPIRITS', th: 'ผลัด 5 ฐาน', need: 50, sub: 3, key: 'spirits', group: true, line: 'https://line.me/ti/g/e25hhKR45F',
    rules: ['5 ฐาน × 10 คน', 'ผูกข้อเท้า · ย้ายบ้าน · ส่งฮูลาฮูป', 'แก้วหัวส่งบอล · หนีบบอลห้ามร่วง', 'ครบ 5 ฐานเร็วสุดชนะ'] },
  { t: '15:25–16:05', n: 'HYSPIRIT TEAM RELAY', th: 'ผลัดฟิตเนส', need: 13, key: 'hyspirit', group: true, line: 'https://line.me/R/ti/g/7SbuwAtXrv',
    rules: ['วิ่ง 500 ม.', 'Sandbag Lunge → Burpee Broad Jump → Kettlebell Carry', 'วิ่งปิด 500 ม.', 'คนแรกและคนสุดท้ายใส่ชุดเป่าลม', 'ใช้เวลาน้อยสุดชนะ'] },
  { br: '16:05–16:10 · พิธีปิด' },
  { t: 'ตัวสำรอง', n: 'พร้อมลงทุกกีฬา', th: 'เล่นอะไรก็ได้ · ใช้เติมกีฬาที่ยังขาด', key: 'any', pool: true, rules: [] },
];

const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fmt = n => Number(n).toLocaleString('th-TH', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
// ตัวอักษรแรกของชื่อเล่น ข้ามสระหน้าภาษาไทย
// ปิดชื่อจริง: 3 ตัวแรกของชื่อ + * และ 3 ตัวแรกของนามสกุล + *  เช่น "Paitoon Kurusa" -> "Pai* Kur*"
const mask = s => { const w = String(s || '').trim().split(/\s+/).filter(Boolean);
  const m = x => [...x].slice(0, 3).join('') + '*';
  return w.length > 1 ? `${m(w[0])} ${m(w[w.length - 1])}` : w.length ? m(w[0]) : ''; };
const initial = s => (String(s || '?').replace(/^[เแโใไ]/, '')[0] || '?').toUpperCase();

function upcoming() {
  const now = new Date(), bkk = d => d.toLocaleDateString('en-CA', { timeZone: 'Asia/Bangkok' });
  const L = [...UPCOMING, ...weekendEvents(), ...fridayEvents(), ...lunchEvents()]
    .filter(e => new Date(e.end) > now && (!e.show || new Date(e.show) <= now))
    .sort((a, b) => new Date(a.start) - new Date(b.start));
  $('upEmpty').hidden = !!L.length;
  if (!L.length) { $('upList').innerHTML = ''; return; }
  const tmr = new Date(now.getTime() + 864e5);
  $('upList').innerHTML = L.map(e => {
    const s = new Date(e.start), live = s <= now;
    const tag = live ? ['ตอนนี้', 'live'] : bkk(s) === bkk(now) ? ['วันนี้', 'today'] : bkk(s) === bkk(tmr) ? ['พรุ่งนี้', ''] : ['เร็วๆ นี้', ''];
    const [day, dt, mo] = e.dateBox || [s.toLocaleDateString('th-TH', { weekday: 'short', timeZone: 'Asia/Bangkok' }),
      s.toLocaleDateString('th-TH', { day: 'numeric', timeZone: 'Asia/Bangkok' }), s.toLocaleDateString('th-TH', { month: 'short', timeZone: 'Asia/Bangkok' })];
    return `<article class="card up-card">
      <div class="up-date"><small>${esc(day)}</small><b>${esc(dt)}</b><small>${esc(mo)}</small></div>
      <div class="up-body">
        ${e.img && BADGE_IMG.has(e.img) ? `<img class="up-badge" src="assets/badges/${e.img}.webp?v=${BADGE_V}" alt="">` : ''}
        <span class="up-tag ${tag[1]}">${tag[0]}</span>
        <h3>${e.icon} ${esc(e.title)}</h3>
        <div class="up-when">🕕 ${esc(e.when)}</div>
        ${e.place ? `<div class="up-when">📍 ${esc(e.place)}</div>` : ''}
        <p>${esc(e.detail)}</p>
        ${e.dress ? `<div class="up-dress">${esc(e.dress)}</div>` : ''}
        ${e.link ? (e.link.startsWith('#') ? `<a class="btn-ghost up-btn" href="${esc(e.link)}">${esc(e.linkText)} ›</a>`
          : `<a class="btn-ghost up-btn" href="${esc(e.link)}" target="_blank" rel="noopener">${esc(e.linkText)} ↗</a>`) : ''}
      </div></article>`;
  }).join('');
}

function countdown() {
  const d = Math.max(0, EVENT_START - new Date());
  const u = [[Math.floor(d / 864e5), 'วัน'], [Math.floor(d / 36e5) % 24, 'ชม.'], [Math.floor(d / 6e4) % 60, 'นาที']];
  $('count').innerHTML = u.map(([v, l]) => `<div><b>${v}</b><small>${l}</small></div>`).join('');
}

function join() {
  $('joinBtn').href = JOIN_URL;
  $('joinUrl').textContent = JOIN_URL.replace(/^https?:\/\//, '');
  if (window.QRCode) {
    new QRCode($('qr'), { text: JOIN_URL, width: 160, height: 160, colorDark: '#1f5c3b', colorLight: '#ffffff', correctLevel: QRCode.CorrectLevel.M });
  } else {
    $('qr').style.display = 'none';
  }
}

function virtualRun(vr) {
  const T = vr.teams, me = T.find(t => t.key === 'air');
  const total = vr.airTotal || me.members, ns = vr.noStrava || [];
  const mx = Math.max(1, ...T.map(t => t.total));
  const ranked = [...T].sort((a, b) => b.total - a.total);
  const rank = t => 1 + T.filter(o => o.total > t.total).length;   // เสมอกันได้อันดับเดียวกัน
  const myRank = rank(me), ahead = ranked.filter(t => t.total > me.total).pop();   // ทีมที่อยู่เหนือเราใกล้สุด
  const behind = ranked.find(t => t.total < me.total);
  const gap = ahead ? ahead.total - me.total : 0;
  const name = t => esc(t.label.split(' ')[0]);
  const gapTxt = ahead ? `ห่าง ${name(ahead)} (อันดับ ${rank(ahead)}) แค่ ${fmt(gap)} km` : behind ? `นำ ${name(behind)} อยู่ ${fmt(me.total - behind.total)} km` : '';

  // ส่วนบนของหน้า Virtual Run
  $('heroKpi').innerHTML = `<div class="card big"><small>ระยะรวมทีม Air</small><b>${fmt(me.total)} <span>km</span></b>
      <em>${myRank === 1 ? '🏆 ' : ''}อันดับ ${myRank} จาก ${T.length} สี${gapTxt ? ' · ' + gapTxt : ''}</em></div>
    <div class="card"><small>ส่งผลแล้ว</small><b>${me.submitted}</b><em>จาก ${me.members} คนที่สมัคร</em></div>
    <div class="card"><small>สมัคร Virtual Run</small><b>${me.members}</b><em>${Math.round(me.members / total * 100)}% ของทีม ${total} คน</em></div>`;

  // แซงอันดับถัดไป: ต้องเพิ่มอีกเท่าไหร่ (ปัดขึ้น 0.1 km)
  const need = Math.ceil((gap + 0.01) * 10) / 10;
  // อัปเดตล่าสุด (เวลาที่ดึงจาก thai.fit) + รอบถัดไป: ทุกชั่วโมง 06:00–00:00 เที่ยงคืน (GitHub Actions)
  const h = +new Date().toLocaleString('en-GB', { hour: '2-digit', hour12: false, timeZone: 'Asia/Bangkok' }) % 24;
  const nextRound = h < 6 ? 'วันนี้ ~06:00 น.' : h < 23 ? `~${String(h + 1).padStart(2, '0')}:00 น.` : '~00:00 น. (เที่ยงคืน)';
  $('ovUpd').innerHTML = vr.updated ? `🔄 อัปเดตล่าสุด <b>${esc(vr.updated.replace(/ 20\d\d /, ' '))}</b> · รอบถัดไป ${nextRound}` : '';
  $('gapBox').hidden = !ahead;
  if (ahead) $('gapBox').innerHTML = `🎯 ขอเพิ่มอีก <b>${need.toLocaleString('th-TH')} km</b> แซง ${name(ahead)} ขึ้นอันดับ ${rank(ahead)}`
    + (me.submitted ? ` — ถ้าคนที่ส่งผลแล้ว ${me.submitted} คน วิ่งเพิ่มคนละ ${fmt(need / me.submitted)} km ก็ทัน!` : '');

  // แถว "ยังไม่ Link Strava": กดแล้วกางรายชื่อเป็นชิปเต็มความกว้างใต้แถว
  const nsRow = ns.length
    ? `<li class="ns-row"><details><summary><span>ยังไม่ Link Strava</span><b>${ns.length} คน <i>▾</i></b></summary>
        <div class="ns-chips">${ns.map(p => `<span class="ns-chip"><b>${esc(p.nick || mask(p.name))}</b>${p.nick ? `<small>${esc(mask(p.name))}</small>` : ''}</span>`).join('')}</div>
        <p class="ns-tip">💡 Link Strava ในแอป THAIFIT แล้วผลวิ่งจะส่งเข้าเองอัตโนมัติ</p></details></li>`
    : `<li><span>ยังไม่ Link Strava</span><b>ครบแล้ว 🎉</b></li>`;
  const row = ([l, v]) => `<li><span>${l}</span>${v}</li>`;
  $('ovMini').innerHTML = [
    ['เฉลี่ยต่อคนที่ส่งผล', `<b>${me.submitted ? fmt(me.total / me.submitted) : '–'} km</b>`],
    ['อนุมัติแล้ว', `<b>${fmt(me.approved)} km</b>`],
    ['รออนุมัติ', `<b>${fmt(me.pending)} km</b>`],
    ['ยังไม่เริ่มวิ่ง', `<b>${me.members - me.submitted} คน</b>`],
  ].map(row).join('') + nsRow + row(['ยังไม่สมัคร Virtual Run', `<b>${Math.max(0, total - me.members)} คน</b>`]);
  $('bars').innerHTML = ranked.map(t => `<div class="row ${t.key === 'air' ? 'me' : ''}">
    <span class="lbl"><i class="rk">${rank(t)}</i><span>${esc(t.label)}${t.key === 'air' ? `<em class="rank-badge">${rank(t) === 1 ? '🏆 ' : ''}อันดับ ${rank(t)}</em>` : ''}</span></span>
    <div class="track" title="อนุมัติ ${fmt(t.approved)} · รอ ${fmt(t.pending)} km">
      <div class="fill" style="width:${t.approved / mx * 100}%;background:${TEAM_COLOR[t.key]}"></div>
      <div class="fill pend" style="width:${t.pending / mx * 100}%;background:${TEAM_COLOR[t.key]}"></div></div>
    <span class="num">${fmt(t.total)}</span></div>`).join('');

  // ระยะเฉลี่ยต่อคนที่ส่งผลแล้ว
  const avg = (km, n) => n ? fmt(km / n) : '–';
  // วิ่งเพิ่มเฉลี่ยต่อวัน: จากยอดปลายวันใน vr.daily เฉพาะวันที่จบแล้ว (ไม่นับวันนี้)
  const today = new Date(Date.now() + 7 * 3600e3).toISOString().slice(0, 10);   // วันที่ไทย
  const days = Object.keys(vr.daily || {}).sort().filter(k => k < today);
  const perDay = key => {
    if (!days.length) return null;
    const lastDay = days[days.length - 1];
    // นับเป็นวันตามปฏิทิน (กันกรณีบางวันไม่มีรอบอัปเดต) · วันแรกเริ่มจาก 0 จึงเท่ากับเฉลี่ยของส่วนต่างรายวัน
    const n = Math.round((Date.parse(lastDay) - Date.parse(days[0])) / 864e5) + 1;
    return (vr.daily[lastDay][key] || 0) / n;
  };
  const f1 = v => v.toLocaleString('th-TH', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const pd = (key) => { const v = perDay(key); return v == null ? '–' : f1(v); };
  const pdp = (key, n) => { const v = perDay(key); return v == null || !n ? '–' : fmt(v / n); };
  $('vrt').innerHTML = ranked.map(t => `<tr class="${t.key === 'air' ? 'me' : ''}"><td>${esc(t.label)}</td><td>${t.members}</td>
    <td class="hide-m">${t.members - t.strava}</td><td>${t.submitted}</td><td class="hide-m">${fmt(t.approved)}</td><td class="hide-m">${fmt(t.pending)}</td><td>${fmt(t.total)}</td><td>${avg(t.total, t.submitted)}</td><td>${pd(t.key)}</td><td class="hide-m">${pdp(t.key, t.members)}</td></tr>`).join('');
  const sum = k => T.reduce((a, t) => a + t[k], 0);
  $('vrf').innerHTML = `<tr><td>รวม</td><td>${sum('members')}</td><td class="hide-m">${sum('members') - sum('strava')}</td><td>${sum('submitted')}</td>
    <td class="hide-m">${fmt(sum('approved'))}</td><td class="hide-m">${fmt(sum('pending'))}</td><td>${fmt(sum('total'))}</td><td>${avg(sum('total'), sum('submitted'))}</td>
    <td>${days.length ? f1(T.reduce((a, t) => a + perDay(t.key), 0)) : '–'}</td><td class="hide-m">${days.length ? fmt(T.reduce((a, t) => a + perDay(t.key), 0) / sum('members')) : '–'}</td></tr>`;

  const top = vr.top || [];
  $('top').innerHTML = top.length ? top.map((p, i) => `<li class="r${i + 1}"><span class="rank">${i + 1}</span>
    <div><b>${esc(p.nick || mask(p.name))}</b><small>${p.nick ? esc(mask(p.name)) : ''}</small></div>
    <span class="km">${fmt(p.km)} <small>km</small>${p.pending > 0 ? '<span class="wait">รอ</span>' : ''}</span></li>`).join('')
    : '<li class="empty">ยังไม่มีคนส่งผล</li>';

  const tot = Math.round((VR_END - VR_START) / 864e5);
  const day = Math.min(tot, Math.max(0, Math.floor((new Date() - VR_START) / 864e5) + 1));
  $('vrday').textContent = new Date() < VR_START ? 'ยังไม่เริ่ม' : day >= tot && new Date() > VR_END ? 'จบกิจกรรมแล้ว' : `วันที่ ${day} / ${tot}`;
  $('vrleft').textContent = new Date() > VR_END ? '' : `เหลือ ${Math.max(0, tot - day)} วัน`;
  $('vrprog').style.width = (day / tot * 100) + '%';
}

// ===== Green Challenges · ข้อมูลจาก data.json → challenges (คำนวณใน scripts/challenges.py) =====
const TH_M = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.'];
const bkkDate = s => new Date(s.length > 10 ? s.replace(' ', 'T') + ':00+07:00' : s + 'T00:00:00+07:00');
const thWhen = s => { const d = bkkDate(s); return `${d.toLocaleDateString('th-TH', { day: 'numeric', month: 'short', timeZone: 'Asia/Bangkok' })} ${d.toLocaleTimeString('th-TH', { hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Bangkok' })} น.`; };
const daysTo = s => Math.max(1, Math.ceil((bkkDate(s) - new Date()) / 864e5));
const pname = p => p.nick || mask(p.name);
const nf = n => Number(n).toLocaleString('th-TH', { maximumFractionDigits: 1 });

// รูปเหรียญจริง (assets/badges/<id>.webp) · ใส่ id ที่มีไฟล์แล้วลงในนี้ ที่เหลือใช้เหรียญวาดด้วย CSS
const BADGE_V = 3;   // เปลี่ยนรูปเหรียญเมื่อไหร่ ให้บวกเลขนี้ คนดูจะได้รูปใหม่ทันที
const BADGE_IMG = new Set(['first-step', 'first-2k', 'first-5k', 'first-10k', 'first-half',
  'weekend-1', 'weekend-2', 'weekend-3', 'weekend-4', 'weekend-5', 'weekend-6',
  'mission-100', 'mission-250', 'mission-500', 'mission-1000', 'mission-2000',
  'mission-3000', 'mission-4000', 'mission-5000', 'lunch-walker']);

// หน้าเหรียญระยะวิ่งรวดเดียว: ตัวเลขใหญ่ + RUN
const distFace = l => `<span class="gc-num">${l.km >= 21 ? '21.1' : l.km + 'K'}</span><span class="gc-unit">${l.km >= 21 ? 'HALF' : 'RUN'}</span>`;

const NAME_SALT = 'air27|';   // ต้องตรงกับ scripts/challenges.py
async function nameKey(t) {
  if (!window.crypto || !crypto.subtle) return '';
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(NAME_SALT + t));
  return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('').slice(0, 12);
}

// ===== Badge ของฉัน: ค้นชื่อแล้วเห็นเหรียญส่วนตัวที่สะสมได้ + นักล่า Badge Top 5 =====
function myBadges(MINE) {
  const total = MINE.length, ppl = new Map();
  MINE.forEach(w => (w.people || []).forEach(p => {
    const k = p.nick + '|' + p.name;
    if (!ppl.has(k)) ppl.set(k, { p, got: [] });
    ppl.get(k).got.push(w);
  }));
  const L = [...ppl.values()].sort((a, b) => b.got.length - a.got.length || pname(a.p).localeCompare(pname(b.p), 'th'));
  const row = (x, rank) => `<li>${rank ? `<i class="rk">${rank}</i>` : ''}<span class="who"><b>${esc(pname(x.p))}</b>${x.p.nick ? `<small>${esc(mask(x.p.name))}</small>` : ''}</span>
    <span class="icons">${x.got.map(w => `<span title="${esc(w.label)}">${w.icon}</span>`).join('')}</span><em>${x.got.length}/${total}</em></li>`;
  $('gcHunters').innerHTML = L.length ? `<b>🏅 นักล่า Badge</b><ol>${L.slice(0, 5).map((x, i) => row(x, i + 1)).join('')}</ol>` : '';
  const q = $('gcMeQ'), out = $('gcMeOut');
  let seq = 0;
  q.oninput = async () => {
    const v = q.value.trim().toLowerCase(), my = ++seq;
    if (!v) { out.innerHTML = ''; return; }
    // ชื่อจริงไม่ได้อยู่ใน data.json (ปิดไว้) · เทียบแฮชของแต่ละคำที่พิมพ์กับแฮชชื่อจริงแทน ต้องพิมพ์ครบทั้งคำ
    const toks = v.split(/[\s.,()]+/).filter(t => t.length >= 2);
    const hs = await Promise.all(toks.map(nameKey));
    if (my !== seq) return;   // พิมพ์ต่อไปแล้ว ทิ้งผลเก่า
    const byName = x => hs.length && x.p.k && hs.every(h => x.p.k.includes(h));
    const M = L.filter(x => (x.p.nick + ' ' + x.p.name).toLowerCase().includes(v) || byName(x)).slice(0, 8);
    out.innerHTML = M.length ? `<ul>${M.map(x => row(x)).join('')}</ul>`
      : `<p class="empty">ยังไม่เจอชื่อนี้ในรายชื่อคนที่ได้ Badge — ส่งผลครั้งแรกรับ 1st Step ได้เลย 💚</p>`;
  };
  q.oninput();
}

// ===== กราฟแท่งระยะรวมรายวัน (เลื่อนซ้าย–ขวาได้ เปิดมาเห็นวันล่าสุด) =====
function dailyChart(D) {
  const box = $('dly'), tip = $('dlyTip');
  if (!D || !D.length) { box.closest('.dly-card').hidden = true; return; }
  const today = new Date().toLocaleDateString('en-CA', { timeZone: 'Asia/Bangkok' });
  const max = Math.max(1, ...D.map(d => d.approved + d.pending));
  const top = Math.ceil(max / 50) * 50;   // ปัดขึ้นให้สเกลดูกลม
  const fmtD = (s, o) => bkkDate(s).toLocaleDateString('th-TH', { timeZone: 'Asia/Bangkok', ...o });
  box.innerHTML = D.map((d, i) => {
    const t = d.approved + d.pending, h = v => (v / top * 100).toFixed(2) + '%';
    return `<div class="dc ${d.date === today ? 'today' : ''}" role="listitem" tabindex="0" data-i="${i}"
        aria-label="${fmtD(d.date, { day: 'numeric', month: 'short' })} ${nf(t)} km">
      <span class="v">${t ? nf(t) : ''}</span>
      <div class="col">${d.pending ? `<i class="pd" style="height:${h(d.pending)}"></i>` : ''}${d.approved ? `<i class="ap" style="height:${h(d.approved)}"></i>` : ''}</div>
      <span class="d">${d.date === today ? 'วันนี้' : fmtD(d.date, { weekday: 'short' })}</span>
      <span class="d2">${fmtD(d.date, { day: 'numeric', month: 'short' })}</span></div>`;
  }).join('');
  const showTip = el => {
    const d = D[el.dataset.i], t = d.approved + d.pending;
    tip.innerHTML = `<b>${fmtD(d.date, { weekday: 'long', day: 'numeric', month: 'short' })}</b>
      <div>รวม <b>${fmt(t)} km</b></div><div><i class="ap"></i>อนุมัติแล้ว ${fmt(d.approved)}</div>
      <div><i class="pd"></i>รออนุมัติ ${fmt(d.pending)}</div><div class="m">${d.people} คน · ${d.runs} ครั้ง</div>`;
    tip.hidden = false;
    const wrap = box.parentElement.getBoundingClientRect(), r = el.getBoundingClientRect();
    const x = Math.min(Math.max(r.left - wrap.left + r.width / 2 - tip.offsetWidth / 2, 0), wrap.width - tip.offsetWidth);
    tip.style.left = x + 'px';
  };
  box.querySelectorAll('.dc').forEach(el => {
    el.addEventListener('mouseenter', () => showTip(el)); el.addEventListener('focus', () => showTip(el));
    el.addEventListener('click', () => showTip(el));
    el.addEventListener('mouseleave', () => { tip.hidden = true; }); el.addEventListener('blur', () => { tip.hidden = true; });
  });
  box.addEventListener('scroll', () => { tip.hidden = true; nav(); }, { passive: true });
  const step = () => box.clientWidth * 0.8;
  $('dlyPrev').onclick = () => box.scrollBy({ left: -step(), behavior: 'smooth' });
  $('dlyNext').onclick = () => box.scrollBy({ left: step(), behavior: 'smooth' });
  const nav = () => {
    const over = box.scrollWidth > box.clientWidth + 2;
    $('dlyPrev').hidden = $('dlyNext').hidden = !over;
    $('dlyPrev').disabled = box.scrollLeft <= 2;
    $('dlyNext').disabled = box.scrollLeft + box.clientWidth >= box.scrollWidth - 2;
  };
  box.scrollLeft = box.scrollWidth;   // เปิดมาเห็นวันล่าสุด
  nav();
}

function challenges(C) {
  dailyChart(C.daily);
  const I = C.items || [], by = t => I.find(c => c.type === t) || {};
  const st = c => c.status === 'live' ? ['live', 'กำลังดำเนินการ'] : c.status === 'soon' ? ['soon', `เริ่ม ${c.when.split(' – ')[0]}`] : ['done', 'จบแล้ว'];
  const bar = (v, goal) => `<div class="gc-bar"><i style="width:${Math.min(100, goal ? v / goal * 100 : 0)}%"></i></div>`;
  // หัวการ์ด: ใช้รูปเหรียญของกิจกรรมนั้นแทน emoji (ไม่มีรูป → ใช้ emoji เดิม)
  const bImg = id => `<img src="assets/badges/${id}.webp?v=${BADGE_V}" alt="">`;
  const hdIcon = c => {
    let ids = [];
    if (c.type === 'first_km') ids = ['first-step'];
    else if (c.type === 'single_run_goal') ids = [`first-${c.km}k`];
    else if (c.type === 'time_window') ids = [(c.badge || {}).id];
    else if (c.type === 'weekend_team_km') { const W = c.weekends || [], w = W.find(x => x.status !== 'done') || W[W.length - 1]; ids = [w ? w.id : 'weekend-1']; }
    else if (c.type === 'single_run') ids = (c.levels || []).map(l => l.id);
    ids = ids.filter(id => BADGE_IMG.has(id));
    if (!ids.length) return `<span class="ic">${c.icon}</span>`;
    return `<span class="ic pic${ids.length > 1 ? ' stack' : ''}">${ids.map(bImg).join('')}</span>`;
  };
  const card = (c, body, chip) => { const [k, l] = chip || st(c);
    return `<article class="card gc-card"><div class="hd">${hdIcon(c)}<span class="gc-st ${k}">${esc(l)}</span></div>
      <h3>${esc(c.title)}</h3><p class="desc">${esc(c.desc)}</p><div class="gc-when">📅 ${esc(c.when)}</div>${body}</article>`; };

  const html = I.map(c => {
    if (c.type === 'first_km') return card(c, `<div class="gc-nums"><span><b>${c.done}</b> / ${c.of} คน</span><span>เป้า ${c.goal} คน</span></div>
      ${bar(c.done, c.goal)}<div class="gc-cta">${c.done >= c.goal ? '🎉 ถึงเป้าแล้ว! ชวนต่ออีกนิดให้ครบทุกคน' : `👋 ยังเหลือ <b>${c.of - c.done} คน</b> ที่รอก้าวแรก — ส่งผลครั้งแรกรับ Badge · นับเฉพาะผลที่<b>อนุมัติแล้ว</b>`}</div>`);
    if (c.type === 'single_run_goal') {
      const cta = !c.hasRuns ? '⏳ รอข้อมูลรายครั้งจากรอบอัปเดตถัดไป'
        : c.done >= c.goal ? `🎉 ถึงเป้าแล้ว! ${c.done} คนได้ Badge ${esc(c.badgeTitle)}`
        : `🏃 เดิน/วิ่งครั้งเดียวให้ถึง ${c.km} km รับ Badge <b>${esc(c.badgeTitle)}</b>${c.moving ? ` · อีก <b>${c.moving} คน</b> เริ่มแล้วแต่ยังไม่ถึง` : ''} · นับเฉพาะผลที่<b>อนุมัติแล้ว</b>`;
      return card(c, `<div class="gc-nums"><span><b>${c.done}</b> / ${c.of} คน</span><span>เป้า ${c.goal} คน</span></div>${bar(c.done, c.goal)}<div class="gc-cta">${cta}</div>`);
    }
    if (c.type === 'time_window') {
      const bid = (c.badge || {}).id, [mk, pic] = BADGE_IMG.has(bid) ? ['pic', bImg(bid)] : ['lw', '<span class="gc-num">🍚</span>'];
      const cta = !c.hasData ? '⏳ รอข้อมูลรายครั้งจากรอบอัปเดตถัดไป'
        : `${c.icon} เดินไปกินข้าวครั้งเดียว <b>≥ ${c.km * 1000} m</b> เริ่ม ${c.from}–12:59 น. วันจันทร์–ศุกร์ รับ Badge <b>${esc(c.title)}</b> · นับเฉพาะผลที่<b>อนุมัติแล้ว</b>`;
      return card(c, `<div class="gc-lunch">${mk === 'pic' ? '' : `<span class="gc-medal sm ${mk} ${c.done ? '' : 'locked'}">${pic}</span>`}<div class="gc-nums"><span><b>${c.done}</b> / ${c.of} คนได้ Badge</span>
        <span>${c.today ? `วันนี้ <b>${c.today}</b> คน` : `รวม ${c.times} ครั้ง`}</span></div></div><div class="gc-cta">${cta}</div>`);
    }
    if (c.type === 'per_person_km') {
      const cta = c.status === 'soon' ? `⏳ อีก <b>${daysTo(c.start)} วัน</b> เริ่ม · นับเฉพาะระยะที่วิ่งในช่วงนี้`
        : c.status === 'live' ? (c.moving ? `🏃 กำลังเก็บระยะอยู่ <b>${c.moving} คน</b> · อีกนิดเดียวก็ครบ ${c.km} กม.!`
          : `🏃 เริ่มแล้ว! วิ่งให้ครบ ${c.km} กม. ภายใน ${c.when.split(' – ')[1]} รับ Badge ${esc(c.badge ? c.badge.label : '')}`)
        : `🏁 จบแล้ว · พิชิต ${c.km} กม. ทั้งหมด <b>${c.done} คน</b>`;
      const since = c.partial && c.baseAt ? `<div class="gc-when">⏱️ นับระยะตั้งแต่ ${thWhen(c.baseAt)}</div>` : '';
      return card(c, `${since}<div class="gc-nums"><span><b>${c.done}</b> / ${c.of} คน</span><span>เป้า ${c.goal} คน</span></div>${bar(c.done, c.goal)}<div class="gc-cta">${cta}</div>`);
    }
    if (c.type === 'weekend_team_km') {
      const W = c.weekends || [], nx = W.find(w => w.status !== 'done');
      const chip = nx ? (nx.status === 'live' ? ['live', 'วันหยุดนี้!'] : ['soon', `ถัดไป ${nx.label}`]) : ['done', 'จบแล้ว'];
      // แต่ละช่อง = 1 สุดสัปดาห์ · โชว์จำนวนคนที่ได้ Badgeของสุดสัปดาห์นั้น
      const cells = W.map(w => `<div class="${w.winners.length ? 'star' : ''} ${w === nx ? 'next' : ''}" title="${w.status === 'soon' ? 'ยังไม่ถึง' : w.winners.length + ' คนได้ Badge'}">
        <b>#${w.n} ${esc(w.label.split(' ')[0])}</b>${esc(w.label.split(' ')[1] || '')}${w.status !== 'soon' ? ` · 🏅${w.winners.length}` : ''}</div>`).join('');
      const got = W.reduce((n, w) => n + w.winners.length, 0);
      return card(c, `<div class="gc-nums"><span><b>${got}</b> Badge</span><span>${W.length} สุดสัปดาห์ · ${W.length} Badge</span></div>
        <div class="gc-wk">${cells}</div><div class="gc-cta">🌪️ เดิน/วิ่ง<b>ครั้งเดียว ≥ ${c.runKm} km</b> ในเสาร์–อาทิตย์ไหน รับ Badge ประจำสุดสัปดาห์นั้น · สะสมให้ครบ ${W.length} Badge! · นับเฉพาะผลที่<b>อนุมัติแล้ว</b></div>`, chip);
    }
    if (c.type === 'single_run') {
      const L = c.levels || [];
      const face = l => BADGE_IMG.has(l.id) ? ['pic', `<img src="assets/badges/${l.id}.webp?v=${BADGE_V}" alt="">`] : [`d${L.indexOf(l) + 1}`, distFace(l)];
      const rows = L.map(l => `<div class="gc-dist"><span class="gc-medal sm ${face(l)[0]} ${l.done ? '' : 'locked'}">${face(l)[1]}</span>
        <span><b>${esc(l.title)}</b><small>วิ่งรวดเดียว ≥ ${l.km} km</small></span><em>${l.done} คน</em></div>`).join('');
      const cta = !c.hasData ? '⏳ รอข้อมูลรายครั้งจากรอบอัปเดตถัดไป' : '🏅 นับเฉพาะผลที่<b>อนุมัติแล้ว</b> ตั้งแต่ 1 ธ.ค. · ได้ครั้งแรกแล้วเก็บ Badge ไว้ตลอด';
      return card(c, `<div class="gc-dists">${rows}</div><div class="gc-cta">${cta}</div>`);
    }
    if (c.type === 'team_ladder') {
      const S = c.steps || [], k = v => v >= 1000 ? v / 1000 + 'K' : v;
      // สเกล 0 → ขั้นถัดไป (ปลายสเกล = ถ้วยที่จะได้) · ขั้นที่ผ่านแล้วเป็นขีดบนเส้น · หมุดบอกระยะตอนนี้
      const scale = (c, S) => {
        const end = c.next, pct = v => Math.min(100, v / end * 100), id = `mission-${end}`;
        const ticks = S.filter(s => s.km < end).map(s => `<span class="tk" style="left:${pct(s.km)}%"><em>${k(s.km)}</em></span>`).join('');
        return `<div class="gc-scale"><div class="line"><i style="width:${pct(c.total)}%"></i>${ticks}
          <span class="cur" style="left:${pct(c.total)}%"><b>${nf(c.total)}</b></span><span class="zero">0</span></div>
          <div class="goal">${BADGE_IMG.has(id) ? `<img src="assets/badges/${id}.webp?v=${BADGE_V}" alt="">` : '🏆'}<b>${k(end)}</b><small>km</small></div></div>`;
      };
      // แสดง Trophy ทีมในการ์ดเลย: ได้แล้ว = สีเต็ม · ขั้นถัดไป = กรอบไฮไลต์ · ที่เหลือ = จาง
      const prev = [...S].reverse().find(s => s.reached), lo = prev ? prev.km : 0;
      const thDay = s => bkkDate(s).toLocaleDateString('th-TH', { day: 'numeric', month: 'short', timeZone: 'Asia/Bangkok' });
      const tImg = id => BADGE_IMG.has(id) ? `<img src="assets/badges/${id}.webp?v=${BADGE_V}" alt="">` : '🏆';
      // ถ้วยที่ได้แล้ว: ประทับวันที่ได้ไว้ใต้ถ้วย
      const tro = S.map(s => { const id = `mission-${s.km}`, st = s.reached ? 'ok' : s.km === c.next ? 'now' : 'lock';
        const face = BADGE_IMG.has(id) ? `<img src="assets/badges/${id}.webp?v=${BADGE_V}" alt="">` : `<span>${k(s.km)}</span>`;
        const stamp = s.reached && s.at ? `<small class="stamp">✓ ${thDay(s.at)}</small>` : '';
        return `<div class="gc-tro ${st}" title="${s.reached ? 'ปลดล็อกแล้ว' + (s.at ? ' ' + thWhen(s.at) : '') : 'อีก ' + nf(s.km - c.total) + ' km'}">${face}<b>${k(s.km)}</b>${stamp}</div>`; }).join('');
      // กล่องยินดี: เฉพาะ "วันที่ได้ถ้วย" (เวลาไทย) · พ้นวันนั้นแล้วซ่อน จนกว่าจะได้ถ้วยขั้นต่อไป
      const todayBkk = new Date().toLocaleDateString('en-CA', { timeZone: 'Asia/Bangkok' });
      const got = [...S].reverse().find(s => s.reached && s.at && s.at.slice(0, 10) === todayBkk);
      const congrats = got ? `<div class="gc-congrats">${tImg(`mission-${got.km}`)}<div><b>🎉 ยินดีด้วย ทีมเขียวทะลุ ${got.km.toLocaleString()} km!</b>
        <small>ได้ Trophy Mission ${got.km.toLocaleString()} เมื่อ ${thWhen(got.at)}</small></div></div>` : '';
      return card(c, `<div class="gc-nums"><span><b>${nf(c.total)}</b> km <small class="gc-ok">อนุมัติแล้ว${c.pending ? ` · รออีก ${nf(c.pending)}` : ''}</small></span><span>${c.next ? `ขั้นต่อไป ${c.next.toLocaleString()} km` : 'ครบทุกขั้น!'}</span></div>
        ${congrats}${c.next ? scale(c, S) : ''}<div class="gc-tros">${tro}</div><div class="gc-cta">${c.next ? `🚀 อีก <b>${nf(c.next - c.total)} km</b> ถึงขั้น ${c.next.toLocaleString()} — ปลดล็อก Trophy ทีม` : '🏆 ทีมเขียวพิชิตทุกขั้นแล้ว!'}</div>`);
    }
    return '';
  }).join('');
  $('gcCards').innerHTML = html || '<p class="empty">ยังไม่มีชาเลนจ์</p>';

  // เหรียญ
  const fs = by('first_km'), tk = by('per_person_km'), wk = by('weekend_team_km'), ms = by('team_ladder');
  // กดที่เหรียญ = ดูรายชื่อทุกคนที่ได้ (เหรียญส่วนตัว) หรือสถานะของทีม (เหรียญทีม)
  const WHO = [];
  const medal = (icon, label, rule, cnt, { team, locked, people, note, tier, id } = {}) => {
    const pic = id && BADGE_IMG.has(id) ? `<img src="assets/badges/${id}.webp?v=${BADGE_V}" alt="">` : '';
    const face = pic ? `<span class="gc-medal sm pic">${pic}</span>` : tier ? `<span class="gc-medal sm ${tier}">${icon}</span>` : icon;
    const i = WHO.push({ icon: face, label, rule, team, people, note, id }) - 1;
    const html = `<button type="button" class="gc-bd" data-w="${i}" data-id="${id || ''}" aria-expanded="false"><div class="gc-medal ${pic ? 'pic' : `${team && !tier ? 'gold' : ''} ${tier || ''}`} ${locked ? 'locked' : ''}">${pic || icon}${pic ? '' : `<span class="tag">${team ? 'ทีม' : 'ส่วนตัว'}</span>`}</div>
    <b>${esc(label)}</b><small>${esc(rule)}</small><div class="cnt">${cnt}</div><span class="gc-see">${team ? 'ดูสถานะ' : 'ดูรายชื่อ'} ›</span></button>`;
    return { html, team }; };
  const B = [];
  if (fs.badge) B.push(medal(fs.badge.icon, fs.badge.label, fs.badge.rule, `${fs.done} คนได้แล้ว`, { id: 'first-step', locked: !fs.done, people: fs.winners || [] }));
  const sr = by('single_run');
  (sr.levels || []).forEach((l, i) => B.push(medal(distFace(l), l.title, `วิ่งรวดเดียว ≥ ${l.km} km`, sr.hasData ? `${l.done} คนได้แล้ว` : 'รอข้อมูล',
    { id: l.id, locked: !l.done, tier: `d${i + 1}`, people: l.winners || [], note: sr.hasData ? `วิ่งครั้งเดียวให้ได้ ${l.km} km ขึ้นไป ชื่อจะขึ้นที่นี่` : 'รอข้อมูลรายครั้งจากรอบอัปเดตถัดไป' })));
  // Lunch Walker: เดินไปกินข้าวตอนเที่ยง
  I.filter(c => c.type === 'time_window' && c.badge).forEach(c => B.push(medal(
    `<span class="gc-num">🍚</span><span class="gc-unit">LUNCH</span>`, c.badge.label, c.badge.rule,
    c.hasData ? `${c.done} คนได้แล้ว` : 'รอข้อมูล',
    { id: c.badge.id, locked: !c.done, tier: 'lw', people: c.winners || [],
      note: `เดิน/วิ่งครั้งเดียว ≥ ${c.km * 1000} m เริ่มช่วง ${c.from}–12:59 น. วันจันทร์–ศุกร์ ชื่อจะขึ้นที่นี่` })));
  // Cyclone Weekend ส่วนตัว: 1 เหรียญต่อสุดสัปดาห์ (เดิน/วิ่งครั้งเดียว ≥ runKm ในเสาร์–อาทิตย์นั้น)
  (wk.weekends || []).forEach(w => B.push(medal(`<span class="gc-num">#${w.n}</span><span class="gc-unit">${esc(w.label)}</span>`,
    `Weekend #${w.n}`, `${w.label} · ครั้งเดียว ≥ ${wk.runKm} km`,
    w.status === 'soon' ? `เปิด ส. ${esc(w.label)}` : `${w.winners.length} คนได้แล้ว`,
    { id: w.id, tier: `w${w.n}`, locked: !w.winners.length, people: w.winners,
      note: w.status === 'soon' ? `เสาร์–อาทิตย์ ${w.label} เดินหรือวิ่งครั้งเดียวให้ได้ ${wk.runKm} km ขึ้นไป ชื่อจะขึ้นที่นี่` : `ยังไม่มีใครเดิน/วิ่งครั้งเดียวครบ ${wk.runKm} km ในสุดสัปดาห์นี้` })));
  // เหรียญ Mission: ตัวเลขบนเหรียญ + สีตามระดับ (ทองแดง → เงิน → ทอง → มรกต → เพชร) + ดาวตามขั้น
  const TIER = ['ทองแดง', 'เงิน', 'ทอง', 'มรกต', 'เพชร', 'ทับทิม', 'ไพลิน', 'ตำนาน'];
  (ms.steps || []).forEach((s, i) => B.push(medal(
    `<span class="gc-stars">${'★'.repeat(i + 1)}</span><span class="gc-num">${s.km >= 1000 ? s.km / 1000 + 'K' : s.km}</span><span class="gc-unit">KM</span>`,
    `Mission ${s.km.toLocaleString()}`, `ถ้วย${TIER[i] || ''} · ทีมสะสมครบ ${s.km.toLocaleString()} km`,
    s.reached ? (s.at ? `✓ ${thWhen(s.at)}` : '✓ ปลดล็อกแล้ว') : `อีก ${nf(s.km - ms.total)} km`,
    { id: `mission-${s.km}`, team: 1, locked: !s.reached, tier: `m${Math.min(i + 1, 8)}`, note: s.reached ? `ทีมเขียวปลดล็อกแล้ว${s.at ? ` เมื่อ ${thWhen(s.at)}` : ' (ก่อนเริ่มเก็บข้อมูลรายรอบ)'} · ทุกคนในทีมได้ Badgeนี้ 💚`
      : `ตอนนี้ ${nf(ms.total)} km · อีก ${nf(s.km - ms.total)} km ทีมจะปลดล็อก` })));
  $('gcBadgesMe').innerHTML = B.filter(b => !b.team).map(b => b.html).join('');
  myBadges(WHO.filter(w => !w.team));
  $('gcBadgesTeam').innerHTML = B.filter(b => b.team).map(b => b.html).join('');
  const who = $('gcWho');
  const showWho = (btn) => {
    const w = WHO[btn.dataset.w], open = btn.getAttribute('aria-expanded') === 'true';
    document.querySelectorAll('#badge .gc-bd').forEach(b => { b.setAttribute('aria-expanded', 'false'); b.classList.remove('on'); });
    if (open) { who.hidden = true; return; }
    btn.setAttribute('aria-expanded', 'true'); btn.classList.add('on');
    const P = w.people || [];
    const sub = p => p.weekends ? `${p.weekends} สุดสัปดาห์ · ${nf(p.km)} km` : p.times ? `เดินเที่ยง ${p.times} ครั้ง · ได้ ${thWhen(p.at)}` : p.at ? `ไกลสุด ${fmt(p.km)} km · ได้ ${thWhen(p.at)}` : `${fmt(p.km)} km`;
    const body = w.team ? `<p class="gc-who-note">${esc(w.note).replace(/\n/g, '<br>')}</p>`
      : P.length ? `<div class="gc-who-tools"><input type="search" placeholder="ค้นหาชื่อ…" aria-label="ค้นหาชื่อ"></div>
        <div class="ppl">${P.map(p => person({ ...p, role: sub(p) })).join('')}</div>`
      : `<p class="gc-who-note">ยังไม่มีใครได้ Badgeนี้${w.note ? ` · ${esc(w.note)}` : ''}</p>`;
    who.innerHTML = `<div class="gc-who-hd"><span class="ic">${w.icon}</span><div><b>${esc(w.label)}</b><small>${esc(w.rule)}${w.team ? '' : ` · ${P.length} คน`}</small></div>
      <button type="button" class="gc-x" aria-label="ปิด">✕</button></div>${body}`;
    who.hidden = false;
    who.querySelector('.gc-x').onclick = () => showWho(btn);
    const q = who.querySelector('input');
    if (q) q.oninput = () => { const v = q.value.trim().toLowerCase();
      who.querySelectorAll('.ppl .p').forEach(el => { el.hidden = v && !el.textContent.toLowerCase().includes(v); }); };
    who.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  };
  document.querySelectorAll('#badge .gc-bd').forEach(b => b.addEventListener('click', () => showWho(b)));

  // กระดานแสดงความยินดี
  const F = C.feed || [];
  // แสดงชื่อทุกคน (ไม่ตัดเป็น "และอีก N คน")
  const names = P => P.map(p => esc(pname(p))).join(', ') + (P.length > 8 ? ` (${P.length} คน)` : '');
  const line = e => `${e.people ? `<b>${names(e.people)}</b> ` : ''}${esc(e.text)}`;
  // แสดงทีละ 8 รายการ · กด "ดูเพิ่ม" โหลดต่ออีก 8
  const PAGE = 8; let shown = PAGE;
  // ไอคอน = รูป Badge/Trophy ของ mission นั้น (ถ้ามีรูป) ไม่งั้นใช้ emoji เดิม
  const feedIcon = e => { const id = e.badge || e.kind;
    return BADGE_IMG.has(id) ? `<img src="assets/badges/${id}.webp?v=${BADGE_V}" alt="">` : e.icon; };
  const feedItem = e => `<li><span class="em">${feedIcon(e)}</span><div>${line(e)}<small>${thWhen(e.at)}</small></div></li>`;
  const drawFeed = () => {
    $('gcFeed').innerHTML = F.slice(0, shown).map(feedItem).join('');
    $('gcMore').hidden = shown >= F.length;
    $('gcMore').textContent = `ดูเพิ่ม (อีก ${Math.min(PAGE, F.length - shown)} จาก ${F.length - shown} รายการ)`;
  };
  $('gcMore').onclick = () => { shown += PAGE; drawFeed(); };
  if (F.length) drawFeed(); else $('gcMore').hidden = true;
  if (!F.length) $('gcFeed').innerHTML = `<li class="empty">ยังไม่มีความสำเร็จใหม่ — ใครจะเป็นคนแรก? 💚</li>`;

  // แบนเนอร์ยินดี: คนที่ "เริ่มส่งผลวันนี้" (เทียบกับรอบสุดท้ายของเมื่อวาน) · 1 คน = 1 ชิป ไม่ซ้ำ
  const T = C.today, cheer = $('gcCheer');
  const isToday = T && T.date === new Date().toLocaleDateString('en-CA', { timeZone: 'Asia/Bangkok' });
  if (T && T.count && isToday) {
    const seen = new Set(), P = T.people.filter(p => { const k = p.nick + '|' + p.name; return !seen.has(k) && seen.add(k); });
    cheer.innerHTML = `<div class="gc-conf"></div><div class="big">🎉</div><div>
      <b>ยินดีต้อนรับ! วันนี้มี ${P.length} คนเริ่มส่งผลครั้งแรก</b>
      <p>นับจากรอบสุดท้ายของเมื่อวาน (${thWhen(T.since)}) ถึง ${thWhen(T.asOf)} · ขอบคุณที่มาช่วยทีมเขียวนะ 💚</p>
      <div class="gc-names">${P.map(p => `<span class="gc-chip">💚 ${esc(pname(p))}</span>`).join('')}</div></div>`;
    const col = ['#8ccfa5', '#2f7f52', '#e9b949', '#f2a99e', '#a3cdf0'], cf = cheer.querySelector('.gc-conf');
    for (let i = 0; i < 26; i++) { const e = document.createElement('i'); e.style.cssText = `left:${Math.random() * 100}%;background:${col[i % 5]};animation-delay:${Math.random() * 3}s`; cf.appendChild(e); }
    cheer.hidden = false;
  } else cheer.hidden = true;

  // ตัวตึงสุดสัปดาห์
  const bd = wk.board;
  $('gcBoardLbl').textContent = bd ? `${bd.label}${bd.status === 'live' ? ' · กำลังนับ' : ''}` : '';
  $('gcBoard').innerHTML = bd && bd.people.length ? bd.people.map(p => `<li><span>${esc(pname(p))}</span><b>${nf(p.km)} km</b></li>`).join('')
    : `<li class="empty" style="list-style:none">${wk.weekends ? `เริ่มนับสุดสัปดาห์ ${esc(wk.weekends[0].label)}` : '–'}</li>`;
  $('gcNote').textContent = C.trackingSince ? `* นับระยะรายช่วงจากข้อมูลที่เก็บทุกรอบอัปเดต ตั้งแต่ ${thWhen(C.trackingSince)} · ผลที่ส่งย้อนหลังจะนับรวมถ้าส่งภายใน 12 ชม. หลังจบช่วง` : '';
}

const person = p => `<div class="p"><div class="av ${esc(p.g)}">${esc(initial(p.nick || p.name))}</div>
  <div><b>${esc(p.nick || '-')}</b><small>${esc(mask(p.name))}</small>${p.role ? `<div class="tag">${esc(p.role)}</div>` : ''}</div></div>`;

function roster(e, all, el, f) {
  const L = all.filter(p => f === 'all' || p.g === f);
  let html;
  if (!all.length) html = '<p class="empty">ยังไม่มีรายชื่อ</p>';
  else if (!L.length) html = '<p class="empty">ไม่มีรายชื่อในกลุ่มนี้</p>';
  else if (e.group && f === 'all') {
    const g = {};
    L.forEach(p => (g[p.role || 'ยังไม่เลือกฐาน/ช่วง (จะสุ่มให้)'] ??= []).push(p));
    const keys = Object.keys(g).sort((a, b) => a.startsWith('ยังไม่') - b.startsWith('ยังไม่') || a.localeCompare(b));
    html = keys.map(k => `<div class="group-title">${esc(k)} · ${g[k].length} คน</div><div class="ppl">${g[k].map(p => person({ ...p, role: null })).join('')}</div>`).join('');
  } else html = `<div class="ppl">${L.map(person).join('')}</div>`;
  const slots = !e.pool && f === 'all' ? Math.max(0, e.need - all.length) : 0;
  if (slots) html += `<div class="ppl" style="margin-top:8px"><div class="p slot">+ ยังว่างอีก ${slots} ที่ · สนใจ${e.line ? `<a href="${esc(e.line)}" target="_blank" rel="noopener">เข้ากลุ่ม LINE</a>` : '<a href="#join">เข้ากลุ่ม</a>'}</div></div>`;
  el.innerHTML = html;
}

function games(A) {
  $('tl').innerHTML = SCHEDULE.map((e, i) => {
    if (e.br) return `<div class="ev break">${esc(e.br)}</div>`;
    const L = A[e.key] || [], have = L.length;
    const needHtml = e.pool
      ? `<b>${have}</b> คน`
      : `<b>${have}</b> / ${e.need} คน${e.sub ? ` +สำรอง ${e.sub}` : ''}<div class="prog"><i style="width:${Math.min(100, have / e.need * 100)}%"></i></div>`;
    return `<div class="ev"><details class="card" data-i="${i}"><summary>
      <span class="time">${esc(e.t)}</span>
      <span class="nm"><b>${esc(e.n)}</b><small>${esc(e.th)}${e.line ? ' · <span class="line-mini">LINE</span>' : ''}</small></span>
      <span class="need">${needHtml}</span>
      <span class="chev" aria-hidden="true">›</span></summary>
      <div class="body">
        ${e.line ? `<div class="line-box">
          <div class="line-qr" data-url="${esc(e.line)}"></div>
          <div class="line-txt"><span class="line-badge">LINE</span>
            <b>กลุ่ม ${esc(e.n)}</b>
            <small>ติดตามข่าวสาร · นัดหมายทีม · เชียร์กันให้สุด!</small>
            <a class="line-btn" href="${esc(e.line)}" target="_blank" rel="noopener">เข้ากลุ่ม LINE</a></div>
        </div>` : ''}
        ${e.rules.length ? `<div class="chips">${e.rules.map(r => `<span>${esc(r)}</span>`).join('')}</div>` : '<div style="height:14px"></div>'}
        ${have ? `<div class="gsum">ชาย ${L.filter(p => p.g === 'M').length} · หญิง ${L.filter(p => p.g === 'F').length}</div>
        <div class="filter">${[['all', 'ทั้งหมด'], ['M', 'ชาย'], ['F', 'หญิง']].map(([k, l]) => `<button type="button" data-f="${k}" class="${k === 'all' ? 'on' : ''}">${l}</button>`).join('')}</div>` : ''}
        <div class="list"></div></div></details></div>`;
  }).join('');

  document.querySelectorAll('#tl details').forEach(d => {
    const e = SCHEDULE[d.dataset.i], all = A[e.key] || [], list = d.querySelector('.list');
    roster(e, all, list, 'all');
    const qr = d.querySelector('.line-qr');
    if (qr && window.QRCode) new QRCode(qr, { text: qr.dataset.url, width: 112, height: 112, colorDark: '#1f5c3b', colorLight: '#ffffff', correctLevel: QRCode.CorrectLevel.M });
    else if (qr) qr.remove();
    d.querySelectorAll('.filter button').forEach(b => b.addEventListener('click', () => {
      d.querySelectorAll('.filter button').forEach(x => x.classList.toggle('on', x === b));
      roster(e, all, list, b.dataset.f);
    }));
  });
}

// ===== สลับงาน: VIRTUAL RUN (หน้าหลัก) | ONE SPIRIT GAMES DAY · จำแท็บด้วย #hash =====
const ALIAS = { vr: 'ov', challenge: 'chal', gd: 'games' };   // ลิงก์เก่า
const TOPS = { ov: 1, games: 1 };                               // section แรกของแต่ละงาน = เลื่อนขึ้นบนสุด
let curView = 'vr', first = true;
function route() {
  const raw = decodeURIComponent(location.hash.slice(1));
  let id = ALIAS[raw] || raw || (HIDE_VR ? 'games' : 'ov');
  if (HIDE_VR && document.getElementById(id)?.closest('#view-vr')) id = 'games';   // ลิงก์เก่าที่ชี้หน้า VR → ตารางแข่ง
  const el = document.getElementById(id);
  const view = HIDE_VR ? 'gd' : el && el.closest('#view-gd') ? 'gd' : el && el.closest('#view-vr') ? 'vr' : curView;
  const changed = view !== curView;
  curView = view;
  if ($('view-vr')) $('view-vr').hidden = view !== 'vr';
  $('view-gd').hidden = view !== 'gd';
  document.querySelectorAll('.subnav').forEach(n => { n.hidden = n.dataset.for !== view; });
  document.querySelectorAll('.events button').forEach(b => {
    const on = b.dataset.view === view; b.classList.toggle('on', on); b.setAttribute('aria-selected', on);
  });
  document.title = view === 'gd' ? 'ONE SPIRIT GAMES DAY · AIR Green Cyclone' : 'VIRTUAL RUN 2027 · AIR Green Cyclone';
  // เปลี่ยนแท็บ = ต้องเลื่อนเอง (ก่อนหน้านี้ section ถูกซ่อนอยู่) · แท็บเดิม = ให้เบราว์เซอร์เลื่อนตามลิงก์ตามปกติ
  if (TOPS[id] || !raw || !el) window.scrollTo({ top: 0, behavior: changed || first ? 'instant' : 'smooth' });
  else if (changed || first) el.scrollIntoView({ behavior: 'instant' });
  first = false;
  spy();
}
document.querySelectorAll('.events button').forEach(b => b.addEventListener('click', () => {
  if (location.hash === '#' + b.dataset.go) route(); else location.hash = b.dataset.go;
}));
window.addEventListener('hashchange', route);
// เมนูย่อยที่ชี้ section แรก (ภาพรวม/ตารางแข่ง) = เลื่อนขึ้นบนสุดเสมอ แม้กดซ้ำ
document.querySelectorAll('.subnav a').forEach(a => a.addEventListener('click', e => {
  if (!TOPS[a.hash.slice(1)]) return;
  e.preventDefault();
  if (location.hash !== a.hash) history.pushState(null, '', a.hash);
  route();
}));

// ไฮไลต์เมนูย่อยตาม section ที่กำลังดูอยู่
function spy() {
  const nav = document.querySelector(`.subnav[data-for="${curView}"]`);
  if (!nav) return;
  const links = [...nav.querySelectorAll('a')], line = document.querySelector('.site-head').offsetHeight + 60;
  let cur = links[0];
  const atEnd = innerHeight + scrollY >= document.documentElement.scrollHeight - 4;
  links.forEach(a => { const el = document.getElementById(a.hash.slice(1)); if (el && el.getBoundingClientRect().top <= line) cur = a; });
  if (atEnd && scrollY > 0) cur = links[links.length - 1];
  if (!cur || cur.classList.contains('on')) return;   // ไม่เปลี่ยน = ไม่ต้องทำอะไร
  links.forEach(a => a.classList.toggle('on', a === cur));
  // เลื่อนแค่แถบเมนูแนวนอน (ห้ามใช้ scrollIntoView ที่จะลากทั้งหน้ากลับขึ้นไป)
  const bar = nav.querySelector('.wrap');
  const l = cur.getBoundingClientRect().left - bar.getBoundingClientRect().left + bar.scrollLeft, r = l + cur.offsetWidth;
  if (l < bar.scrollLeft || r > bar.scrollLeft + bar.clientWidth) bar.scrollLeft = l - 16;
}
let spyQueued = false;
window.addEventListener('scroll', () => {
  if (spyQueued) return;
  spyQueued = true;
  requestAnimationFrame(() => { spyQueued = false; spy(); });
}, { passive: true });

if (HIDE_VR) {
  curView = 'gd';
  document.querySelector('.events button[data-view="vr"]').remove();
  $('view-vr').remove();
  document.querySelector('.subnav[data-for="vr"]').remove();
  $('siteUpdated').remove();
  $('gen').remove();
  document.querySelector('.brand').setAttribute('href', '#games');
}
// เปิดเว็บทุกครั้ง = เริ่มที่ VIRTUAL RUN บนสุดเสมอ (ไม่จำตำแหน่ง/แท็บเดิม)
if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
if (location.hash) history.replaceState(null, '', location.pathname + location.search);
route();
window.addEventListener('load', () => { if (!location.hash) window.scrollTo({ top: 0, behavior: 'instant' }); }, { once: true });
if (!HIDE_VR) { upcoming(); setInterval(upcoming, 60000); }
countdown();
setInterval(countdown, 30000);
join();
fetch('data.json', { cache: 'no-cache' })
  .then(r => r.json())
  .then(d => {
    games(d.athletes);
    if (HIDE_VR) return;
    virtualRun(d.virtualRun);
    if (d.challenges) challenges(d.challenges);
    // ใช้เวลาที่ดึงข้อมูลจาก thai.fit จริง (virtualRun.updated) ถ้าไม่มีค่อยใช้เวลาที่สร้างไฟล์
    const m = /(\d{1,2}) (\S+) (\d{4}) (\d{1,2}):(\d{2})/.exec(d.virtualRun.updated || '');
    const mi = m ? TH_M.indexOf(m[2]) : -1;
    const g = mi >= 0 ? new Date(`${+m[3] > 2400 ? m[3] - 543 : m[3]}-${String(mi + 1).padStart(2, '0')}-${m[1].padStart(2, '0')}T${m[4].padStart(2, '0')}:${m[5]}:00+07:00`)
      : new Date(d.generated.replace(' ', 'T') + ':00+07:00');
    const opt = { timeZone: 'Asia/Bangkok' };
    const txt = isNaN(g) ? d.generated
      : g.toLocaleString('th-TH', { ...opt, day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' }) + ' น.';
    const short = isNaN(g) ? esc(d.generated)
      : `${g.toLocaleString('th-TH', { ...opt, day: 'numeric', month: 'short' })}<span class="sep"> ·</span> ${g.toLocaleString('th-TH', { ...opt, hour: '2-digit', minute: '2-digit' })}<span class="u"> น.</span>`;
    $('siteUpdated').innerHTML = `<i></i><span class="lbl">อัปเดต</span> ${short}`;
    $('siteUpdated').title = `ข้อมูล Virtual Run จาก thai.fit · อัปเดตล่าสุด ${txt}`;
    $('gen').textContent = `อัปเดตข้อมูลล่าสุด ${txt}`;
  })
  .catch(() => { $('tl').innerHTML = '<p class="empty">โหลดข้อมูลไม่ได้ (ต้องเปิดผ่าน web server)</p>'; });
