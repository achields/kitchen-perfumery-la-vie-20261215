"""Kitchen Perfumery: an inspired-by La Vie Est Belle recipe.

Competition: u-goldbars-kitchen-perfumery-an-inspired-by-la-vie-54d32b3b
Task: one short, simple DIY perfume recipe inspired by La Vie Est Belle,
built only from its public notes, with every ingredient in grams, simple
mixing and maceration steps, and one patch-test safety note.
Gate: /output/entry.txt must be UTF-8 text of 1 to 800 characters.

This is an original inspired-by blend, not the proprietary formula.
Public notes worked here: blackcurrant and pear on top; iris, jasmine
and orange blossom in the heart; praline, vanilla, patchouli and tonka
bean in the base. The gourmand praline-vanilla base carries the scent,
the iris-jasmine heart keeps it powdery and floral, and the fruity
blackcurrant-pear top gives the bright opening, while patchouli and
tonka add the warm, lasting dry-down.

Amounts are chosen for a kitchen scale: every ingredient is at least
0.40 g, so a 0.01 g scale weighs each one reliably, and the numbers
add up cleanly. The nine scent materials total 8.00 g of concentrate;
adding 42.00 g of perfumer's alcohol makes a 50.00 g bottle at 16%
concentrate, a normal eau de parfum strength a beginner can spray.

Run locally:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
In the grading sandbox MAKEFUN_OUTPUT_DIR is unset and /output is used.
Only the Python standard library is used: no network, nothing installed.
"""

import os
import sys

MAX_CHARS = 800
TOTAL_GRAMS = 50.00
CONCENTRATE_GRAMS = 8.00
ALCOHOL_GRAMS = 42.00

# (layer, ingredient label as printed, grams)
INGREDIENTS = [
    ("Top", "blackcurrant oil", 0.40),
    ("Top", "pear oil", 0.60),
    ("Heart", "iris (orris) oil", 1.20),
    ("Heart", "jasmine oil", 1.00),
    ("Heart", "orange blossom oil", 0.80),
    ("Base", "praline accord", 1.50),
    ("Base", "vanilla oil", 1.50),
    ("Base", "patchouli oil", 0.50),
    ("Base", "tonka bean oil", 0.50),
]

REQUIRED_NOTES = (
    "blackcurrant",
    "pear",
    "iris",
    "jasmine",
    "orange blossom",
    "praline",
    "vanilla",
    "patchouli",
    "tonka",
)


def layer_line(layer):
    """Render one layer, e.g. 'Top: blackcurrant oil 0.40 g; pear oil 0.60 g.'"""
    parts = [
        f"{name} {grams:.2f} g"
        for item_layer, name, grams in INGREDIENTS
        if item_layer == layer
    ]
    return f"{layer}: " + "; ".join(parts) + "."


def build_recipe():
    """Assemble the entry text from the ingredient table.

    Building the text from the same table the validator checks means the
    printed grams can never drift away from the checked grams.
    """
    lines = [
        "Kitchen Perfumery: La Vie Est Belle Inspired-By (50.00 g)",
        "Original blend from public notes only, not the proprietary formula.",
        layer_line("Top"),
        layer_line("Heart"),
        layer_line("Base"),
        "Carrier: perfumer's alcohol 42.00 g. "
        "Concentrate 8.00 g + alcohol 42.00 g = 50.00 g (16%).",
        "Mix: 1) Tare a clean amber spray bottle on a 0.01 g scale. "
        "2) Add base, then heart, then top, swirling after each. "
        "3) Add alcohol, cap, shake 30 seconds. "
        "4) Macerate 2 weeks cool and dark, shaking gently daily; "
        "rest 24 h before wearing.",
        "Safety: patch-test one spray inside your elbow and wait "
        "24 hours; do not wear it if redness or itching appears.",
    ]
    return "\n".join(lines)


def validate(recipe):
    """Return a list of problems; empty means the entry is safe to write.

    Checks the gate (length, non-blank), that every public note is
    named, that the grams really sum to the printed totals, and that
    the patch-test note and maceration step survived editing.
    """
    problems = []
    if not 1 <= len(recipe) <= MAX_CHARS:
        problems.append(f"entry is {len(recipe)} chars (must be 1-{MAX_CHARS})")
    if not recipe.strip():
        problems.append("entry is only whitespace")
    for note in REQUIRED_NOTES:
        if note not in recipe.lower():
            problems.append(f"missing public note: {note}")
    concentrate = round(sum(grams for _, _, grams in INGREDIENTS), 2)
    if concentrate != CONCENTRATE_GRAMS:
        problems.append(f"concentrate sums to {concentrate} g, not 8.00 g")
    if round(concentrate + ALCOHOL_GRAMS, 2) != TOTAL_GRAMS:
        problems.append("concentrate + alcohol does not total 50.00 g")
    if any(grams < 0.10 for _, _, grams in INGREDIENTS):
        problems.append("an ingredient is too small to weigh reliably")
    # Layer subtotals: top 1.00 g, heart 3.00 g, base 4.00 g.
    expected_layers = {"Top": 1.00, "Heart": 3.00, "Base": 4.00}
    for layer, expected in expected_layers.items():
        subtotal = round(
            sum(g for item_layer, _, g in INGREDIENTS if item_layer == layer), 2
        )
        if subtotal != expected:
            problems.append(f"{layer} sums to {subtotal} g, not {expected} g")
    # Every printed amount must match the table, gram for gram.
    for _, name, grams in INGREDIENTS:
        if f"{name} {grams:.2f} g" not in recipe:
            problems.append(f"printed amount missing or wrong for {name}")
    if "perfumer's alcohol 42.00 g" not in recipe:
        problems.append("printed alcohol amount missing or wrong")
    for phrase in ("patch-test", "Macerate 2 weeks", "0.01 g scale"):
        if phrase not in recipe:
            problems.append(f"missing required step/note: {phrase}")
    return problems


def main():
    recipe = build_recipe()
    problems = validate(recipe)
    if problems:
        for problem in problems:
            print(f"main.py: {problem}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(recipe)
    print(f"main.py: wrote {target} ({len(recipe)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
