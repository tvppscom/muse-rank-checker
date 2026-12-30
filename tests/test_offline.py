#!/usr/bin/env python3
"""Offline self-check: no network, no account, no paid service."""
import importlib.util, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(name, rel):
    spec=importlib.util.spec_from_file_location(name, ROOT/rel)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
def skill_text(): return (ROOT/"SKILL.md").read_text(encoding="utf-8")
def check_frontmatter():
    text=skill_text(); assert text.startswith("---\n"), "missing frontmatter"
    assert f"name: {ROOT.name}" in text.split("---",2)[1], "name mismatch"
    assert "description:" in text.split("---",2)[1], "missing description"

def main():
    check_frontmatter(); m=load("rankcheck","scripts/rankcheck.py")
    assert m.domain_matches("https://blog.tvpps.com/a","tvpps.com")
    assert not m.domain_matches("https://eviltvpps.com/a","tvpps.com")
    hits=m.parse_bing('<li class="b_algo"><h2><a href="https://www.tvpps.com/">工具箱</a></h2></li>')
    assert hits[0]["url"]=="https://www.tvpps.com/"
    m.search=lambda engine,kw: ([],True)
    assert m.check("tvpps.com","工具箱","bing")["blocked"] is True
    print("rank-checker offline ok")
if __name__=="__main__": main()
