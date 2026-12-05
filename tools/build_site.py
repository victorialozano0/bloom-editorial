"""Build the Bloom Editorial journal, article pages and author pages from content/journal/*.json.

Usage (from the repo root):  python tools/build_site.py
Writes: journal/index.html, journal/<slug>.html, authors/<id>.html, authors.html, sitemap.xml, robots.txt,
and refreshes the shared nav + "From the journal" block in index.html (between markers).

Article dates in the JSON-LD and sitemap come from the git history of content/journal, so an article shows
them only once it is committed: commit new or edited articles first, then build and commit the output.

Optional article fields seo_title and seo_description override the <title>, meta description, Open Graph and
JSON-LD text; the visible H1 (title) and subtitle (dek) never change with them.
"""
import html
import json
import pathlib
import re
import subprocess
from xml.sax.saxutils import escape as xml_escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = "/assets/vendor/fonts.css"   # self-hosted (no Google request per visit; GDPR)
SITE = "https://bloom.liboprint.com"

AUTHORS = {
    "hannah-grace": {
        "name": "Hannah Grace", "short": "Hannah", "season": "Faith & healing", "panel": "p-rose", "accent": "#c2577a",
        "emblem": "olive.webp", "ew": 360, "eh": 691,
        "tagline": "For the woman who loves God and is still carrying something heavy.",
        "bio": "Hannah Grace writes for the woman who sings on Sunday and cries in the car on Monday. Grief, anxiety, betrayal, the quiet ache of feeling unseen: she does not rush past any of it, and she never hands you a verse like a bandage.",
        "story": ["Her studies walk with one wound from beginning to end, the way Scripture does with Joseph in the pit, Nehemiah at the broken wall and the woman at the well with her water jar. You read the passage word for word, you see where it sits in the story, and then you pick up a pen. In her books, healing is something you work through, not something you skim.", "She makes room for lament. She knows forgiveness is not the same as going back. And none of it has to be done alone: every question is written so a small group can sit with it too."],
        "knows": [["Scripture in its setting", "The full verse and its context, with the original Hebrew or Greek word only when a source confirms it. No verse pulled out of its story."], ["A path, not a pile of verses", "Each book follows one theme, week by week, from naming the hurt to walking out whole."], ["Practices with a name", "Lament, the Lie Audit, the Nehemiah wall map and a different prayer practice for each of 52 weeks. Never the same blank page twice."], ["Honest, never forced", "Room for sorrow and hard questions, with no pressure to feel better on schedule."]],
        "books": [{"title": "Healing Bible Study for Women", "cover": "healing-bible-study-for-women", "ch": 720,
                   "dek": "A 6-week, Scripture-based journey to restore your broken heart and renew your mind.",
                   "links": [("Paperback", "B0H17PD38W"), ("Kindle", "B0H18ZX2SX"), ("Hardcover", "B0HQDCMYZH")],
                   "review": "B0H17PD38W", "readers": "healing-bible-study"},
                  {"title": "Daily Prayer Journal for Women", "cover": "prayer-journal-for-women", "ch": 720,
                   "dek": "52 undated weeks of guided prayer: a King James verse, a short reflection and a different creative practice every week.",
                   "links": [("Paperback", "B0HSBT636V"), ("Hardcover", "B0HSM92J5S")], "review": "B0HSBT636V", "readers": "prayer-journal"},
                  {"title": "Scripture Journal for Women", "cover": "scripture-writing-journal-for-women", "ch": 720,
                   "dek": "96 King James passages to copy slowly, with a reflection page for each and a creative practice in every part.",
                   "links": [("Paperback", "B0HSFNZ2NM"), ("Hardcover", "B0HSKFFKWK")], "review": "B0HSFNZ2NM", "readers": "scripture-journal"}],
        "planned": ["Anxiety and Faith",
                    "Psalms for the Brokenhearted", "A Bible Study for Women in Grief", "Proverbs for Women", "Walking Through Fire"],
    },
    "maya-chen": {
        "name": "Maya Chen", "short": "Maya", "season": "Anxiety & nervous system", "panel": "p-mint", "accent": "#2c7d5b",
        "emblem": "tree.webp", "ew": 360, "eh": 361,
        "tagline": "Your body learned to brace. It can learn, gently, to soften.",
        "bio": "Maya Chen writes for people who understand their anxiety in their head and still feel it in their chest, their jaw, their stomach at 3 a.m. They have tried the apps and the breathing videos. What they need is something the body can actually do.",
        "story": ["Her books are short, guided practices for a nervous system stuck on alert, sorted by the moment you need them: under two minutes for a spike, five to ten for every day, fifteen or more when you have room to go deeper. Each one comes with clear steps, gentler options and who should skip it.", "And she tells you the truth about the science. Every practice carries an honest evidence label, from Strong to Limited, because you deserve to know what the research says before you trust your body to it."],
        "knows": [["Evidence, labeled", "Strong, Moderate, Preliminary or Limited, printed on every practice. No vague \"science-backed\"."], ["The science in plain words", "The vagus nerve, the breath and polyvagal ideas explained without jargon and without overselling them."], ["Checked at the source", "Every study she names is checked against the original paper, with its author and year."], ["Everything on the page", "No apps, QR codes or videos required. Just the book and a few minutes."]],
        "books": [{"title": "Vagus Nerve Exercises for Anxiety", "cover": "vagus-nerve-exercises-for-anxiety", "ch": 720,
                   "dek": "A 10-minute daily reset with step-by-step practices you can actually do.",
                   "links": [("Paperback", "B0H19KD54V"), ("Kindle", "B0H19DC7YS"), ("Hardcover", "B0H19KSCRL")],
                   "review": "B0H19KD54V", "readers": "vagus-nerve"}],
        "planned": ["My Nervous System Tracker", "The Vagus Nerve Practice Journal", "Somatic Healing for Trauma",
                    "The Nervous System Reset", "Polyvagal Exercises for Beginners", "Somatic Healing for Women", "Heal Your Nervous System"],
    },
    "clara-bennett": {
        "name": "Clara Bennett", "short": "Clara", "season": "Grief & remembering Mom", "panel": "p-sand", "accent": "#b4651f",
        "emblem": "forget.webp", "ew": 360, "eh": 345,
        "tagline": "There is no right way to miss your mother. There is yours.",
        "bio": "Clara Bennett writes for daughters who lost their mother, whether it was last month or twenty years ago. For the birthdays that still catch in your throat, and the ordinary Tuesdays when you reach for the phone to call her.",
        "story": ["Her journals are not about getting over it. Grief keeps no calendar and follows no rulebook. They are about carrying it, honoring her and keeping her close: her recipes, her handwriting, the questions you still have, the letters you never got to send.", "There are no silver linings here and no \"everything happens for a reason\". Just room for your truth, whatever it is on the day you open the book."],
        "knows": [["Only the loss of a mother", "Never generic grief. Every page is written for a daughter missing her mom."], ["Grief without a timeline", "For the anniversaries and the ordinary days, with no deadline to feel better."], ["Her memory, kept", "Keepsake pages for her recipes, her handwriting and the stories only you remember."], ["No forced positivity", "Nothing to fix and nothing to rush. Your grief is allowed to be exactly what it is."]],
        "books": [{"title": "Grief Journal for the Loss of a Mother", "cover": "grief-journal-loss-of-mother", "ch": 720,
                   "dek": "Reflections, guided prompts, letters and keepsake pages for daughters missing their mom.",
                   "links": [("Paperback", "B0HT2BKZFZ"), ("Hardcover", "B0HT25TPC5")], "review": "B0HT2BKZFZ", "readers": "grief-journal"}],
        "planned": ["Mom's Kitchen: A Recipe Memory Book", "My Mother, My Heart",
                    "A Mother's Legacy", "Dear Mom: Letters I Never Got to Send", "A Year Without Mom",
                    "Healing After Losing Your Mother", "The Grief Companion"],
    },
    "claire-harmon": {
        "name": "Claire Harmon", "short": "Claire", "season": "Perimenopause", "panel": "p-lilac", "accent": "#7d52c9",
        "emblem": "lavender.webp", "ew": 360, "eh": 429,
        "tagline": "You are not losing your mind. You might be in perimenopause.",
        "bio": "Claire Harmon writes for the woman who never thought of herself as anxious, until now. The racing heart at 4 a.m., the word that vanishes mid-sentence, the rage that feels bigger than the moment. Many of her readers have been told it's just stress. Claire gives it a name.",
        "story": ["She takes one symptom per book, starting with anxiety and brain fog, and gives it the room the all-in-one guides never do. The hormone science comes in plain words. Chapters are short and end with something to do, because she writes for a tired brain, not a perfect one.", "She also helps you walk into your doctor's appointment ready: what to track, what to say and the treatment options laid out without pushing any of them. Her plans bend to green, yellow and red days, and missing one resets nothing."],
        "knows": [["One symptom, done properly", "A whole book for each symptom, instead of a few pages in a guide that covers everything."], ["Written for brain fog", "Short sentences, short chapters and one clear next step."], ["Ready for the appointment", "A symptom summary, words to say and questions to ask, with no treatment sold or pushed."], ["Checked at the source", "Every study she names is checked against the original paper, with its author and year."]],
        "books": [{"title": "Perimenopause Anxiety Workbook", "cover": "perimenopause-anxiety-workbook", "ch": 720,
                   "dek": "A 30-day guided workbook with trackers and 10-minute calm strategies.",
                   "links": [("Paperback", "B0HQFBDRF9"), ("Kindle", "B0HQFZ15DW"), ("Hardcover", "B0HT8LX797")], "review": "B0HQFBDRF9", "readers": "perimenopause-anxiety"},
                  {"title": "The Perimenopause Brain Fog Workbook", "cover": "perimenopause-brain-fog-book", "ch": 720,
                   "dek": "Map your memory lapses, build paper backups for focus and prepare for your doctor's visit.",
                   "links": [("Paperback", "B0HSLXYB6S"), ("Kindle", "B0HSM98BB3"), ("Hardcover", "B0HT8WVV8B")], "review": "B0HSLXYB6S", "readers": "brain-fog"}],
        "planned": ["My Perimenopause Journal", "Perimenopause Daily Symptom Tracker",
                    "Sleep Through Perimenopause", "The HRT Decision Workbook", "Perimenopause Mood & Rage Workbook",
                    "The Complete Perimenopause Workbook"],
    },
    # Línea infantil (R-36). Retrato ilustrado en el estilo de la marca, nunca foto realista (docs/marcas/amelia-larkin.md).
    # Inspiring Stories for Girls LIVE en papel el 2026-12-01 (ASIN B0HT8C7VH3). Solo se enlaza lo que se puede comprar.
    "amelia-larkin": {
        "name": "Amelia Larkin", "short": "Amelia", "season": "Stories for girls & grown-ups", "panel": "p-sky", "accent": "#16807f",
        "emblem": "sunflower.webp", "ew": 360, "eh": 360, "portrait_alt": "Illustrated portrait of Amelia Larkin",
                "seo_title": "Amelia Larkin | Inspiring Stories for Girls with Mother-Daughter Activities",
        "seo_desc": "Short, full-color stories for girls aged 8 to 10 about everyday brave moments, each one followed by a Together "
                    "activity for a girl and her mom, grandma or any grown-up she trusts.",
        "tagline": "Girls grow brave by practicing, with someone who loves them right beside them.",
        "bio": "Amelia Larkin writes for girls aged 8 to 10 and the women who love them. She knows the moments that feel enormous at that age: the wrong answer in front of the whole class, the friend who suddenly sits with someone else, the little voice that says don't even try.",
        "story": ["She also knows a speech about confidence rarely reaches a girl. So her stories end without a moral. Instead, they hand the book to both of you: a Together page where she leads, you join in, and you both draw, plan, play or practice the words for next time.", "She believes some of the best conversations happen side by side: over a pancake, on a bus seat, at the kitchen table with a pencil. A Together person can be a mom, a grandma, an aunt or a godmother. Any woman who loves her."],
        "knows": [["No lectures, no morals", "The story stays open. The conversation does the work."], ["She leads, you join", "She picks, she speaks first, and she can always say Pass."], ["Praise for the effort", "Notes for the grown-up with words to try, praising what she did, never \"smart\" or \"perfect\"."], ["Practice, not just reading", "Pretend practice, games you win together and small plans for her real week."]],
        "books": [{"title": "Inspiring Stories for Girls", "cover": "girls-confidence-stories", "ch": 720,
                   "dek": "Ten short, full-color stories, each followed by a Together activity for a girl and the grown-up who loves her.",
                   "links": [("Paperback", "B0HT8C7VH3")], "review": "B0HT8C7VH3"}],
        "planned": ["Inspiring Stories for Boys", "Friendship Stories for Girls",
                    "A Mother-Daughter Guided Journal", "Confidence Stories for Tween Girls (ages 10 to 12)"],
    },
}
NUMBERS = {4: "Four", 5: "Five", 6: "Six", 7: "Seven"}
ORDER = list(AUTHORS)
e = html.escape


def nav():
    items = "".join(f'<li><a href="/authors/{a}.html"><img class="avatar" src="/img/authors/{a}-sq.webp" width="240" height="240" alt="" aria-hidden="true">'
                    f'<span><b>{e(d["name"])}</b>{e(d["season"])}</span></a></li>' for a, d in AUTHORS.items())
    return f'''<header class="nav">
  <div class="wrap nav-in">
    <a class="logo" href="/" aria-label="Bloom Editorial, home"><img class="logo-h" src="/img/brand/bloom-logo-horizontal.png" width="2172" height="724" alt="Bloom Editorial"></a>
    <nav aria-label="Main" class="main-nav" id="main-nav">
      <ul class="nav-list">
        <li><a href="/journal/">Journal</a></li>
        <li class="dd">
          <button type="button" class="dd-btn" aria-expanded="false" aria-controls="dd-authors">Authors <i class="ph ph-caret-down" aria-hidden="true"></i></button>
          <ul class="dd-menu" id="dd-authors">{items}</ul>
        </li>
        <li><a href="/#inside">Look inside</a></li>
        <li><a href="/#books">The books</a></li>
      </ul>
    </nav>
    <a class="btn btn-sm nav-cta" href="/#books">Browse the books</a>
    <button type="button" class="menu-btn" aria-expanded="false" aria-controls="main-nav" aria-label="Open menu"><i class="ph ph-list" aria-hidden="true"></i></button>
  </div>
</header>'''


def foot():
    links = "".join(f'<li><a href="/authors/{a}.html">{e(d["name"])}</a></li>' for a, d in AUTHORS.items())
    return f'''<footer class="foot">
  <div class="wrap foot-in">
    <a class="logo" href="/" aria-label="Bloom Editorial, home"><img class="logo-h" src="/img/brand/bloom-logo-horizontal.png" width="2172" height="724" alt="Bloom Editorial"></a>
    <ul aria-label="Explore"><li><a href="/journal/">Journal</a></li>{links}</ul>
    <p class="legal">&copy; <span data-year>2026</span> Bloom Editorial, a <a href="https://liboprint.com">Libo</a> imprint. Our books support, but never replace, medical care. This site counts visits and clicks without cookies or personal data. <a href="/privacy.html">Privacy</a></p>
  </div>
</footer>'''


def page(title, desc, canonical, body, jsonld="", og_image="/img/og-bloom-launch.jpg"):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#faf8f4">
<link rel="icon" type="image/png" sizes="32x32" href="/img/brand/favicon-32.png">
<link rel="apple-touch-icon" href="/img/brand/favicon-180.png">
<link rel="canonical" href="{SITE}{canonical}">
<meta name="p:domain_verify" content="83dda4692c602d16284c48a86e32cccb"/>
<meta name="google-site-verification" content="eRNovpwSJmBu7XOfD_QKKp5ew4jJzAWrQIZtua6B8c0"/>
<meta property="og:type" content="article">
<meta property="og:site_name" content="Bloom Editorial">
<meta property="og:url" content="{SITE}{canonical}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}{og_image}">{jsonld}
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="/assets/vendor/phosphor/style.css">
<link rel="stylesheet" href="/assets/bloom.css">
<script>document.documentElement.classList.add('js')</script>
</head>
<body class="inner">
<a class="skip" href="#main">Skip to content</a>
{nav()}
<main id="main">
{body}
</main>
{foot()}
<script src="/assets/bloom.js" defer></script>
<script src="/assets/analytics.js" defer></script>
</body>
</html>
'''


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout


def article_dates():
    """slug -> (commit that first added the article, last commit that changed its JSON). Uncommitted articles are absent."""
    dates = {}
    for f in sorted((ROOT / "content" / "journal").glob("*.json")):
        rel = f.relative_to(ROOT).as_posix()
        prev = {}
        try:
            for line in git("log", "--reverse", "--format=%H %cI", "--", rel).splitlines():
                sha, when = line.split()
                now = {a["slug"]: a for a in json.loads(git("show", f"{sha}:{rel}"))}
                for slug, a in now.items():
                    if slug not in dates:
                        dates[slug] = (when, when)
                    elif a != prev.get(slug):
                        dates[slug] = (dates[slug][0], when)
                prev = now
        except (OSError, subprocess.CalledProcessError) as err:
            print(f"warning: no git dates for {rel}: {err}")
    # The history was squashed on 2026-11-25: dates before that live in content/journal-dates.json.
    # Git only wins for an article changed (or added) in a later commit.
    ledger_f = ROOT / "content" / "journal-dates.json"
    if ledger_f.exists():
        root_when = git("log", "--max-parents=0", "--format=%cI", "HEAD").split()[-1]
        for slug, (pub, mod) in json.loads(ledger_f.read_text(encoding="utf-8")).items():
            g = dates.get(slug)
            dates[slug] = (pub, g[1] if g and g[1] > root_when else mod)
    return dates


def article_jsonld(a, d, dates):
    """Article schema: author name and author page only, no credentials."""
    url = f'{SITE}/journal/{a["slug"]}.html'
    data = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": a.get("seo_title") or a["title"],
        "description": a.get("seo_description") or a["dek"],
        "author": {"@type": "Person", "name": d["name"], "url": f'{SITE}/authors/{a["author"]}.html'},
        "publisher": {"@type": "Organization", "name": "Bloom Editorial", "url": f"{SITE}/"},
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
    }
    if a["slug"] in dates:
        data["datePublished"], data["dateModified"] = dates[a["slug"]]
    # Escaping "<" keeps any "</script>" in the text from closing the tag
    return '\n<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>"


def author_jsonld(k, d):
    """ProfilePage + Person: name, page, the same bio as the page and nothing else (no credentials, no photo claims; R-09)."""
    url = f"{SITE}/authors/{k}.html"
    data = {"@context": "https://schema.org", "@type": "ProfilePage", "@id": url,
            "mainEntity": {"@type": "Person", "name": d["name"], "url": url, "description": d["bio"],
                           "knowsAbout": d["season"]},
            "publisher": {"@type": "Organization", "name": "Bloom Editorial", "url": f"{SITE}/"}}
    return '\n<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>"


def live_readers():
    """Reader pages whose Brevo form is in place (tools/forms/<slug>.html); the others are not linked or listed."""
    return sorted(f.stem for f in (ROOT / "tools" / "forms").glob("*.html"))


def build_seo_files(arts, dates):
    """sitemap.xml (real, canonical pages only; catalog.html is a redirect) and robots.txt."""
    paths = ["/", "/journal/", *(f'/journal/{a["slug"]}.html' for a in sorted(arts, key=lambda x: x["slug"])),
             "/authors.html", *(f"/authors/{k}.html" for k in ORDER), "/peek-inside.html", *(f"/readers/{s}/" for s in live_readers()), "/privacy.html"]
    entries = []
    for path in paths:
        rel = path.strip("/")
        target = ROOT / rel / "index.html" if path.endswith("/") else ROOT / rel
        assert target.is_file(), path
        slug = path.removeprefix("/journal/").removesuffix(".html")
        lastmod = f"<lastmod>{dates[slug][1]}</lastmod>" if slug in dates else ""
        entries.append(f"  <url><loc>{xml_escape(SITE + path)}</loc>{lastmod}</url>")
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "\n".join(entries) + "\n</urlset>\n", encoding="utf-8")
    # printable files sent by email after double opt-in stay out of search results
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /readers/*/files/\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")


def banner(text):
    """'Your wound deserves a [name].' -> escaped HTML with <b> around the key words."""
    return re.sub(r"\[(.+?)\]", lambda m: f"<b>{m.group(1)}</b>", e(text))


def card(a, big=False):
    d = AUTHORS[a["author"]]
    cls = "jcard jcard-big" if big else "jcard"
    return f'''<a class="{cls} rv" href="/journal/{a["slug"]}.html" data-author="{a["author"]}">
  <span class="jcard-top {d["panel"]}"><img src="/img/botanical/{d["emblem"]}" alt="" aria-hidden="true" loading="lazy"><q>{e(a["pull_quote"])}</q></span>
  <span class="jcard-body"><span class="jcard-meta">{e(d["name"])} &middot; {a["read_minutes"]} min read</span>
  <strong>{e(a["title"])}</strong><span class="jcard-dek">{e(a["dek"])}</span></span>
</a>'''


def book_block(b):
    links = "".join(f'<a href="https://www.amazon.com/dp/{asin}" rel="noopener" target="_blank">{fmt}<span class="sr"> on Amazon (opens in a new tab)</span></a>'
                    for fmt, asin in b["links"])
    buy = f'<p class="formats">{links}</p>' if links else '<p class="soon">Coming soon</p>'
    if b.get("review"):
        # Readers arrive here from the "One small favor" page at the end of each book
        buy += (f'<p class="review-ask">Finished the book? <a href="https://www.amazon.com/review/create-review?asin={b["review"]}" '
                f'rel="noopener" target="_blank">Leave an honest review on Amazon<span class="sr"> (opens in a new tab)</span></a></p>')
    if b.get("readers") in live_readers():
        # free printable pages from this book (web only; the book never links to a sign-up form, KDP rule)
        buy += f'<p class="review-ask"><a href="/readers/{b["readers"]}/">Get free printable pages from this book &rarr;</a></p>'
    # id = book slug, so the QR short link /b/<book> can land on this block (author page #<cover slug>)
    return f'''<div class="side-book" id="{b["cover"]}"><img src="/img/{b["cover"]}-480.webp" width="480" height="{b["ch"]}" alt="Cover of {e(b["title"])}" loading="lazy">
  <div><p class="eyebrow">The book</p><h3>{e(b["title"])}</h3><p class="muted">{e(b["dek"])}</p>{buy}</div></div>'''


# "Peek inside" (link in bio): real lines and full exercises from the published books. No interior pages.
PEEK = [
    {"id": "calm", "chip": "Calm body", "author": "maya-chen", "book": 0,
     "feeling": "Your mind knows you're okay. Your body hasn't heard.",
     "quotes": ["Your nervous system isn't broken. It's been protecting you with the tools it had. The work now is giving it better ones.",
                "Vagal resilience doesn't mean you stop getting activated. It means you stop staying there."],
     "ex_title": "The Physiological Sigh", "ex_time": "Under a minute",
     "ex_intro": "Something your body already knows how to do. Find a seated or standing position.",
     "safety": "If you're prone to lightheadedness or hyperventilation, go slowly with the double inhale and reduce the exhale duration on your first attempt. If you feel dizzy, return to normal breathing immediately.",
     "steps": ["Inhale fully through your nose. (4 counts)",
               "Without exhaling, take a second, shorter sniff through your nose on top of the first inhale, as if you're topping off a nearly full glass. You'll feel your chest and belly expand further.",
               "Now exhale slowly and completely through your mouth, lips slightly parted, for 6–8 counts. Let it be longer than feels necessary. Let your shoulders drop on the way out.",
               "Pause naturally at the bottom of the exhale, 1–2 seconds.",
               "Return to normal breathing. Notice the quality of your next few breaths."],
     "outro": "Feeling nothing: also normal. Do 2–3 cycles and notice cumulatively."},
    {"id": "faith", "chip": "Faith that feels far", "author": "hannah-grace", "book": 0,
     "feeling": "You keep praying, and you can't feel a thing.",
     "quotes": ["Your wound doesn't have to be the worst wound in the room to deserve a name.",
                "The middle is not evidence that you're failing. It's evidence that you started."],
     "ex_title": "Naming the Wound for the Healer", "ex_time": "A few quiet minutes and a pen",
     "ex_intro": "Name what you're actually bringing. Not the general category (\"my health,\" \"my grief\") but the specific, particular wound you are carrying right now.",
     "safety": "",
     "steps": ["Write a single, specific sentence that names what you most need healing from right now.",
               "Not \"my anxiety\": \"the anxiety that wakes me up at 3 a.m. convinced my marriage is ending.\"",
               "Not \"my grief\": \"the grief over my mother's death that I haven't been able to talk about for two years because everyone expects me to be over it.\""],
     "outro": "The naming is not for His information. He already knows. It's for yours. When we name the wound honestly before God, we stop carrying it in the dark."},
    # Daily Prayer Journal, live interior candidate-2026-11-21: quotes p. 4 and p. 5, practice p. 12 (verbatim, verse KJV)
    {"id": "pray", "chip": "A prayer habit", "author": "hannah-grace", "book": 1,
     "feeling": "You want to pray, and your thoughts wander off before you get anywhere.",
     "quotes": ["Most of us don't need more guilt about praying. We need a place to put it.",
                "Skip it and keep going. This isn't a test you can fail. Grace covers blank lines too."],
     "ex_title": "Read, Notice, Pray, Live It", "ex_time": "A few quiet minutes and a pen",
     "ex_intro": "An old, slow way of reading Scripture called lectio divina. Take your time with each step. \"Then shall ye call upon me, and ye shall go and pray unto me, and I will hearken unto you. And ye shall seek me, and find me, when ye shall search for me with all your heart.\" (Jeremiah 29:12-13, KJV)",
     "safety": "",
     "steps": ["Read the verse slowly, twice. Circle the word above that catches your attention.",
               "The word or phrase that stayed with me.",
               "What I want to say to God about it.",
               "One thing I will do today because of this verse."],
     "outro": "You don't need the right words to start. You only need to show up."},
    {"id": "change", "chip": "Perimenopause", "author": "claire-harmon", "book": 0,
     "feeling": "It's 3 a.m. again, and you don't recognize yourself.",
     "quotes": ["You are not your thoughts. You are the person noticing them. That distance is everything.",
                "Your body is not your enemy. It is responding to a real, massive hormonal shift with the tools it has. You're simply giving it better ones."],
     "ex_title": "\"I'm Having the Thought That...\"", "ex_time": "About 3 minutes",
     "ex_intro": "Use it for the thought-spiral: the 3 a.m. loop, the rumination after a hard conversation, or when you're too flooded to focus on breathing. Sit or lie somewhere you won't be interrupted.",
     "safety": "This technique works best for the everyday anxiety spiral.",
     "steps": ["Identify the anxious thought that is most active right now. Don't reach for the most logical one. Write the one that actually keeps arriving, exactly as it sounds in your head.",
               "Now rewrite that thought using the stem: \"I'm having the thought that...\"",
               "Read your rewritten sentence aloud or in your head. Notice how it feels different from the original. You don't need to believe it is different. Just notice if there's any shift, even a small one.",
               "Add one more layer if you want to go further: \"I notice that I'm having the thought that...\"",
               "Sit with the defused version for 60 seconds. Breathe normally. You don't need to do anything with the thought. Just let it be there, labeled, at arm's length."],
     "outro": ""},
    # Perimenopause Brain Fog Workbook, live interior candidate-2026-11-20d: quotes p. 12 and p. 19, practice p. 14 (verbatim)
    {"id": "fog", "chip": "Brain fog", "author": "claire-harmon", "book": 1,
     "feeling": "You walked into the room and forgot why. Again.",
     "quotes": ["This book will not ask you to beat the fog with willpower. It will help you build systems that work with your brain as it is right now, on foggy days and clear ones.",
                "Naming takes about three seconds. Covering can take the rest of the day."],
     "ex_title": "The Lapse List", "ex_time": "A few seconds per lapse, for seven days",
     "ex_intro": "Seven days. A few seconds per lapse. One week of watching gives you more useful information than months of worrying. Keep the list where you can reach it within 30 seconds: a small notebook, a sticky note on your desk, or your phone.",
     "safety": "If writing about your lapses makes you more anxious, keep entries to three words or fewer. This is a noticing tool, not a worry journal. You can stop at any time.",
     "steps": ["Write 3 to 5 words. Within a minute or two of the lapse: \"Lost name in meeting.\" \"Keys in fridge.\" Speed beats detail.",
               "Add what you did next. (\"Paused, it came back.\" \"Retraced steps.\" \"Asked a colleague.\") This is noticing that you recovered.",
               "If you notice a context (tired, bad night, stressful morning), add it. If not, skip it. Never force a reason.",
               "At the end of each day, glance at the list. No analysis. Close it and move on.",
               "After seven days, read the whole list. Do lapses cluster at a time of day, after a kind of night, or in certain situations? Write what you notice."],
     "outro": ""},
]


def peek_section(p):
    d = AUTHORS[p["author"]]; b = d["books"][p["book"]]
    quotes = "".join(f'<blockquote class="peek-q">{e(q)}</blockquote>' for q in p["quotes"])
    steps = "".join(f"<li>{e(x)}</li>" for x in p["steps"])
    safety = f'<p class="peek-safety"><b>A safety note.</b> {e(p["safety"])}</p>' if p["safety"] else ""
    outro = f'<p class="peek-outro">{e(p["outro"])}</p>' if p["outro"] else ""
    links = "".join(f'<a class="btn btn-sm{"" if i == 0 else " btn-soft"}" href="https://www.amazon.com/dp/{asin}" rel="noopener" target="_blank">{fmt}<span class="sr"> on Amazon (opens in a new tab)</span></a>'
                    for i, (fmt, asin) in enumerate(b["links"]))
    return f"""<section class="peek-sec" id="{p["id"]}" aria-labelledby="{p["id"]}-h">
  <div class="wrap peek-grid">
    <div class="peek-words {d["panel"]}">
      <p class="eyebrow peek-eyebrow">{e(d["season"])}</p>
      <h2 id="{p["id"]}-h">{e(p["feeling"])}</h2>
      {quotes}
      <p class="peek-from">From <i>{e(b["title"])}</i>, by <a href="/authors/{p["author"]}.html">{e(d["name"])}</a></p>
    </div>
    <div class="peek-ex">
      <p class="eyebrow">Try it now &middot; {e(p["ex_time"])}</p>
      <h3>{e(p["ex_title"])}</h3>
      <p>{e(p["ex_intro"])}</p>
      {safety}
      <ol>{steps}</ol>
      {outro}
      <div class="peek-book"><img src="/img/{b["cover"]}-480.webp" width="480" height="{b["ch"]}" alt="Cover of {e(b["title"])}" loading="lazy">
        <div><p class="peek-book-t">There's more where this came from.</p><p class="muted">{e(b["dek"])}</p><p class="peek-buy">{links}</p></div></div>
    </div>
  </div>
</section>"""


def build_peek():
    chips = "".join(f'<a class="jpill" href="#{p["id"]}">{e(p["chip"])}</a>' for p in PEEK) + '<a class="jpill" href="#mom">Missing your mom</a>'
    body = f"""<section class="page-head"><div class="wrap">
  <p class="eyebrow">Peek inside</p>
  <h1>A true sentence and a small practice, <em>for today.</em></h1>
  <p class="lede">Real words and real exercises from our books. Find the season you're in and try one right now. You don't have to buy anything to begin.</p>
  <nav class="jpills" aria-label="Choose your season">{chips}</nav>
</div></section>
{"".join(peek_section(p) for p in PEEK)}
<section class="peek-sec" id="mom" aria-labelledby="mom-h"><div class="wrap"><div class="peek-mom p-sand">
  <p class="eyebrow peek-eyebrow">{e(AUTHORS["clara-bennett"]["season"])}</p>
  <h2 id="mom-h">You reach for the phone to call her, and then you remember.</h2>
  <p>Clara's first journal is here: <i>Grief Journal for the Loss of a Mother</i>. She also wrote this note for you.</p>
  <a class="btn btn-sm" href="/authors/clara-bennett.html">See Clara's journal <span aria-hidden="true">&rarr;</span></a> <a class="btn btn-sm" href="/journal/reaching-for-the-phone.html">Read Clara's note <span aria-hidden="true">&rarr;</span></a>
</div></div></section>"""
    (ROOT / "peek-inside.html").write_text(page("Peek inside | Bloom Editorial", "Real words and real exercises from Bloom Editorial's books for anxiety, a faith that feels far, perimenopause and missing your mom. Try one today.", "/peek-inside.html", body), encoding="utf-8")


def build():
    arts = []
    for f in sorted((ROOT / "content" / "journal").glob("*.json")):
        arts += json.loads(f.read_text(encoding="utf-8"))
    for a in arts:
        assert a["author"] in AUTHORS, a["author"]
        assert "—" not in json.dumps(a, ensure_ascii=False) and "–" not in json.dumps(a, ensure_ascii=False), a["slug"]
    # interleave authors so lists feel varied
    by = {k: [x for x in arts if x["author"] == k] for k in ORDER}
    mixed = []
    for i in range(max(len(v) for v in by.values())):
        mixed += [by[k][i] for k in ORDER if i < len(by[k])]

    dates = article_dates()
    (ROOT / "journal").mkdir(exist_ok=True)
    # article pages
    for a in mixed:
        d = AUTHORS[a["author"]]
        more = [x for x in mixed if x["slug"] != a["slug"]]
        more = [x for x in more if x["author"] == a["author"]][:1] + [x for x in more if x["author"] != a["author"]][:2]
        # side book = the book the entry's practice comes from (its `source` names it), else the author's first book (2026-11-23)
        _src = a.get("source", "").lower()
        _match = [bk for bk in d["books"] if bk["title"].lower().replace("the ", "", 1) in _src]
        book = book_block(_match[0] if _match else d["books"][0]) if d["books"] else ""
        # Optional vertical 2:3 image so the entry can be saved to Pinterest (fields pin_image, pin_alt; 2026-11-21)
        pin = (f'''<figure class="article-pin wrap"><img src="{a["pin_image"]}" width="1000" height="1500" loading="lazy" alt="{e(a.get("pin_alt", a["title"]))}" data-pin-description="{e(a.get("seo_description") or a["dek"])}"><figcaption>Save this one for later.</figcaption></figure>'''
               if a.get("pin_image") else "")
        body = f'''<article class="article">
  <header class="article-head wrap">
    <p class="crumbs"><a href="/journal/">Journal</a> <span aria-hidden="true">/</span> <a href="/authors/{a["author"]}.html">{e(d["name"])}</a></p>
    <h1>{e(a["title"])}</h1>
    <p class="article-dek">{e(a["dek"])}</p>
    <p class="byline"><img class="avatar" src="/img/authors/{a["author"]}-sq.webp" width="240" height="240" alt="" aria-hidden="true"><span>By <a href="/authors/{a["author"]}.html">{e(d["name"])}</a> &middot; {a["read_minutes"]} min read</span></p>
  </header>
  <div class="article-hero {d["panel"]}" style="--accent:{d["accent"]}">
    <p class="banner" aria-label="{e(a["banner"].replace("[", "").replace("]", ""))}"><span aria-hidden="true">{banner(a["banner"])}</span></p>
    <img src="/img/botanical/{d["emblem"]}" alt="" aria-hidden="true">
  </div>
  <div class="article-body wrap">{a["body_html"]}</div>
  {pin}
  <aside class="article-end wrap">
    <div class="author-box"><img class="avatar" src="/img/authors/{a["author"]}-sq.webp" width="240" height="240" alt="Portrait of {e(d["name"])}" loading="lazy"><div><p class="eyebrow">About the author</p><h3>{e(d["name"])}</h3><p class="muted">{e(d["bio"])}</p><a class="textlink" href="/authors/{a["author"]}.html">More from {e(d["short"])} &rarr;</a></div></div>
    {book}
  </aside>
</article>
<section class="sec"><div class="wrap"><h2 class="h2">Keep reading</h2><div class="jgrid">{"".join(card(x) for x in more)}</div></div></section>'''
        (ROOT / "journal" / f'{a["slug"]}.html').write_text(page(f'{a.get("seo_title") or a["title"]} | Bloom Editorial Journal', a.get("seo_description") or a["dek"], f'/journal/{a["slug"]}.html', body, article_jsonld(a, d, dates), a.get("pin_image") or "/img/og-bloom-launch.jpg"), encoding="utf-8")

    # journal index
    pills = '<button type="button" class="jpill" aria-pressed="true" data-filter="all">All</button>' + "".join(
        f'<button type="button" class="jpill" aria-pressed="false" data-filter="{k}">{e(d["short"])}</button>' for k, d in AUTHORS.items()
        if any(x["author"] == k for x in mixed))
    body = f'''<section class="page-head"><div class="glow g1" aria-hidden="true"></div><div class="wrap">
  <p class="eyebrow">The Bloom Journal</p>
  <h1>Short reads for <em>hard seasons.</em></h1>
  <p class="lede">Reflections, practices and notes from our authors. Five minutes, a cup of tea, and something to carry into your day.</p>
  <div class="jpills" role="group" aria-label="Filter by author">{pills}</div>
</div></section>
<section class="sec sec-top0"><div class="wrap"><div class="jgrid jgrid-index">{card(mixed[0], big=True)}{"".join(card(x) for x in mixed[1:])}</div></div></section>'''
    (ROOT / "journal" / "index.html").write_text(page("The Bloom Journal | Bloom Editorial", "Short reflections, practices and notes from Bloom Editorial's authors.", "/journal/", body), encoding="utf-8")

    # author pages
    for k, d in AUTHORS.items():
        mine = [x for x in mixed if x["author"] == k]
        books = "".join(book_block(b) for b in d["books"])
        planned = "".join(f"<li>{e(t)}</li>" for t in d["planned"])
        others = "".join(f'<a class="other" href="/authors/{o}.html"><img class="avatar" src="/img/authors/{o}-sq.webp" width="240" height="240" alt="" aria-hidden="true"><span><b>{e(AUTHORS[o]["name"])}</b>{e(AUTHORS[o]["season"])}</span></a>'
                         for o in ORDER if o != k)
        empty = (f'<div class="side-book side-empty"><div><p class="eyebrow">The books</p><h3>Her first book is on the way</h3>'
                 f'<p class="muted">{e(d["short"])} is finishing the books listed here. They will arrive in print first.</p></div></div>')
        story = "".join(f'<p class="muted">{e(t)}</p>' for t in d.get("story", []))
        knows = (f'<section class="sec knows-sec"><div class="wrap"><h2 class="h2">What {e(d["short"])} brings to every book</h2>'
                 f'<div class="knows" style="--accent:{d["accent"]}">'
                 + "".join(f'<div class="know"><h3>{e(h)}</h3><p class="muted">{e(t)}</p></div>' for h, t in d.get("knows", []))
                 + '</div></div></section>\n') if d.get("knows") else ""
        journal = (f'<section class="sec"><div class="wrap"><h2 class="h2">From {e(d["short"])}\'s journal</h2><div class="jgrid">{"".join(card(x) for x in mine)}</div></div></section>\n'
                   if mine else "")
        body = f'''<section class="author-hero wrap">
  <div class="author-panel author-photo {d["panel"]}"><img class="portrait" src="/img/authors/{k}.webp" width="800" height="1000" alt="{e(d.get("portrait_alt") or "Portrait of " + d["name"])}"><span class="badge"><img src="/img/botanical/{d["emblem"]}" alt="" aria-hidden="true"></span></div>
  <div class="author-intro"><p class="eyebrow">{e(d["season"])}</p><h1>{e(d["name"])}</h1><p class="article-dek">{e(d["tagline"])}</p><p class="muted">{e(d["bio"])}</p>{story}</div>
</section>
{knows}{journal}<section class="sec{" sec-top0" if mine else ""}"><div class="wrap author-books">{books if books else empty}
  <div class="planned"><p class="eyebrow">In the works</p><ul>{planned}</ul></div></div></section>
<section class="sec sec-top0"><div class="wrap"><h2 class="h2">The other authors</h2><div class="others">{others}</div></div></section>'''
        (ROOT / "authors" / f"{k}.html").write_text(page(d.get("seo_title") or f'{d["name"]} | Bloom Editorial', d.get("seo_desc") or d["tagline"],
                                                         f"/authors/{k}.html", body, author_jsonld(k, d)), encoding="utf-8")

    # authors index
    tiles = "".join(f'<a class="other other-big" href="/authors/{k}.html"><span class="author-panel author-photo {d["panel"]}"><img class="portrait" src="/img/authors/{k}.webp" width="800" height="1000" alt="{e(d.get("portrait_alt") or "Portrait of " + d["name"])}" loading="lazy"><span class="badge"><img src="/img/botanical/{d["emblem"]}" alt="" aria-hidden="true"></span></span><span><b>{e(d["name"])}</b>{e(d["tagline"])}</span></a>' for k, d in AUTHORS.items())
    n = NUMBERS[len(AUTHORS)]
    body = f'''<section class="page-head"><div class="wrap"><p class="eyebrow">Our authors</p><h1>{n} authors, <em>{n.lower()} seasons.</em></h1><p class="lede">Each author writes for one season of life, and only that one.</p></div></section>
<section class="sec sec-top0"><div class="wrap"><div class="others others-big">{tiles}</div></div></section>'''
    (ROOT / "authors.html").write_text(page("Our authors | Bloom Editorial", f"Meet the {n.lower()} authors of Bloom Editorial.", "/authors.html", body), encoding="utf-8")

    # home: shared nav + journal teaser
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    teaser = f'''<section class="sec" id="journal" aria-labelledby="journal-h">
  <div class="wrap">
    <div class="head-row rv"><div><h2 class="h2" id="journal-h">From the journal</h2><p class="sub">Short reads from our authors, for the days that ask more of you.</p></div>
    <a class="btn btn-ghost" href="/journal/">Read the journal <span aria-hidden="true">&rarr;</span></a></div>
    <div class="jgrid">{"".join(card(x) for x in mixed[:4])}</div>
  </div>
</section>'''
    home = re.sub(r"<!-- NAV:START -->.*?<!-- NAV:END -->", f"<!-- NAV:START -->\n{nav()}\n<!-- NAV:END -->", home, flags=re.S)
    home = re.sub(r"<!-- JOURNAL:START -->.*?<!-- JOURNAL:END -->", f"<!-- JOURNAL:START -->\n{teaser}\n<!-- JOURNAL:END -->", home, flags=re.S)
    (ROOT / "index.html").write_text(home, encoding="utf-8")
    build_peek()
    import build_readers
    build_readers.main()
    build_seo_files(arts, dates)
    # 404 (GitHub Pages serves /404.html for any missing path) and the short links of redirects.txt
    body404 = '''<section class="page-head"><div class="wrap"><p class="eyebrow">Page not found</p><h1>This page has <em>moved or gone.</em></h1>
<p class="lede">The link may be old. Everything we publish is one click away from here.</p>
<p><a class="btn" href="/">Go to the home page</a> &nbsp; <a class="textlink" href="/journal/">Read the journal &rarr;</a></p></div></section>'''
    html404 = page("Page not found | Bloom Editorial", "This page has moved or no longer exists.", "/404.html", body404)
    (ROOT / "404.html").write_text(html404.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1), encoding="utf-8")
    import build_redirects
    build_redirects.main()
    print(f"built {len(mixed)} articles, {len(AUTHORS)} author pages, journal index, home teaser")


if __name__ == "__main__":
    build()
