"""Fetch a job posting as plain text, using the ATS's public API when there is one.

Usage: python3 fetch_posting.py <posting-url>
       python3 fetch_posting.py --find <company> [title words...]

--find is for when the user names a company and role but has no link (say, a
recruiter message). It tries <company> as a board name on Greenhouse, Lever and
Ashby, lowercased with spaces and punctuation removed ("Shop My" -> shopmy), and
lists open jobs whose title contains every title word, one per line with its
URL. Pass a URL from that list back in to fetch the posting. If no board turns
up, search the web for the posting instead.

Many job pages (Ashby, Greenhouse, Lever, iCIMS) load the description with
JavaScript, so a plain page fetch returns only a title. This script goes
straight to where the text lives:

  Ashby       jobs.ashbyhq.com/<org>/<id>, or ?ashby_jid=<id> on a careers page
              -> api.ashbyhq.com/posting-api/job-board/<org>
  Greenhouse  (job-)boards.greenhouse.io/<board>/jobs/<id>, or ?gh_jid=<id>
              -> boards-api.greenhouse.io/v1/boards/<board>/jobs/<id>
  Lever       jobs.lever.co/<company>/<id>
              -> api.lever.co/v0/postings/<company>/<id>?mode=json
  iCIMS       *.icims.com/jobs/<id>/...  -> same URL with ?in_iframe=1
  anything else: the page itself, with tags stripped

Prints "ATS: <vendor>" and "Source: <url fetched>", a blank line, then the text.
Standard library only, so it works before setup.sh has installed anything.
Exits 1 with a message when it can't get the text; then ask the user to paste it.
"""
import html
import json
import re
import sys
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (resume-editor posting fetcher)"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def strip_html(text):
    text = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", text)
    text = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h[1-6]|tr)>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    lines = [re.sub(r"[ \t\xa0]+", " ", l).strip() for l in text.splitlines()]
    return "\n".join(l for l in lines if l)


def ashby(org, job_id):
    src = f"https://api.ashbyhq.com/posting-api/job-board/{org}?includeCompensation=true"
    for j in json.loads(get(src)).get("jobs", []):
        if job_id in (j.get("id"), j.get("jobUrl", "").rstrip("/").split("/")[-1]) or job_id in j.get("jobUrl", ""):
            comp = (j.get("compensation") or {}).get("compensationTierSummary") or ""
            head = "\n".join(x for x in [j.get("title", ""), j.get("location", ""), comp] if x)
            return src, head + "\n\n" + (j.get("descriptionPlain") or strip_html(j.get("descriptionHtml", "")))
    raise LookupError(f"job {job_id} not found on Ashby board '{org}' (it may be closed)")


def greenhouse(board, job_id):
    src = f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs/{job_id}"
    j = json.loads(get(src))
    loc = (j.get("location") or {}).get("name", "")
    return src, f"{j.get('title', '')}\n{loc}\n\n{strip_html(html.unescape(j.get('content', '')))}"


def lever(company, job_id):
    src = f"https://api.lever.co/v0/postings/{company}/{job_id}?mode=json"
    j = json.loads(get(src))
    parts = [j.get("text", ""), (j.get("categories") or {}).get("location", ""), "", j.get("descriptionPlain", "")]
    for lst in j.get("lists", []):
        parts += ["", lst.get("text", ""), strip_html(lst.get("content", ""))]
    parts += ["", j.get("additionalPlain", "")]
    return src, "\n".join(parts)


def find_board(page, pattern):
    m = re.search(pattern, page)
    return m.group(1) if m else None


def fetch(url):
    u = urllib.parse.urlparse(url)
    host, parts = u.netloc.lower(), [p for p in u.path.split("/") if p]
    q = urllib.parse.parse_qs(u.query)

    if host == "jobs.ashbyhq.com" and len(parts) >= 2:
        return "Ashby", *ashby(parts[0], parts[1])
    if "ashby_jid" in q:
        jid = q["ashby_jid"][0]
        org = "ashby" if host.endswith("ashbyhq.com") else find_board(get(url), r"jobs\.ashbyhq\.com/([\w.-]+)")
        if org:
            return "Ashby", *ashby(org, jid)
    if host.endswith("greenhouse.io") and "jobs" in parts:
        i = parts.index("jobs")
        board = parts[i - 1] if i > 0 else (q.get("for") or [None])[0]
        if board and i + 1 < len(parts):
            return "Greenhouse", *greenhouse(board, parts[i + 1])
    if "gh_jid" in q:
        board = find_board(get(url), r"(?:boards|job-boards)\.greenhouse\.io/(?:embed/job_board\?for=)?([\w-]+)")
        if board:
            return "Greenhouse", *greenhouse(board, q["gh_jid"][0])
    if host == "jobs.lever.co" and len(parts) >= 2:
        return "Lever", *lever(parts[0], parts[1])
    if host.endswith(".icims.com"):
        src = urllib.parse.urlunparse(u._replace(query="in_iframe=1"))
        return "iCIMS", src, strip_html(get(src))

    vendor = next((v for k, v in [("myworkdayjobs.com", "Workday"), ("taleo.net", "Oracle Taleo"),
                                  ("smartrecruiters.com", "SmartRecruiters"), ("workable.com", "Workable"),
                                  ("bamboohr.com", "BambooHR"), ("jobvite.com", "Jobvite"),
                                  ("successfactors.com", "SAP SuccessFactors")] if host.endswith(k)), "unknown")
    return vendor, url, strip_html(get(url))


def list_jobs(company):
    """Yield (ats, title, location, url) for every open job on the company's boards."""
    slug = re.sub(r"[^a-z0-9-]", "", company.lower())
    boards = [
        ("Greenhouse", f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs",
         lambda d: [(j["title"], (j.get("location") or {}).get("name", ""), j["absolute_url"]) for j in d.get("jobs", [])]),
        ("Lever", f"https://api.lever.co/v0/postings/{slug}?mode=json",
         lambda d: [(j["text"], (j.get("categories") or {}).get("location", ""), j["hostedUrl"]) for j in d]),
        ("Ashby", f"https://api.ashbyhq.com/posting-api/job-board/{slug}",
         lambda d: [(j["title"], j.get("location", ""), j["jobUrl"]) for j in d.get("jobs", [])]),
    ]
    for ats, url, parse in boards:
        try:
            rows = parse(json.loads(get(url)))
        except Exception:  # no board under this name on this ATS
            continue
        for title, loc, link in rows:
            yield ats, title, loc, link


def find(company, words):
    words = [w.lower() for w in words]
    hits = [r for r in list_jobs(company) if all(w in r[1].lower() for w in words)]
    if not hits:
        sys.exit(f"no open jobs matching {' '.join(words) or '(any)'} on a Greenhouse, Lever or Ashby board "
                 f"named '{company}'.\nSearch the web for the posting, or ask the user for the link.")
    for ats, title, loc, link in hits:
        print(f"{ats} | {title} | {loc} | {link}")


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--find":
        return find(sys.argv[2], sys.argv[3:])
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        vendor, src, text = fetch(sys.argv[1])
    except Exception as e:  # network errors, closed postings, unexpected JSON
        sys.exit(f"could not fetch the posting: {e}\nAsk the user to paste the posting text.")
    if len(text.split()) < 80:
        sys.exit(f"ATS: {vendor}\nonly {len(text.split())} words came back (likely a JavaScript page or a closed posting).\n"
                 "Ask the user to paste the posting text.")
    print(f"ATS: {vendor}\nSource: {src}\n\n{text}")


if __name__ == "__main__":
    main()
