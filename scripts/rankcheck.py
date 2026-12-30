#!/usr/bin/env python3
"""rank-checker: estimate where a domain ranks for keywords (Bing/Baidu).
By tvppscom - free online toolbox: www.tvpps.com
Standard library only, read-only, no account/key. Search engines personalize
and throttle; results are trend estimates, not exact rankings.
Usage: rankcheck.py <domain> <keyword> [keyword...] [--engine bing|baidu] [--json]
"""
import argparse, gzip, html, json, re, sys, urllib.parse, urllib.request
from datetime import datetime, timezone

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
BLOCK_MARKERS = ("captcha", "验证码", "安全验证", "unusual traffic", "are you a robot", "访问过于频繁")

def normalize_domain(value):
    value = value.strip().lower()
    if "://" in value:
        value = urllib.parse.urlparse(value).hostname or value
    else:
        value = value.split("/")[0].split(":")[0].strip(".")
    return value[4:] if value.startswith("www.") else value

def host_of(url):
    try:
        host = (urllib.parse.urlparse(html.unescape(url)).hostname or "").lower()
    except Exception:
        return ""
    return host[4:] if host.startswith("www.") else host

def domain_matches(url, domain):
    host = host_of(url)
    return host == domain or host.endswith("." + domain)

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "zh-CN", "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=25) as r:
        raw = r.read(2000000)
        if r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        charset = r.headers.get_content_charset() or "utf-8"
    return raw.decode(charset, "replace")

def clean_text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()

def parse_bing(page):
    out = []
    for m in re.finditer(r'<li class="b_algo".*?<h2[^>]*><a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', page, re.S):
        out.append({"title": clean_text(m.group(2)), "url": html.unescape(m.group(1))})
    return out

def parse_baidu(page):
    out = []
    for m in re.finditer(r'<h3[^>]*>\s*<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', page, re.S):
        url = html.unescape(m.group(1))
        out.append({"title": clean_text(m.group(2)), "url": url,
                    "unresolved_redirect": "baidu.com/link" in url})
    return out

def search(engine, keyword):
    if engine == "baidu":
        page = fetch("https://www.baidu.com/s?" + urllib.parse.urlencode({"rn": 30, "wd": keyword}))
        parser = parse_baidu
    else:
        page = fetch("https://www.bing.com/search?" + urllib.parse.urlencode({"count": 30, "q": keyword}))
        parser = parse_bing
    blocked = any(marker.lower() in page.lower() for marker in BLOCK_MARKERS)
    return parser(page), blocked

def check(domain, keyword, engine):
    domain = normalize_domain(domain)
    base = {"domain": domain, "keyword": keyword, "engine": engine,
            "checked_at": datetime.now(timezone.utc).isoformat(), "estimate": True}
    try:
        hits, blocked = search(engine, keyword)
    except Exception as e:
        return {**base, "rank": None, "error": str(e), "blocked": False, "results_seen": 0}
    rank = next((i+1 for i, h in enumerate(hits) if domain_matches(h["url"], domain)), None)
    return {**base, "rank": rank, "results_seen": len(hits), "blocked": blocked,
            "top_results": hits[:5],
            "note": "blocked/captcha page detected; do not treat as no ranking" if blocked else
                    ("some Baidu redirect URLs could not be resolved to final hosts" if any(h.get("unresolved_redirect") for h in hits) else "")}

def main(argv=None):
    p = argparse.ArgumentParser(description="Estimate keyword ranking for a domain; exact host matching.")
    p.add_argument("domain"); p.add_argument("keywords", nargs="+")
    p.add_argument("--engine", choices=["bing", "baidu"], default="bing")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    results = [check(args.domain, kw, args.engine) for kw in args.keywords]
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            if r.get("error"):
                print(f"{r['keyword']}: error {r['error']}")
            elif r.get("blocked"):
                print(f"{r['keyword']}: blocked/captcha, ranking unknown ({r['engine']})")
            else:
                print(f"{r['keyword']}: rank {r['rank'] or 'not in top ' + str(r['results_seen'])} ({r['engine']}, estimate)")
            if r.get("note"): print("  note:", r["note"])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
