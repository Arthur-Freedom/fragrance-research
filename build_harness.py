"""Assemble harness/harness.html: the dashboard page (page/index.html) inside a stand-in for the
dashboard runtime, with every dataset inlined. ?fail=<id> makes that dataset load as an error.

The stand-in records, in window.__faults, any write made outside a data-draw element other than
the attributes the one-writer rule allows, so the screenshots come with that check."""
import json
import re

DATASETS = {
    "fragrances": "fragrances.json",
    "score_bins": "score_bins.json",
    "low_examples": "low_examples.json",
    "random_sample": "random_sample.json",
    "ingredients": "ingredients.json",
    "clone_pairs": "clone_pairs.json",
    "copy_brands": "copy_brands.json",
}
HEAD = "harness/head.html"  # the stand-in page's <head>: design tokens and d3
OUT = "harness/harness.html"
D3_TAG = '<script src="vendor/d3.v7.min.js"></script>'

STAND_IN = r"""
window.__errors = []; window.__faults = [];
window.dash = (function () {
  const FAIL = new URLSearchParams(location.search).get('fail');
  const draws = {}, ons = [], calcs = {};
  function data(id) {
    if (id === FAIL) return { status: 'error', data: [], message: 'forced' };
    if (DATASETS[id]) return { status: 'ok', data: DATASETS[id], columns: Object.keys(DATASETS[id][0] || {}) };
    if (calcs[id]) {
      const ins = calcs[id].inputs.map((i) => data(i));
      const bad = ins.find((r) => r.status !== 'ok');
      if (bad) return { status: bad.status, data: null };
      return { status: 'ok', data: calcs[id].fn(...ins.map((r) => r.data)) };
    }
    return { status: 'missing', data: [] };
  }
  function run(n) {
    document.querySelectorAll('[data-draw="' + n + '"]').forEach((el) => {
      try { draws[n](el); } catch (e) { __errors.push(n + ': ' + e.message); }
    });
  }
  return {
    colors: ['#2f6fdb', '#d4542b', '#1a9a6c'],
    data, calc(id, s) { calcs[id] = s; },
    draw(n, fn) { if (fn === undefined) { run(n); return; } draws[n] = fn; },
    onData(fn) { ons.push(fn); },
    __run() { ons.forEach((f) => { try { f(); } catch (e) { __errors.push('onData: ' + e.message); } }); Object.keys(draws).forEach(run); }
  };
})();
"""

WATCH = r"""
(function () {
  const OK_ATTR = /^(class|style|hidden|open|disabled|checked|selected|value|tabindex|aria-.*)$/;
  const inDraw = (n) => { const e = n && (n.nodeType === 1 ? n : n.parentElement); return !!(e && e.closest('[data-draw]')); };
  new MutationObserver((recs) => recs.forEach((r) => {
    if (!r.target.isConnected || inDraw(r.target)) return; // a node a drawing made and removed is no write to the page
    if (r.type === 'attributes' && OK_ATTR.test(r.attributeName)) return;
    __faults.push(r.type + ' on ' + (r.target.id || r.target.getAttribute && r.target.getAttribute('class') || r.target.nodeName) + (r.attributeName ? ' [' + r.attributeName + ']' : ''));
  })).observe(document.getElementById('dash-root'), { subtree: true, childList: true, characterData: true, attributes: true });
})();
dash.__run();
window.addEventListener('resize', () => dash.__run());
"""


def inline_json(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def main():
    head = open(HEAD, encoding="utf-8").read().rstrip()
    if not head.endswith(D3_TAG):
        raise SystemExit(f"{HEAD} must end with the d3 script tag")
    data = {k: json.load(open(v, encoding="utf-8"))["rows"] for k, v in DATASETS.items()}
    page = open("page/index.html", encoding="utf-8").read()
    if re.search(r"<script[^>]*\bsrc=", page):
        raise SystemExit("page loads a script file; the harness can't serve it")
    html = (head + "<script>window.DATASETS=" + inline_json(data) + ";</script><script>" + STAND_IN
            + "</script></head>\n<body><div id=\"dash-root\">" + page + "</div><script>" + WATCH
            + "</script></body></html>")
    open(OUT, "w", encoding="utf-8").write(html)
    print("harness:", {k: len(v) for k, v in data.items()}, len(html), "bytes")


if __name__ == "__main__":
    main()
