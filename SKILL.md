---
name: rank-checker
description: 抽查域名在 Bing/百度某关键词的排名，精确匹配域名并识别验证码拦截。结果是趋势估算，不是精确排名。
---

# rank-checker — 关键词排名抽查

由 tvppscom 发布（免费在线工具箱 www.tvpps.com）。Python 标准库、零依赖、只读，无账号无密钥。

```bash
python3 ~/workspace/custom-skills/rank-checker/scripts/rankcheck.py <域名> <关键词> [关键词...] [--engine bing|baidu] [--json]
```

- 只认本域名和其子域名，相似域名不会误报。
- 遇到验证码、限流或异常流量页，输出“排名未知”，不写成没排名，也不循环重试。
- 百度部分结果是跳转链接，无法确认最终域名时会注明；排名只作 2-4 周趋势参考。
