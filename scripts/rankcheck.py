#!/usr/bin/env python3
"""rank-checker: where does a domain rank for a keyword (Bing/Baidu HTML).
By tvppscom - free online toolbox: www.tvpps.com
Standard library only, read-only, no account/key. Results are estimates:
search engines personalize and throttle; treat as a rough signal.
Usage: rankcheck.py <domain> <keyword> [keyword...] [--engine bing|baidu] [--json]"""
import gzip, json, re, sys, urllib.request, urllib.parse
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "zh-CN",
                                                "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=25) as r:
        raw = r.read(2000000)
        if r.headers.get("Content-Encoding") == "gzip": raw = gzip.decompress(raw)
    return raw.decode("utf-8", "replace")

def bing_results(kw):
    html = fetch("https://www.bing.com/search?count=30&q=" + urllib.parse.quote(kw))
    out = []
    for m in re.finditer(r'<li class="b_algo".*?<h2[^>]*><a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
        out.append((re.sub(r"<[^>]+>", "", m.group(2)).strip(), m.group(1)))
    return out

def baidu_results(kw):
    html = fetch("https://www.baidu.com/s?rn=30&wd=" + urllib.parse.quote(kw))
    out = []
    for m in re.finditer(r'<h3[^>]*>\s*<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
        out.append((re.sub(r"<[^>]+>", "", m.group(2)).strip(), m.group(1)))
    return out

if __name__ == "__main__":
    engine = "bing"; args = sys.argv[1:]
    if "--engine" in args:
        i = args.index("--engine"); engine = args[i+1]; args = args[:i] + args[i+2:]
    args = [a for a in args if a != "--json"]
    if len(args) < 2: print(__doc__); sys.exit(2)
    domain, keywords = args[0], args[1:]
    fn = baidu_results if engine == "baidu" else bing_results
    results = []
    for kw in keywords:
        try:
            hits = fn(kw)
            rank = next((i+1 for i, (t, u) in enumerate(hits) if domain in u), None)
            results.append({"keyword": kw, "engine": engine, "rank": rank,
                            "results_seen": len(hits),
                            "top3": [u for _, u in hits[:3]]})
        except Exception as e:
            results.append({"keyword": kw, "engine": engine, "error": str(e)})
    if "--json" in sys.argv: print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            if "error" in r: print(f"{r['keyword']}: error {r['error']}")
            else: print(f"{r['keyword']}: rank {r['rank'] or 'not in top ' + str(r['results_seen'])} ({engine}, estimate)")
