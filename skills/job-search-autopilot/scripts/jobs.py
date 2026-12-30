#!/usr/bin/env python3
"""Job tracker and schedule check for the job-search-autopilot skill.

Run it from the Job Search folder:
  jobs.py init --every "every 2 days" [--time 07:00] [--tz America/New_York] [--batch 8]
  jobs.py every "mon, thu"          change how often to search
  jobs.py due                       is a search due today? (exit code 0 = yes, 3 = no)
  jobs.py check found.json          which of these jobs are new?
  jobs.py add found.json            add the new ones to the tracker
  jobs.py ran                       remember that today's search is done
  jobs.py decisions                 what did I mark apply, maybe or skip?
  jobs.py set 12 --status Applied [--note "..."] [--date 2027-01-05]
  jobs.py stats                     applications and callbacks
"""
import argparse, datetime as dt, json, os, re, sys
from urllib.parse import urlsplit, parse_qsl

SETTINGS, TRACKER, WAITING = "settings.json", "Job Tracker.xlsx", "waiting_rows.json"
COLS = [("ID", 6), ("Found on", 12), ("Company", 24), ("Role", 34), ("Fit", 10), ("Pay", 22), ("Location", 22),
        ("Posted", 12), ("Link", 38), ("Why it fits", 46), ("Gap", 34), ("Resume file", 36), ("Decision", 12),
        ("Status", 13), ("Applied on", 12), ("Callback on", 12), ("Latest update", 40)]
NAMES = [c for c, _ in COLS]
STATUSES = ["New", "Applied", "Interview", "Offer", "Rejected", "Closed", "Skipped"]
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def die(msg, code=1):
    print(msg)
    sys.exit(code)


def book():
    try:
        import openpyxl
        return openpyxl
    except ImportError:
        die("openpyxl is missing. Run: pip install openpyxl")


def settings():
    if not os.path.exists(SETTINGS):
        die("No settings.json here. Run this from the Job Search folder, or run init first.")
    with open(SETTINGS, encoding="utf-8") as f:
        return json.load(f)


def save_settings(s):
    with open(SETTINGS + ".tmp", "w", encoding="utf-8") as f:
        json.dump(s, f, indent=2)
    os.replace(SETTINGS + ".tmp", SETTINGS)


def today(s):
    if os.environ.get("JOBS_TODAY"):  # for testing
        return dt.date.fromisoformat(os.environ["JOBS_TODAY"])
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime.now(ZoneInfo(s["tz"])).date()
    except Exception:
        return dt.date.today()


# ---------------------------------------------------------------- schedule

def parse_every(text):
    """Turn plain words into a rule. Raises ValueError if the words aren't clear."""
    t = re.sub(r"\s+", " ", text.lower().strip().replace("&", ",").replace(" and ", ", "))
    t = t.replace("every other", "every 2").replace("biweekly", "every 2 weeks")
    if t in ("paused", "pause", "off"):
        return {"kind": "paused"}
    if t in ("twice a day", "twice daily", "morning, evening"):
        return {"kind": "always"}
    if t in ("daily", "every day", "every 1 day", "every 1 days"):
        return {"kind": "days", "n": 1}
    if t in ("weekdays", "every weekday"):
        return {"kind": "week", "days": [0, 1, 2, 3, 4], "weeks": 1}
    if t in ("weekly", "once a week", "every week"):
        return {"kind": "days", "n": 7}
    m = re.fullmatch(r"every (\d+) days?", t)
    if m and int(m[1]) > 0:
        return {"kind": "days", "n": int(m[1])}
    m = re.fullmatch(r"(?:on )?(?:the )?days? ([\d, ]+)(?: of the month)?", t)
    if m:
        d = sorted({int(x) for x in re.findall(r"\d+", m[1])})
        if d and all(1 <= x <= 31 for x in d):
            return {"kind": "month", "days": d}
    weeks = 1
    m = re.match(r"every (\d+) weeks?,?(?: on)? ?", t)
    if m:
        weeks, t = int(m[1]), t[m.end():]
        if not t:
            return {"kind": "days", "n": 7 * weeks}
    t = re.sub(r"^(weekly|once a week|every)? ?(on )?", "", t)
    words = [w for w in re.split(r"[, ]+", t) if w]
    days = {DAYS.index(w[:3]) for w in words
            if w[:3] in DAYS and re.fullmatch(r"(mon|tues?|wed(nes)?|thu(rs?)?|fri|sat(ur)?|sun)(day)?s?", w)}
    if words and len(days) == len(set(words)) and weeks > 0:
        return {"kind": "week", "days": sorted(days), "weeks": weeks}
    raise ValueError(text)


def month_days(rule, day):
    last = (day.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
    return {min(x, last.day) for x in rule["days"]}  # the 31st becomes the last day of a short month


def next_due(rule, last, now):
    """The first search date after the last one. It can be in the past, which means catch up now."""
    if rule["kind"] == "paused":
        return None
    if rule["kind"] == "always":
        return now
    if rule["kind"] == "days":
        return now if last is None else last + dt.timedelta(days=rule["n"])
    d = now if last is None else last + dt.timedelta(days=1)
    for _ in range(800):
        if rule["kind"] == "week" and d.weekday() in rule["days"]:
            monday = lambda x: x - dt.timedelta(days=x.weekday())
            if last is None or rule["weeks"] == 1 or monday(d) == monday(last) \
                    or (monday(d) - monday(last)).days // 7 >= rule["weeks"]:
                return d
        if rule["kind"] == "month" and d.day in month_days(rule, d):
            return d
        d += dt.timedelta(days=1)


def cmd_every(a):
    s = settings()
    try:
        s["rule"] = parse_every(a.words)
    except ValueError:
        die('I don\'t know that schedule. Try "daily", "weekdays", "every 3 days", "mon, thu", '
            '"every 2 weeks mon", "day 1, 15", "twice a day" or "paused".')
    s["every"] = a.words
    save_settings(s)
    cmd_due(a, quiet_exit=True)


def cmd_due(a, quiet_exit=False):
    s = settings()
    now = today(s)
    last = dt.date.fromisoformat(s["last_run"]) if s.get("last_run") else None
    d = next_due(s["rule"], last, now)
    if d is None:
        print("NOT DUE. The search is paused.")
    elif d <= now:
        print(f"DUE. Search now. Last search: {last or 'never'}. Schedule: {s['every']}. Jobs per search: {s['batch']}.")
    else:
        print(f"NOT DUE. Next search: {d:%A, %B} {d.day}, {d.year}. Schedule: {s['every']}.")
    if not quiet_exit:
        sys.exit(0 if d and d <= now else 3)


# ---------------------------------------------------------------- tracker

def make_tracker():
    x = book()
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.formatting.rule import CellIsRule
    wb = x.Workbook()
    ws = wb.active
    ws.title = "Jobs"
    ws.append(NAMES)
    for i, (_, w) in enumerate(COLS, 1):
        c = ws.cell(1, i)
        c.font, c.fill = Font(name="Calibri", bold=True, color="FFFFFF"), PatternFill("solid", fgColor="10261E")
        c.alignment = Alignment(vertical="center")
        ws.column_dimensions[c.column_letter].width = w
    ws.row_dimensions[1].height = 24
    ws.freeze_panes = "E2"
    ws.auto_filter.ref = f"A1:{ws.cell(1, len(COLS)).column_letter}1"
    L = {n: ws.cell(1, i).column_letter for i, n in enumerate(NAMES, 1)}
    for col, vals in (("Decision", ["apply", "maybe", "skip"]), ("Status", STATUSES), ("Fit", ["High", "Medium", "Stretch"])):
        v = DataValidation(type="list", formula1='"' + ",".join(vals) + '"', allow_blank=True)
        ws.add_data_validation(v)
        v.add(f"{L[col]}2:{L[col]}2000")
    for col, val, color in (("Fit", "High", "CBE7D7"), ("Fit", "Medium", "FFF1C9"), ("Fit", "Stretch", "FFE2DA"),
                            ("Decision", "apply", "CBE7D7"), ("Status", "Interview", "CBE7D7"), ("Status", "Offer", "CBE7D7")):
        ws.conditional_formatting.add(f"{L[col]}2:{L[col]}2000",
                                      CellIsRule(operator="equal", formula=[f'"{val}"'], fill=PatternFill("solid", bgColor=color)))
    st = wb.create_sheet("Results")
    st.column_dimensions["A"].width, st.column_dimensions["B"].width = 34, 14
    rng = lambda n: f"Jobs!{L[n]}2:{L[n]}2000"
    for r in (["Results so far", None], ["Jobs found", f"=COUNTA({rng('ID')})"], ["Applied", f"=COUNTA({rng('Applied on')})"],
              ["Callbacks", f"=COUNTA({rng('Callback on')})"], ["Callback rate", '=IF(B3=0,"",B4/B3)'],
              ["Offers", f'=COUNTIF({rng("Status")},"Offer")']):
        st.append(r)
    st["A1"].font, st["B5"].number_format = Font(name="Calibri", bold=True, size=14), "0%"
    wb.save(TRACKER)


def load():
    if not os.path.exists(TRACKER):
        die(f"No {TRACKER} here. Run this from the Job Search folder, or run init first.")
    wb = book().load_workbook(TRACKER)
    ws = wb["Jobs"]
    head = {str(c.value).strip(): c.column for c in ws[1] if c.value}
    missing = [n for n in NAMES if n not in head]
    if missing:
        die("The tracker is missing these columns: " + ", ".join(missing))
    rows = []
    for r in range(2, ws.max_row + 1):
        d = {n: ws.cell(r, head[n]).value for n in NAMES}
        if d["Company"] or d["ID"]:
            d["_row"] = r
            rows.append(d)
    return wb, ws, head, rows


def save(wb):
    try:
        wb.save(TRACKER)
        return True
    except PermissionError:
        return False


def norm(x):
    return re.sub(r"[^a-z0-9]+", " ", str(x or "").lower()).strip()


def link_key(u):
    """Same posting, same key: drops tracking bits but keeps the job number."""
    if not u:
        return None
    p = urlsplit(str(u).strip())
    ids = [(k, v) for k, v in parse_qsl(p.query)
           if re.fullmatch(r"(gh_jid|jid|jk|job|job_?id|id|req_?id|requisition_?id|currentjobid|posting_?id|pid)", k.lower())]
    return (p.netloc.lower().removeprefix("www."), re.sub(r"/(apply|application)$", "", p.path.rstrip("/").lower()), tuple(sorted(ids)))


def name_key(company, role):
    c = re.sub(r"\b(inc|llc|ltd|corp|co|company)\b", "", norm(company)).strip()
    r = re.sub(r"\bsr\b", "senior", re.sub(r"\bjr\b", "junior", norm(role)))
    return (re.sub(r"\s+", " ", c), r)


def split_new(jobs, rows):
    links = {link_key(r["Link"]): r["ID"] for r in rows if r["Link"]}
    names = {name_key(r["Company"], r["Role"]): r["ID"] for r in rows}
    out = []
    for j in jobs:
        lk, nk = link_key(j.get("link")), name_key(j["company"], j["role"])
        hit = links.get(lk) if lk in links else names.get(nk)
        out.append((j, hit))
        if hit is None:
            links[lk or object()] = names[nk] = "this list"
    return out


def read_jobs(path):
    with open(path, encoding="utf-8") as f:
        jobs = json.load(f)
    if not isinstance(jobs, list):
        die("found.json has to be a list of jobs.")
    for i, j in enumerate(jobs, 1):
        gone = [k for k in ("company", "role", "link") if not j.get(k)]
        if gone:
            die(f"Job {i} is missing: {', '.join(gone)}")
        if not str(j["link"]).startswith(("https://", "http://")):
            die(f"Job {i} has a link that isn't a web address.")
        if j.get("fit") not in (None, "High", "Medium", "Stretch"):
            die(f"Job {i}: fit has to be High, Medium or Stretch.")
    return jobs


def safe(v):
    """Text from the web must never turn into a spreadsheet formula."""
    return "'" + v if isinstance(v, str) and v and v[0] in "=+-@" else v


def waiting():
    if not os.path.exists(WAITING):
        return []
    with open(WAITING, encoding="utf-8") as f:
        return json.load(f)


def cmd_check(a):
    _, _, _, rows = load()
    held = [{"ID": "waiting", "Company": j["company"], "Role": j["role"], "Link": j["link"]} for j in waiting()]
    for j, hit in split_new(read_jobs(a.file), rows + held):
        print(("new       " if hit is None else ("repeat (twice in this list) " if hit == "this list" else f"repeat of #{hit} ")) + f"{j['company']} | {j['role']}")


def cmd_add(a):
    from openpyxl.styles import Alignment
    wb, ws, head, rows = load()
    held = waiting()
    s = settings()
    now = today(s).isoformat()
    jobs = held + [dict(j, found=j.get("found") or now) for j in read_jobs(a.file)]
    fresh = [j for j, hit in split_new(jobs, rows) if hit is None]
    nid = max([int(r["ID"]) for r in rows if str(r["ID"] or "").isdigit()] or [0])
    at = max([r["_row"] for r in rows] or [1])
    done = []
    for j in fresh:
        nid, at = nid + 1, at + 1
        vals = {"ID": nid, "Found on": j["found"], "Company": j["company"], "Role": j["role"], "Fit": j.get("fit"),
                "Pay": j.get("pay") or "not listed", "Location": j.get("location") or "not listed", "Posted": j.get("posted") or "not listed",
                "Link": j["link"], "Why it fits": j.get("why"), "Gap": j.get("gap"), "Resume file": j.get("resume"), "Status": "New"}
        for k, v in vals.items():
            c = ws.cell(at, head[k], safe(v))
            c.alignment = Alignment(vertical="top", wrap_text=k in ("Why it fits", "Gap", "Role"))
        ws.cell(at, head["Link"]).hyperlink = j["link"]
        done.append(f"#{nid} {j['company']} | {j['role']}")
    if save(wb):
        if held:
            os.remove(WAITING)
        print(f"Added {len(done)}, left out {len(jobs) - len(done)} repeats.")
        print("\n".join(done))
    else:
        with open(WAITING, "w", encoding="utf-8") as f:
            json.dump(fresh, f, indent=2)
        print(f"The tracker is open in another app. {len(fresh)} jobs are saved in {WAITING} and go in next time.")
    if os.path.basename(a.file) == "found.json" and os.path.abspath(a.file) != os.path.abspath(WAITING):
        os.remove(a.file)  # its jobs are in the tracker now, or waiting to go in


def cmd_ran(a):
    s = settings()
    s["last_run"] = today(s).isoformat()
    save_settings(s)
    cmd_due(a, quiet_exit=True)


def cmd_decisions(a):
    _, _, _, rows = load()
    for want in ("apply", "maybe", "skip"):
        hit = [r for r in rows if norm(r["Decision"]) == want and (want == "skip" or r["Status"] in (None, "New"))]
        print(f"{want.upper()} ({len(hit)})")
        for r in hit[-25:]:
            print(f"  #{r['ID']} {r['Company']} | {r['Role']} | {r['Resume file'] or 'no resume yet'} | {r['Link']}")
    print(f"NOT DECIDED ({sum(1 for r in rows if not r['Decision'] and r['Status'] in (None, 'New'))})")


def cmd_set(a):
    wb, ws, head, rows = load()
    r = next((r for r in rows if str(r["ID"]) == str(a.id)), None)
    if not r:
        die(f"No job #{a.id} in the tracker.")
    day = a.date or today(settings()).isoformat()
    dt.date.fromisoformat(day)
    put = lambda k, v: ws.cell(r["_row"], head[k], safe(v))
    if a.status:
        put("Status", a.status)
        if a.status == "Applied" and not r["Applied on"]:
            put("Applied on", day)
        if a.status in ("Interview", "Offer") and not r["Callback on"]:
            put("Callback on", day)
    if a.note:
        put("Latest update", f"{day}: {a.note}")
    if not save(wb):
        die("The tracker is open in another app. Close it and try again. Nothing was changed.")
    print(f"#{a.id} {r['Company']} | {r['Role']} is now {a.status or r['Status']}.")


def cmd_stats(a):
    _, _, _, rows = load()
    sent = [r for r in rows if r["Applied on"]]
    back = [r for r in sent if r["Callback on"]]
    print(f"Found {len(rows)}, applied {len(sent)}, callbacks {len(back)}" + (f" ({len(back) / len(sent):.0%})" if sent else ""))
    for fit in ("High", "Medium", "Stretch"):
        f = [r for r in sent if r["Fit"] == fit]
        if f:
            print(f"  {fit}: {len(f)} applied, {sum(1 for r in f if r['Callback on'])} callbacks")
    if len(sent) < 20:
        print("Under 20 applications, so it's too early to judge.")


def cmd_init(a):
    if os.path.exists(SETTINGS) or os.path.exists(TRACKER):
        die("This folder is already set up. Nothing was changed.")
    try:
        rule = parse_every(a.every)
    except ValueError:
        die("I don't know that schedule. See references/schedule.md for the wordings.")
    from zoneinfo import available_timezones
    zones = available_timezones()  # empty on some Windows setups, where the computer's own clock is used
    if zones and a.tz not in zones:
        die("I don't know that time zone. Use a name like America/New_York.")
    for d in ("batches", "resumes", "tools"):
        os.makedirs(d, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))  # started from the skill's own folder: keep a copy with their files
    for n in ("jobs.py", "resume.py"):
        src, to = os.path.join(here, n), os.path.join("tools", n)
        if os.path.exists(src) and os.path.abspath(src) != os.path.abspath(to):
            with open(src, "rb") as f, open(to, "wb") as g:
                g.write(f.read())
    make_tracker()
    save_settings({"every": a.every, "rule": rule, "time": a.time, "tz": a.tz, "batch": a.batch, "last_run": None})
    print("Ready: settings.json, Job Tracker.xlsx, batches, resumes, tools.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = p.add_subparsers(dest="cmd", required=True)
    c = q.add_parser("init")
    c.add_argument("--every", required=True); c.add_argument("--time", default="07:00")
    c.add_argument("--tz", default="America/New_York"); c.add_argument("--batch", type=int, default=8)
    q.add_parser("every").add_argument("words")
    for n in ("check", "add"):
        q.add_parser(n).add_argument("file")
    for n in ("due", "ran", "decisions", "stats"):
        q.add_parser(n)
    c = q.add_parser("set")
    c.add_argument("id"); c.add_argument("--status", choices=STATUSES); c.add_argument("--note"); c.add_argument("--date")
    a = p.parse_args()
    globals()["cmd_" + a.cmd](a)


if __name__ == "__main__":
    main()
