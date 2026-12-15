"""Week 1 and Week 2 presentations, built afterwards from the Week 1/2 notes, the project canvas and the
images already in the submission folders. Every number is copied from docs/weekly/week2/REPORT_NOTES.md.

    python tools/submission/week12.py "weekly report"
"""
import sys
from pathlib import Path

from deck import BLUE, GREEN, MUTED, NAVY, ORANGE, RED, TEXT, L, Deck

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "weekly report")
FOOT = "Muhamed Iseni · 131939 · ECS-609 Introduction to AI · Local Business Website-Lead Scorer"


def cards(dk, sl, items, y=1.5, h=2.9, cols=3, size=14):
    w = (12.1 - 0.25 * (cols - 1)) / cols
    for i, (head, body, c) in enumerate(items):
        x = L + (i % cols) * (w + 0.25)
        yy = y + (i // cols) * (h + 0.25)
        dk.card(sl, x, yy, w, h)
        dk.dot(sl, x + 0.3, yy + 0.32, c)
        dk.text(sl, x + 0.65, yy + 0.25, w - 0.9, 0.4, head, size=17, bold=True)
        dk.text(sl, x + 0.3, yy + 0.85, w - 0.6, h - 1.0, body if isinstance(body, list) else [body], size=size,
                color=MUTED, spacing=1.2)


def week1():
    dk = Deck(FOOT)
    t = dk.text
    dk.title_slide("Local Business Website-Lead Scorer", "Week 1: Project selection and AI Project Canvas",
                   "Muhamed Iseni · 131939 · ECS-609 Introduction to AI · SEEU Tetovo",
                   "My project helps me, a freelance web developer, decide which local businesses to offer a website to.")

    sl = dk.slide("The problem: hours of checking, few good leads",
                  "Every week I open Maps listings and websites one by one. Most businesses I check aren't worth "
                  "contacting: they already have a good site, they're a chain, or they're too small to pay.")
    cards(dk, sl, [
        ("Manual and slow", "I open every Maps listing and website by hand to judge it.", ORANGE),
        ("Most aren't worth it", "Good site already, a chain, or too small to pay for a website.", RED),
        ("What I need", "A ranked shortlist: which businesses should I contact first, and why?", NAVY)])
    t(sl, L, 4.8, 12, 0.6, [(("Primary user: ", True), ("me, one freelance web developer doing outreach to local "
                                                       "businesses in North Macedonia.", False))], size=16)

    sl = dk.slide("Inputs → processing → outputs",
                  "The tool takes a business's public features, validates them, scores them, ranks the list and shows "
                  "the reasons. It never contacts anyone.")
    dk.picture(sl, OUT / "week 1" / "MuhamedIseni_Week1_Workflow_Diagram.png", L, 1.35, h=5.4)

    sl = dk.slide("AI component vs non-AI baseline",
                  "The AI part is a supervised classifier that learns my own judgement from labels. The baseline is the "
                  "rule scorer I already use. Both get compared on the same frozen test set.")
    cards(dk, sl, [
        ("AI component", ["Supervised binary classifier: logistic regression, with a decision tree to compare.",
                          "Predicts P(good lead) from public features, learned from my labels."], ORANGE),
        ("Non-AI baseline", ["The rule scorer from my outreach system:",
                             "opportunity = 0.55 × strength + 0.45 × digital need; high ≥ 80, medium ≥ 65."], BLUE),
        ("Out of scope", ["Sending messages, finding contact details, scraping, writing outreach text, judging how "
                          "good a business is."], MUTED)], h=3.3)

    sl = dk.slide("Data and labels",
                  "Data is collected by hand from public listings, with pseudonymous IDs. I label each business with a "
                  "fixed rubric, which was frozen before any model was trained.")
    cards(dk, sl, [
        ("Public features only", "Category, city, rating, reviews, recency, photos, hours, website checks, chain.",
         NAVY),
        ("Privacy", "No names, phones, emails or URLs in Git; the ID map stays in a private, git-ignored folder.",
         GREEN),
        ("Labelling rubric v1", "Good lead only if checks A–D all pass; “unsure” kept under 10%. Frozen as tag "
                                "rubric-v1.", ORANGE)])

    sl = dk.slide("How I'll measure success (proposed targets)",
                  "These are targets, not results. The model has to beat the rule baseline on a test set that is frozen "
                  "before any tuning.")
    dk.table(sl, L, 1.5, 12.1, ["KPI", "Target"], [
        ["Model F1 on the frozen test set", "higher than the baseline's"],
        ["Precision@5 (top of the ranked list)", "≥ baseline"],
        ["Valid inputs scored", "100%"],
        ["Crashes on invalid input", "0"],
        ["Time per lead", "< 1 s, offline on a laptop"]], [6.5, 5.6], size=15)

    sl = dk.slide("Risks and limitations",
                  "The biggest risk is too few labels from one person. The model might also just copy the rule score.")
    cards(dk, sl, [
        ("Too few labels", "About 50 rows gives wide error bars.", RED),
        ("One labeller", "All labels are mine; regional skew (North Macedonia only).", ORANGE),
        ("Manual features", "Website checks partly by eye; features age over time.", NAVY),
        ("Copying the rules", "The model could just learn the baseline score back.", BLUE)], cols=2, h=1.7)

    sl = dk.slide("Next week and AI disclosure",
                  "Week 2: the data model, a data dictionary, seeded synthetic data and the baseline running with "
                  "hand-checked examples and a test log.")
    dk.card(sl, L, 1.5, 7.4, 3.2)
    t(sl, L + 0.3, 1.75, 6.8, 0.4, "Week 2 plan", size=17, bold=True, color=NAVY)
    t(sl, L + 0.3, 2.35, 6.8, 2.3, ["•  Data model (SQLite) and data dictionary", "•  Seeded synthetic dataset",
                                     "•  Baseline running, with hand-checked examples", "•  Test log"],
      size=15, spacing=1.35)
    dk.card(sl, 8.25, 1.5, 4.45, 3.2)
    t(sl, 8.55, 1.75, 3.9, 0.4, "AI-assistance disclosure", size=17, bold=True, color=NAVY)
    t(sl, 8.55, 2.35, 3.9, 2.3, "Claude helped with brainstorming and document structure. Logged in "
                                "docs/ai_use_log.md.", size=14, color=MUTED, spacing=1.25)
    dk.save(OUT / "week 1" / "MuhamedIseni_Week1_Presentation.pptx", "Week 1: Project Canvas")
    return dk.n


def week2():
    dk = Deck(FOOT)
    t = dk.text
    W2 = OUT / "week 2"
    dk.title_slide("Dataset, Data Model and Baseline", "Week 2 milestone",
                   "Muhamed Iseni · 131939 · ECS-609 Introduction to AI · SEEU Tetovo",
                   "Week 2 builds the data model, a synthetic test dataset and the non-AI baseline, all tested.")

    sl = dk.slide("Data model: ground truth kept apart from outputs",
                  "Four tables. Labels are my ground truth; baseline scores and predictions are outputs. Keeping them in "
                  "separate tables means they can't be mixed up.")
    dk.picture(sl, W2 / "MuhamedIseni_Week2_Data_Model.png", L, 1.35, h=5.3)

    sl = dk.slide("Synthetic data: reproducible, unlabelled on purpose",
                  "Seed 42 gives a byte-identical file every time, and a test checks that. Six rows are designed by hand "
                  "to hit specific rule branches. There are no labels: generating them would be inventing ground truth.")
    for i, (big, small, c) in enumerate([("40", "synthetic businesses, seed 42", NAVY),
                                         ("6", "hand-designed rows (S001–S006) for rule branches", ORANGE),
                                         ("1", "planted duplicate (S010) to test rejection", RED),
                                         ("0", "labels: synthetic data never trains or evaluates the model", BLUE)]):
        x = L + i * 3.06
        dk.card(sl, x, 1.5, 2.85, 2.3)
        t(sl, x + 0.3, 1.7, 2.3, 0.8, big, size=40, color=c, font="Cambria")
        t(sl, x + 0.3, 2.6, 2.3, 1.1, small, size=13, color=MUTED)

    sl = dk.slide("Baseline: 40 scored, 1 duplicate rejected",
                  "The rule baseline: strength from rating, reviews, category fit and completeness; need from website "
                  "signals. Opportunity is 0.55 times strength plus 0.45 times need. On synthetic data: 17 high, 10 "
                  "medium, 13 low, and the hand calculations match the code 6 out of 6.")
    dk.picture(sl, W2 / "screenshots" / "01_baseline_on_synthetic_data.png", L, 1.3, h=5.5)
    dk.card(sl, 8.5, 1.5, 4.2, 3.9)
    t(sl, 8.8, 1.75, 3.7, 3.6, [(("Rule: ", True), ("opportunity = round(0.55 × strength + 0.45 × need)", False)),
                                (("Bands: ", True), ("high ≥ 80, medium ≥ 65", False)),
                                (("Synthetic: ", True), ("17 high / 10 medium / 13 low", False)),
                                (("Manual check: ", True), ("6/6 match the code", False))], size=14, spacing=1.35)

    sl = dk.slide("Tests: 39 logged cases, all pass",
                  "77 pytest tests group into 39 logged cases covering normal, missing or zero, duplicate, edge and "
                  "invalid input. All 39 pass. The test log is written from the real pytest run.")
    dk.picture(sl, W2 / "screenshots" / "05_automated_tests.png", L, 1.35, w=7.6)
    dk.table(sl, 8.5, 1.5, 4.2, ["Case type", "Examples"], [
        ["Normal", "W2-V01, W2-B01"], ["Missing / zero", "W2-V02–V04"], ["Duplicate", "W2-V05, S04, D01"],
        ["Edge", "W2-V06, B02, B03"], ["Invalid", "W2-V07, V08, V10"], ["Regression", "W2-B07"]],
             [1.9, 2.3], size=12)

    sl = dk.slide("Problems found",
                  "The hand calculation for M6 showed six good-fit categories getting the wrong points. I fixed it, "
                  "re-checked, and then froze the baseline. Unchecked websites and missing ratings also needed rules.")
    cards(dk, sl, [
        ("Category gap (fixed)", "Six good-fit categories got 10 fit points instead of 30, affecting 19 of 40 rows. "
                                 "Found by hand calculation, fixed (D012), then frozen as baseline-v1.", RED),
        ("Unchecked website", "Empty website-audit fields add no need points, so an unchecked site looks like a "
                              "perfect one.", ORANGE),
        ("Missing rating", "Now valid only when review count is 0, because Maps shows no rating without reviews.",
         NAVY)], h=3.1)

    sl = dk.slide("Next week and AI disclosure",
                  "Week 3: turn rows into features, score one business from the command line with clear errors, the "
                  "architecture diagram and a demo. Meanwhile I label the real pilot.")
    dk.card(sl, L, 1.5, 7.4, 3.2)
    t(sl, L + 0.3, 1.75, 6.8, 0.4, "Week 3 plan", size=17, bold=True, color=NAVY)
    t(sl, L + 0.3, 2.35, 6.8, 2.3, ["•  Features for the model", "•  Score one business or a CSV from the command line",
                                     "•  Tests for invalid and incomplete input", "•  Architecture diagram and demo",
                                     "•  Me: complete and label the real pilot"], size=15, spacing=1.3)
    dk.card(sl, 8.25, 1.5, 4.45, 3.2)
    t(sl, 8.55, 1.75, 3.9, 0.4, "AI-assistance disclosure", size=17, bold=True, color=NAVY)
    t(sl, 8.55, 2.35, 3.9, 2.3, "Claude Code wrote the generator, validation, database builder, tests and draft "
                                "notes. I reviewed them and made the decisions. Logged in docs/ai_use_log.md.",
      size=14, color=MUTED, spacing=1.25)
    dk.save(W2 / "MuhamedIseni_Week2_Presentation.pptx", "Week 2: Dataset, Data Model and Baseline")
    return dk.n


if __name__ == "__main__":
    print("week 1 slides:", week1())
    print("week 2 slides:", week2())
