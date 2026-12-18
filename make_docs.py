"""Write the dashboard documents for the distribution section into page/: three file datasets,
dash/meta and files/index.html. Usage: make_docs.py <score_bins url> <low_examples url> <random_sample url>"""
import json
import sys
from datetime import datetime, timezone

TITLE = "9PM Elixir: where it ranks, and what beats it for the price"


def dataset(title, description, url, name):
    at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"title": title, "description": description,
            "source": {"kind": "file", "url": url, "name": name, "format": "json"},
            "updated": {"at": at, "by": "Claude"}, "fixed": True}


def write(name, obj):
    json.dump(obj, open(f"page/{name}", "w", encoding="utf-8"), ensure_ascii=False)


def main(bins_url, low_url, sample_url):
    write("doc_score_bins.json", dataset(
        "Fragrantica score spread (2024)",
        "How many Fragrantica perfumes with 26 or more votes sit at each score, from a public copy of the site's ratings taken in September 2024.",
        bins_url, "score_bins.json"))
    write("doc_low_examples.json", dataset(
        "Lowest-rated perfumes (2024)",
        "The 10 lowest-scoring Fragrantica perfumes with 500 or more votes in the September 2024 copy, plus regular Le Male for comparison.",
        low_url, "low_examples.json"))
    write("doc_random_sample.json", dataset(
        "Live random sample of Fragrantica",
        "Fragrantica perfume pages read on 18 Dec 2026 at random perfume numbers, with each one's score and vote count.",
        sample_url, "random_sample.json"))
    write("doc_meta.json", {"title": TITLE, "lang": "en"})
    write("doc_index.json", {"text": open("page/index.html", encoding="utf-8").read()})
    print("docs written")


if __name__ == "__main__":
    main(*sys.argv[1:4])
