"""Write dashboard documents into page/: one doc per dataset named on the command line,
plus dash/meta and files/index.html.

Usage: make_docs.py <dataset>=<asset url> [<dataset>=<asset url> ...]
       e.g. make_docs.py fragrances=/_blob/abc clone_pairs=/_blob/def

Each dataset doc goes to page/doc_<dataset>.json; write it to datasets/<dataset> in the store.
Only the datasets you name are written, so an unchanged dataset keeps its stored version."""
import json
import sys
from datetime import datetime, timezone

TITLE = "9PM Elixir: where it ranks, and what beats it for the price"

DATASETS = {
    "fragrances": (
        "Fragrance scores and Ulta prices",
        "Fragrantica scores and Ulta US prices read on 18 Dec 2026, one row per fragrance, "
        "with the famous fragrance each clone copies."),
    "score_bins": (
        "Fragrantica score spread (2024)",
        "How many Fragrantica perfumes with 26 or more votes sit at each score, from a public "
        "copy of the site's ratings taken in September 2024."),
    "low_examples": (
        "Lowest-rated perfumes (2024)",
        "The 10 lowest-scoring Fragrantica perfumes with 500 or more votes in the September 2024 "
        "copy, plus regular Le Male for comparison."),
    "random_sample": (
        "Live random sample of Fragrantica",
        "Fragrantica perfume pages read on 18 Dec 2026 at random perfume numbers, with each one's "
        "score and vote count; stopped after 11 when the site began refusing reads."),
    "ingredients": (
        "9PM Elixir ingredient lists",
        "The ingredients two shops list for Afnan 9PM Elixir, read on 18 Dec 2026, with a plain "
        "safety note on each."),
    "clone_pairs": (
        "Cheap copies of top fragrances",
        "22 clones of famous fragrances, each named by two public clone lists or by one list and "
        "reviewers, with both scores and US prices per 100 ml."),
    "copy_brands": (
        "Copy brands compared",
        "Eight clone houses: their typical Fragrantica score and share scoring 4 or more (September "
        "2024 copy, perfumes with 500+ votes), typical Ulta price per 100 ml, and what they copy."),
}


def dataset_doc(name, url):
    title, description = DATASETS[name]
    at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"title": title, "description": description,
            "source": {"kind": "file", "url": url, "name": f"{name}.json", "format": "json"},
            "updated": {"at": at, "by": "Claude"}, "fixed": True}


def write(name, obj):
    with open(f"page/{name}", "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False)


def parse_args(args):
    pairs = []
    for arg in args:
        name, sep, url = arg.partition("=")
        if not sep or name not in DATASETS or not url.startswith("/_blob/"):
            sys.exit(f"bad argument {arg!r}: want <dataset>=/_blob/<id>, dataset one of {sorted(DATASETS)}")
        pairs.append((name, url))
    return pairs


def main(args):
    pairs = parse_args(args)
    for name, url in pairs:
        write(f"doc_{name}.json", dataset_doc(name, url))
    write("doc_meta.json", {"title": TITLE, "lang": "en"})
    with open("page/index.html", encoding="utf-8") as fh:
        write("doc_index.json", {"text": fh.read()})
    print(f"docs written: {', '.join(n for n, _ in pairs)} + meta + index")


if __name__ == "__main__":
    main(sys.argv[1:])
