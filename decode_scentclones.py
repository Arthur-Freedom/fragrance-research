import re, json, sys
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
i = t.find("const _0xa = [")
j = t.find("];", i)
body = t[i + len("const _0xa = "): j + 1]
body = re.sub(r"\\x([0-9a-fA-F]{2})", lambda m: chr(int(m.group(1), 16)), body)
body = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), body)
items = []
for obj in re.findall(r"\{(.*?)\}", body, re.S):
    d = {}
    for k, v in re.findall(r"'(\w+)'\s*:\s*(?:'((?:[^'\\]|\\.)*)'|\"[^\"]*\"|[\d.]+)", obj):
        d[k] = v.replace("\\'", "'")
    for k, v in re.findall(r"'(\w+)'\s*:\s*([\d.]+)", obj):
        d[k] = v
    items.append(d)
json.dump(items, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(items), "items; keys:", sorted({k for d in items for k in d}))
for d in items[:5]: print(d)
