# -*- coding: utf-8 -*-
p = "/vol1/@appdata/mihomo/config.yaml"
s = open(p, encoding="utf-8").read()
import re

if "♻️Auto" in s:
    print("Auto group already exists, skip")
    raise SystemExit

lines = s.split("\n")

# 1) 找到 Proxies 组行，提取全部节点名
pg_idx = None
for i, ln in enumerate(lines):
    if ln.strip().startswith("- { name: Proxies, type: select"):
        pg_idx = i
        break
if pg_idx is None:
    raise SystemExit("Proxies group not found")

m = re.search(r"proxies: \[(.*)\]\s*\}?\s*$", lines[pg_idx])
node_names = [x.strip().strip("'\"") for x in m.group(1).split(",") if x.strip()]
node_names = [n for n in node_names if n and n not in ("DIRECT", "REJECT")]
print("nodes in Proxies group:", len(node_names))

# 2) 构造 url-test 自动组
auto_line = ("    - { name: \u267b\ufe0fAuto, type: url-test, "
             "url: 'http://www.gstatic.com/generate_204', interval: 300, "
             "tolerance: 80, lazy: true, proxies: [" +
             ", ".join("'" + n + "'" for n in node_names) + "] }")

# 3) 插到 Proxies 组之前
lines.insert(pg_idx, auto_line)

# 4) Proxies 和 Final 组的候选首位加入 Auto
s = "\n".join(lines)
s = s.replace("- { name: Proxies, type: select, proxies: [",
              "- { name: Proxies, type: select, proxies: ['\u267b\ufe0fAuto', ", 1)
s = s.replace("- { name: \u2708\ufe0fFinal, type: select, proxies: [",
              "- { name: \u2708\ufe0fFinal, type: select, proxies: ['\u267b\ufe0fAuto', ", 1)

open(p, "w", encoding="utf-8").write(s)
print("patched ok")
