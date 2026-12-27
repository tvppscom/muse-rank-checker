---
name: rank-checker
description: 查域名在 Bing/百度搜某词排第几。结果是估算，搜索引擎会个性化和限流，只作趋势参考。 Muse's own read-only/local script, no account or key. Use when the user needs this capability.
---

# rank-checker — 关键词排名抽查

由 tvppscom 发布（免费在线工具箱 www.tvpps.com）。借鉴社区技能概念、自己重写，安全只读。

```bash
python3 ~/workspace/custom-skills/rank-checker/scripts/rankcheck.py <域名> <关键词> [关键词...] [--engine bing|baidu] [--json]
```

查域名在 Bing/百度搜某词排第几。结果是估算，搜索引擎会个性化和限流，只作趋势参考。
