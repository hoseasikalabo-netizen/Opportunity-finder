#!/usr/bin/env python3
"""Daily finder: remote jobs open to Kenyans, US grants, cash-prize hackathons.
Standard library only. Writes site/index.html."""
import html, json, os, re, urllib.request
from datetime import datetime, timedelta, timezone

UA = {"User-Agent": "Mozilla/5.0 (personal job finder)"}
OPEN = re.compile(r"worldwide|anywhere|global|kenya|africa|\bemea\b", re.I)
EXCLUDES = re.compile(r"(excluding|except)\s+(kenya|africa)", re.I)
BEGINNER = re.compile(
    r"data entry|annotat|transcri|virtual assistant|customer (support|service)|"
    r"junior|intern\b|internship|entry.level|moderat|tutor|freelance writ", re.I)


def get(url, body=None):
    headers = dict(UA)
    if body is not None:
        body = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def eligibility(location):
    """'yes' if open to Kenya, 'unknown' if not stated, None if restricted."""
    loc = (location or "").strip()
    if not loc:
        return "unknown"
    if EXCLUDES.search(loc):
        return None
    # "South Africa" alone must not count as open to Kenya
    cleaned = re.sub("south africa", "", loc, flags=re.I)
    return "yes" if OPEN.search(cleaned) else None


def job(title, company, url, location, source):
    ok = eligibility(location)
    if not (ok and title and url):
        return None
    return {"title": title, "who": company or "", "url": url, "source": source,
            "note": "Open to you" if ok == "yes" else "Location not stated, check",
            "beginner": bool(BEGINNER.search(title))}


def remotive():
    d = get("https://remotive.com/api/remote-jobs")
    return [job(j.get("title"), j.get("company_name"), j.get("url"),
                j.get("candidate_required_location"), "Remotive") for j in d["jobs"]]


def remoteok():
    d = get("https://remoteok.com/api")
    return [job(j.get("position"), j.get("company"), j.get("url"),
                j.get("location"), "Remote OK") for j in d if j.get("position")]


def jobicy():
    d = get("https://jobicy.com/api/jobs?count=200")
    return [job(j.get("jobTitle"), j.get("companyName"), j.get("url"),
                j.get("jobGeo"), "Jobicy") for j in d["jobs"]]


def himalayas():
    out = []
    for page in range(1, 6):
        d = get("https://himalayas.app/jobs/api/search?worldwide=true"
                f"&sort=recent&page={page}")
        for j in d.get("jobs", []):
            names = [x.get("name", "") if isinstance(x, dict) else str(x)
                     for x in j.get("locationRestrictions") or []]
            out.append(job(j.get("title"), j.get("companyName"),
                           j.get("applicationLink"),
                           ", ".join(names) or "Worldwide", "Himalayas"))
    return out


def grants():
    d = get("https://api.grants.gov/v1/api/search2",
            {"rows": 100, "eligibilities": "21", "oppStatuses": "posted"})
    return [{"title": html.unescape(o.get("title", "")),
             "who": o.get("agencyName") or o.get("agencyCode", ""),
             "url": f"https://www.grants.gov/search-results-detail/{o['id']}",
             "source": "Grants.gov",
             "note": "Closes " + (o.get("closeDate") or "not stated")
                     + ". Check if non-US applicants are allowed",
             "beginner": False} for o in d["data"]["oppHits"]]


def hackathons():
    # Unofficial Devpost feed; may change without notice
    d = get("https://devpost.com/api/hackathons?status[]=open")
    out = []
    for h in d["hackathons"]:
        prize = html.unescape(re.sub(r"<[^>]+>", "", h.get("prize_amount") or ""))
        out.append({"title": h.get("title", ""), "who": "Prize: " + prize,
                    "url": h.get("url", ""), "source": "Devpost",
                    "note": (h.get("submission_period_dates") or "")
                            + ". Check country rules", "beginner": False})
    return out


SOURCES = {"Jobs": [remotive, remoteok, jobicy, himalayas],
           "US grants": [grants],
           "Hackathons": [hackathons]}


def collect():
    results, errors = {}, []
    for section, funcs in SOURCES.items():
        items, seen = [], set()
        for f in funcs:
            try:
                for it in f():
                    if not it:
                        continue
                    key = (it["title"].lower().strip(), it["who"].lower().strip())
                    if key not in seen and it["url"].startswith("http"):
                        seen.add(key)
                        items.append(it)
            except Exception as e:  # one broken source must not stop the rest
                errors.append(f"{f.__name__}: {e}")
        items.sort(key=lambda i: not i["beginner"])
        results[section] = items
    return results, errors


def render(results, errors):
    e = lambda s: html.escape(str(s), quote=True)
    now = datetime.now(timezone(timedelta(hours=3))).strftime("%d %b %Y, %H:%M EAT")
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Opportunity Finder</title><style>
body{font:16px system-ui;max-width:760px;margin:auto;padding:16px;background:#0f1420;color:#e8ecf5}
input,button{font:inherit;padding:8px;border-radius:8px;border:1px solid #345}
input{width:100%;box-sizing:border-box;margin:8px 0}
article{background:#1a2133;border-radius:10px;padding:12px;margin:8px 0}
a{color:#7cc4ff}small{color:#9aa6bf;display:block}.b{color:#7be0a0}
</style><h1>Opportunity Finder</h1>""",
             f"<small>Updated {now}. Never pay a fee to apply or to receive money.</small>",
             '<input id="q" placeholder="Search: python, data entry, writing...">',
             '<button id="bg">Beginner friendly only</button>']
    for section, items in results.items():
        parts.append(f"<section><h2>{e(section)} ({len(items)})</h2>")
        for i in items:
            tag = '<small class="b">Beginner friendly</small>' if i["beginner"] else ""
            parts.append(
                f'<article data-b="{int(i["beginner"])}">'
                f'<a href="{e(i["url"])}" target="_blank" rel="noopener">{e(i["title"])}</a>'
                f'<small>{e(i["who"])} | {e(i["source"])} | {e(i["note"])}</small>{tag}</article>')
        parts.append("</section>")
    if errors:
        parts.append("<h3>Sources that failed today</h3>"
                     + "".join(f"<small>{e(x)}</small>" for x in errors))
    parts.append("""<p><small>Jobs from <a href="https://remotive.com">Remotive</a>,
<a href="https://remoteok.com">Remote OK</a>, <a href="https://jobicy.com">Jobicy</a> and
<a href="https://himalayas.app">Himalayas</a>. This product uses the Grants.gov API but is not
endorsed or certified by the U.S. Department of Health and Human Services.</small></p>
<script>
var only=false,q=document.getElementById('q'),b=document.getElementById('bg');
function f(){var s=q.value.toLowerCase();document.querySelectorAll('article').forEach(function(a){
a.hidden=(a.textContent.toLowerCase().indexOf(s)<0)||(only&&a.dataset.b!=='1')})}
q.oninput=f;b.onclick=function(){only=!only;b.textContent=only?'Show all':'Beginner friendly only';f()};
</script></html>""")
    return "\n".join(parts)


def main():
    results, errors = collect()
    for x in errors:
        print("WARNING", x)
    if not any(results.values()):
        raise SystemExit("All sources failed; keeping the previous page.")
    os.makedirs("site", exist_ok=True)
    with open("site/index.html", "w", encoding="utf-8") as fh:
        fh.write(render(results, errors))
    print({k: len(v) for k, v in results.items()})


if __name__ == "__main__":
    main()
