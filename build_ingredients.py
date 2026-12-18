"""Ingredients listed for Afnan 9PM Elixir by two shops, read 18 Dec 2026, with a plain note on
each one's known safety issue -> ingredients.json, {rows, meta}."""
import json

ULTA = "Alcohol Denat, Aqua (DM Water), Parfums,Carvone,Cinnamal,Citrus Limon Peel Oil,Geraniol,Geranyl Acetate,Vanillin"
BOOTH = "Alcohol Denat., Parfum (Fragrance), Aqua (Water), Limonene, Linalool, Citral, Geraniol (may vary by batch)"
URLS = {
    "Ulta": "https://www.ulta.com/p/9-pm-elixir-extrait-de-parfum-mkt77006374?sku=77009941",
    "Beauty Booth": "https://beautyboothqa.com/product/afnan-9pm-elixir-extrait-de-parfum-spray-fragrance-for-unisex-100ml",
}
ALLERGEN = "A labelled fragrance allergen: the EU makes perfumes name it above 0.001%."
NEW_2023 = "Added to the EU's labelled fragrance allergens in 2023."
ROWS = [
    ("Alcohol denat.", "The alcohol that carries the scent", "Both shops",
     "Dries skin with heavy use, and burns: keep it away from flames."),
    ("Parfum", "The scent blend itself", "Both shops",
     "Its recipe is a trade secret, as in nearly every perfume, so its full make-up isn't public."),
    ("Aqua", "Water", "Both shops", "None."),
    ("Geraniol", "Rose-like scent", "Both shops",
     ALLERGEN + " One of the allergens dermatologists patch-test for perfume allergy."),
    ("Cinnamal", "Cinnamon scent", "Ulta",
     ALLERGEN + " One of the stronger ones, and patch-tested for perfume allergy."),
    ("Citrus limon peel oil", "Lemon oil", "Ulta",
     "Can leave dark patches if strong sun hits freshly sprayed skin. Industry rules (IFRA) cap how much a perfume may hold."),
    ("Carvone", "Spearmint-like scent", "Ulta", NEW_2023),
    ("Geranyl acetate", "Fruity rose scent", "Ulta", NEW_2023),
    ("Vanillin", "Vanilla scent", "Ulta", NEW_2023),
    ("Limonene", "Citrus scent", "Beauty Booth",
     ALLERGEN + " Mostly a problem once it has oxidised, in old or air-exposed perfume."),
    ("Linalool", "Lavender-like scent", "Beauty Booth",
     ALLERGEN + " Mostly a problem once it has oxidised, in old or air-exposed perfume."),
    ("Citral", "Lemony scent", "Beauty Booth",
     ALLERGEN + " Patch-tested for perfume allergy."),
]


def main(out):
    rows = [{"order": i + 1, "ingredient": a, "what_it_is": b, "listed_by": c, "note": d}
            for i, (a, b, c, d) in enumerate(ROWS)]
    meta = [
        {"label": "Ulta's list, as printed", "value": ULTA},
        {"label": "Ulta page", "value": URLS["Ulta"]},
        {"label": "Beauty Booth's list, as printed", "value": BOOTH},
        {"label": "Beauty Booth page", "value": URLS["Beauty Booth"]},
        {"label": "Notes", "value": "Plain summaries of EU Regulation 2023/1545 (fragrance allergen labelling), "
                                    "the EU SCCS 2012 opinion on fragrance allergens, and IFRA's citrus furocoumarin standard."},
        {"label": "build_ingredients.py", "value": open(__file__, encoding="utf-8").read(),
         "type": "code", "lang": "python"},
    ]
    json.dump({"rows": rows, "meta": meta}, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print(len(rows), "ingredients")


if __name__ == "__main__":
    import sys
    main(sys.argv[1])
