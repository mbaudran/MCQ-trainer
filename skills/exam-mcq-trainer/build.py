#!/usr/bin/env python3
"""Build an exam-prep page from a JSON spec, after validating it.

Usage: python3 build.py spec.json out.html   (build)
       python3 build.py spec.json              (check only, e.g. to audit an old spec)

spec.json keys:
  title, course_tag ("IN0xx · Course name"), h1 ("Final exam prep: 20 MCQ + 2 open questions"),
  sub (one paragraph under the title), search_desc (one sentence describing the page),
  search_hint (a course term, e.g. "encryption"), store (unique localStorage key, e.g. "mkt_prep_v1"),
  sim_n (questions in the exam simulation), right (points per right answer), wrong (points subtracted
  per wrong answer, 0 = no penalty), outof (grade scale of the exam result: net points are rescaled as net / (sim_n*right) * outof;
  use sim_n*right to show raw points, or e.g. 10 for a grade out of 10),
  side_note (marking text under the score panel), prac_title, prac_intro,
  topics: {"key": "Label"}            -- keys are also the theory section ids (s-key)
  theory: {"scope_html": "...", "sections": [{"key": "...", "title": "...", "html": "..."}]}
  questions: [{"id":101,"t":"key","q":"...","o":[4 options],"a":0,"e":"why","s":"Deck 3, slide 9"}]
  open: [{"t":"key","title":"...","prompt":"<p>html</p>","solution":"<p>html</p><p class=\\"kbd\\">Marking guide…</p>"}]
"""
import json, sys, statistics, collections, html, os, re

HERE = os.path.dirname(os.path.abspath(__file__))

RECALL = re.compile(r"according to (the )?(course|slides?|lecture|deck|professor|teacher|recap)|"
                    r"\b(the|our) (course|lecture|slides?|deck)('s)?\b|\bin (the )?class\b|\bthe slides?\b", re.I)

STOP = set("which what when where that this these those there their they them with from into about because does "
           "would could should other only also than then more most some such each every both being been have has "
           "having will your it's isn't don't doesn't cannot following statement true correct best example".split())

def norm(t):
    return html.unescape(re.sub(r"<[^>]+>", " ", t)).lower().replace("’", "'")

def uncovered(spec):
    """Questions whose answer may not be in the cheatsheet (a word-overlap heuristic: check each by hand)."""
    th = spec["theory"]
    sec = {x["key"]: norm(x["html"]) for x in th["sections"]}
    full = norm(th["scope_html"] + " ".join(sec.values()))
    words = lambda t: [w for w in re.findall(r"[a-z][a-z'\-]{3,}", t) if w not in STOP]
    stems = {w[:6] for w in words(full)}
    nums = set(re.findall(r"\d+", full))
    out = []
    for q in spec["questions"]:
        if not isinstance(q.get("a"), int) or q["a"] >= len(q.get("o", [])): continue
        # For "NOT" questions the right answer is the odd one out, so check the other options instead.
        ans = " ".join(x for j, x in enumerate(q["o"]) if j != q["a"]) if re.search(r"\bNOT\b", q["q"]) else q["o"][q["a"]]
        ws = words(norm(ans))
        cov = sum(w[:6] in stems for w in ws) / len(ws) if ws else 1
        missing_nums = [n for n in re.findall(r"\d+", norm(ans)) if n not in nums]
        if cov < 0.5 or missing_nums:
            out.append(f"Q{q['id']}: '{q['o'][q['a']][:50]}'" + (f" (numbers not in notes: {missing_nums})" if missing_nums else ""))
    return out

def validate(spec):
    errs, warns = [], []
    Q, T = spec["questions"], spec["topics"]
    for k in ("title", "course_tag", "h1", "sub", "search_desc", "search_hint", "store", "sim_n", "right",
              "wrong", "outof", "side_note", "prac_title", "prac_intro", "topics", "theory", "questions"):
        if k not in spec: errs.append(f"spec: missing '{k}'")
    if errs: return errs, warns, {}, {}
    if not re.fullmatch(r"[A-Za-z0-9_\-]+", spec["store"]): errs.append("store: use letters, digits, _ and - only")
    if spec["store"] == "git_basics_example_v1" and "git basics" not in spec["title"].lower():
        errs.append("store: 'git_basics_example_v1' is the example's key; give this course its own")
    if spec["sim_n"] > len(Q): errs.append(f"sim_n {spec['sim_n']} > number of questions {len(Q)}")
    if spec["outof"] <= 0: errs.append("outof must be > 0")
    for i, c in collections.Counter(q.get("id") for q in Q).items():
        if c > 1: errs.append(f"duplicate id {i}")
    sec_keys = [s["key"] for s in spec["theory"]["sections"]]
    for k in T:
        if k not in sec_keys: warns.append(f"topic '{k}' has no theory section (notes drawer falls back to all notes)")
    seen, longest, shortest, recall = set(), 0.0, 0.0, 0
    for q in Q:
        tag = f"Q{q.get('id')}"
        miss = [k for k in ("id", "t", "q", "o", "a", "e", "s") if k not in q]
        if miss: errs.append(f"{tag}: missing {miss}"); continue
        if q["t"] not in T: errs.append(f"{tag}: unknown topic {q['t']}")
        o = q["o"]
        if len(o) != 4: errs.append(f"{tag}: needs 4 options, has {len(o)}")
        if len({x.strip().lower() for x in o}) != len(o): errs.append(f"{tag}: duplicate options")
        if not (isinstance(q["a"], int) and 0 <= q["a"] < len(o)): errs.append(f"{tag}: bad answer index"); continue
        lens = [len(x) for x in o]; c = lens[q["a"]]
        others = [l for j, l in enumerate(lens) if j != q["a"]]
        longest += 1 / lens.count(max(lens)) if c == max(lens) else 0   # ties share the credit
        shortest += 1 / lens.count(min(lens)) if c == min(lens) else 0
        if c == max(lens) and c > 1.25 * statistics.mean(others) and c - statistics.mean(others) > 8:
            warns.append(f"{tag}: correct option is {c / statistics.mean(others):.0%} of the distractors' length (keep within ±25%)")
        elif c == min(lens) and c < 0.75 * statistics.mean(others) and statistics.mean(others) - c > 8:
            warns.append(f"{tag}: correct option is much shorter than the distractors (reverse giveaway)")
        if any(re.search(r"\b(all|none|both) of (the )?(above|these)\b", x, re.I) for x in o):
            errs.append(f"{tag}: no 'all/none/both of the above' (options are shuffled)")
        if any(x.count("`") >= 2 or "**" in x for x in [q["q"], *o]):
            warns.append(f"{tag}: Markdown (`code`, **bold**) shows as literal characters; questions and options are plain text")
        if RECALL.search(q["q"]):
            recall += 1; warns.append(f"{tag}: slide-recall wording ('{RECALL.search(q['q']).group(0)}'); ask about the idea instead")
        key = q["q"].strip().lower()
        if key in seen: errs.append(f"{tag}: duplicate question text")
        seen.add(key)
    for x in spec.get("open", []):
        if x["t"] not in T: errs.append(f"open '{x['title']}': unknown topic {x['t']}")
        if "marking guide" not in x["solution"].lower(): warns.append(f"open '{x['title']}': no 'Marking guide' line")
    per = collections.Counter(q.get("t") for q in Q)
    for k in T:
        if not per.get(k): warns.append(f"topic '{k}' has no questions")
    for u in uncovered(spec):
        warns.append(f"{u}: answer may not be in the cheatsheet; check, and add it to the topic's theory section")
    n = len(Q)
    stats = {"longest": longest / n if n else 0, "shortest": shortest / n if n else 0, "recall": recall}
    # With 4 options a fair spec has the correct one longest (and shortest) about 25% of the time.
    if n >= 12 and stats["longest"] > 0.32:
        errs.append(f"correct option is the longest in {stats['longest']:.0%} of questions (fair: 25%, max 32%); "
                    "shorten correct options or lengthen distractors")
    if n >= 12 and stats["shortest"] > 0.40:
        errs.append(f"correct option is the shortest in {stats['shortest']:.0%} of questions (over-corrected; max 40%)")
    if n and recall / n > 0.05:
        errs.append(f"{recall}/{n} questions are worded as slide recall (max 5%); test the concept instead")
    return errs, warns, per, stats

def js(v):
    return json.dumps(v, ensure_ascii=False).replace("</", "<\\/")

def build(spec, out):
    tpl = open(os.path.join(HERE, "template.html")).read()
    th = spec["theory"]
    nav = "".join(f'<a href="#s-{s["key"]}">{html.escape(s["title"])}</a>' for s in th["sections"])
    secs = "\n".join(
        f' <section class="th" id="s-{s["key"]}">\n  <h2>{i} · {html.escape(s["title"])}</h2>\n{s["html"]}\n </section>'
        for i, s in enumerate(th["sections"], 1))
    theory_view = (f' <nav class="secnav scroll" aria-label="Sections">\n  {nav}\n </nav>\n\n'
                   f' <div class="scope">\n{th["scope_html"]}\n </div>\n\n{secs}')
    Q = [[q["t"], q["q"], q["o"], q["a"], f'{q["e"]} ({q["s"]})', q["id"]] for q in spec["questions"]]
    EX = [[x["t"], x["title"], x["prompt"], x["solution"]] for x in spec.get("open", [])]
    nq, nx = len(Q), len(EX)
    rep = {
        "{{TITLE}}": html.escape(spec["title"]), "{{SEARCH_DESC}}": html.escape(spec["search_desc"]),
        "{{COURSE_TAG}}": html.escape(spec["course_tag"]), "{{H1}}": html.escape(spec["h1"]),
        "{{SUB}}": spec["sub"], "{{COUNT_HTML}}": f"<b>{nq}</b> questions · {nx} open questions",
        "{{SIM_N}}": str(spec["sim_n"]), "{{RIGHT}}": str(spec["right"]), "{{WRONG}}": str(spec["wrong"]),
        "{{OUTOF}}": str(spec["outof"]), "{{SIDE_NOTE}}": spec["side_note"],
        "{{PRAC_TITLE}}": html.escape(spec["prac_title"]), "{{PRAC_INTRO}}": spec["prac_intro"],
        "{{SEARCH_HINT}}": html.escape(spec["search_hint"]), "{{STORE}}": spec["store"],
        "{{THEORY_VIEW}}": theory_view,
        "{{TOP_JSON}}": js(spec["topics"]), "{{EX_JSON}}": js(EX),
        "{{Q_JSON}}": "[\n" + ",\n".join("  " + js(q) for q in Q) + "\n]",
    }
    for k, v in rep.items():
        tpl = tpl.replace(k, v)
    left = [k for k in rep if k in tpl]
    assert not left, f"unfilled placeholders: {left}"
    open(out, "w").write(tpl)

if __name__ == "__main__":
    if len(sys.argv) not in (2, 3): sys.exit(__doc__)
    spec = json.load(open(sys.argv[1]))
    errs, warns, per, stats = validate(spec)
    for w in warns: print("WARN ", w)
    for e in errs: print("ERROR", e)
    print("Per topic:", dict(per), "· total", len(spec.get("questions", [])), "· open", len(spec.get("open", [])))
    if stats:
        print(f"Correct option longest: {stats['longest']:.0%} · shortest: {stats['shortest']:.0%} (fair ≈ 25%) · recall-worded: {stats['recall']}")
    if errs: sys.exit(1)
    if len(sys.argv) == 3: build(spec, sys.argv[2]); print("Built", sys.argv[2])
    else: print("OK (check only, nothing built)")
