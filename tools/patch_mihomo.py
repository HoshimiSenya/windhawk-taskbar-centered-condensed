import re

p = "/vol1/@appdata/mihomo/config.yaml"
s = open(p, encoding="utf-8").read()

DEAD_NAMES = [
    "邮箱客服juzimao2333@gmail.com",
    "最新官网 ok.riolu.work",
    "支持AI:新加坡/马来/美国/台湾",
]

# 1) 删除 server 指向 moe233.org 的节点行
lines = s.split("\n")
out, removed = [], 0
for ln in lines:
    if "server: moe233.org" in ln and ln.strip().startswith("- {"):
        removed += 1
        continue
    out.append(ln)
s = "\n".join(out)

# 2) 从所有组引用里移除失效节点名（占位符法，避免引号嵌套）
for i, nm in enumerate(DEAD_NAMES):
    ph = "__DEAD%d__" % i
    s = s.replace(nm, ph)
    # 清理 ph, / , ph / 'ph',
    for pat in [ph + ", ", ph + ","]:
        s = s.replace(pat, "")
    for pat in [", '" + ph + "'", ", " + ph, "'" + ph + "', ", ph + "', "]:
        s = s.replace(pat, "")

# 3) Proxies / Final 组首选改为香港01
s = s.replace(
    "- { name: Proxies, type: select, proxies: [",
    "- { name: Proxies, type: select, proxies: ['\U0001F1ED\U0001F1F0 香港01', ",
    1,
)
s = s.replace(
    "- { name: \u2708\uFE0FFinal, type: select, proxies: [",
    "- { name: \u2708\uFE0FFinal, type: select, proxies: ['\U0001F1ED\U0001F1F0 香港01', ",
    1,
)

# 4) 去掉可能产生的空项
s = s.replace("proxies: [, ", "proxies: [")
s = s.replace(", , ", ", ")

open(p, "w", encoding="utf-8").write(s)
print("removed dead proxies:", removed)
print("remaining moe233 refs:", s.count("moe233.org"))
print("remaining DEAD placeholders:", sum(s.count("__DEAD") for _ in [0]))
