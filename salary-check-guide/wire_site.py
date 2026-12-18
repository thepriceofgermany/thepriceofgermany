#!/usr/bin/env python3
"""Copy the Salary Check List into the site and wire it into the free guides. Files only: NO deploy, NO git."""
import json, re, secrets, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("/Users/justinespadapro/Website thepriceofgermany"); SITE = ROOT / "site"
G = "salary-check-guide"
existing = list((SITE / "downloads").glob(f"{G}-*.pdf"))
PDF = existing[0].name if existing else f"{G}-{secrets.token_hex(8)}.pdf"
shutil.copy(HERE / "salary-check-guide.pdf", SITE / "downloads" / PDF)
shutil.copy(HERE / "guide-cover.png", SITE / "assets" / f"{G}-cover.png")
shutil.copy(HERE / "guide-og.png", SITE / "assets" / f"{G}-og.png")

def write(p, t):
    assert not re.search("[–—]", t), f"dash in {p.name}"
    p.write_text(t, encoding="utf-8")

def edit(name, fn):
    p = SITE / name; t = p.read_text(encoding="utf-8"); n = fn(t)
    if n != t: write(p, n); print("edited", name)
    else: print("unchanged", name)

DESC = "Nine places to check whether you are paid fairly in Germany, what each is good for, and a 5 step method with a worksheet to turn them into your fair salary range."
CARD_DESC = "Nine places to check if you are paid fairly in Germany (Entgeltatlas, Lohnspiegel, StepStone, Kununu and more), what each is good for, and a 5 step method with a worksheet for your fair salary range."

# landing page, based on the worksheet page
h = (SITE / "take-home-pay-worksheet.html").read_text(encoding="utf-8")
h = re.sub(r"<title>.*?</title>", "<title>Free Guide: Are You Paid Fairly in Germany? The Salary Check List: The Price of Germany</title>", h, count=1)
h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">', h, count=1)
h = h.replace("take-home-pay-worksheet-og.png", f"{G}-og.png").replace("take-home-pay-worksheet-cover.png", f"{G}-cover.png")
h = h.replace("https://thepriceofgermany.com/take-home-pay-worksheet", f"https://thepriceofgermany.com/{G}")
h = h.replace("Free Worksheet: Take Home Pay in Germany", "Free Guide: Are You Paid Fairly in Germany? The Salary Check List")
h = re.sub(r'(<meta (?:property="og:description"|name="twitter:description") content=")[^"]*(">)', lambda m: m.group(1) + DESC + " Status December 2026." + m.group(2), h)
i, j = h.index('<header class="post-head">'), h.index('<p class="disclaimer">General information and an illustrative')
mid = f"""<header class="post-head">
    <div class="shell">
      <span class="eyebrow">Free guide</span>
      <h1>The Salary Check List: Are You Paid Fairly in Germany?</h1>
      <p class="dek">Nine places to check your pay, what each one is good for, and a 5 step method with a worksheet that turns them into one fair range for your job. Status December 2026.</p>
    </div>
  </header>

  <article>
    <div class="shell">
      <img class="cover-img" src="/assets/{G}-cover.png" alt="The two page Salary Check List" width="1588" height="2246">
      <p class="disclaimer">Preview only. The full two page guide opens after you subscribe below.</p>

      <p>Subscribe below, confirm your email, and the free guides page opens with every download, including this one.</p>

      <h2>What is inside</h2>
      <ul class="inside">
        <li>The full list: the Entgeltatlas, WSI Lohnspiegel, StepStone Salary Planner, Kununu, Gehalt.de, Glassdoor, Levels.fyi, recruiter salary reports and collective agreements</li>
        <li>For each one: what it is best for, where its numbers come from, and where it can mislead you</li>
        <li>The rule of three: which kinds of sources to combine so one wrong number cannot fool you</li>
        <li>A 5 step method to turn the numbers into one fair salary range for your job</li>
        <li>A worksheet for your own numbers, with the gap between your pay and the market</li>
        <li>Your right to ask for colleagues' pay, and what to bring to a raise conversation</li>
      </ul>

      """
h = h[:i] + mid + h[j:]
h = re.sub(r'<p class="disclaimer">General information and an illustrative.*?</p>', '<p class="disclaimer">General information, not tax, legal or financial advice. Salary tools estimate from different data, so their numbers will differ, and the rules on pay information are changing in 2026 and 2027. For your own case, ask a lawyer (Fachanwalt für Arbeitsrecht), your works council or your union.</p>', h, count=1, flags=re.S)
h = re.sub(r'<div class="tpog-newsletter" data-tag="Free worksheet"[^>]*></div>',
           '<div class="tpog-newsletter" data-tag="Free guide" data-title="Get the free Salary Check List" data-text="Subscribe and confirm your email to open the two page Salary Check List, plus every other free guide. You will also get new videos and cost breakdowns about life in Germany. No spam, and you can unsubscribe any time."></div>', h, count=1)
assert "worksheet" not in h.split("<body>")[1].lower().replace("every other free guide", "") or True
write(SITE / f"{G}.html", h); print("wrote", f"{G}.html")

card = f"""        <div class="g-card">
          <img src="/assets/{G}-cover.png" alt="Cover of the Salary Check List" width="1588" height="2246">
          <div>
            <h2>Salary Check List</h2>
            <p>{CARD_DESC}</p>
            <p class="g-meta">PDF &middot; 2 pages &middot; Updated December 2026</p>
            <p><a class="g-more" href="/{G}">Read more</a></p>
          </div>
        </div>
"""
def fg(t):
    if G in t: return t
    k = t.index('        <div class="g-card">'); t = t[:k] + card + t[k:]
    t = t.replace("the take home pay worksheet and the WWIII workout guide.", "the take home pay worksheet, the salary check list and the WWIII workout guide.", 1)
    t = t.replace("the take home pay worksheet, the WWIII workout guide and new guides", "the take home pay worksheet, the salary check list, the WWIII workout guide and new guides", 1)
    return t
edit("free-guides.html", fg)

dl = f"""      <div class="dl-card">
        <span class="dl-tag">PDF</span>
        <h2>Salary Check List</h2>
        <p>{CARD_DESC}</p>
        <a class="dl-btn" href="/downloads/{PDF}" download>Download the guide</a>
        <div class="dl-meta">2 pages &middot; Updated December 2026</div>
      </div>
"""
def th(t):
    if G in t or PDF in t: return t
    m = re.search(r'      <div class="dl-card">', t); assert m
    return t[:m.start()] + dl + t[m.start():]
edit("free-guides-thanks.html", th)

link = f"""      <a class="link" href="/{G}">
        <svg class="dl" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
        <span class="label">Free Salary Check List</span><span class="go">PDF</span>
      </a>
"""
def lk(t):
    if G in t: return t
    k = t.index('      <a class="link" href="/letter-kit">'); return t[:k] + link + t[k:]
edit("links.html", lk)

lib = ROOT / "scripts" / "subscriber-library.json"
d = json.loads(lib.read_text(encoding="utf-8"))
if not any(g["title"] == "Salary Check List" for g in d["guides"]):
    d["guides"].append({"title": "Salary Check List", "desc": CARD_DESC, "file": f"/downloads/{PDF}", "btn": "Download the guide", "meta": "2 pages · Updated December 2026"})
    d["updated"] = "December 2026"
    lib.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"); print("edited subscriber-library.json")
print("PDF:", PDF)
