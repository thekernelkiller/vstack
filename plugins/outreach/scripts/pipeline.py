#!/usr/bin/env python3
"""Outreach pipeline for one company. Standard library only.

Run from the project root with -w companies/<slug>, or from inside a company folder:

  pipeline.py schema                       print the lead CSV columns
  pipeline.py status                       leads, sendable, written, uploaded per ICP
  pipeline.py batch --icp NAME [--size 10] [--limit N]
                                           write writer batches for sendable, unwritten leads
  pipeline.py check [BATCH ...]            rule-check written sequences; writes fix lists
  pipeline.py collect                      move clean sequences into writer/drafts.jsonl
  pipeline.py ngrams --icp NAME            list phrases repeated across an ICP's sequences
  pipeline.py export --icp NAME            CSV for the sending tool (written, not yet uploaded)
  pipeline.py mark-uploaded CSV            record a CSV's emails as uploaded

State lives in files: leads/<ICP>.csv (the list), writer/drafts.jsonl (written copy),
sent/uploaded.txt (one email per line). A lead's key is its lowercased email.
"""
import argparse, collections, csv, json, re, sys
from pathlib import Path

# The lead CSV schema. This is the one place it is defined.
LEAD_COLUMNS = ["Email", "First Name", "Last Name", "Title", "Company", "Website", "LinkedIn",
                "Country", "City", "Staff", "Email status", "Signal", "Tier", "Source", "Notes"]
SEQ_KEYS = ["subject", "email_1", "email_2", "email_3", "email_4"]
AI_ISMS = ["hope this finds", "leverage", "streamline", "game-changer", "game changer", "unlock", "delve",
           "seamless", "cutting-edge", "revolutioni", "empower", "synergy", "robust", "elevate",
           "in today's", "fast-paced", "touch base", "circle back", "excited to", "transformative"]


def root():
    p = Path.cwd().resolve()
    if "-w" in sys.argv:
        i = sys.argv.index("-w")
        p = Path(sys.argv[i + 1]).resolve()
        del sys.argv[i : i + 2]
    for d in [p, *p.parents]:
        if (d / "outreach.json").exists():
            return d
    sys.exit("No outreach.json found. Pass -w companies/<slug>, or run /outreach:onboard first.")


R = root()
CFG = json.loads((R / "outreach.json").read_text())
W = CFG.get("writer", {})
MAX_WORDS = W.get("max_words", 75)
SUBJ_MIN, SUBJ_MAX = W.get("subject_words", [2, 4])
RUNS = R / "writer" / "runs"
DRAFTS = R / "writer" / "drafts.jsonl"
UPLOADED = R / "sent" / "uploaded.txt"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def sendable(row):
    st = str(row.get("Email status", "")).strip().lower()
    ok = [s.lower() for s in CFG["email_status"]["send"]]
    return bool(row.get("Email", "").strip()) and st in ok


def leads(icp):
    f = R / "leads" / f"{icp}.csv"
    if not f.exists():
        return []
    with f.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def written():
    out = {}
    if DRAFTS.exists():
        for line in DRAFTS.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                out[r["key"]] = r
    return out


def uploaded():
    return {l.strip().lower() for l in UPLOADED.read_text().splitlines() if l.strip()} if UPLOADED.exists() else set()


def manifest():
    f = RUNS / "manifest.json"
    return json.loads(f.read_text()) if f.exists() else {}


def words(t):
    return len(re.findall(r"\b[\w'&%.-]+\b", t))


def numbers(t):
    """Whole numbers as tokens, so an invented 5 does not pass because the proof says 150."""
    return {n.rstrip(".,").replace(",", "") for n in re.findall(r"\d[\d,.]*%?", t)}


def client_names():
    f = R / "clients.md"
    names = re.findall(r"\*\*([^*]+?)\*\*", f.read_text()) if f.exists() else []
    return [n for n in names if not n.lower().startswith("measured")]


def check_one(res, lead):
    fails = []
    for k in SEQ_KEYS:
        if not str(res.get(k, "")).strip():
            fails.append(f"{k} missing")
    if fails:
        return fails
    first = str(lead.get("First Name", "")).strip().lower()
    local = lead.get("Email", "").split("@")[0].split(".")[0].lower()
    for i in range(1, 5):
        e = res[f"email_{i}"]
        n = words(e)
        if n > MAX_WORDS:
            fails.append(f"e{i} {n} words (max {MAX_WORDS})")
        if "—" in e or "–" in e or " - " in e:
            fails.append(f"e{i} dash")
        g = e.strip().split("\n")[0].strip()
        if not re.match(r"^(hi |hey |hello )?[\w.'-]+,$", g, re.I):
            fails.append(f'e{i} greeting line "{g[:30]}"')
        elif first and first not in g.lower() and local not in g.lower():
            fails.append(f'e{i} greeting name "{g}"')
        if re.search(r"\n\s*(best|regards|thanks|cheers|warm regards|sincerely)\b[^\n]*(\n[^\n]{0,40})?$", e.strip(), re.I) or re.fullmatch(r"\W*\w+( \w+)?", e.strip().split("\n")[-1]):
            fails.append(f"e{i} sign-off")
        for w in AI_ISMS:
            if w in e.lower():
                fails.append(f'e{i} ai-ism "{w}"')
        if "\n\n" not in e:
            fails.append(f"e{i} no paragraphs")
    if re.search(r"https?://|www\.|\.com\b", res["email_1"]):
        fails.append("e1 link")
    if re.search(r"\b(open to|up for|time for|book|schedule|hop on|jump on|set up|grab|have) (a |an )?(quick |short |brief |\d+-minute )?(call|chat|meeting)\b", res["email_1"], re.I):
        fails.append("e1 asks for a call")
    names = client_names()
    if names and not any(" ".join(c.split(" (")[0].split()[:2]) in res["email_2"] for c in names):
        fails.append("e2 names no client from clients.md")
    if not re.search(r"\b(call|chat|meeting|talk|speak|walk you through|minutes?|walk-?through|catch up|connect|find a time|time on)\b", res["email_3"], re.I):
        fails.append("e3 no call ask")
    if words(res["email_4"]) > 60:
        fails.append(f"e4 long ({words(res['email_4'])})")
    n = len(str(res["subject"]).split())
    if not SUBJ_MIN <= n <= SUBJ_MAX:
        fails.append(f"subject {n} words (need {SUBJ_MIN} to {SUBJ_MAX})")
    notes = " ".join(x.get("fact", "") for x in res.get("research_notes", []))
    allowed = (R / "clients.md").read_text() if (R / "clients.md").exists() else ""
    allowed += " ".join(str(v) for v in lead.values()) + " " + notes
    allowed = numbers(allowed)
    for i in range(1, 5):
        for core in sorted(numbers(res[f"email_{i}"])):
            if core not in allowed and not re.search(rf"{re.escape(core)}-minute", res[f"email_{i}"]):
                fails.append(f"e{i} unsourced number {core}")
    if not res.get("research_notes"):
        fails.append("no research notes")
    return fails


def cmd_schema(a):
    print(",".join(LEAD_COLUMNS))


def cmd_status(a):
    wr, up = written(), uploaded()
    print(f"{'ICP':40} {'leads':>6} {'sendable':>9} {'written':>8} {'uploaded':>9}")
    for icp in CFG["icps"]:
        rows = leads(icp)
        keys = [r["Email"].strip().lower() for r in rows if sendable(r)]
        print(f"{icp:40} {len(rows):>6} {len(keys):>9} {sum(k in wr for k in keys):>8} {sum(k in up for k in keys):>9}")


def cmd_batch(a):
    if a.icp not in CFG["icps"]:
        sys.exit(f"Unknown ICP {a.icp!r}. ICPs: {CFG['icps']}")
    wr, up, man = written(), uploaded(), manifest()
    queued = {m["key"] for m in man.values()}
    todo = []
    seen = set()
    for r in leads(a.icp):
        k = r["Email"].strip().lower()
        if sendable(r) and k not in wr and k not in up and k not in queued and k not in seen:
            seen.add(k)
            todo.append((k, r))
    todo.sort(key=lambda kr: (not str(kr[1].get("Signal", "")).strip(), str(kr[1].get("Tier", "")).strip() or "Z"))
    if a.limit:
        todo = todo[: a.limit]
    for d in ("batches", "out", "fix"):
        (RUNS / d).mkdir(parents=True, exist_ok=True)
    n = len(list((RUNS / "batches").glob("b*.md")))
    ex = R / "writer" / "examples" / f"{a.icp}.md"
    ov = R / "writer" / "overused" / f"{a.icp}.txt"
    made = []
    for i in range(0, len(todo), a.size):
        n += 1
        bid = f"b{n:04d}"
        blocks = []
        for k, r in todo[i : i + a.size]:
            s = slug(k)
            man[s] = {"key": k, "icp": a.icp, "lead": r, "batch": bid}
            blocks.append(f"## Lead {len(blocks) + 1}\nWrite to: {RUNS / 'out' / (s + '.json')}\n"
                          + "\n".join(f"- {c}: {v}" for c, v in r.items() if str(v).strip()))
        head = (f"# Batch {bid}: {a.icp}\n\n"
                f"- Workspace: {R}\n- ICP: {a.icp} (its section in {R / 'ICP.md'})\n"
                f"- What we sell and how we sound: {R / 'company.md'}\n"
                f"- Clients and proof: {R / 'clients.md'}\n"
                f"- Approved examples: {ex if ex.exists() else 'none yet (pilot run: write from the brief and company.md)'}\n"
                f"- Overused phrases: {ov if ov.exists() else 'none yet'}\n\n")
        (RUNS / "batches" / f"{bid}.md").write_text(head + "\n\n".join(blocks) + "\n")
        made.append(bid)
    (RUNS / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=0))
    print(f"{len(todo)} leads in {len(made)} batches: {' '.join(made) or '-'}")
    for b in made:
        print(RUNS / "batches" / f"{b}.md")


def results(want=None):
    for s, m in manifest().items():
        if want and m["batch"] not in want:
            continue
        f = RUNS / "out" / f"{s}.json"
        if not f.exists():
            yield s, m, None, ["not written"]
            continue
        try:
            res = json.loads(f.read_text())
        except Exception as e:
            yield s, m, None, [f"invalid JSON: {e}"]
            continue
        if res.get("disqualified"):
            yield s, m, res, []
            continue
        yield s, m, res, check_one(res, m["lead"])


def cmd_check(a):
    wr = written()
    fixes, ok, dq, tot = collections.defaultdict(list), 0, 0, 0
    for s, m, res, fails in results(set(a.batches) or None):
        if m["key"] in wr:
            continue
        tot += 1
        if res and res.get("disqualified"):
            dq += 1
        elif fails:
            fixes[m["batch"]].append((s, fails))
        else:
            ok += 1
    for b, items in fixes.items():
        print(b, *(f"  {s}: {'; '.join(fl)}" for s, fl in items), sep="\n")
        (RUNS / "fix" / f"{b}.md").write_text(
            "\n".join(f"- {RUNS / 'out' / (s + '.json')}: {'; '.join(fl)}" for s, fl in items) + "\n")
    print(f"clean {ok}, disqualified {dq}, failing {sum(len(v) for v in fixes.values())} of {tot}")


def cmd_collect(a):
    wr = written()
    new, dq = [], []
    for s, m, res, fails in results():
        if m["key"] in wr or res is None:
            continue
        if res.get("disqualified"):
            dq.append(f"{m['key']}\t{m['icp']}\t{res.get('reason', '')}")
        elif not fails:
            new.append({"key": m["key"], "icp": m["icp"], "lead": m["lead"], "result": res})
    DRAFTS.parent.mkdir(parents=True, exist_ok=True)
    with DRAFTS.open("a") as fh:
        for r in new:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    if dq:
        f = R / "writer" / "disqualified.tsv"
        have = set(f.read_text().splitlines()) if f.exists() else set()
        with f.open("a") as fh:
            for line in dq:
                if line not in have:
                    fh.write(line + "\n")
    print(f"added {len(new)} sequences, {len(dq)} disqualified leads logged")


def cmd_ngrams(a):
    texts = [" ".join(r["result"][f"email_{i}"] for i in range(1, 5)).lower()
             for r in written().values() if r["icp"] == a.icp]
    c = collections.Counter()
    for t in texts:
        toks = re.findall(r"[a-z']+", t)
        c.update({" ".join(toks[i : i + 5]) for i in range(len(toks) - 4)})
    lim = max(3, len(texts) // 20)
    common = [g for g, n in c.most_common() if n >= lim]
    out = R / "writer" / "overused" / f"{a.icp}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(common) + "\n")
    print(f"{len(common)} phrases used by {lim}+ of {len(texts)} sequences -> {out}")


def cmd_export(a):
    up = uploaded()
    status = {r["Email"].strip().lower(): r for r in leads(a.icp)}
    rows = []
    for k, r in written().items():
        lead = status.get(k)
        if r["icp"] != a.icp or k in up or not lead or not sendable(lead):
            continue
        res = r["result"]
        rows.append({"email": lead["Email"].strip(), "first_name": lead.get("First Name", ""),
                     "last_name": lead.get("Last Name", ""), "company_name": lead.get("Company", ""),
                     "website": lead.get("Website", ""), "title": lead.get("Title", ""),
                     **{k2: res[k2] for k2 in SEQ_KEYS}})
    d = R / "sent" / "csv"
    d.mkdir(parents=True, exist_ok=True)
    out = d / f"{slug(a.icp)}-{len(list(d.glob(slug(a.icp) + '-*.csv'))) + 1:03d}.csv"
    if not rows:
        print("nothing to export")
        return
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} leads -> {out}")


def cmd_mark(a):
    with open(a.csv, newline="", encoding="utf-8") as fh:
        emails = [r["email"].strip().lower() for r in csv.DictReader(fh)]
    up = uploaded()
    UPLOADED.parent.mkdir(parents=True, exist_ok=True)
    with UPLOADED.open("a") as fh:
        for e in emails:
            if e not in up:
                fh.write(e + "\n")
                up.add(e)
    print(f"{len(emails)} emails recorded as uploaded")


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sp = ap.add_subparsers(dest="cmd", required=True)
sp.add_parser("schema").set_defaults(f=cmd_schema)
sp.add_parser("status").set_defaults(f=cmd_status)
p = sp.add_parser("batch"); p.add_argument("--icp", required=True); p.add_argument("--size", type=int, default=W.get("batch_size", 10)); p.add_argument("--limit", type=int); p.set_defaults(f=cmd_batch)
p = sp.add_parser("check"); p.add_argument("batches", nargs="*"); p.set_defaults(f=cmd_check)
sp.add_parser("collect").set_defaults(f=cmd_collect)
p = sp.add_parser("ngrams"); p.add_argument("--icp", required=True); p.set_defaults(f=cmd_ngrams)
p = sp.add_parser("export"); p.add_argument("--icp", required=True); p.set_defaults(f=cmd_export)
p = sp.add_parser("mark-uploaded"); p.add_argument("csv"); p.set_defaults(f=cmd_mark)
a = ap.parse_args()
a.f(a)
