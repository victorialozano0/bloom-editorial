"""Reader pages (email list, one per book) and the privacy policy.

    python tools/build_readers.py        (build_site.py calls it)

KDP rules (2026-11-23): the book itself never links to a sign-up form and never promises a gift. These pages
live on the website only and are reached from the author pages and the journal. The resource is always pages
that are already inside the book (checked against the live interior), never new content.
The form is Brevo's hosted form with double opt-in, kept in tools/forms/<slug>.html; until that file exists,
the page says sign-up is not open yet, is noindex, and is neither linked nor listed in the sitemap.
"""
import html
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_site as bs  # noqa: E402

ROOT = bs.ROOT
e = html.escape

# Legal identity for the privacy policy (GDPR Art. 13). Filled in from the site owner; empty = page not built.
CONTROLLER = "Libo and Bloom Editorial are trade names of Victoria Lozano"
CONTACT = "bloom@liboprint.com"
UPDATED = "November 23, 2026"

HEALTH_NOTE = "They are not medical advice. They support, but never replace, medical care."
NUM = {3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten", 11: "Eleven", 12: "Twelve", 20: "Twenty"}


# Page and email copy (emotional experience, brand principle in KDP docs/marcas/bloom-web.md, 2026-12-05).
# Strings are trusted HTML with {placeholders}; scripts/readers_templates.py reads the same file for Brevo.
import json  # noqa: E402
COPY = json.loads((ROOT / "tools" / "readers_copy.json").read_text(encoding="utf-8"))


def fill(s, **kw):
    return s.format(**kw)


def the(title, slug=""):
    """'the ' before a book title in running text ('pages from the Daily Prayer Journal'), except titles that don't take it."""
    return "" if title.startswith("The ") or slug in ("vagus-nerve", "so-are-we") else "the "


# Brevo's embed comes in its own look (Helvetica, grey box, "EMAIL" placeholder, Spanish locale and messages).
# The pasted file stays as Brevo gives it; these swaps bring it into the site's type and voice (A87), and the
# rest of the look is in assets/bloom.css (.readers-form .sib-*). Every swap must hit, or the build stops.
FORM_SWAPS = [
    ("font-family:Helvetica, sans-serif;", "font-family:inherit;"),
    ("font-family: Helvetica, sans-serif;", "font-family:inherit;"),
    ('placeholder="EMAIL"', 'placeholder="you@example.com"'),
    ('<input type="hidden" name="locale" value="es">', '<input type="hidden" name="locale" value="en">'),
    ("window.LOCALE = 'es';", "window.LOCALE = 'en';"),
    ("window.REQUIRED_CODE_ERROR_MESSAGE = 'Elige un código de país';", "window.REQUIRED_CODE_ERROR_MESSAGE = 'Please choose a country code';"),
    ('window.INVALID_DATE = "Introduce una fecha válida";', 'window.INVALID_DATE = "Please enter a valid date";'),
    ("window.REQUIRED_MULTISELECT_MESSAGE = 'Selecciona al menos una opción';", "window.REQUIRED_MULTISELECT_MESSAGE = 'Please choose at least one option';"),
    ("selectedList: '{quantity} lista seleccionada'", "selectedList: '{quantity} list selected'"),
    ("selectedLists: '{quantity} listas seleccionadas'", "selectedLists: '{quantity} lists selected'"),
    ("selectedOption: '{quantity} seleccionado'", "selectedOption: '{quantity} selected'"),
    ("selectedOptions: '{quantity} seleccionados'", "selectedOptions: '{quantity} selected'"),
]
BUTTON = {"SEND MY PAGES": "Send my pages", "SEND MY GIFT": "Send my gift", "SEND MY FREE COPY": "Send my free copy"}  # one of them per form


def form(slug):
    """Brevo form block for this page (only the Begin/End Brevo Form markup), or "" while sign-up is not open."""
    f = ROOT / "tools" / "forms" / f"{slug}.html"
    if not f.exists():
        return ""
    s = f.read_text(encoding="utf-8")
    for old, new in FORM_SWAPS:
        if old not in s:
            raise SystemExit(f"tools/forms/{slug}.html: Brevo markup changed, swap not found: {old[:60]}")
        s = s.replace(old, new)
    hits = [k for k in BUTTON if k in s]
    if not hits:  # the form was saved in Brevo with the button already in sentence case
        hits = [k for k, v in BUTTON.items() if v in s]
    if len(hits) != 1:
        raise SystemExit(f"tools/forms/{slug}.html: button text not found")
    return s.replace(hits[0], BUTTON[hits[0]])


# Each sheet is one or two pages of the live interior, copied unchanged into the PDF by
# "KDP - Amazon KDP/scripts/readers_printables.py" (same pages, same order). Wording taken from each page.
READERS = {
    "brain-fog": {
        "author": "claire-harmon", "kind": "workbook", "note": HEALTH_NOTE,
        "book": "The Perimenopause Brain Fog Workbook",
        "asin": "B0HSLXYB6S",
        "pages": 9,  # pages of the book in the printable (checked by readers_printables.py)
        "sheets": [  # interior final-2026-11-28c (p. 17, 29, 109, 110-112, 135, 137, 138)
            ("The Lapse Tally", "Fill in one circle each time a lapse happens; on Day 7, see which column filled up fastest."),
            ("Your Four-Week Fog Calendar", "Shade one circle each evening for a clear, foggy or heavy-fog day. Nothing resets."),
            ("When Did It Start?", "Mark the last twelve months for brain fog, cycle changes and hot flashes, before your appointment."),
            ("My One-Page Appointment Summary", "The draft in plain words, then the clean copy to bring to your doctor and read from."),
            ("My Red-Day Letter", "Three to five kind sentences, written on a clearer day, to read on a Red one."),
            ("My Green / Yellow / Red Plan Sheet", "Your plan for any kind of day, to put where you'll see it on a Red day."),
            ("Counting Days, Not Streaks", "Color one light a day and count your Green days at the end of the month."),
        ],
    },
    "perimenopause-anxiety": {
        "author": "claire-harmon", "kind": "workbook", "note": HEALTH_NOTE,
        "book": "Perimenopause Anxiety Workbook",
        "asin": "B0HQFBDRF9",
        "pages": 11,  # pages of the book in the printable (checked by readers_printables.py)
        "sheets": [  # interior final-2026-11-29c (p. 36-37, 41-42, 91, 143-144, 146-147, 184-185)
            ("Your 7-Day Anxiety Intensity Log", "Seven days of same-day notes: intensity, time of day, your profile and the trigger or context."),
            ("Two-Week Three-Point Tracker", "Rate sleep, mood and energy from 1 to 5 each day. The whole entry should take less than 90 seconds."),
            ("6-Week Practice Tracker", "Mark each day you use your chosen tool. Six weeks of daily practice gives a tool a fair trial."),
            ("The Evidence Courtroom", "Argue for one anxious belief, then against it, using only actual evidence, and end with a more balanced version."),
            ("The Perimenopause Thought Record", "Trigger, automatic thought, emotion, evidence for and against, and a more balanced version of the thought."),
            ("My Appointment Preparation Sheet", "Fill it in 24 to 48 hours before your visit: your three questions, the tests to ask about and your goal."),
        ],
    },
    "vagus-nerve": {
        "author": "maya-chen", "kind": "workbook", "note": HEALTH_NOTE,
        "book": "Vagus Nerve Exercises for Anxiety",
        "asin": "B0H19KD54V",
        "pages": 3,  # pages of the book in the printable (checked by readers_printables.py)
        "sheets": [  # interior final-2026-11-29 (p. 32, 141, 241); out because they don't work alone: the Check-In (p. 22),
            # the Three States (a box inside chapter text, p. 41) and the 90-second sequence (its steps start before p. 166)
            ("My Nervous System This Week", "A lined page for what you noticed in your body this week."),
            ("Your 28 Days at a Glance", "Each row is one week: add each morning's anxiety rating from 0 to 5, and your weekly HRV reading if you measure it."),
            ("The Minimum Viable Practice", "For the days when 10 minutes isn't available: three physiological sighs in the morning and two minutes of humming before sleep."),
        ],
    },
    "healing-bible-study": {
        "author": "hannah-grace", "kind": "Bible study", "note": "",
        "book": "Healing Bible Study for Women",
        "asin": "B0H17PD38W",
        "pages": 20,  # pages of the book in the printable (checked by readers_printables.py)
        "sheets": [  # interior final-2026-11-29b (p. 24-28, 60-63, 88-89, 153-159, 168-169): each exercise whole, with its lined pages;
            # the Four Chambers (p. 129-135) out: seven pages on its own
            ("Your Written Lament", "Write your own lament in four movements: Remember, Acknowledge, Hope, Choose."),
            ("The Lie Audit", "Name the lie that took root and the Scripture that answers it, then write the declaration you will speak this week."),
            ("The Seven-Day Healing Covenant Prayer", "Seven days, seven passages, a prayer prompt for each day. Set aside 15 to 20 minutes a day."),
            ("Mapping Your Section of the Wall", "Name the areas of your inner life where the wall feels most broken, what each gap costs you, and the one nearest your own house."),
            ("Your Assigned Section This Week", "One section and one specific action for the coming week: the day, the time and what it will look like."),
        ],
    },
    "prayer-journal": {
        "author": "hannah-grace", "kind": "journal", "note": "",
        "book": "Daily Prayer Journal for Women",
        "asin": "B0HSBT636V",
        "pages": 8,  # pages of the book in the printable (checked by readers_printables.py)
        "sheets": [  # interior final-2026-11-29 (p. 6, 9, 12, 13-14, 15, 64-65)
            ("Four Simple Ways to Pray", "Praise, lay down, ask, thank; pray the verse; pray the Lord's Prayer line by line; or just say the name."),
            ("People I'm Carrying in Prayer", "Names and needs to keep in front of you all year, with the date you started and a box for when God answers."),
            ("Read, Notice, Pray, Live It", "The first week's practice: an old, slow way of reading Scripture, step by step."),
            ("The Daily Pages", "Six days of the daily page: what I praise You for, what I'm laying down, what I'm asking, thank You for."),
            ("Where Was God This Week?", "The seventh-day look back: one word for the week, where you noticed God, prayers answered and still waiting."),
            ("Looking Back", "The pages that close each part: the week that meant the most, a prayer God answered, a prayer for the weeks ahead."),
        ],
    },
    "scripture-journal": {
        "author": "hannah-grace", "kind": "journal", "note": "",
        "book": "Scripture Journal for Women",
        "asin": "B0HSFNZ2NM",
        "pages": 8,  # pages of the book in the printable (checked by readers_printables.py)
        "sheets": [  # interior candidate-2026-11-27 (p. 8, 10, 11, 13-14, 15-16, 27); each reflection page with its passage
            ("My Scripture Writing Tracker", "Shade or check a square each time you finish a passage. The numbers match the passages in the book."),
            ("Write It Out", "Copy the passage slowly, word for word (the book's first passage, Exodus 34:6)."),
            ("Make It Personal", "In my own words, where I need this right now, going deeper, and a short prayer."),
            ("Hide It in My Heart", "Psalm 23:1-3 to copy, then write it again from memory. Peek if you need to."),
            ("Look Closer", "Psalm 90:2 to copy, then the word that stopped me, what it shows me about God, praying it back, and one way to live it."),
            ("Looking Back", "The passage you want to memorize, what changed in how you see God, and a prayer to close the part."),
        ],
    },
}


def readers_desc(r, name, n):
    """Meta description: the book, the author and as many sheet names as fit in 155 characters."""
    base = f'{n} free printable pages from {r["book"]} by {name}, sent to your email'
    best = base + "."
    names = [s.removesuffix("?") for s, _ in r["sheets"]]
    for k in range(1, len(names) + 1):
        t = f"{base}, including {' and '.join(names[:k]) if k < 3 else ', '.join(names[:k - 1]) + ' and ' + names[k - 1]}."
        if len(t) <= 155:
            best = t
    return best


def readers_page(slug, r):
    a = bs.AUTHORS[r["author"]]
    sheets = "".join(f'<li><b>{e(t)}</b><span>{e(d)}</span></li>' for t, d in r["sheets"])
    n = NUM.get(r["pages"], str(r["pages"]))
    c, bk = COPY["authors"][r["author"]], COPY["books"][slug]
    kw = dict(moment=bk["moment"], n=n, book=e(r["book"]), the=the(r["book"], slug), short=e(a["short"]), kind=e(r["kind"]),
              privacy="/privacy.html", amazon=f'https://www.amazon.com/dp/{r["asin"]}')
    form_html = form(slug)
    if form_html:
        form_block = f'''<div class="readers-form">{form_html}
  <p class="muted small">{fill(c["form_note"], **kw)}</p></div>'''
    else:
        form_block = '<div class="readers-form"><p class="muted">Sign-up opens soon.</p></div>'
    body = f'''<section class="page-head"><div class="wrap">
  <p class="eyebrow">{fill(c["readers_eyebrow"], **kw)}</p>
  <h1 style="text-wrap:balance">{bk.get("readers_h1", c["readers_h1"])}</h1>
  <p class="lede">{fill(c["readers_lede"], **kw)}</p>
</div></section>
<section class="sec sec-top0"><div class="wrap readers-grid">
  <div><h2 class="h2">{c["list_heading"]}</h2><ul class="readers-list">{sheets}</ul>
  <p class="muted small">{c["after_list"]} {e(r["note"])}</p></div>
  <div>{form_block}
  <p class="muted small">{fill(c["no_book"], **kw)}</p></div>
</div></section>'''
    out = ROOT / "readers" / slug
    out.mkdir(parents=True, exist_ok=True)
    html_ = bs.page(bs.title_tag(f'{r["book"]}: Free Printable Pages'), readers_desc(r, a["name"], n), f"/readers/{slug}/", body)
    if not form_html:
        html_ = html_.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1)
    (out / "index.html").write_text(html_, encoding="utf-8")


def thanks_page(slug, r):
    """Where Brevo sends readers after they click the confirmation link (double opt-in)."""
    a = bs.AUTHORS[r["author"]]
    files = sorted((ROOT / "readers" / slug / "files").glob("*.pdf"))
    link = f'/readers/{slug}/files/{files[-1].name}' if files else ""
    c = COPY["authors"][r["author"]]
    kw = dict(book=e(r["book"]), short=e(a["short"]), the=the(r["book"], slug))
    body = f'''<section class="page-head"><div class="wrap">
  <p class="eyebrow">{c["thanks_eyebrow"]}</p>
  <h1 style="text-wrap:balance">{c["thanks_h1"]}</h1>
  <p class="lede">{fill(c["thanks_lede"], **kw)}</p>
  {f'<p style="margin-top:28px"><a class="btn" href="{link}">{c["thanks_btn"]}</a></p>' if link else ''}
  <aside class="review-card" aria-labelledby="review-card-h">
    <p class="eyebrow">{c["review_eyebrow"]}</p>
    <h2 id="review-card-h">{c["review_h2"]}</h2>
    <p>{fill(c["review_p"], **kw)}</p>
    <p><a class="btn" href="https://www.amazon.com/review/create-review?asin={r["asin"]}" rel="noopener" target="_blank">{c["review_btn"]}<span class="sr"> (opens in a new tab)</span></a></p>
    <p class="review-card-note">{c["review_note"]}</p>
  </aside>
  <p class="muted small">{c["spam_note"]}</p>
  <p><a class="textlink" href="/authors/{r["author"]}.html">{fill(c["more_link"], **kw)} &rarr;</a></p>
</div></section>'''
    out = ROOT / "readers" / slug / "thanks"
    out.mkdir(parents=True, exist_ok=True)
    html_ = bs.page("Thank you | Bloom Editorial", "Your printable pages are on their way.", f"/readers/{slug}/thanks/", body)
    (out / "index.html").write_text(html_.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1), encoding="utf-8")


def privacy_page():
    body = f'''<section class="page-head"><div class="wrap"><p class="eyebrow">Privacy</p><h1>Privacy policy</h1><p class="lede">Last updated: {UPDATED}</p></div></section>
<section class="sec sec-top0"><div class="wrap prose">
<h2>Who we are</h2>
<p>This website belongs to Bloom Editorial, an imprint of Libo, an independent publisher of workbooks and guided journals. {e(CONTROLLER)}. She is responsible for your data and can be reached at <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>
<h2>What we collect and why</h2>
<p><b>Our email list.</b> If you ask for printable pages from one of our books, we collect your email address and, if you choose to give it, your first name. We use them to send you the pages you asked for, news about new books from the same author, and occasional invitations to read a new book before it is published. The legal basis is your consent (GDPR Art. 6(1)(a)), which you give by submitting the form and confirming by email (double opt-in).</p>
<p><b>Visits.</b> We count visits and clicks with Umami, which does not use cookies and does not collect personal data. Our host processes technical data such as your IP address to deliver the website and keep it secure (legitimate interest, GDPR Art. 6(1)(f)). Fonts and icons are served from this website, not from third parties.</p>
<p>We do not use advertising cookies or tracking pixels, and we never sell or rent your data.</p>
<h2>Who processes data for us</h2>
<ul><li>Brevo (Sendinblue SAS, France): stores the email list, sends our emails and serves the sign-up form.</li>
<li>GitHub, Inc. (USA): hosts this website.</li>
<li>Umami Software, Inc.: cookieless visit statistics.</li></ul>
<p>Transfers to the USA are covered by the EU-US Data Privacy Framework and/or Standard Contractual Clauses.</p>
<h2>How long we keep it</h2>
<p>Until you unsubscribe or ask us to delete it. Sign-ups that are never confirmed are deleted within 30 days.</p>
<h2>Your rights</h2>
<p>You can access, correct or delete your data, restrict or object to its use, ask for a copy, and withdraw your consent at any time. Every email has a one-click unsubscribe link. Write to <a href="mailto:{CONTACT}">{CONTACT}</a> to use these rights. If you are not satisfied, you can complain to your data protection authority.</p>
<h2>Children</h2>
<p>Our email list is for adults. We do not knowingly collect data from anyone under 16.</p>
<h2>Reviews</h2>
<p>We never ask for a review in exchange for anything, and receiving our emails never depends on leaving one.</p>
<h2>Changes</h2>
<p>If this policy changes, we will update the date above and, for important changes, tell subscribers by email.</p>
</div></section>'''
    (ROOT / "privacy.html").write_text(bs.page("Privacy policy | Bloom Editorial", "How Bloom Editorial handles your data.", "/privacy.html", body), encoding="utf-8")



# ── Gifts for EverySeasonPages (Etsy) customers ───────────────────────────────────────────────────
# Etsy rules (2026-11-26): no buyer is added to a list from an order. The digital product only invites them here;
# this page only gives a free gift and the newsletter (double opt-in). Nothing is sold off Etsy.
ESP_SHOP = "https://everyseasonpages.etsy.com"  # enlace personal de Comparte y ahorra (cuenta para el reembolso)
BONUS = {
    "hard-seasons": {
        "author": "hannah-grace",
        "product": "Scripture for Hard Seasons",
        "title": "Season Tabs & Verse Cards",
        "items": [
            ("Season tabs", "Printable tabs for grief, anxiety, weariness, waiting and betrayal: cut, fold over the page edge and tape."),
            ("12 verse cards", "Twelve KJV verses from the kit, each with a line of context, to cut out and keep close."),
            ("A note from us", "How to print them and where to keep them."),
        ],
    },
}


def bonus_page(slug, r):
    a = bs.AUTHORS[r["author"]]
    items = "".join(f'<li><b>{e(t)}</b><span>{e(d)}</span></li>' for t, d in r["items"])
    c = COPY["bonus"][slug]
    form_html = form(slug)
    form_block = (f'''<div class="readers-form">{form_html}
  <p class="muted small">{fill(c["doi_note"], privacy="/privacy.html")}</p></div>'''
                  if form_html else '<div class="readers-form"><p class="muted">Sign-up opens soon.</p></div>')
    body = f'''<section class="page-head"><div class="wrap">
  <p class="eyebrow">{c["eyebrow"]}</p>
  <h1 style="text-wrap:balance">{c["h1"]}</h1>
  <p class="lede">{c["lede"]}</p>
</div></section>
<section class="sec sec-top0"><div class="wrap readers-grid">
  <div><h2 class="h2">{c["list_heading"]}</h2><ul class="readers-list">{items}</ul>
  <p class="muted small">Scripture from the King James Version (public domain). For your personal use.</p></div>
  <div>{form_block}</div>
</div></section>'''
    out = ROOT / "readers" / slug
    out.mkdir(parents=True, exist_ok=True)
    html_ = bs.page(f'{r["title"]}: a free gift | Bloom Editorial', f'A free printable gift for customers of {r["product"]}.', f"/readers/{slug}/", body)
    (out / "index.html").write_text(html_.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1), encoding="utf-8")


def bonus_thanks(slug, r):
    a = bs.AUTHORS[r["author"]]
    files = sorted((ROOT / "readers" / slug / "files").glob("*.pdf"))
    link = f'/readers/{slug}/files/{files[-1].name}' if files else ""
    body = f'''<section class="page-head"><div class="wrap">
  <p class="eyebrow">{COPY["authors"][r["author"]]["thanks_eyebrow"]}</p>
  <h1 style="text-wrap:balance">{COPY["bonus"][slug]["thanks_h1"]}</h1>
  <p class="lede">{COPY["bonus"][slug]["thanks_lede"]}</p>
  {f'<p style="margin-top:28px"><a class="btn" href="{link}">{COPY["bonus"][slug]["thanks_btn"]}</a></p>' if link else ''}
  <p class="muted small">Can't find the email? Check your spam or promotions folder. It comes from Bloom Editorial, bloom@liboprint.com.</p>
  <p><a class="textlink" href="/authors/{r["author"]}.html">More from {e(a["short"])} &rarr;</a> &nbsp; <a class="textlink" href="{ESP_SHOP}">EverySeasonPages on Etsy &rarr;</a></p>
</div></section>'''
    out = ROOT / "readers" / slug / "thanks"
    out.mkdir(parents=True, exist_ok=True)
    html_ = bs.page("Thank you | Bloom Editorial", "Your gift is ready.", f"/readers/{slug}/thanks/", body)
    (out / "index.html").write_text(html_.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1), encoding="utf-8")


# ── Free reader copy from Pinterest (R-26, A338; strategy: "KDP - Amazon KDP/docs/estrategia/arc-lectoras-pinterest.md") ──
# One page per journal at /free-copy/<slug>/ (noindex, out of the sitemap) and its thanks page after double opt-in.
# The PDF is built by "KDP - Amazon KDP/scripts/free_copy.py" into free-copy/<slug>/files/. "open": False closes the round
# (cap of copies reached): the form and the download link go away and the page says so.
# The offer wording is fixed and identical in the PDF, this page and the e-mails.
FREE_COPY_OFFER = ("A review is welcome but never required, and it should be honest. "
                   "If you post one, please mention you received a free copy.")
FREE_COPY_TEXT = json.loads((ROOT / "tools" / "free_copy.json").read_text(encoding="utf-8"))
FREE_COPY = {
    "prayer-journal": {"author": "hannah-grace", "book": "Daily Prayer Journal for Women", "asin": "B0HSBT636V",
                       "pages": 234, "cap": 50, "open": True},
    "scripture-journal": {"author": "hannah-grace", "book": "Scripture Journal for Women", "asin": "B0HSFNZ2NM",
                          "pages": 238, "cap": 50, "open": True},
    "so-are-we": {"author": "nora-hollins", "book": "So Are We", "asin": "B0HWFHB2GV",
                  "pages": 160, "cap": 50, "open": True},  # AP-139 (2026-12-22): for couples, own lines in free_copy.json "books"
}


def free_copy_text(slug):
    """Shared page copy, with the book's own lines on top (So Are We speaks to couples, not to women)."""
    return {**FREE_COPY_TEXT, **FREE_COPY_TEXT.get("books", {}).get(slug, {})}


def free_copy_file(slug):
    files = sorted((ROOT / "free-copy" / slug / "files").glob(f"{slug}-free-copy-*.pdf"))
    if len(files) > 1:
        raise SystemExit(f"free-copy/{slug}/files: more than one PDF ({', '.join(f.name for f in files)})")
    return files[0] if files else None


def free_copy_photo(slug, r):
    """Hands-and-book photo of the current cover (2026-12-22, user's request): required for every free-copy page.
    Files: img/free-copy/<slug>-ugc-480.webp and -960.webp, made from an approved art-bank image (R-45).
    Illustrative only: no face, no testimonial, never presented as a reader's photo."""
    base = ROOT / "img" / "free-copy"
    missing = [n for n in (f"{slug}-ugc-480.webp", f"{slug}-ugc-960.webp") if not (base / n).exists()]
    if missing:
        raise SystemExit(f"free-copy/{slug}: missing hands-and-book photo {', '.join(missing)} in img/free-copy/")
    return (f'<figure class="free-copy-photo"><img src="/img/free-copy/{slug}-ugc-960.webp" '
            f'srcset="/img/free-copy/{slug}-ugc-480.webp 480w, /img/free-copy/{slug}-ugc-960.webp 960w" '
            f'sizes="(max-width: 860px) 90vw, 420px" alt="Hands holding a printed copy of {e(r["book"])}" '
            f'width="960" height="1440" loading="eager"></figure>')


def free_copy_page(slug, r):
    a = bs.AUTHORS[r["author"]]
    c = free_copy_text(slug)
    kw = dict(book=e(r["book"]), the=the(r["book"], slug), the_cap=the(r["book"], slug).capitalize(), short=e(a["short"]), author=e(a["name"]), pages=r["pages"], privacy="/privacy.html",
              amazon=f'https://www.amazon.com/dp/{r["asin"]}')
    items = "".join(f'<li><b>{fill(t, **kw)}</b><span>{fill(d, **kw)}</span></li>' for t, d in c["items"])
    form_html = form(f"free-copy/{slug}") if r["open"] else ""
    if not r["open"]:
        form_block = f'<div class="readers-form"><p>{fill(c["closed"], **kw)}</p><p><a class="btn" href="{kw["amazon"]}">{c["closed_btn"]}</a></p></div>'
    elif form_html:
        form_block = f'''<div class="readers-form">{form_html}
  <p class="muted small">{fill(c["doi_note"], **kw)}</p></div>'''
    else:
        form_block = '<div class="readers-form"><p class="muted">Sign-up opens soon.</p></div>'
    body = f'''<section class="page-head free-copy-head"><div class="wrap">
  <p class="eyebrow">{fill(c["eyebrow"], **kw)}</p>
  <h1 style="text-wrap:balance">{fill(c["h1"], **kw)}</h1>
  <p class="lede">{fill(c["lede"], **kw)}</p>
</div></section>
<section class="sec sec-top0"><div class="wrap readers-grid">
  <div><h2 class="h2">{c["list_heading"]}</h2><ul class="readers-list">{items}</ul>
  <p class="free-copy-offer"><b>{c["offer_heading"]}</b> {e(FREE_COPY_OFFER)}</p>
  {free_copy_photo(slug, r)}</div>
  <div>{form_block}</div>
</div></section>'''
    out = ROOT / "free-copy" / slug
    out.mkdir(parents=True, exist_ok=True)
    html_ = bs.page(f'{r["book"]}: a free copy | Bloom Editorial', fill(c["meta"], **kw), f"/free-copy/{slug}/", body)
    (out / "index.html").write_text(html_.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1), encoding="utf-8")


def free_copy_thanks(slug, r):
    a = bs.AUTHORS[r["author"]]
    c = free_copy_text(slug)
    kw = dict(book=e(r["book"]), the=the(r["book"], slug), the_cap=the(r["book"], slug).capitalize(), short=e(a["short"]))
    f = free_copy_file(slug) if r["open"] else None
    btn = f'<p style="margin-top:28px"><a class="btn" href="/free-copy/{slug}/files/{f.name}">{c["thanks_btn"]}</a></p>' if f else ""
    body = f'''<section class="page-head"><div class="wrap">
  <p class="eyebrow">{fill(c["eyebrow"], **kw)}</p>
  <h1 style="text-wrap:balance">{c["thanks_h1"] if f else c["thanks_closed_h1"]}</h1>
  <p class="lede">{fill(c["thanks_lede"] if f else c["closed"], **kw)}</p>
  {btn}
  <aside class="review-card" aria-labelledby="review-card-h">
    <p class="eyebrow">{c["review_eyebrow"]}</p>
    <h2 id="review-card-h">{c["review_h2"]}</h2>
    <p>{e(FREE_COPY_OFFER)}</p>
    <p><a class="btn" href="https://www.amazon.com/review/create-review?asin={r["asin"]}" rel="noopener" target="_blank">{c["review_btn"]}<span class="sr"> (opens in a new tab)</span></a></p>
    <p class="review-card-note">{c["review_note"]}</p>
  </aside>
  <p class="muted small">Can't find the email? Check your spam or promotions folder. It comes from {e(a["name"])} from Bloom (bloom@liboprint.com).</p>
  <p><a class="textlink" href="/authors/{r["author"]}.html">More from {e(a["short"])} &rarr;</a></p>
</div></section>'''
    out = ROOT / "free-copy" / slug / "thanks"
    out.mkdir(parents=True, exist_ok=True)
    html_ = bs.page("Thank you | Bloom Editorial", "Your free copy is ready.", f"/free-copy/{slug}/thanks/", body)
    (out / "index.html").write_text(html_.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1), encoding="utf-8")


def main():
    for slug, r in READERS.items():
        readers_page(slug, r)
        thanks_page(slug, r)
    for slug, r in BONUS.items():
        bonus_page(slug, r)
        bonus_thanks(slug, r)
    for slug, r in FREE_COPY.items():
        free_copy_page(slug, r)
        free_copy_thanks(slug, r)
    if CONTROLLER:
        privacy_page()
    print(f"reader pages: {', '.join(READERS)}; privacy: {'built' if CONTROLLER else 'waiting for the controller name'}")


if __name__ == "__main__":
    main()
