"""Green Challenges — เก็บ snapshot ระยะรายคนของทีม Air ทุกรอบอัปเดต แล้วคำนวณความคืบหน้าแต่ละชาเลนจ์

ThaiFit ให้แค่ระยะสะสมรายคน จึงต้องเก็บ snapshot ไว้แล้วเอามาลบกัน เพื่อรู้ว่าใครวิ่งช่วงไหน
- snapshot เก็บที่ ../snapshots/air_km.json (นอก site/ ไม่ขึ้น git) · key = เลข ticket, ค่า = ระยะรวม km
- ตั้งค่าชาเลนจ์ที่ site/challenges.json
- ผลลัพธ์มีแค่ชื่อเล่น + ชื่อ (ถูกปิดด้วย mask_all ใน build_data.py) + ระยะ ไม่มีอีเมล/รหัสพนักงาน
"""
import hashlib
import json
import re
from datetime import datetime, timedelta

FMT = "%Y-%m-%d %H:%M"
TH_MON = {"ม.ค.": 1, "ก.พ.": 2, "มี.ค.": 3, "เม.ย.": 4, "พ.ค.": 5, "มิ.ย.": 6,
          "ก.ค.": 7, "ส.ค.": 8, "ก.ย.": 9, "ต.ค.": 10, "พ.ย.": 11, "ธ.ค.": 12}
TH_MON_S = {v: k for k, v in TH_MON.items()}
EPS = 0.005


def parse_updated(s):
    """'2 ธ.ค. 2026 10:51 น.' -> datetime (รองรับปี พ.ศ.)"""
    m = re.search(r"(\d{1,2})\s+(\S+)\s+(\d{4})\s+(\d{1,2}):(\d{2})", s or "")
    if not m or m.group(2) not in TH_MON:
        return None
    y = int(m.group(3))
    y = y - 543 if y > 2400 else y
    return datetime(y, TH_MON[m.group(2)], int(m.group(1)), int(m.group(4)), int(m.group(5)))


def th_day(d):
    return f"{d.day} {TH_MON_S[d.month]}"


# ---------- snapshot store ----------

def record_snapshot(path, at, km):
    """เพิ่ม snapshot (เวลาเดียวกันซ้ำ = เขียนทับ) แล้วคืนรายการทั้งหมดเรียงตามเวลา"""
    store = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"snapshots": []}
    snaps = [s for s in store["snapshots"] if s["at"] != at]
    snaps.append({"at": at, "km": {k: round(v, 2) for k, v in km.items()}})
    snaps.sort(key=lambda s: s["at"])
    store["snapshots"] = snaps
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(store, ensure_ascii=False, indent=0), encoding="utf-8")
    return snaps


def run_key(key, r):
    return f"{key}|{r[1]}|{r[0]:.2f}"


def record_approvals(path, runs):
    """จำเวลาที่ "เห็นว่าอนุมัติแล้ว" ครั้งแรกของแต่ละครั้งที่วิ่ง (เก็บในไฟล์ประวัติเดียวกับ snapshot)
    ใช้ลงเวลาในกระดานยินดี: ส่งเมื่อวาน อนุมัติวันนี้ → ขึ้นเป็นรายการของวันนี้ (บนสุด)
    ครั้งแรกที่ยังไม่มีประวัติ: ใช้วันที่วิ่งแทน (เหมือนเดิม) จะได้ไม่เด้งขึ้นบนสุดพร้อมกันทั้งหมด"""
    if not runs:
        return {}
    store = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"snapshots": []}
    fresh = "approvedSeen" not in store
    seen = store.setdefault("approvedSeen", {})
    at = runs.get("fetched")
    for key, R in (runs.get("runs") or {}).items():
        for r in R:
            k = run_key(key, r)
            if r[2] == "approved" and k not in seen:
                seen[k] = r[1] if fresh or not at else max(at, r[1])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(store, ensure_ascii=False, indent=0), encoding="utf-8")
    return seen


class Hist:
    def __init__(self, snaps):
        self.s = [dict(s, t=datetime.strptime(s["at"], FMT)) for s in snaps]

    def at_or_before(self, t):
        best = None
        for s in self.s:
            if s["t"] <= t:
                best = s
        return best

    def between(self, a, b):
        """snapshot ที่ a < t <= b"""
        return [s for s in self.s if a < s["t"] <= b]

    def window(self, start, cutoff):
        """(base, end, partial) · base = snapshot ล่าสุดก่อนเริ่ม ถ้าไม่มีใช้ตัวแรกหลังเริ่ม (partial)"""
        base = self.at_or_before(start)
        partial = False
        if base is None:
            after = [s for s in self.s if start <= s["t"] <= cutoff]
            if not after:
                return None, None, True
            base, partial = after[0], True
        end = self.at_or_before(cutoff)
        return base, (end if end["t"] >= base["t"] else base), partial


def km(snap, k):
    return snap["km"].get(k, 0.0) if snap else 0.0


def status(now, start, cutoff):
    return "soon" if now < start else "live" if now <= cutoff else "done"


NAME_SALT = "air27|"   # ต้องตรงกับ NAME_SALT ใน app.js


def name_keys(*names):
    """แฮชของแต่ละคำในชื่อจริง (ตัวพิมพ์เล็ก) ให้ค้นด้วยชื่อเต็มได้ โดยไม่ต้องเผยชื่อจริงใน data.json"""
    toks = {t for n in names for t in re.findall(r"[^\s.,()]+", str(n or "").lower()) if len(t) >= 2}
    return sorted(hashlib.sha256((NAME_SALT + t).encode("utf-8")).hexdigest()[:12] for t in toks)


def ok_runs(H, key):
    """เฉพาะครั้งที่วิ่งที่ "อนุมัติแล้ว" · Badge ส่วนตัวและ Trophy นับเฉพาะอันนี้ (รออนุมัติ/ถูกปฏิเสธ ไม่นับ)"""
    return [r for r in (H.runs or {}).get(key, []) if r[2] == "approved"]


def ok_at(H, key, r):
    """เวลาที่ใช้ลงกระดานยินดี = เวลาที่เห็นว่าอนุมัติ (ไม่มีประวัติ → วันที่วิ่ง)"""
    return (getattr(H, "seen", None) or {}).get(run_key(key, r), r[1])


def who(p):
    return {"nick": p["nick"], "name": p["name"], "k": name_keys(p["name"], p.get("tf", p["key"]))}


# ---------- challenges ----------

def first_km(c, H, P, now, grace):
    start, end = day(c["start"]), day(c["end"]) + timedelta(days=1)
    # นับเฉพาะคนที่มีระยะ "อนุมัติแล้ว" · เวลาที่ได้ = วันที่วิ่งของครั้งแรกที่อนุมัติ
    winners = [p for p in P if p.get("approved", p["km"]) > EPS]
    events = {}
    for p in winners:
        R = ok_runs(H, p["key"])
        if R:
            at = min(ok_at(H, p["key"], r) for r in R)
            events.setdefault(at[:10], []).append((at, p))
    feed = [{"at": max(a for a, _ in L), "icon": c["icon"], "kind": "first-step", "people": [who(p) for _, p in L],
             "text": "ก้าวแรกสำเร็จ ยินดีต้อนรับสู่สนาม!"} for L in events.values()]
    return {"status": status(now, start, end + grace), "done": len(winners), "of": len(P),
            "goal": c.get("goalPeople"),
            "winners": [dict(who(p), km=p.get("approved", p["km"])) for p in sorted(winners, key=lambda p: -p.get("approved", p["km"]))]}, feed


def per_person_km(c, H, P, now, grace):
    start, end = day(c["start"]), day(c["end"]) + timedelta(days=1)
    cutoff = end + grace
    st = status(now, start, cutoff)
    out = {"status": st, "km": c["km"], "of": len(P), "goal": c.get("goalPeople"), "done": 0, "moving": 0}
    if st == "soon":
        return out, []
    base, last, partial = H.window(start, cutoff)
    if base is None:
        return dict(out, partial=True), []
    d = {p["key"]: km(last, p["key"]) - km(base, p["key"]) for p in P}
    done = [p for p in P if d[p["key"]] >= c["km"] - EPS]
    events = {}
    for p in done:
        hit = next((s for s in H.between(base["t"], cutoff) if km(s, p["key"]) - km(base, p["key"]) >= c["km"] - EPS), None)
        if hit:
            events.setdefault(hit["at"], []).append(who(p))
    feed = [{"at": at, "icon": c["icon"], "kind": c["id"], "people": ps,
             "text": f"พิชิต {c['km']:g} กม. ในช่วงชาเลนจ์แล้ว!"} for at, ps in events.items()]
    out.update(done=len(done), moving=sum(1 for v in d.values() if v > EPS), partial=partial, baseAt=base["at"],
               winners=[dict(who(p), km=round(d[p["key"]], 2)) for p in sorted(done, key=lambda p: -d[p["key"]])])
    return out, feed


def weekend_team_km(c, H, P, now, grace):
    first, last_day = day(c["start"]), day(c["end"])
    sat = first + timedelta(days=(5 - first.weekday()) % 7)
    weeks, feed = [], []
    board = None
    run_km = c.get("runKm", 5)
    while sat <= last_day:
        start, end = sat, sat + timedelta(days=2)
        cutoff = end + grace
        n = len(weeks) + 1
        w = {"n": n, "id": f"weekend-{n}",
             "label": f"{sat.day}–{(sat + timedelta(days=1)).day} {TH_MON_S[(sat + timedelta(days=1)).month]}",
             "start": sat.strftime("%Y-%m-%d"), "status": status(now, start, cutoff), "km": 0.0, "star": False}
        # เหรียญส่วนตัวประจำสุดสัปดาห์: เดิน/วิ่งครั้งเดียว ≥ run_km โดยวันที่วิ่งจริงอยู่ในเสาร์–อาทิตย์นั้น
        a, b = start.strftime(FMT), end.strftime(FMT)
        got = []
        for p in P:
            OK = ok_runs(H, p["key"])
            hit = next((r for r in OK if a <= r[1] < b and r[0] >= run_km - EPS), None)
            if hit:
                best = max(r[0] for r in OK if a <= r[1] < b)
                seen = min(ok_at(H, p["key"], r) for r in OK if a <= r[1] < b and r[0] >= run_km - EPS)
                got.append((hit[1], p, best, seen))
        got.sort(key=lambda g: g[0])
        w["winners"] = [dict(who(p), km=best, at=at) for at, p, best, _ in got]
        for dday in sorted({s[:10] for *_, s in got}):
            L = [(s, p) for _, p, _, s in got if s[:10] == dday]
            feed.append({"at": max(x for x, _ in L), "icon": "🌪️", "kind": w["id"], "people": [who(p) for _, p in L],
                         "text": f"เดิน/วิ่งครบ {run_km:g} km ในสุดสัปดาห์ {w['label']} รับ Badge Cyclone Weekend #{n}!"})
        if w["status"] != "soon":
            base, last, partial = H.window(start, cutoff)
            if base is not None:
                d = {p["key"]: km(last, p["key"]) - km(base, p["key"]) for p in P}
                w["km"] = round(sum(v for v in d.values() if v > 0), 2)
                w["partial"] = partial
                if c.get("teamKm") and w["km"] >= c["teamKm"] - EPS:   # ดาวทีม (เลิกใช้แล้ว ถ้าไม่ตั้ง teamKm)
                    w["star"] = True
                    hit = next((s for s in H.between(base["t"], cutoff)
                                if sum(max(0, km(s, p["key"]) - km(base, p["key"])) for p in P) >= c["teamKm"] - EPS), None)
                    if hit:
                        feed.append({"at": hit["at"], "icon": "🌀", "kind": "weekend",
                                     "text": f"ทีมเขียวเก็บครบ {c['teamKm']} km สุดสัปดาห์ {w['label']} ได้ดาวพายุ 1 ดวง!"})
                ranked = sorted((p for p in P if d[p["key"]] > EPS), key=lambda p: -d[p["key"]])
                board = {"label": w["label"], "status": w["status"],
                         "people": [dict(who(p), km=round(d[p["key"]], 2)) for p in ranked[:5]]}
            else:
                w["partial"] = True
        weeks.append(w)
        sat += timedelta(days=7)
    nxt = next((w for w in weeks if w["status"] in ("live", "soon")), None)
    return {"status": "soon" if now < first else "live" if nxt else "done",
            "weekends": weeks, "runKm": run_km, "hasRuns": H.runs is not None,
            "board": board}, feed


def team_ladder(c, H, P, now, grace):
    start, end = day(c["start"]), day(c["end"]) + timedelta(days=1)
    # Trophy นับเฉพาะระยะ "อนุมัติแล้ว" · เวลาที่ปลดล็อก = วันที่วิ่งของครั้งที่ทำให้ระยะสะสม (อนุมัติแล้ว) ข้ามขั้น
    total = round(sum(p.get("approved", p["km"]) for p in P), 2)
    pending = round(sum(p["km"] - p.get("approved", p["km"]) for p in P), 2)
    # เรียงตามเวลาที่อนุมัติ (ไม่มีประวัติ → วันที่วิ่ง) แล้วสะสมหาครั้งที่ข้ามขั้น
    allok = sorted(([r[0], ok_at(H, p["key"], r)] for p in P for r in ok_runs(H, p["key"])), key=lambda r: r[1])
    steps, feed = [], []
    for v in c["steps"]:
        acc, at = 0.0, None
        for r in allok:
            acc += r[0]
            if acc >= v - EPS:
                at = r[1]
                break
        if total < v - EPS:
            at = None
        steps.append({"km": v, "reached": total >= v - EPS, "at": at})
        if at:
            feed.append({"at": at, "icon": c["icon"], "kind": "mission", "badge": f"mission-{v}",
                         "text": f"ทีมเขียวทะลุ {v:,} km! ปลดล็อก Trophy Mission {v:,}"})
    nxt = next((s["km"] for s in steps if not s["reached"]), None)
    return {"status": status(now, start, end + grace), "total": total, "pending": pending, "steps": steps, "next": nxt}, feed


def single_run(c, H, P, now, grace):
    """เหรียญวิ่งรวดเดียว: มีกิจกรรมครั้งเดียวที่ระยะ ≥ เป้า (ใช้ข้อมูลแต่ละครั้งที่วิ่งจาก air_runs.json)"""
    start, end = day(c["start"]), day(c["end"]) + timedelta(days=1)
    R = H.runs
    out = {"status": status(now, start, end + grace), "levels": [], "hasData": R is not None,
           "runsAt": (H.runs_at if R is not None else None)}
    feed = []
    for lv in c["levels"]:
        got = []
        for p in P:
            OK = ok_runs(H, p["key"])
            hit = next((r for r in OK if r[0] >= lv["km"] - EPS), None)
            if hit:
                best = max(r[0] for r in OK)
                seen = min(ok_at(H, p["key"], r) for r in OK if r[0] >= lv["km"] - EPS)
                got.append((hit[1], p, best, seen))
        got.sort(key=lambda g: g[0])
        by_day = {}
        for at, p, best, seen in got:
            by_day.setdefault(seen[:10], []).append((seen, p))
        for d, L in by_day.items():
            feed.append({"at": max(a for a, _ in L), "icon": lv["icon"], "kind": lv["id"],
                         "people": [who(p) for _, p in L], "text": f"วิ่งรวดเดียวครบ {lv['label']} เป็นครั้งแรก!"})
        out["levels"].append({**lv, "done": len(got),
                              "winners": [dict(who(p), km=best, at=at) for at, p, best, _ in got]})
    return out, feed


def single_run_goal(c, H, P, now, grace):
    """การ์ดชวนทั้งทีม: นับคนที่มีการเดิน/วิ่งครั้งเดียว ≥ km ในช่วงวัน (ใช้เหรียญเดียวกับ single_run ระดับนั้น)"""
    start, end = day(c["start"]), day(c["end"]) + timedelta(days=1)
    a, b = start.strftime(FMT), end.strftime(FMT)
    R = H.runs or {}
    done = [p for p in P if any(a <= r[1] < b and r[0] >= c["km"] - EPS for r in ok_runs(H, p["key"]))]
    moving = [p for p in P if p not in done and any(a <= r[1] < b for r in R.get(p["key"], []))]
    return {"status": status(now, start, end + grace), "km": c["km"], "of": len(P), "goal": c.get("goalPeople"),
            "done": len(done), "moving": len(moving), "hasRuns": H.runs is not None,
            "badgeTitle": c.get("badgeTitle", "")}, []


def time_window(c, H, P, now, grace):
    """Badge ช่วงเวลา (เช่น Lunch Walker): เดิน/วิ่งครั้งเดียว ≥ km โดย "เวลาเริ่ม" อยู่ในช่วง from–to
    ของวันที่กำหนด (weekdays: 0=จันทร์ … 6=อาทิตย์) · นับเฉพาะผลที่อนุมัติแล้ว · ได้ครั้งแรกแล้วเก็บไว้ตลอด"""
    start, end = day(c["start"]), day(c["end"]) + timedelta(days=1)
    a, b = start.strftime(FMT), end.strftime(FMT)
    lo, hi, wd = c.get("from", "12:00"), c.get("to", "13:00"), set(c.get("weekdays", range(7)))
    today = now.strftime("%Y-%m-%d")

    def ok(r):
        return (a <= r[1] < b and r[0] >= c["km"] - EPS and lo <= r[1][11:16] < hi
                and datetime.strptime(r[1][:10], "%Y-%m-%d").weekday() in wd)

    got = []
    for p in P:
        R = [r for r in ok_runs(H, p["key"]) if ok(r)]
        if R:
            got.append((R[0][1], p, len(R), max(r[0] for r in R), R[-1][1], min(ok_at(H, p["key"], r) for r in R)))
    got.sort(key=lambda g: g[0])
    bid = (c.get("badge") or {}).get("id", c["id"])
    feed, by_day = [], {}
    for at, p, *_, seen in got:
        by_day.setdefault(seen[:10], []).append((seen, p))
    for L in by_day.values():
        feed.append({"at": max(x for x, _ in L), "icon": c["icon"], "kind": bid, "people": [who(p) for _, p in L],
                     "text": f"{c.get('feedText', 'ได้ Badge ' + c['title'] + ' ครั้งแรก!')}"})
    return {"status": status(now, start, end + grace), "km": c["km"], "from": lo, "to": hi, "of": len(P),
            "goal": c.get("goalPeople"), "done": len(got), "hasData": H.runs is not None,
            "today": sum(1 for *_, last, _ in got if last[:10] == today),
            "times": sum(g[2] for g in got),
            "winners": [dict(who(p), km=best, at=at, times=n) for at, p, n, best, *_ in got]}, feed


TYPES = {"single_run_goal": single_run_goal, "time_window": time_window, "single_run": single_run, "first_km": first_km, "per_person_km": per_person_km,
         "weekend_team_km": weekend_team_km, "team_ladder": team_ladder}


def day(s):
    return datetime.strptime(s, "%Y-%m-%d")


def build(config, people, snaps, now, runs=None, seen=None):
    """people = [{key, nick, name, km}] ของทีม Air ณ ตอนนี้ · snaps = รายการ snapshot ทั้งหมด
    seen = {run_key: เวลาที่เห็นว่าอนุมัติ} จาก record_approvals"""
    H = Hist(snaps)
    H.seen = seen or {}
    H.runs = runs["runs"] if runs else None
    H.runs_at = runs.get("fetched") if runs else None
    grace = timedelta(hours=config.get("graceHours", 12))
    items, feed = [], []
    for c in config["challenges"]:
        res, f = TYPES[c["type"]](c, H, people, now, grace)
        keep = {k: c[k] for k in ("id", "icon", "title", "desc", "type", "start", "end", "badge", "teamBadge") if k in c}
        keep["when"] = f"{th_day(day(c['start']))} – {th_day(day(c['end']))}"
        items.append({**keep, **res})
        feed += f
    feed.sort(key=lambda e: e["at"], reverse=True)
    return {"asOf": snaps[-1]["at"] if snaps else None,
            "trackingSince": snaps[0]["at"] if snaps else None,
            "today": new_today(H, people),
            "daily": daily_km(H, config),
            "items": items, "feed": feed[:100]}


def daily_km(H, config):
    """ระยะรวมทีม Air รายวัน ตามวันที่วิ่งจริง (อนุมัติแล้ว / รออนุมัติ) · ไม่นับที่ถูกปฏิเสธ"""
    if H.runs is None:
        return []
    first = min(day(c["start"]) for c in config["challenges"])
    days = {}
    for key, runs in H.runs.items():
        for kmv, at, st in runs:
            d = days.setdefault(at[:10], {"approved": 0.0, "pending": 0.0, "people": set(), "runs": 0})
            d["approved" if st == "approved" else "pending"] += kmv
            d["people"].add(key)
            d["runs"] += 1
    if not days:
        return []
    last = max(datetime.strptime(k, "%Y-%m-%d") for k in days)
    out, t = [], first
    while t <= last:
        k = t.strftime("%Y-%m-%d")
        d = days.get(k, {"approved": 0.0, "pending": 0.0, "people": set(), "runs": 0})
        out.append({"date": k, "approved": round(d["approved"], 2), "pending": round(d["pending"], 2),
                    "people": len(d["people"]), "runs": d["runs"]})
        t += timedelta(days=1)
    return out


def new_today(H, P):
    """แบนเนอร์ยินดี: คนที่ "เริ่มส่งผลวันนี้" = รอบสุดท้ายของเมื่อวานยังเป็น 0 แต่ตอนนี้มีระยะแล้ว (รวมรออนุมัติ)"""
    if not H.s:
        return None
    last = H.s[-1]
    midnight = last["t"].replace(hour=0, minute=0, second=0, microsecond=0)
    base = H.at_or_before(midnight - timedelta(seconds=1))
    if base is None:
        return None
    new = [p for p in P if km(base, p["key"]) <= EPS and p["km"] > EPS]
    new.sort(key=lambda p: -p["km"])
    return {"date": last["t"].strftime("%Y-%m-%d"), "since": base["at"], "asOf": last["at"],
            "count": len(new), "people": [dict(who(p), km=p["km"]) for p in new]}
