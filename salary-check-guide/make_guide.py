#!/usr/bin/env python3
"""Salary Check List (free guide, short "Are you paid fair in Germany?"): 2 A4 pages, PDF + cover + og, then landing page + wiring on the site.
Files only: NO deploy, NO git. Run: python3 make_guide.py [--site]   (without --site it only builds PDF/PNGs here)
After --site run in the site folder: npm run library && npm run related && npm run sitemap && npm run rss
"""
import json, re, secrets, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "70k-in-germany" / "graphics-project" / "assets" / "fonts"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SITE_ROOT = Path("/Users/justinespadapro/Website thepriceofgermany")
SITE = SITE_ROOT / "site"
GUIDE = "salary-check-guide"
TITLE = "Salary Check List"
STATUS = "December 2026"

CSS = f"""
@font-face{{font-family:SG;src:url('file://{FONTS}/SpaceGrotesk-700.woff2')}}
@font-face{{font-family:IN;src:url('file://{FONTS}/Inter-500.woff2');font-weight:400}}
@font-face{{font-family:IN;src:url('file://{FONTS}/Inter-600.woff2');font-weight:700}}
@font-face{{font-family:PM;src:url('file://{FONTS}/IBMPlexMono-500.woff2');font-weight:400}}
@font-face{{font-family:PM;src:url('file://{FONTS}/IBMPlexMono-700.woff2');font-weight:700}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:210mm;background:#FFFDF6}}
body{{font-family:IN,Helvetica,Arial,sans-serif;color:#121210;-webkit-print-color-adjust:exact;print-color-adjust:exact;font-size:8pt;line-height:1.32}}
.page{{width:210mm;height:296.5mm;position:relative;overflow:hidden;page-break-after:always;break-after:page}}
.page:last-child{{page-break-after:auto;break-after:auto}}
.top{{display:flex;justify-content:space-between;padding:7mm 14mm 0;font:500 7pt PM,monospace;letter-spacing:.14em;text-transform:uppercase}}
.top span:last-child{{color:#D83A2E}}
.wrap{{padding:3mm 14mm 0}}
.pill{{display:inline-block;background:#121210;color:#FFFDF6;font:700 7pt PM,monospace;letter-spacing:.14em;text-transform:uppercase;padding:1.5mm 3.4mm;border-radius:1.2mm}}
h1{{font:700 19pt/1.05 SG,sans-serif;letter-spacing:-.02em;margin:2.2mm 0 1.1mm}}
.rule{{width:15mm;height:1.1mm;background:#D83A2E;margin:0 0 2.2mm}}
.sub{{font-size:7.8pt;color:#67665F;max-width:178mm;margin-bottom:2mm}}
h2{{font:700 9pt SG,sans-serif;margin:3mm 0 1mm;letter-spacing:-.01em}}
h2 b{{color:#D83A2E}}
table{{width:100%;border-collapse:collapse;table-layout:fixed}}
th{{text-align:left;font:700 6pt PM,monospace;letter-spacing:.09em;text-transform:uppercase;color:#67665F;padding:0 1.6mm 1mm;border-bottom:.45mm solid #121210}}
td{{padding:2.1mm 1.8mm;vertical-align:top;overflow-wrap:anywhere;border-bottom:.25mm solid #E6E1D4}}
td.l{{font-weight:700}}
td.l small{{display:block;font:500 5.4pt PM,monospace;color:#D83A2E;font-weight:400;margin-top:.4mm}}
td.l em{{display:inline-block;font:700 5.6pt PM,monospace;letter-spacing:.08em;text-transform:uppercase;font-style:normal;background:#F3EFE3;border-radius:.8mm;padding:.3mm 1.3mm;margin-top:.6mm;color:#121210}}
.in{{display:block;height:4.4mm;border:.3mm solid #121210;border-radius:.9mm;background:#fff}}
tr.sum td{{background:#F3EFE3;font-weight:700;border-bottom:.45mm solid #121210}}
tr.res td{{background:#FBE5E1;font-weight:700;border-bottom:.45mm solid #D83A2E;vertical-align:middle}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin-top:2.6mm}}
.box{{border:.3mm solid #E6E1D4;border-radius:2mm;padding:2mm 2.8mm;background:#fff}}
.box h3{{font:700 8.6pt SG,sans-serif;margin-bottom:1.3mm;color:#D83A2E}}
.box p,.box li{{font-size:7pt;line-height:1.34}}
.box p+p{{margin-top:1mm}}
.box ul{{padding-left:3.6mm}}
.steps{{list-style:none;counter-reset:s}}
.steps li{{counter-increment:s;display:flex;gap:3mm;padding:1.5mm 0;border-bottom:.25mm dashed #E6E1D4;font-size:7.6pt;line-height:1.36}}
.steps li:last-child{{border-bottom:0}}
.steps li::before{{content:counter(s);font:700 11pt SG,sans-serif;color:#D83A2E;width:5mm;flex:none;line-height:1.1}}
.steps b{{font-weight:700}}
.foot{{position:absolute;left:14mm;right:14mm;bottom:6.5mm;border-top:.25mm solid #E6E1D4;padding-top:1.8mm;font-size:6.3pt;color:#67665F;line-height:1.45}}
.foot b{{color:#121210}}
"""

def src(name, url, kind, best, data, watch):
    return f'<tr><td class="l">{name}<small>{url}</small><em>{kind}</em></td><td>{best}</td><td>{data}</td><td>{watch}</td></tr>'

rows = "\n".join([
    src("Entgeltatlas", "entgeltatlas.arbeitsagentur.de", "Official, free",
        "The anchor number: median gross monthly pay for your occupation, filterable by state, city size and age.",
        "Employer reports to social insurance, full-time employees only.",
        "A median for the whole job, not your level. Very high paying jobs show a ceiling instead of a number."),
    src("WSI Lohnspiegel", "lohnspiegel.de", "Survey, free",
        "Pay check for 500+ jobs with many filters. Run by the Hans-Böckler-Stiftung, a non-profit foundation.",
        "Pay entered by employees in a long questionnaire.",
        "Self-reported. Rare jobs have small samples, so look at how many entries stand behind the number."),
    src("StepStone Salary Planner", "stepstone.de/en-DE/salary-planner", "Job board, free",
        "The fastest range for your job title, city, experience and company size. Available in English.",
        "StepStone's own salary data from its users.",
        "Gives a range. Use the middle, not the top. Job titles at the same level can differ a lot."),
    src("Kununu", "kununu.com", "Crowd, free",
        "Pay at one named employer, with reviews of the culture next to it.",
        "Anonymous entries from current and former employees.",
        "Few entries per company. One or two high numbers can pull the picture up."),
    src("Gehalt.de", "gehalt.de", "Questionnaire, free",
        "Second opinion with a detailed questionnaire about your role, team size and tasks.",
        "Answers from people who fill in the salary questionnaire.",
        "The result depends on how exactly you answer. Take the range, not one number."),
    src("Glassdoor", "glassdoor.de", "Crowd, free",
        "International companies and English speaking jobs, including bonus and stock.",
        "Anonymous entries from employees.",
        "Thin for small German firms. Check the date of the entries, old ones are out of date."),
    src("Levels.fyi", "levels.fyi", "Crowd, free",
        "Tech jobs: total pay including bonus and shares, by level and company, with Germany filters.",
        "Entries submitted by employees.",
        "Skews to big tech and funded startups. Do not compare it with a small local company."),
    src("Recruiter salary reports", "search: Gehaltsreport 2026 + your field", "Recruiters, free",
        "Pay ranges by industry and seniority. Several big recruiters and job boards publish a free PDF each year.",
        "Their own placements and surveys.",
        "Often reflects pay for people hired recently, which can be higher than for long-term staff."),
    src("Collective agreements", "search: Tarifvertrag + industry + state", "Contract, free",
        "If your employer is covered (IG Metall, ver.di and others), the pay table is public and exact.",
        "The signed agreements between unions and employers.",
        "Only applies if your employer is covered. Ask HR which pay grade (Entgeltgruppe) you are in."),
])

PAGE1 = f"""<div class="page">
<div class="top"><span>The Price of Germany</span><span>thepriceofgermany.com</span></div>
<div class="wrap" style="zoom:1.05">
<span class="pill">Free guide</span>
<h1>Salary Check List</h1><div class="rule"></div>
<p class="sub">Nine places to check whether you are paid fairly in Germany, what each one is good for and where it can mislead you. Use at least three, then follow the 5 steps on page 2 to turn them into one fair range for your job.</p>
<table>
<tr><th style="width:36mm">Source</th><th style="width:44mm">Best for</th><th style="width:32mm">Where the numbers come from</th><th>Watch out</th></tr>
{rows}
</table>
<div class="cols" style="grid-template-columns:1fr 1fr">
<div class="box"><h3>The rule of three</h3><p>Never trust one site. Use one official source (Entgeltatlas or a collective agreement), one survey (Lohnspiegel or StepStone) and one crowd source (Kununu, Glassdoor or Levels.fyi). If all three point to the same range, you can believe it.</p></div>
<div class="box"><h3>Compare like with like</h3><p>Match your job title level, city, years of experience and company size. Compare gross pay per year, including fixed bonuses, not the net amount and not just one number.</p></div>
</div>
</div>
<div class="foot"><b>General information, not tax, legal or financial advice.</b> Sources and tools change, so check each site for its current data. Status {STATUS}. thepriceofgermany.com</div>
</div>"""

BOX = '<span class="in"></span>'
PAGE2 = f"""<div class="page">
<div class="top"><span>The Price of Germany</span><span>thepriceofgermany.com</span></div>
<div class="wrap" style="zoom:1.22">
<span class="pill">Instructions</span>
<h1>Your fair range in 5 steps</h1><div class="rule"></div>
<ol class="steps">
<li><div><b>Describe your job exactly.</b> Write down your title and level, city, years of experience, industry and company size. Use the same description on every site. Fill in your own salary below: gross per year, including fixed bonuses.</div></li>
<li><div><b>Get the official anchor.</b> Search your occupation in the Entgeltatlas and choose your state. Multiply the monthly median by 12. This is the middle of the market for your job, not for your level.</div></li>
<li><div><b>Pull at least two market ranges.</b> Run StepStone and Lohnspiegel, then add Kununu, Glassdoor or Levels.fyi for your employer or your field. Write low, middle and high in the table below.</div></li>
<li><div><b>Throw out the odd ones.</b> Drop any result with few entries, with old dates, or from a different level, city size or company size. Keep the rest.</div></li>
<li><div><b>Compare and decide.</b> Average your middle numbers into one number. If your pay is within about 5% of it, you are paid fairly. If you are 10% or more below it, prepare a raise conversation. (My rule of thumb, not a legal rule.)</div></li>
</ol>

<h2><b>6</b> Your numbers (gross per year, EUR)</h2>
<table>
<tr><th style="width:56mm">Source</th><th>Low</th><th>Middle</th><th>High</th></tr>
<tr><td class="l">Entgeltatlas (median x 12)</td><td style="color:#67665F">only a median</td><td>{BOX}</td><td style="color:#67665F">only a median</td></tr>
<tr><td class="l">StepStone Salary Planner</td><td>{BOX}</td><td>{BOX}</td><td>{BOX}</td></tr>
<tr><td class="l">Lohnspiegel</td><td>{BOX}</td><td>{BOX}</td><td>{BOX}</td></tr>
<tr><td class="l">Kununu, Glassdoor or Levels.fyi</td><td>{BOX}</td><td>{BOX}</td><td>{BOX}</td></tr>
<tr class="sum"><td class="l">My fair range (average of the middles)</td><td colspan="3">{BOX}</td></tr>
<tr><td class="l">My gross salary today</td><td colspan="3">{BOX}</td></tr>
<tr class="res"><td class="l">Gap: my salary vs the middle, in %</td><td colspan="3">{BOX}</td></tr>
</table>

<div class="cols">
<div class="box"><h3>You can ask for the numbers</h3>
<p>Under the Entgelttransparenzgesetz you can ask your employer for the median pay of colleagues doing the same or equal work. Today it applies at workplaces with more than 200 employees, and the comparison group needs at least 6 people of the other gender, otherwise you get no figure.</p>
<p>The EU pay transparency rules were due in June 2026. Germany missed the deadline, and a new German law is not expected before 2027, so check the current rules before you rely on them.</p></div>
<div class="box"><h3>Before you ask for more</h3>
<ul><li>Bring two sources and your range, not just one screenshot.</li><li>Say gross per year, and ask for the answer in writing.</li><li>Check if a works council (Betriebsrat) or union covers you. They often know the pay table.</li><li>If you are below the range, ask what it would take to reach the middle, and by when.</li></ul></div>
</div>
</div>
<div class="foot"><b>General information, not tax, legal or financial advice.</b> The ranges on these sites are estimates from different data, so they will not match exactly. Rules about pay information are changing, so ask a lawyer (Fachanwalt für Arbeitsrecht) or your union about your own case. Status {STATUS}. thepriceofgermany.com</div>
</div>"""

html = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}: Are You Paid Fairly in Germany?</title><style>{CSS}</style></head><body>{PAGE1}{PAGE2}</body></html>'
assert not re.search("[–—]", html), "dash found"
(HERE / "guide.html").write_text(html, encoding="utf-8")
run = lambda cmd: subprocess.run(cmd, check=True, capture_output=True)
run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={HERE / 'salary-check-guide.pdf'}", f"file://{HERE / 'guide.html'}"])
run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--screenshot={HERE / 'guide-page.png'}", "--window-size=794,1123", "--force-device-scale-factor=2", f"file://{HERE / 'guide.html'}"])

(HERE / "cover.html").write_text(f"""<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:SG;src:url('file://{FONTS}/SpaceGrotesk-700.woff2')}}
html,body{{margin:0;width:1588px;height:2246px;overflow:hidden;background:#FFFDF6}}
img{{position:absolute;left:0;top:0;width:1588px;height:2246px}}
.blur{{position:absolute;left:0;right:0;top:1120px;bottom:0;backdrop-filter:blur(9px);background:linear-gradient(to bottom,rgba(255,253,246,0) 0,rgba(255,253,246,.78) 20%,rgba(255,253,246,.97) 55%);-webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 12%)}}
.pill{{position:absolute;left:50%;top:1230px;transform:translateX(-50%);background:#121210;color:#FFFDF6;font:700 58px SG,sans-serif;padding:34px 62px;border-radius:26px;white-space:nowrap}}
</style><img src="guide-page.png"><div class="blur"></div><div class="pill">Full guide after you subscribe</div>""", encoding="utf-8")
(HERE / "og.html").write_text(f"""<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:SG;src:url('file://{FONTS}/SpaceGrotesk-700.woff2')}}
@font-face{{font-family:IN;src:url('file://{FONTS}/Inter-500.woff2')}}
@font-face{{font-family:PM;src:url('file://{FONTS}/IBMPlexMono-500.woff2')}}
@font-face{{font-family:PMB;src:url('file://{FONTS}/IBMPlexMono-700.woff2')}}
html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#FFFDF6;position:relative}}
.t{{position:absolute;left:72px;top:68px;font:500 22px PM;letter-spacing:.14em;color:#121210}}
.u{{position:absolute;right:72px;top:68px;font:500 22px PM;letter-spacing:.14em;color:#D83A2E}}
.p{{position:absolute;left:72px;top:158px;background:#121210;color:#FFFDF6;font:700 22px PMB;letter-spacing:.14em;padding:10px 18px;border-radius:6px}}
h1{{position:absolute;left:72px;top:216px;margin:0;font:700 88px/1.04 SG;letter-spacing:-.02em;color:#121210;width:800px}}
.r{{position:absolute;left:72px;top:408px;width:88px;height:8px;background:#D83A2E}}
.s{{position:absolute;left:72px;top:440px;font:500 30px/1.45 IN;color:#67665F;width:720px}}
.f{{position:absolute;left:72px;top:548px;font:500 21px PM;color:#67665F}}
.e{{position:absolute;right:50px;top:150px;font:700 560px/1 SG;color:#FBE5E1}}
</style><div class="e">&euro;</div><div class="t">THE PRICE OF GERMANY</div><div class="u">THEPRICEOFGERMANY.COM</div><div class="p">FREE GUIDE</div>
<h1>Salary Check List</h1><div class="r"></div><div class="s">Nine ways to check if you are paid fairly in Germany, and how to use them.</div><div class="f">Free download &middot; no spam &middot; made for expats in Germany</div>""", encoding="utf-8")
run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--screenshot={HERE / 'guide-cover.png'}", "--window-size=1588,2246", f"file://{HERE / 'cover.html'}"])
run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--screenshot={HERE / 'guide-og.png'}", "--window-size=1200,630", f"file://{HERE / 'og.html'}"])
print("built PDF + cover + og in", HERE)
