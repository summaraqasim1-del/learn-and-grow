"""Build separate, search-friendly pages for Learn & Grow Academy.

Reads the `resources` and `examPapers` lists from index.html, then writes:
  pages/<grade>-worksheets.html, pages/<subject>-worksheets.html,
  pages/<board>-<subject>-practice-papers.html, pages/index.html
and rewrites sitemap.xml (also listing quiz/*.html).

Run from the repository folder after adding new worksheets or papers:
    python3 tools/build_pages.py        (needs Python 3 and Node.js)
"""
import html, json, os, re, subprocess, glob, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://summaraqasim1-del.github.io/learn-and-grow/"
E = html.escape


def extract(src, name):
    """Return the JS array literal assigned to `const name = [...]`."""
    i = src.index(f"const {name} = [") + len(f"const {name} = ")
    depth, j, q = 0, i, None
    while True:
        c = src[j]
        if q:
            if c == "\\": j += 1
            elif c == q: q = None
        elif c in "\"'`": q = c
        elif c == "[": depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0: return src[i:j + 1]
        j += 1


def load():
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    js = "const resources=" + extract(src, "resources") + ";const examPapers=" + extract(src, "examPapers") + \
         ";process.stdout.write(JSON.stringify({resources,examPapers}))"
    data = json.loads(subprocess.run(["node"], input=js, capture_output=True, text=True, check=True).stdout)
    m = re.search(r"const worksheetPreviews = (\{.*?\});", src, re.S)
    prev = json.loads(subprocess.run(["node"], input="process.stdout.write(JSON.stringify(" + m.group(1) + "))",
                                     capture_output=True, text=True, check=True).stdout)
    return data["resources"], data["examPapers"], prev


SUBJ = ["Biology", "Chemistry", "Physics", "Mathematics", "Computer Science"]


def chap_key(ch):
    m = re.match(r"Chapter (\d+)", ch)
    return (0, int(m.group(1)), ch) if m else (1, 0, ch)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("–", "-").replace("&", "and")).strip("-")


HEAD = """<!DOCTYPE html><html lang="en"><head>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-N8PBNEYY7B"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-N8PBNEYY7B');
</script><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{site}{path}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="{site}{path}"><meta property="og:image" content="{site}og-image.png"><meta property="og:site_name" content="Learn &amp; Grow Academy"><meta name="twitter:card" content="summary_large_image">{jsonld}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/site.css"></head><body>
<header><div class="wrap nav"><a class="brand" href="../index.html"><span class="logo">L<i>&amp;</i>G</span><span>Learn &amp; Grow Academy<small>Worksheets to Exam Prep · Early Years to Grade 12</small></span></a>
<nav><a href="../index.html">Home</a><a href="../index.html#grades">Grade Levels</a><a href="../index.html#exam-prep">Exam Prep</a><a href="index.html">All pages</a></nav></div></header><main>
<div class="hero"><div class="wrap"><div class="crumbs"><a href="../index.html">Home</a> › <a href="index.html">All pages</a> › {crumb}</div><h1>{h1}</h1><p>{intro}</p></div></div>"""
FOOT = """</main><footer><div class="wrap">© Learn &amp; Grow Academy · Worksheets to Exam Prep · <a href="../index.html">Home</a> · <a href="index.html">All pages</a> · <a href="mailto:learnandgrow.pk26@gmail.com">learnandgrow.pk26@gmail.com</a></div></footer></body></html>"""

GRADES = [("Early Years", ["Baby 3–6 months", "Baby 6–12 months", "Toddler 1–2 years", "Toddler 2–3 years", "Early Years", "Nursery / KG"], "Play-based worksheets for nursery and kindergarten: counting, shapes, phonics, rhyming words, animals and more."),
          ("Grade 1–2", ["Grade 1–2", "Grade 1"], "Worksheets for Grades 1 and 2 in English, Urdu, Maths, Science, Social Studies and Health."),
          ("Grade 3–5", ["Grade 3–5"], "Worksheets for Grades 3, 4 and 5 in Maths, Urdu, English and Science, with answer keys."),
          ("Grade 6–8", ["Grade 6–8"], "Worksheets for Grades 6, 7 and 8."),
          ("Grade 9–12", ["Grade 9–12"], "Resources for Grades 9 to 12, including IGCSE and O Level exam preparation.")]


AGES = ["Babies 3–6 months", "Babies 6–12 months", "Toddlers 1–2 years", "Toddlers 2–3 years", "Ages 3–4 (Nursery)", "Ages 4–5 (KG)"]



EY_APPROACH = (
    '<div class="panel" style="margin-bottom:22px"><h2 style="margin-top:0">How we plan our Early Years worksheets</h2>'
    "<p>Our Early Years worksheets are <b>inspired by Finland's National Core Curriculum for Early Childhood Education and Care (2022)</b> and combined with the "
    "<b>Cambridge Early Years</b> curriculum. Learning is play-based: children talk, move, explore, make things and learn with an adult, and the worksheets are one part of that play.</p>"
    '<table class="plan" style="width:100%;border-collapse:collapse;font-size:14px;background:#fff"><tr><th style="border:1px solid #dfe3ea;padding:8px;text-align:left;background:#f1f3f8">Finnish learning area</th>'
    '<th style="border:1px solid #dfe3ea;padding:8px;text-align:left;background:#f1f3f8">Cambridge Early Years area</th><th style="border:1px solid #dfe3ea;padding:8px;text-align:left;background:#f1f3f8">What children do</th></tr>'
    + "".join(f'<tr><td style="border:1px solid #dfe3ea;padding:8px"><b>{a}</b></td><td style="border:1px solid #dfe3ea;padding:8px">{b}</td><td style="border:1px solid #dfe3ea;padding:8px">{c}</td></tr>' for a, b, c in [
        ("Rich world of languages", "Communication, Language and Literacy", "Talk, listen, rhyme, share stories and meet letters and sounds in English and Urdu"),
        ("Diverse forms of expression", "Creative Expression", "Draw, colour, sing, move to music and make things"),
        ("Me and our community", "Personal, Social and Emotional Development", "Feelings, friends, family, taking turns and looking after each other"),
        ("Exploring my environment", "Mathematics · Understanding the World", "Count, sort, find shapes and patterns, explore nature, animals and the senses, care for the planet"),
        ("I grow, move and develop", "Physical Development", "Look, reach, move, use hands and fingers, eat well and stay safe")])
    + "</table><p style='font-size:13px;margin:10px 0 0'>Sources: <a href='https://www.oph.fi/en/education-and-qualifications/national-core-curriculum-ecec-nutshell' target='_blank' rel='noopener'>Finnish National Agency for Education</a> · "
    "<a href='https://help.cambridgeinternational.org/hc/en-gb/articles/15391923464593-What-is-in-the-Cambridge-Early-Years-curriculum' target='_blank' rel='noopener'>Cambridge Early Years curriculum</a>. "
    "These are free practice worksheets by Learn &amp; Grow Academy, not official Finnish or Cambridge materials.</p></div>")


def res_card(r, prev):
    img = prev.get(r.get("file", ""))
    cover = f'<img src="../{E(img)}" alt="First page of {E(r["title"])}" loading="lazy">' if img else "<span>LEARN &amp; GROW</span>"
    f = r.get("file", "")
    href = f if f.startswith("http") else "../" + f
    label = "Download free →" if f and not f.startswith("http") else "Open →"
    btn = f'<a class="btn" href="{E(href)}" target="_blank" rel="noopener">{label}</a>' if f else ""
    aid = re.sub(r"[^a-z0-9]+", "-", r["title"].lower()).strip("-")
    return (f'<article class="card" id="{aid}" style="scroll-margin-top:20px"><div class="cover">{cover}</div><div class="body"><div class="tags"><span class="tag t">{E(r["subject"])}</span>'
            f'<span class="tag">{E(r.get("age") or r["grade"])}</span>'
            + (f'<span class="tag" style="background:#e7f5ff;color:#1864ab">Finland: {E(r["area"])}</span><span class="tag" style="background:#fff4e6;color:#d9480f">Cambridge: {E(r["cam"])}</span>' if r.get("area") else "")
            + f'</div><h3>{E(r["title"])}</h3><p>{E(r["desc"])}</p><div class="btns">{btn}</div></div></article>')


def paper_card(p):
    cover = f'<img src="../{E(p["preview"])}" alt="First page of {E(p["title"])}" loading="lazy">' if p.get("preview") else "<span>EXAM PREP</span>"
    topics = "".join(f"<li>{E(t)}</li>" for t in p.get("topics", []))
    quiz = f'<a class="btn alt" href="../{E(p["quiz"])}">Take online quiz →</a>' if p.get("quiz") else ""
    return (f'<article class="card"><div class="cover">{cover}</div><div class="body"><div class="tags"><span class="tag t">{E(p["subject"])}</span>'
            f'<span class="tag">{E(p["course"])}</span></div><div class="chapter">{E(p["chapter"])}</div><h3>{E(p["title"])}</h3><ul>{topics}</ul>'
            f'<p>{E(p.get("details", ""))}</p><div class="btns"><a class="btn" href="../{E(p["file"])}" target="_blank" rel="noopener">Open paper →</a>{quiz}</div></div></article>')


MATRIC_LINKS = {"FBISE (Federal Board)": "https://www.fbise.edu.pk/curriculum_model_paper.php",
                "Sindh Boards (BSEK)": "https://www.bsek.edu.pk/uploads/p1.pdf",
                "Sindh Boards Class 10 (BSEK)": "https://bsek.edu.pk/uploads/p2.pdf",
                "Punjab Boards (BISE)": "https://www.biserawalpindi.edu.pk/Content/Uploads/Documents/28da7550-89b4-4617-9f5a-6cbcad3ea670_Smart%20Syllabus%20(ALP)%20and%20Model%20Papers%20for%20Grade-9.pdf"}
OFFICIAL = {"0610": "cambridge-igcse-biology-0610", "0620": "cambridge-igcse-chemistry-0620", "0625": "cambridge-igcse-physics-0625",
            "5090": "cambridge-o-level-biology-5090", "5070": "cambridge-o-level-chemistry-5070", "5054": "cambridge-o-level-physics-5054",
            "4024": "cambridge-o-level-mathematics-d-4024"}


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def write(path, title, desc, crumb, h1, intro, body, extra_ld=None):
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
        {"@type": "ListItem", "position": 2, "name": "All pages", "item": SITE + "pages/index.html"},
        {"@type": "ListItem", "position": 3, "name": crumb, "item": SITE + path}]}
    j = ld(crumbs) + "".join(ld(x) for x in (extra_ld or []))
    out = HEAD.format(title=E(title), desc=E(desc), site=SITE, path=path, crumb=E(crumb), h1=E(h1), intro=E(intro), jsonld=j) + body + FOOT
    open(os.path.join(ROOT, path), "w", encoding="utf-8").write(out)
    return path


def GR(b):
    """Grade wording for a board label: ('10th', 'Matric Part 2') or ('9th', 'Matric Part 1')."""
    return ("10th", "Matric Part 2") if "Class 10" in b else ("9th", "Matric Part 1")


BOARD_SHORT = {"Sindh Boards Class 10 (BSEK)": "Sindh Board", "Sindh Boards (BSEK)": "Sindh Board", "FBISE (Federal Board)": "FBISE", "Punjab Boards (BISE)": "Punjab Board"}


def matric_title(b, s, items):
    kinds = ("Guess Paper, Model Papers, MCQs & Short Questions" if any(p["chapter"].startswith("Guess") for p in items)
             else "Model Papers, Chapter Wise MCQs & Short Questions" if any(p["chapter"].startswith("Full") for p in items)
             else "Chapter Wise Tests, MCQs & Short Questions")
    return f"{GR(b)[0]} Class {s} {BOARD_SHORT[b]} 2027: {kinds} | Learn & Grow Academy"


def matric_desc(b, s, items):
    n_ch = sum(p["chapter"].startswith("Chapter") for p in items)
    n_mp = sum(p["chapter"].startswith("Full") for p in items)
    guess = ", guess paper 2027 (important questions)" if any(p["chapter"].startswith("Guess") for p in items) else ""
    return (f"Free {GR(b)[0]} class {s} ({GR(b)[1]}) for {BOARD_SHORT[b]} 2027: chapter wise MCQs and short questions with answers, {n_ch} chapter tests{guess} " +
            (f"and {n_mp} full model paper{'s' if n_mp != 1 else ''}, plus MCQs online tests." if n_mp else "plus MCQs online tests."))


def item_list(name, items):
    return {"@context": "https://schema.org", "@type": "ItemList", "name": name, "itemListElement": [
        {"@type": "ListItem", "position": n, "item": {"@type": "LearningResource", "name": f'{p["course"]} – {p["chapter"]}: {p["title"]}',
         "url": SITE + p["file"], "learningResourceType": "Practice paper", "isAccessibleForFree": True,
         "educationalLevel": "Class 9" if "Class 9" in p["course"] else p["board"], "about": p["subject"],
         "provider": {"@type": "EducationalOrganization", "name": "Learn & Grow Academy", "url": SITE}}}
        for n, p in enumerate(items, 1)]}


def seo_quizzes(papers):
    """Give every Class 9 quiz page a title and description in the words students search with."""
    n = 0
    boards, chaps = {}, {}
    for p in papers:
        if p.get("quiz") and p["board"] in BOARD_SHORT:
            boards.setdefault(p["quiz"], []).append(BOARD_SHORT[p["board"]])
            chaps.setdefault(p["quiz"], set()).add(p["chapter"])
    for p in papers:
        b = BOARD_SHORT.get(p["board"])
        if b and p.get("quiz"):
            bs = sorted(set(boards[p["quiz"]]), key=["Sindh Board", "FBISE", "Punjab Board"].index)
            b = bs[0] if len(bs) == 1 else (" and ".join(bs) if len(bs) == 2 else "Sindh, FBISE and Punjab Board")
        q = p.get("quiz")
        if not b or not q or not os.path.exists(os.path.join(ROOT, q)):
            continue
        path = os.path.join(ROOT, q)
        h = open(path, encoding="utf-8").read()
        m = re.search(r"Free self-marking (\d+)-question", h) or re.search(r"Free \d+th class .*? (\d+) MCQs", h)
        k = m.group(1) if m else "12"
        s, ch, t = p["subject"], p["chapter"], p["title"]
        g, mpt = GR(p["board"])
        if ch.startswith("Chapter"):
            ch = ch if len(chaps[q]) == 1 else "Chapter Wise"
            title = f"{g} Class {s} {ch} MCQs Online Test – {t} ({b} 2027)"
            desc = f"Free {g} class {s} {ch if ch != 'Chapter Wise' else 'chapter wise'} ({t}) MCQs online test with answers for {b}, {mpt}. {k} MCQs, instant score, plus a printable chapter test."
        elif ch.startswith("Guess"):
            title = f"{g} Class {s} Important MCQs 2027 – {b} Guess Paper Online Test"
            desc = f"Free {g} class {s} important MCQs 2027 for {b} ({mpt}): {k} MCQs from the guess paper, with answers and instant score."
        else:
            sm = re.search(r"Set (\d+)", t)
            title = f"{g} Class {s} MCQs Online Test – {b} Model Paper 2027 Set {sm.group(1) if sm else 1}"
            desc = f"Free {g} class {s} full syllabus MCQs online test for {b} 2027 ({mpt}): {k} MCQs from model paper set {sm.group(1) if sm else 1}, with answers and instant score."
        title = E(title + " | Learn & Grow Academy"); desc = E(desc)
        h = re.sub(r"<title>.*?</title>", lambda _: f"<title>{title}</title>", h, count=1, flags=re.S)
        h = re.sub(r'<meta name="description" content="[^"]*">', lambda _: f'<meta name="description" content="{desc}">', h, count=1)
        h = re.sub(r'<meta property="og:title" content="[^"]*">', lambda _: f'<meta property="og:title" content="{title}">', h, count=1)
        h = re.sub(r'<meta property="og:description" content="[^"]*">', lambda _: f'<meta property="og:description" content="{desc}">', h, count=1)
        open(path, "w", encoding="utf-8").write(h); n += 1
    return n


QA_CSS = ("<style>.qa{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:0 0 12px}"
          ".qa .n{font-weight:800;color:var(--teal);margin-right:6px}.qa ol{margin:8px 0 6px;padding-left:22px}.qa ol li{margin:3px 0}"
          ".qa details{margin-top:8px}.qa summary{cursor:pointer;font-weight:700;color:var(--teal);font-size:14px}"
          ".qa .ans{background:#f3f8f6;border-left:3px solid var(--teal);padding:8px 12px;margin-top:6px;border-radius:6px}"
          ".qa .part{margin:6px 0}.chips{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 0}.chips a{font-size:13px}</style>")


def qa_boards(c):
    names = [BOARD_SHORT[b] for b, _ in c["boards"]]
    order = ["Sindh Board", "FBISE", "Punjab Board"]
    names = sorted(set(names), key=order.index)
    lab = names[0] if len(names) == 1 else (" & ".join(names) if len(names) == 2 else "Sindh, FBISE & Punjab Board")
    nums = {n for _, n in c["boards"]}
    ch = f"Chapter {nums.pop()}" if len(nums) == 1 else ""
    where = "; ".join(f"{BOARD_SHORT[b]} Chapter {n}" for b, n in sorted(c["boards"], key=lambda x: order.index(BOARD_SHORT[x[0]])))
    return lab, ch, where


def qa_paths(c):
    base = f"pages/{c.get('grade', 9)}th-class-{slug(c['subject'])}-{slug(c['title'])}"
    return base + "-mcqs-with-answers.html", base + "-short-questions-with-answers.html"


def qa_links(b, s):
    path = os.path.join(ROOT, "tools", "qa_data.json")
    if not os.path.exists(path):
        return ""
    cs = [c for c in json.load(open(path, encoding="utf-8")) if c["subject"] == s and any(x == b for x, _ in c["boards"])]
    cs.sort(key=lambda c: next(n for x, n in c["boards"] if x == b))
    if not cs:
        return ""
    out = f'<h2>{GR(b)[0]} Class {E(s)} Chapter Wise MCQs and Short Questions with Answers</h2><div class="links">'
    for c in cs:
        n = next(n for x, n in c["boards"] if x == b)
        mp, sp = qa_paths(c)
        out += f'<a href="{os.path.basename(mp)}">Chapter {n} {E(c["title"])}: MCQs</a><a href="{os.path.basename(sp)}">Chapter {n} {E(c["title"])}: short questions</a>'
    return out + "</div>"


def qa_home_block():
    """Homepage group linking every chapter-wise MCQ and short-question page, grouped by class and subject."""
    path = os.path.join(ROOT, "tools", "qa_data.json")
    if not os.path.exists(path):
        return ""
    cs = json.load(open(path, encoding="utf-8"))
    out = ('<div class="explore-group"><h3>Chapter-wise MCQs and Short Questions with Answers</h3>'
           '<p style="margin:0 0 10px;font-size:14px">Free online practice for every chapter of Class 9 (Matric Part 1) and Class 10, '
           'FBISE, Punjab and Sindh boards. Each chapter has an MCQs page and a short questions page with answers.</p>')
    for g in (9, 10):
        for s in ["Biology", "Chemistry", "Physics", "Mathematics", "Computer Science"]:
            grp = [c for c in cs if c.get("grade", 9) == g and c["subject"] == s]
            if not grp:
                continue
            grp.sort(key=lambda c: min(n for _, n in c["boards"]))
            out += (f'<details class="qa-home"><summary>{g}th Class {E(s)}: {len(grp)} chapters</summary><div class="explore-links">' + "".join(
                f'<a href="{mp}">{E(c["title"])} MCQs</a><a href="{sp}">{E(c["title"])} short questions</a>'
                for c in grp for mp, sp in [qa_paths(c)]) + "</div></details>")
    return out + "</div>"


def build_qa(papers):
    path = os.path.join(ROOT, "tools", "qa_data.json")
    if not os.path.exists(path):
        return []
    made = []
    for c in json.load(open(path, encoding="utf-8")):
        lab, ch, where = qa_boards(c)
        mp, sp = qa_paths(c)
        s, t = c["subject"], c["title"]
        g, mpt = (("10th", "Matric Part 2") if c.get("grade") == 10 else ("9th", "Matric Part 1"))
        rel = [p for p in papers if p["subject"] == s and any(p["board"] == b and p["chapter"] == f"Chapter {n}" for b, n in c["boards"])]
        links = "".join(f'<a class="btn alt" href="../{p["file"]}" target="_blank" rel="noopener">{E(BOARD_SHORT[p["board"]])} chapter test (PDF)</a>' for p in rel)
        quiz = next((p["quiz"] for p in rel if p.get("quiz")), None)
        if quiz:
            links = f'<a class="btn gold" href="../{quiz}">Take the online MCQ test</a>' + links
        subj = "".join(f'<a href="{BOARD_SLUG[b]}-{slug(s)}-practice-papers.html">All {E(BOARD_SHORT[b])} {g} class {E(s)} papers</a>' for b in sorted({b for b, _ in c["boards"]}))
        top = (QA_CSS + f'<section><div class="wrap"><div class="panel"><p><b>Board and chapter:</b> {E(where)} ({g} class / {mpt}, 2027 exams).</p>'
               + (f'<p><b>Topics:</b> {E("; ".join(re.sub("<[^>]+>", "", x) for x in c["topics"]))}.</p>' if c["topics"] else "")
               + f'<div class="btns">{links}</div><div class="links chips">{subj}</div></div>')
        # MCQs page
        body = top + f'<h2>{E(s)} {E(ch or "Chapter")} MCQs with Answers: {E(t)}</h2>'
        for k, q in enumerate(c["mcq"], 1):
            opts = "".join(f"<li>{o}</li>" for o in q["opts"])
            body += (f'<div class="qa"><span class="n">{k}.</span>{q["stem"]}<ol type="A">{opts}</ol>'
                     f'<details><summary>Show answer</summary><div class="ans">Correct answer: <b>({q["ans"]})</b> {q["opts"]["ABCD".index(q["ans"])]}</div></details></div>')
        body += (f'<div class="panel"><p>Next: <a href="{os.path.basename(sp)}"><b>{E(s)} {E(t)} short questions with answers</b></a>.</p></div></div></section>')
        made.append((write(mp, f"{g} Class {s} {ch + ' ' if ch else 'Chapter Wise '}MCQs with Answers – {t} ({lab} 2027) | Learn & Grow Academy",
                           f"{len(c['mcq'])} {g} class {s} MCQs with answers for {t} ({where}), {mpt}, 2027. Free, with an online MCQ test and printable chapter test.",
                           f"{g} class {s}: {t} MCQs", f"{g} Class {s} {ch + ' ' if ch else ''}MCQs with Answers: {t}",
                           f"{len(c['mcq'])} multiple-choice questions with answers for {lab} {g} class {s}. Try each one first, then tap 'Show answer'.", body),
                     f"{g} class {s} {t} MCQs", "Chapter-wise MCQs and short questions"))
        # Short questions page
        body = top + f'<h2>{E(s)} {E(ch or "Chapter")} Short Questions with Answers: {E(t)}</h2>'
        for k, (q, a) in enumerate(c["short"], 1):
            body += f'<div class="qa"><span class="n">{k}.</span>{q}<details><summary>Show answer</summary><div class="ans">{a}</div></details></div>'
        if c["long"]:
            body += f'<h2>{E(s)} {E(t)}: Long Questions with Answers</h2>'
            for k, parts in enumerate(c["long"], 1):
                inner = "".join(f'<div class="part">{"(" + "abc"[j] + ") " if len(parts) > 1 else ""}{q}</div>' for j, (q, _) in enumerate(parts))
                ans = "".join(f'<div class="part">{"(" + "abc"[j] + ") " if len(parts) > 1 else ""}{a}</div>' for j, (_, a) in enumerate(parts))
                body += f'<div class="qa"><span class="n">{k}.</span>{inner}<details><summary>Show answer</summary><div class="ans">{ans}</div></details></div>'
        body += (f'<div class="panel"><p>Also try: <a href="{os.path.basename(mp)}"><b>{E(s)} {E(t)} MCQs with answers</b></a>.</p></div></div></section>')
        made.append((write(sp, f"{g} Class {s} {ch + ' ' if ch else 'Chapter Wise '}Short Questions with Answers – {t} ({lab} 2027) | Learn & Grow Academy",
                           f"{g} class {s} {t} short and long questions with answers ({where}), {mpt}, 2027: {len(c['short'])} short and {len(c['long'])} long questions. Free.",
                           f"{g} class {s}: {t} short questions", f"{g} Class {s} {ch + ' ' if ch else ''}Short Questions with Answers: {t}",
                           f"Important short and long questions with model answers for {lab} {g} class {s}. Write your answer first, then tap 'Show answer' to check.", body),
                     f"{g} class {s} {t} short questions", "Chapter-wise MCQs and short questions"))
    return made


def build_landing(papers):
    """Pages aimed at popular searches: Sindh model papers 2027, and all Class 9 online MCQ tests."""
    out = []
    sd = [p for p in papers if p["board"] == "Sindh Boards (BSEK)" and not p["chapter"].startswith("Chapter")]
    sd.sort(key=lambda p: (SUBJ.index(p["subject"]), p["chapter"].startswith("Full"), p["title"]))
    body = '<section><div class="wrap">'
    for sub in SUBJ:
        its = [p for p in sd if p["subject"] == sub]
        if its:
            body += f'<h2>Sindh Board Class 9 {sub}: Model Papers and Guess Paper 2027</h2><div class="grid">' + "".join(paper_card(p) for p in its) + "</div>"
    body += ('<h2>About these papers</h2><div class="panel"><p>Each full model paper follows the BSEK SSC Part I (Class IX) pattern: 60 marks and 3 hours for Biology, Chemistry and Physics '
             '(12 MCQs, any 8 of 13 short questions, any 4 of 6 descriptive questions), and 75 marks for Mathematics (15 MCQs, any 6 of 10 short questions, any 3 of 5 long questions). '
             'Every paper has a full answer key and a free online MCQ quiz. These are practice papers written by Learn &amp; Grow Academy, not official board papers.</p>'
             '<div class="btns"><a class="btn gold" href="class-9-study-guide.html">Class 9 study guide</a><a class="btn alt" href="https://www.bsek.edu.pk/uploads/p1.pdf" target="_blank" rel="noopener">Official BSEK model papers</a></div></div></div></section>')
    out.append(write("pages/sindh-board-class-9-model-papers-2027.html",
                     "Sindh Board 9th Class Model Papers 2027 with Answers (BSEK Matric Part 1) – All Subjects | Learn & Grow Academy",
                     "Free Sindh Board 9th class model papers 2027 (BSEK Karachi, Matric Part 1) in the full exam pattern, plus guess papers, with answers and MCQ tests for Biology, Chemistry, Physics, Maths and Computer.",
                     "Sindh Board Class 9 Model Papers 2027", "Sindh Board Class 9 Model Papers 2027",
                     "Free full-syllabus model papers (Sets 1 and 2) and Important Questions 2027 guess papers for Sindh Board (BSEK) Class 9, with answer keys and online quizzes.",
                     body, [item_list("Sindh Board Class 9 model papers 2027", sd)]))
    mq = [p for p in papers if p.get("quiz") and p["board"] in ("FBISE (Federal Board)", "Punjab Boards (BISE)", "Sindh Boards (BSEK)")]
    body = '<section><div class="wrap">'
    for b in ["Sindh Boards (BSEK)", "FBISE (Federal Board)", "Punjab Boards (BISE)"]:
        body += f'<h2>{E(b)} Class 9 MCQ Tests</h2><div class="links">'
        for p in sorted([p for p in mq if p["board"] == b], key=lambda p: (SUBJ.index(p["subject"]), chap_key(p["chapter"]))):
            body += f'<a href="../{p["quiz"]}">{E(p["subject"])} – {E(p["chapter"])}: {E(p["title"])}</a>'
        body += "</div>"
    body += '<div class="panel" style="margin-top:22px"><p>Each test marks itself as you answer and explains the result at the end. Free, with no sign-up. For full written papers, see the <a href="class-9-study-guide.html"><b>Class 9 study guide</b></a>.</p></div></div></section>'
    out.append(write("pages/class-9-online-mcq-tests.html",
                     "9th Class MCQs Online Test Chapter Wise 2027 – Sindh, FBISE, Punjab Board | Learn & Grow Academy",
                     "Free 9th class chapter wise MCQs online tests with answers for Sindh Board, FBISE and Punjab Board: Biology, Chemistry, Physics, Maths and Computer. Instant score, no sign-up.",
                     "9th Class MCQs Online Test", "9th Class MCQs Online Tests (Chapter Wise)",
                     "Self-marking MCQ quizzes for every Class 9 chapter test, guess paper and model paper on this site, for Sindh, FBISE and Punjab boards.", body))
    sg = [p for p in papers if p["board"] == "Sindh Boards (BSEK)"]
    body = '<section><div class="wrap"><div class="panel"><p>Important questions for the 2027 Sindh Board (BSEK) 9th class exams: a guess paper for each science subject and Maths, '
    body += 'chapter wise tests with answers, and MCQs online tests. Written by Learn &amp; Grow Academy from the syllabus and past exam patterns, not leaked or official questions.</p></div>'
    for sub in SUBJ:
        g = [p for p in sg if p["subject"] == sub and p["chapter"].startswith("Guess")]
        c = sorted([p for p in sg if p["subject"] == sub and p["chapter"].startswith("Chapter")], key=lambda p: chap_key(p["chapter"]))
        if not (g or c):
            continue
        body += f'<h2>9th Class {sub} Important Questions 2027 (Sindh Board)</h2><div class="grid">' + "".join(paper_card(p) for p in g + c) + "</div>"
    body += ('<div class="panel" style="margin-top:22px"><p>Finished the important questions? Try a <a href="sindh-board-class-9-model-papers-2027.html"><b>full model paper</b></a> '
             'or the <a href="class-9-online-mcq-tests.html"><b>MCQs online tests</b></a>.</p></div></div></section>')
    out.append(write("pages/sindh-board-9th-class-important-questions-2027.html",
                     "9th Class Important Questions 2027 Sindh Board – Guess Papers with Answers | Learn & Grow Academy",
                     "Free 9th class important questions 2027 for Sindh Board (BSEK, Matric Part 1): guess papers and chapter wise tests with answers for Biology, Chemistry, Physics, Maths and Computer.",
                     "9th Class Important Questions 2027 (Sindh Board)", "9th Class Important Questions 2027 – Sindh Board",
                     "Guess papers and chapter wise important questions with full answers for Sindh Board 9th class (Matric Part 1) students.",
                     body, [item_list("Sindh Board 9th class important questions 2027", [p for p in sg if not p["chapter"].startswith("Full")])]))
    return out


BOARD_SLUG = {"Sindh Boards Class 10 (BSEK)": "sindh-boards-class-10-bsek", "FBISE (Federal Board)": "fbise-federal-board", "Punjab Boards (BISE)": "punjab-boards-bise", "Sindh Boards (BSEK)": "sindh-boards-bsek"}


def build_guide(papers):
    """Class 9 'Start here' study guide, generated from the examPapers data so it stays current."""
    css = ("<style>.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.step{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px}"
           ".step b{display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;background:var(--gold);color:var(--navy);font-weight:800;margin-bottom:8px}"
           ".step h3{margin:0 0 6px;font-size:17px}.step p{margin:0;font-size:14px;color:var(--muted)}"
           ".boards{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.board h3{margin:0 0 10px}.board h4{margin:12px 0 4px;font-size:14px;color:var(--teal)}"
           ".board ul{margin:0;padding-left:18px;font-size:13.5px}.board li{margin:3px 0}.board a.qz{font-size:12px;font-weight:700;color:var(--teal);margin-left:4px}"
           "table.plan{width:100%;border-collapse:collapse;background:#fff;font-size:14px}table.plan th,table.plan td{border:1px solid var(--line);padding:9px 11px;text-align:left;vertical-align:top}"
           "table.plan th{background:#f1f3f8}.tips{columns:2;font-size:14.5px}.tips li{margin:0 0 8px;break-inside:avoid}"
           "@media(max-width:900px){.steps,.boards{grid-template-columns:1fr}.tips{columns:1}}</style>")
    steps = [("Learn the chapter", "Read the chapter in your textbook and make short notes of definitions, formulas, diagrams and key points."),
             ("Do the chapter test", "Print the chapter test, do it in the given time without the book, then mark it yourself with the answer key at the end."),
             ("Take the online quiz", "Do the quiz for that chapter. It marks itself instantly. Note every wrong answer and read that topic again."),
             ("Revise with important questions", "Sindh students: work through the Important Questions 2027 guess paper for your subject, chapter by chapter."),
             ("Sit a full model paper", "When the syllabus is finished, do a full model paper in one sitting (3 hours), like the real exam. Then mark it with the answer key."),
             ("Practise past papers", "Finally, do real past papers from your board. The links are in each board's Past Papers box on the Exam Prep page.")]
    body = css + '<section><div class="wrap"><h2>How to use this website: 6 simple steps</h2><div class="steps">' + "".join(
        f'<div class="step"><b>{n}</b><h3>{E(t)}</h3><p>{E(d)}</p></div>' for n, (t, d) in enumerate(steps, 1)) + '</div></div></section>'
    body += '<section><div class="wrap"><h2>Choose your board</h2><div class="boards">'
    for board, slug in BOARD_SLUG.items():
        if "Class 10" in board:
            continue
        body += f'<div class="panel board"><h3>{E(board)}</h3>'
        for sub in SUBJ:
            ps = sorted([p for p in papers if p["board"] == board and p["subject"] == sub],
                        key=lambda p: (0 if p["chapter"].startswith("Chapter") else 1 if p["chapter"].startswith("Guess") else 2, chap_key(p["chapter"]), p["title"]))
            if not ps:
                continue
            body += f'<h4><a href="{slug}-{sub.lower().replace(' ', '-')}-practice-papers.html">{sub} →</a></h4><ul>'
            for p in ps:
                q = f' <a class="qz" href="../{p["quiz"]}">quiz</a>' if p.get("quiz") else ""
                body += f'<li><a href="../{p["file"]}" target="_blank" rel="noopener">{E(p["chapter"])}: {E(p["title"])}</a>{q}</li>'
            body += "</ul>"
        body += "</div>"
    body += "</div>"
    c10 = [sub for sub in SUBJ if any(p["board"] == "Sindh Boards Class 10 (BSEK)" and p["subject"] == sub for p in papers)]
    if c10:
        body += ('<div class="panel" style="margin-top:18px"><h3 style="margin-top:0">Class 10 (Matric Part 2) students</h3>'
                 '<p>Sindh Board Class 10 chapter tests, MCQs with answers and online quizzes are being added chapter by chapter: '
                 + ", ".join(f'<a href="sindh-boards-class-10-bsek-{sub.lower().replace(" ", "-")}-practice-papers.html"><b>{E(sub)}</b></a>' for sub in c10)
                 + '. The same 6 steps on this page work for Class 10 too.</p></div>')
    body += "</div></section>"
    plan = [("Week 1–2", "Finish any chapters you have not studied. Do the chapter test and quiz for each chapter as you go."),
            ("Week 3", "Revise the first half of the syllabus with notes and the Important Questions guess paper (Sindh) or chapter tests (FBISE and Punjab)."),
            ("Week 4", "Revise the second half of the syllabus in the same way. Redo every quiz until you score at least 80%."),
            ("Week 5", "Sit Model Paper Set 1 under exam conditions. Mark it, list your weak topics and revise them."),
            ("Week 6", "Sit Model Paper Set 2 and one or two real past papers. Final revision of definitions, formulas and diagrams.")]
    body += '<section><div class="wrap"><h2>A 6-week revision plan before the exam</h2><table class="plan"><tr><th style="width:120px">When</th><th>What to do</th></tr>' + "".join(
        f"<tr><td><b>{E(w)}</b></td><td>{E(t)}</td></tr>" for w, t in plan) + "</table></div></section>"
    tips = ["Read the whole paper first and tick the questions you will attempt in Sections B and C.",
            "Suggested timing for a 60-mark Sindh science paper (3 hours): MCQs about 15 minutes, Section B about 75 minutes (around 9 minutes per question), Section C about 75 minutes (around 18 minutes per question) and 15 minutes to check.",
            "Answer exactly the number of questions asked. Extra answers do not earn extra marks.",
            "Look at the marks in brackets: a 3-mark question usually needs three clear points.",
            "Draw neat, labelled diagrams with a pencil wherever they help your answer.",
            "In numericals, write the formula, put in the values with units, and give the final answer with its unit.",
            "Never leave an MCQ blank.",
            "Sleep well before the exam. A rested mind remembers more than a tired one."]
    body += '<section><div class="wrap"><h2>Exam-day tips</h2><div class="panel"><ul class="tips">' + "".join(f"<li>{E(t)}</li>" for t in tips) + "</ul></div>"
    faqs = [("Are these papers and quizzes free?", "Yes. Every worksheet, practice paper, model paper and online quiz on Learn & Grow Academy is free to download, print and use, with no sign-up."),
            ("Are these official board papers?", "No. They are practice papers written by Learn & Grow Academy in the pattern of each board's official model papers. Links to official model papers and syllabuses are given on the Exam Prep page."),
            ("What is the BSEK Class 9 paper pattern?", "For Biology, Chemistry and Physics: 60 marks in 3 hours, with 12 MCQs, any 8 of 13 short questions (3 marks each) and any 4 of 6 descriptive questions (6 marks each). Mathematics has 75 marks: 15 MCQs, any 6 of 10 short questions and any 3 of 5 long questions."),
            ("Do the papers have answers?", "Yes. Every chapter test, guess paper and model paper has an answer key or marking points at the end, and every MCQ section also has a self-marking online quiz."),
            ("Which boards and classes are covered?", "Class 9 (Matric Part 1) papers are available for Sindh Boards (BSEK), FBISE (Federal Board) and Punjab Boards. Sindh Board Class 10 (Matric Part 2) chapter tests are being added chapter by chapter. There are also Cambridge IGCSE and O Level practice papers."),
            ("Is there anything for Class 10?", "Yes. Sindh Board Class 10 now has its own section with chapter tests, MCQs with answers, short questions with answers and online quizzes for Biology, Chemistry and Physics. More chapters and a full Class 10 model paper are coming.")]
    body += '<h2 style="margin-top:28px">Frequently asked questions</h2><div class="panel">' + "".join(f"<h3 style='font-size:16px;margin:12px 0 4px'>{E(q)}</h3><p style='margin:0 0 6px'>{E(a)}</p>" for q, a in faqs) + "</div>"
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    body += '<p style="margin-top:18px">Studying Cambridge IGCSE or O Level instead? Go to the <a href="../index.html#exam-prep"><b>Exam Prep</b></a> section and choose your board.</p></div></section>'
    return write("pages/class-9-study-guide.html", "Class 9 Study Guide: How to Prepare for FBISE, Punjab and Sindh Board Exams | Learn & Grow Academy",
                 "A step-by-step Class 9 study guide: chapter tests, online quizzes, guess papers and full model papers for FBISE, Punjab and Sindh boards, with a 6-week revision plan and exam tips.",
                 "Class 9 Study Guide", "Class 9 Study Guide: Start Here",
                 "New here? Follow these steps to prepare for your Class 9 board exams with free chapter tests, quizzes, guess papers and full model papers.", body, [faq_ld])


def build_work():
    """'Work with me' page for publishers, schools and edtech companies."""
    css = ("<style>.svc{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.svc .panel h3{margin:0 0 8px;font-size:18px}"
           ".svc ul{margin:8px 0 0;padding-left:18px;font-size:14px}.svc li{margin:3px 0}"
           ".bk{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}.bk .panel{display:flex;gap:16px;align-items:flex-start}"
           ".bk img{width:120px;height:auto;border-radius:6px;box-shadow:0 4px 14px rgba(0,0,0,.15);flex:none}.bk h3{margin:0 0 6px;font-size:17px}.bk p{margin:0 0 6px;font-size:14px}"
           ".who{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;font-size:14px}.who div{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px}"
           ".contact-box{background:var(--navy);color:#fff;border-radius:14px;padding:26px}.contact-box h2{color:#fff;margin-top:0}.contact-box a.btn{display:inline-block;background:var(--gold);color:var(--navy);font-weight:800;padding:12px 20px;border-radius:8px;margin-top:6px}"
           ".contact-box p{color:#e3e8f2}.me{display:flex;gap:18px;align-items:center}.me img{width:110px;height:110px;border-radius:50%;object-fit:cover;flex:none}"
           "@media(max-width:900px){.svc,.bk,.who{grid-template-columns:1fr}.me{flex-direction:column;align-items:flex-start}}</style>")
    mail = "mailto:learnandgrow.pk26@gmail.com?subject=Freelance%20enquiry%20from%20Learn%20%26%20Grow%20website"
    services = [
        ("Science editing and proofreading", "Careful subject and copy editing of Biology and Chemistry books, workbooks and digital content.",
         ["Checking scientific accuracy, terminology and diagrams", "Syllabus alignment for Cambridge, Edexcel and Pakistani boards",
          "Consistency, clarity and level-appropriate language", "Proof stages, answer keys and glossaries"]),
        ("Curriculum design", "Schemes of work and learning materials that follow the syllabus and build skills step by step.",
         ["Schemes of work and lesson sequences", "Worksheets and activities from Early Years to Grade 12",
          "Science content for school textbooks", "Differentiated practice and revision material"]),
        ("Exam papers and mark schemes", "Original papers written in the exact pattern of each board, with clear marking points.",
         ["Chapter tests, mock and model papers", "MCQ banks and online quiz questions",
          "Mark schemes and answer keys", "Cambridge IGCSE / O Level, FBISE, Punjab and Sindh boards"])]
    body = css + '<section><div class="wrap"><div class="panel me"><img src="../summara-qasim.jpg" alt="Summara Qasim" width="110" height="110"><div>'
    body += ("<h2 style='margin:0 0 6px'>Summara Qasim</h2><p style='margin:0'>Biology and Chemistry teacher, science editor and curriculum designer with more than 10 years' experience "
             "in schools and educational publishing. M.Sc. Zoology (University of Karachi) and Cambridge-trained (Cambridge O Level Biology 5090 Extension course, 2022). "
             "I work as an editor, proofreader and curriculum designer at <a href='https://peakpublishing.co.uk/' target='_blank' rel='noopener'>Peak Publishing</a>, "
             "and I am available for freelance projects.</p></div></div></div></section>")
    body += '<section><div class="wrap"><h2>Services</h2><div class="svc">' + "".join(
        f'<div class="panel"><h3>{E(t)}</h3><p style="margin:0;font-size:14.5px">{E(d)}</p><ul>' + "".join(f"<li>{E(x)}</li>" for x in xs) + "</ul></div>"
        for t, d, xs in services) + "</div></div></section>"
    books = [("book-biology-for-cambridge-o-level.jpg", "Biology for Cambridge O Level, Third Edition", "By Phil Bradfield · Peak Publishing, 2024",
              "Editor and proofreader, named in the book", "https://peakpublishing.co.uk/product/biology-for-cambridge-o-level/"),
             ("book-chemistry-for-cambridge-o-level.jpg", "Chemistry for Cambridge O Level, Third Edition", "By Derek McMonagle · Peak Publishing, 2024",
              "Editor and proofreader, named in the book", "https://peakpublishing.co.uk/product/chemistry-for-cambridge-o-level/")]
    body += '<section><div class="wrap"><h2>Published books</h2><div class="bk">' + "".join(
        f'<div class="panel"><img src="../{img}" alt="Cover of {E(t)}" loading="lazy"><div><h3>{E(t)}</h3><p>{E(by)}</p><p><b>My role:</b> {E(role)}</p>'
        f'<a class="text-link" href="{url}" target="_blank" rel="noopener">View book →</a></div></div>' for img, t, by, role, url in books) + "</div>"
    body += ('<div class="panel" style="margin-top:16px"><ul style="margin:0;padding-left:18px">'
             "<li><b>Foundation Primary Social Studies, Grades 1–3</b> · Peak Publishing, 2024 · Editor, named in the series</li>"
             "<li><b>Science textbooks for Grades 5–7</b> · Wrote original science content for school textbooks at Wisdom House Education System and Fajr Academy</li>"
             "</ul></div></div></section>")
    body += ('<section><div class="wrap"><h2>Samples of my work</h2><p>Everything on this website is written and checked by me, and it is free to view. A few examples:</p><div class="who">'
             '<div><b>Board-pattern model papers</b><br><a href="sindh-board-class-9-model-papers-2027.html">Sindh Board Class 9 model papers →</a></div>'
             '<div><b>Chapter tests with answer keys</b><br><a href="class-9-study-guide.html">Class 9 study guide and all chapter tests →</a></div>'
             '<div><b>Cambridge-style practice papers</b><br><a href="../index.html#exam-prep">IGCSE and O Level papers →</a></div>'
             "</div></div></section>")
    body += ('<section><div class="wrap"><h2>Who I work with</h2><div class="who"><div><b>Publishers</b><br>Editing, proofreading and writing for science textbooks, workbooks and teacher guides.</div>'
             '<div><b>Schools</b><br>Exam papers, mark schemes, schemes of work and worksheets for your classes.</div>'
             '<div><b>Edtech companies</b><br>Question banks, quizzes and checked science content for learning apps and websites.</div></div></div></section>')
    body += ('<section><div class="wrap"><div class="contact-box"><h2>Let\'s work together</h2>'
             '<p>Tell me about your project: the subject, level, board or syllabus, amount of work and your deadline.</p>'
             f'<a class="btn" href="{mail}">Email learnandgrow.pk26@gmail.com</a>'
             '<p style="margin:16px 0 0">Or contact me directly:<br>Email: <a style="color:#fff;text-decoration:underline" href="mailto:summaraqasim1@gmail.com?subject=Freelance%20enquiry">summaraqasim1@gmail.com</a>'
             '<br>Phone: <a style="color:#fff;text-decoration:underline" href="tel:+923062301821">+92 306 2301821</a></p></div></div></section>')
    person = {"@context": "https://schema.org", "@type": "Person", "name": "Summara Qasim", "url": SITE + "pages/work-with-me.html",
              "image": SITE + "summara-qasim.jpg", "email": "mailto:summaraqasim1@gmail.com", "telephone": "+923062301821",
              "jobTitle": "Science editor, proofreader and curriculum designer", "worksFor": {"@type": "Organization", "name": "Peak Publishing"},
              "alumniOf": {"@type": "CollegeOrUniversity", "name": "University of Karachi"},
              "knowsAbout": ["Biology", "Chemistry", "Science editing", "Proofreading", "Curriculum design", "Exam paper writing", "Mark schemes", "Cambridge O Level", "IGCSE"]}
    return write("pages/work-with-me.html", "Work With Me: Science Editor, Proofreader and Exam Paper Writer | Summara Qasim",
                 "Hire Summara Qasim for science editing and proofreading, curriculum design, and exam paper and mark scheme writing. Biology and Chemistry, Cambridge and Pakistani boards.",
                 "Work with me", "Work With Me",
                 "Science editing and proofreading, curriculum design, and exam papers with mark schemes for publishers, schools and edtech companies.", body, [person])


def build_home(resources, prev):
    """Homeschool landing page: printable worksheets for young children."""
    kids = [r for r in resources if r["grade"] in ("Baby 3–6 months", "Baby 6–12 months", "Toddler 1–2 years", "Toddler 2–3 years", "Early Years", "Nursery / KG", "Grade 1", "Grade 1–2")]
    order = {"Baby 3–6 months": -4, "Baby 6–12 months": -3, "Toddler 1–2 years": -2, "Toddler 2–3 years": -1, "Nursery / KG": 0, "Early Years": 1, "Grade 1": 2, "Grade 1–2": 3}
    kids.sort(key=lambda r: (order[r["grade"]], r["subject"], r["title"]))
    body = '<section><div class="wrap"><div class="panel"><h2 style="margin-top:0">How to use these worksheets at home</h2><ul>'
    body += "".join(f"<li>{E(t)}</li>" for t in [
        "Print one worksheet at a time. Short, happy sessions of 10 to 15 minutes work best for young children.",
        "Sit with your child, read the instructions aloud and let them do the work. Praise effort, not neatness.",
        "Most worksheets have a 'For parents' note and an answer page with ideas to practise with everyday things at home.",
        "Mix subjects across the week: letters and sounds, numbers, shapes and patterns, and science about the world around us."])
    body += '</ul></div></div></section>'
    for label, gs in [(a, None) for a in AGES] + [("Grade 1 and 2 (ages 5 to 7)", ("Grade 1", "Grade 1–2"))]:
        items = [r for r in kids if (r.get("age") == label if gs is None else r["grade"] in gs)]
        if items:
            body += f'<section><div class="wrap"><h2>{E(label)}</h2><div class="grid">' + "".join(res_card(r, prev) for r in items) + "</div></div></section>"
    faqs = [("Are these homeschool worksheets free?", "Yes. Every worksheet is free to download and print at home, with no sign-up."),
            ("What age are they for?", "The baby cards are for 3 to 12 months. Nursery and KG worksheets suit children aged about 3 to 5. Grade 1 and 2 worksheets suit children aged about 5 to 7."),
            ("Do the worksheets have answers?", "Yes. The new home-learning worksheets end with an answer page and simple tips for parents.")]
    body += '<section><div class="wrap"><h2>Questions from parents</h2><div class="panel">' + "".join(
        f"<h3 style='font-size:16px;margin:12px 0 4px'>{E(q)}</h3><p style='margin:0 0 6px'>{E(a)}</p>" for q, a in faqs) + "</div></div></section>"
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    return write("pages/homeschool-worksheets-for-kids.html", "Free Homeschool Worksheets for Kids: Nursery, KG and Grade 1 Printables | Learn & Grow Academy",
                 "Free printable homeschool worksheets for babies and young children: high-contrast baby cards, letters and phonics, counting 1 to 10, shapes, patterns, opposites, adding and the five senses. Parent notes and answers included.",
                 "Homeschool worksheets", "Free Homeschool Worksheets for Kids",
                 "Printable cards and worksheets for babies, Nursery, KG and Grade 1 children learning at home, with simple notes for parents.", body, [faq_ld])


def main():
    resources, papers, prev = load()
    os.makedirs(os.path.join(ROOT, "pages"), exist_ok=True)
    made = []  # (path, label, group)

    # grade pages, grouped by subject (gives headings like "Grade 3–5 Urdu Worksheets")
    for g, members, intro in GRADES:
        items = [r for r in resources if r["grade"] in members]
        if not items and g != "Grade 9–12":
            continue
        subs = sorted({r["subject"] for r in items})
        body = '<section><div class="wrap">'
        if g == "Early Years":
            body += EY_APPROACH
            for age in AGES:
                grp = [r for r in items if r.get("age") == age]
                if grp:
                    body += f'<h2>{E(age)}</h2><div class="grid">' + "".join(res_card(r, prev) for r in sorted(grp, key=lambda r: (r["subject"], r["title"]))) + "</div>"
            subs = []
        for sub in subs:
            body += f'<h2>{E(g)} {E(sub)} Worksheets</h2><div class="grid">' + "".join(res_card(r, prev) for r in items if r["subject"] == sub) + "</div>"
        if g == "Grade 9–12":
            body += '<h2>Exam Preparation</h2><div class="links">' + "".join(
                f'<a href="{slug(b.replace('Cambridge ', ''))}-{slug(s)}-practice-papers.html">{E(b)} {E(s)} practice papers</a>'
                for b, s in sorted({(p["board"], p["subject"]) for p in papers})) + "</div>"
        body += "</div></section>"
        n = len(items)
        made.append((write(f"pages/{slug(g)}-worksheets.html", f"Free {g} Worksheets ({n} printable PDFs) | Learn & Grow Academy",
                           f"Free printable {g} worksheets: {intro}", g, f"Free {g} Worksheets", intro, body), f"{g} worksheets", "Grade levels"))

    # subject worksheet pages
    for sub in sorted({r["subject"] for r in resources}):
        items = [r for r in resources if r["subject"] == sub]
        grades = [g for g, m, _ in GRADES if any(r["grade"] in m for r in items)]
        intro = f"Free printable {sub} worksheets for {', '.join(grades) if grades else 'all grades'}."
        body = '<section><div class="wrap">'
        for g, m, _ in GRADES:
            gi = [r for r in items if r["grade"] in m]
            if gi:
                body += f'<h2>{E(g)} {E(sub)} Worksheets</h2><div class="grid">' + "".join(res_card(r, prev) for r in gi) + "</div>"
        body += "</div></section>"
        made.append((write(f"pages/{slug(sub)}-worksheets.html", f"Free {sub} Worksheets | Learn & Grow Academy", intro,
                           sub, f"Free {sub} Worksheets", intro, body), f"{sub} worksheets", "Subjects"))

    # exam board + subject pages
    for b, s in sorted({(p["board"], p["subject"]) for p in papers}):
        items = [p for p in papers if p["board"] == b and p["subject"] == s]
        m = re.search(r"(\d{4})$", items[0]["course"])
        code = m.group(1) if m else "Class 9"
        short = "IGCSE" if "IGCSE" in b else ("O Level" if "O Level" in b else b.split(" (")[0])
        chapters = ", ".join(f'{p["chapter"]}: {p["title"]}' for p in items)
        intro = (f"Free {b} {s} ({code}) chapter-wise practice papers with full mark schemes and self-marking online quizzes. "
                 f"Chapters: {chapters}.")
        body = f'<section><div class="wrap"><h2>{E(short)} {E(s)} {code} Practice Papers by Chapter</h2><div class="grid">' + "".join(paper_card(p) for p in items) + "</div>"
        if not m:
            body += qa_links(b, s)
            body += (f'<h2>{E(short)} {E(s)} Model Papers</h2><div class="panel"><p>See the official model papers and exam pattern for this board.</p><div class="btns">'
                     f'<a class="btn gold" href="../index.html#exam-prep">Open Exam Prep</a>'
                     f'<a class="btn alt" href="{MATRIC_LINKS.get(b, "../index.html#exam-prep")}" target="_blank" rel="noopener">Official model papers</a></div></div></div></section>')
        else:
          body += (f'<h2>{E(short)} {E(s)} Past Papers</h2><div class="panel"><p>Use the year-wise past paper finder (2016–2025) to get the exact paper code for any series, paper and variant, '
                 f'with links to Cambridge and revision sites.</p><div class="btns"><a class="btn gold" href="../index.html#exam-prep">Open the past paper finder</a>'
                 f'<a class="btn alt" href="https://www.cambridgeinternational.org/programmes-and-qualifications/{OFFICIAL.get(code, "")}/past-papers/" target="_blank" rel="noopener">Official Cambridge past papers</a></div></div></div></section>')
        made.append((write(f"pages/{slug(b.replace('Cambridge ', ''))}-{slug(s)}-practice-papers.html",
                           (f"{short} {s} {code} Practice Papers with Mark Schemes | Learn & Grow Academy" if m else matric_title(b, s, items)), (intro if m else matric_desc(b, s, items)),
                           f"{b} {s}", (f"{b} {s} ({code}) Practice Papers" if m else f"{GR(b)[0]} Class {s} – {BOARD_SHORT[b]} Papers, MCQs and Answers"),
                           (intro if m else matric_desc(b, s, items) + f" Chapters: {chapters}."), body,
                           [item_list(f"{b} {s} practice papers", items)]), f"{short} {s} practice papers", "Exam preparation"))

    for lp, lab in zip(build_landing(papers), ["Sindh Board 9th class model papers 2027", "9th class MCQs online tests", "Sindh Board 9th class important questions 2027"]):
        made.append((lp, lab, "Exam preparation"))
    made += build_qa(papers)

    # directory page
    groups = {}
    for path, label, grp in made:
        groups.setdefault(grp, []).append((path, label))
    quizzes = sorted(glob.glob(os.path.join(ROOT, "quiz", "*.html")))
    body = '<section><div class="wrap">'
    for grp in ["Grade levels", "Subjects", "Exam preparation", "Chapter-wise MCQs and short questions"]:
        body += f"<h2>{grp}</h2><div class='links'>" + "".join(f'<a href="{os.path.basename(p)}">{E(l)}</a>' for p, l in groups.get(grp, [])) + "</div>"
    if quizzes:
        body += "<h2>Online quizzes</h2><div class='links'>" + "".join(
            f'<a href="../quiz/{os.path.basename(q)}">{E(os.path.basename(q)[:-5].replace("-", " ").replace("olevel", "O Level").replace("igcse", "IGCSE").title().replace("Igcse", "IGCSE"))}</a>'
            for q in quizzes) + "</div>"
    body += "</div></section>"
    write("pages/index.html", "All Pages – Worksheets, Practice Papers and Quizzes | Learn & Grow Academy",
          "Every Learn & Grow Academy page: worksheets by grade and subject, IGCSE and O Level practice papers, and online quizzes.",
          "All pages", "All Pages", "Browse worksheets by grade or subject, exam practice papers by board, and online quizzes.", body)

    # homepage link block (between PAGES markers in index.html) so search engines can find every page
    idx_path = os.path.join(ROOT, "index.html")
    src = open(idx_path, encoding="utf-8").read()
    block = ('<!-- PAGES:START --><section id="explore"><div class="wrap"><div class="section-head"><h2>Explore by Page</h2>'
             '<a class="text-link" href="pages/index.html">All pages →</a></div>' + "".join(
        f'<div class="explore-group"><h3>{grp}</h3><div class="explore-links">' + "".join(
            f'<a href="{p}">{E(l)}</a>' for p, l in groups.get(grp, [])) + "</div></div>" for grp in ["Grade levels", "Subjects", "Exam preparation"]) +
        qa_home_block() + '</div></section><!-- PAGES:END -->')
    if "<!-- PAGES:START -->" in src:
        src = re.sub(r"<!-- PAGES:START -->.*?<!-- PAGES:END -->", lambda m: block, src, flags=re.S)
    else:
        src = src.replace('<section id="about">', block + '\n<section id="about">', 1)
    open(idx_path, "w", encoding="utf-8").write(src)

    # sitemap
    today = datetime.date.today().isoformat()
    print('quiz pages updated:', seo_quizzes(papers))
    guide = build_guide(papers)
    work = build_work()
    home = build_home(resources, prev)
    urls = [("", "1.0")] + [("pages/index.html", "0.8"), (guide, "0.9"), (work, "0.7"), (home, "0.9")] + [(p, "0.8") for p, _, _ in made] + \
           [("quiz/" + os.path.basename(q), "0.6") for q in quizzes] + \
           [("kids-games.html", "0.8")] + [("games/" + g, "0.8") for g in sorted(os.listdir(os.path.join(ROOT, "games"))) if g.endswith(".html")]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>\n" for u, pr in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(xml)
    print(f"built {len(made)} pages + directory; sitemap has {len(urls)} URLs")
    return made


if __name__ == "__main__":
    main()
