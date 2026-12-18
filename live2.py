"""Live-check candidate pages slowly (reuses retry.get backoff), saving to live2.json."""
import importlib.util, json, sys, time
spec = importlib.util.spec_from_file_location("retry", "retry.py")
sys.argv = [sys.argv[0], "", "", "scrape.py"] + sys.argv[1:]
retry = importlib.util.module_from_spec(spec); spec.loader.exec_module(retry)
paths = [l.strip() for l in open(sys.argv[4], encoding="utf-8") if l.strip()]
rows = []
for n, p in enumerate(paths, 1):
    row = retry.get(p); rows.append(row)
    json.dump(rows, open("live2.json", "w", encoding="utf-8"), indent=1)
    print(f"{n}/{len(paths)} {row.get('http')} {row.get('rating')} {row.get('votes')} {row.get('gender')} {p}", flush=True)
    time.sleep(6)
print("done:", sum(1 for r in rows if r.get("rating") is None), "without a rating", flush=True)
