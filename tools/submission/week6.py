"""Week 6 submission files: screenshots, weekly progress report, Week 6 presentation, and the DRAFT final
report and final presentation. Every number is read from results/ (metrics_cv, experiment, final) and every
screenshot is drawn from saved real output (results/final/clean_retest_<sha>.txt, results/final/defects/).

    python tools/submission/week6.py   # writes into docs/weekly/week6/
"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import term  # noqa: E402
from deck import BLUE, GREEN, MUTED, NAVY, ORANGE, RED, TEXT, Deck, L  # noqa: E402
from docx.shared import Pt  # noqa: E402
from form import C, Form, when
from form import NAVY as DOC_NAVY  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ROOT = HERE.parents[1]
RES, FIN, EXP = ROOT / "results", ROOT / "results/final", ROOT / "results/experiment"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/weekly/week6"
SHOTS = OUT / "extra" / "screenshots"
RETEST = sorted(FIN.glob("clean_retest_*.txt"), key=lambda p: p.stat().st_mtime)[-1]
SHA = RETEST.stem.split("_")[-1]
KPI = list(csv.DictReader((FIN / "kpi_results.csv").open(encoding="utf-8")))
PROBE = list(csv.DictReader((FIN / "invalid_input_probe.csv").open(encoding="utf-8")))
CV = json.loads((RES / "metrics_cv.json").read_text())["models"]
CMP = json.loads((EXP / "comparison.json").read_text())
TM, D, MC, V = CMP["models"], CMP["difference_logreg_minus_baseline"], CMP["mcnemar_logreg_vs_baseline"], CMP["verdict"]
TLOG = list(csv.DictReader((ROOT / "docs/TEST_LOG.csv").open(encoding="utf-8")))
N_CASES, N_PASS = len(TLOG), sum(r["pass_fail"] == "PASS" for r in TLOG)
f2 = "{:.2f}".format
FOOT = "Local Business Website-Lead Scorer  ·  Muhamed Iseni  ·  131939"
DEFECTS = [
    ("DF-01", "Unknown review date shown to the AI as “no”; verdict flips (P 0.88 → 0.34) silently",
     "Shown as “unknown (counted as no)” + warning; model unchanged", "W6-F01"),
    ("DF-02", "scipy imported but not in requirements.txt", "Pinned scipy==1.18.1", "W6-F02"),
    ("DF-03", "Committed pilot results stale (dropped rows B001–B020)", "Regenerated: 70/70 scored", "W6-F03"),
    ("DF-04", "CSV without feature columns “scored” 0/1, exit code 0", "Refused, names the columns, exit 1", "W6-F04"),
    ("DF-05", "Star rating with 0 reviews accepted", "Rejected with a clear message", "W6-F05"),
]


# ------------------------------------------------------------------ real output, taken from the saved files
def log_steps():
    """[(command, output, exit code)] from the clean-retest log, in order."""
    text = RETEST.read_text()
    steps = []
    for m in re.finditer(r"^\$ (.+?)\n(.*?)^\[exit (\d+), \d+ ms\] (\S+)", text, re.S | re.M):
        steps.append((m.group(1), m.group(2).rstrip(), int(m.group(3)), m.group(4)))
    return steps


STEPS = log_steps()


def step_output(starts):
    return next((c, o) for c, o, _, _ in STEPS if starts in c)


def evidence(name):
    lines = (FIN / "defects" / name).read_text().rstrip().splitlines()
    return lines[0].removeprefix("$ "), "\n".join(l for l in lines[1:] if not l.startswith("[exit"))


def stack(parts):
    """Put terminal images under each other, each with a labelled bar above it."""
    font = ImageFont.truetype(term.MONO_B, 28)
    width = max(img.width for _, img in parts)
    bar = 56
    out = Image.new("RGB", (width, sum(img.height + bar for _, img in parts)), "white")
    y = 0
    for label, img in parts:
        d = ImageDraw.Draw(out)
        d.rectangle([0, y, width, y + bar], fill=(0xD6, 0x45, 0x45) if label.startswith("BEFORE") else (0x00, 0x9E, 0x7E))
        d.text((24, y + 12), label, font=font, fill="white")
        out.paste(img, (0, y + bar))
        y += bar + img.height
    return out


def screenshots():
    SHOTS.mkdir(parents=True, exist_ok=True)
    summary = "\n".join(f"{'OK' if r == 'OK' else 'FAIL':4} exit {e}  {c}" for c, _, e, r in STEPS)
    ok = sum(r == "OK" for *_, r in STEPS)
    term.render(term.session([{"cmd": "bash scripts/final_retest.sh https://github.com/Meti27/lead-scorer.git",
                               "output": summary + f"\nSteps with an unexpected exit code: {len(STEPS) - ok}  ->  "
                                                   f"results/final/{RETEST.name}"}], cols=150), cols=150
                ).save(SHOTS / "01_clean_retest_from_github.png")
    for n, (a, b) in {"02_DF01_unknown_review_date_before_after.png": ("DF1_before.txt", "DF1_after.txt"),
                      "03_DF04_missing_columns_before_after.png": ("DF4_before.txt", "DF4_after.txt"),
                      "04_DF05_rating_without_reviews_before_after.png": ("DF5_before.txt", "DF5_after.txt")}.items():
        (c1, o1), (c2, o2) = evidence(a), evidence(b)
        before = term.render(term.session([{"cmd": c1, "output": o1}], cols=140), cols=140)
        after = term.render(term.session([{"cmd": c2, "output": o2}], cols=140), cols=140)
        stack([("BEFORE the fix (commit 6920a66)", before), (f"AFTER the fix (commit {SHA})", after)]).save(SHOTS / n)
    for n, start in {"05_final_kpis.png": "scripts/final_kpis.py", "06_demo_dataset.png": "src/cli.py demo",
                     "07_automated_tests.png": "pytest -q"}.items():
        c, o = step_output(start)
        term.render(term.session([{"cmd": c, "output": o}], cols=150 if "kpi" in n else 100),
                    cols=150 if "kpi" in n else 100).save(SHOTS / n)


def kpi_rows():
    return [[k["id"], k["kpi"], k["cv_week4"] or "—", k["test_week5"] or k["measured"], k["met"]] for k in KPI]


def cmp_rows():
    nice = {"dummy": "Dummy (always good)", "baseline": "Rule baseline (non-AI)", "logreg": "Logistic regression (AI)",
            "tree": "Decision tree"}
    rows = []
    for n in ("dummy", "baseline", "logreg", "tree"):
        c, t = CV[n]["mean"], TM[n]["metrics"]
        rows.append([nice[n], f2(c["balanced_accuracy"]), f2(c["f1"]), f2(c["roc_auc"]), f2(t["balanced_accuracy"]),
                     f2(t["f1"]), f2(t["precision_at_5"]), f"{TM[n]['correct']}/13"])
    return rows


def ok_steps():
    return sum(r == "OK" for *_, r in STEPS), len(STEPS)


def tests_passed():
    return re.search(r"(\d+) passed", step_output("pytest -q")[1]).group(1)


# ------------------------------------------------------------------ weekly progress report
def weekly_report():
    ok, n = ok_steps()
    f = Form("Week 6 Weekly Progress Report", when(2026, 12, 15))
    f.header()
    f.field("Student / project / week",
            "Muhamed Iseni (131939) · Local Business Website-Lead Scorer · Checkpoint 6, Week 6",
            "Identify the student, approved project and checkpoint number.")
    f.field("This week’s planned objective",
            "Final verification: retest the whole workflow from a clean copy of the repository, finish the README, "
            "log every defect with before/after evidence and retest it, and prepare the final KPI table, the "
            "demonstration script and the draft final report and presentation.",
            "Copy or refine the objective agreed in the previous class.")
    f.field("What I completed",
            f"I cloned the project from GitHub into an empty folder, installed it from requirements.txt and ran every "
            f"README command plus deliberately bad inputs. That found 5 defects (DF-01 to DF-05); each was fixed and "
            f"got its own regression test. scripts/final_retest.sh now repeats the whole retest automatically: on the "
            f"fixed commit {SHA}, {ok} of {n} steps gave the expected result and {tests_passed()} automated tests "
            f"passed ({N_PASS}/{N_CASES} logged test cases PASS). scripts/final_kpis.py builds the final KPI table from "
            f"the result files: all targets set before training are met, and 12 invalid inputs gave 0 crashes. The "
            f"README now covers setup, a 2-minute demo, limitations and ethics.",
            "Be specific; do not list activities without results.")
    f.field("Evidence submitted",
            "Final source code (zip + GitHub link), README, dataset (demo, training, frozen test, synthetic), final "
            "test log, defect log with before/after output, clean-retest log, KPI table, screenshots, demonstration "
            "script, draft final report and draft final presentation.",
            "Repository commit, notebook, test result, data artefact or live demonstration.")
    f.field("What I can demonstrate now",
            "python src/cli.py demo (5 of 6 demo businesses scored, the broken one rejected with a reason); scoring "
            "one business with and without the AI model; a clear error for bad input; python scripts/final_kpis.py; "
            "bash scripts/final_retest.sh (fresh clone to green tests).", "Describe the function you can run in class.")
    f.field("Problem or failure encountered",
            "The README’s own example left out the date of the last review. The AI model has never seen an unknown "
            "date (every training business had one), counted it as “no recent review” and quietly changed its answer "
            "from good lead (0.88) to not a lead (0.34), while its explanation said “no”. I did not retrain the model, "
            "because it is the one tested in Week 5; the explanation now says “unknown (counted as no)”, a warning "
            "asks for the date, and the README example gives it.", "Explain the issue and what you tried.")
    f.field("Decision made this week",
            "Fix defects only in validation, messages and documentation, and do not retrain or change the model or "
            "features after the Week 5 test (D022), so the reported result stays the tested one.",
            "Record one technical or scope decision and why.")
    f.field("AI assistance used",
            "Claude Code ran the clean retest, found and fixed the defects with their tests, wrote the KPI and retest "
            "scripts, updated the README and wrote the defense notes, the demonstration script and the drafts of the "
            "final report and presentation. The labels and the data are mine. Logged in docs/ai_use_log.md.",
            "Tool, purpose, relevant prompt/action, accepted changes and verification. Write “None” if unused.")
    f.field("Feedback received", "", "Professor or peer feedback relevant to the next step.")
    f.field("Next week’s objective",
            "Final submission and defense: rewrite the final report and presentation in my own words, record the "
            "demonstration, and practise the live modifications in DEFENSE_NOTES.md without AI.",
            "One specific, feasible and demonstrable outcome.")

    f.label("FINAL VERIFICATION", before=Pt(10), size=13)
    f.label("Defects found, corrected and retested")
    f.table(["ID", "Defect (before)", "Correction", "Retest"], [list(d) for d in DEFECTS],
            widths=[0.6, 2.9, 2.6, 0.8], size=9.5)
    f.label("Final KPI results (targets fixed before training; results/final/kpi_results.csv)")
    f.table(["ID", "KPI", "Cross-val. (W4)", "Test (W5) / measured", "Met"], kpi_rows(),
            widths=[0.45, 2.9, 1.0, 1.65, 0.95], size=9.5)
    f.items("", [("Honest reading:", f"every target is met, but the Week 5 rule written before the test still says "
                                     f"“{V['text']}” (difference {D['point']:+.2f}, 95% interval {D['ci95'][0]:.2f} to "
                                     f"{D['ci95'][1]:+.2f}).")])
    f.items("System limitations", [
        ("Small data:", "50 training and 13 test businesses from one region; one wrong answer moves test balanced "
                        "accuracy by about 0.12."),
        ("One labeller:", "all labels are mine, with a rubric that overlaps the features."),
        ("Manual features:", "website checks are typed in; nothing is fetched live; no “site is broken” feature."),
        ("Unknown review date:", "the model counts it as “no recent review” (now visible, DF-01)."),
        ("No real outcome:", "a “good lead” is my judgement, not a signed client.")])
    f.items("Ethics and privacy", [
        ("Human oversight:", "every result ends with “check the listing and website yourself”; the tool never contacts "
                             "anyone."),
        ("Privacy:", "only public business features and pseudonymous IDs in Git; names and links stay in the "
                     "git-ignored data/private/; the tool refuses names, phones and links."),
        ("Fairness:", "small or new businesses can rank low for reasons outside their control; the score is about "
                      "website need, not business quality, and is not shared.")])
    f.label("Evidence (screenshots of real output)")
    for name, cap, w in [("01_clean_retest_from_github.png", f"clean retest from GitHub: {ok_steps()[0]}/{ok_steps()[1]} "
                          "steps as expected", 6.9),
                         ("02_DF01_unknown_review_date_before_after.png", "DF-01 before and after", 6.9),
                         ("03_DF04_missing_columns_before_after.png", "DF-04 before and after", 6.9),
                         ("05_final_kpis.png", "final KPI table and crash probe", 6.9),
                         ("06_demo_dataset.png", "the demonstration dataset", 5.8),
                         ("07_automated_tests.png", f"{tests_passed()} automated tests pass", 5.8)]:
        f.figure(SHOTS / name, cap, w)
    f.save(OUT / "MuhamedIseni_Week6_Report.docx")


# ------------------------------------------------------------------ Week 6 presentation
def week6_presentation():
    ok, n = ok_steps()
    dk = Deck(FOOT + "  ·  Week 6")
    t = dk.text
    dk.title_slide("Week 6: Final Verification", "Local Business Website-Lead Scorer",
                   "Muhamed Iseni · 131939 · ECS-609 Introduction to AI",
                   "This week I retested the whole project the way a new user would, fixed what broke, and measured "
                   "the final KPIs.")

    sl = dk.slide("How I retested: like a stranger with the README",
                  "I cloned the project from GitHub into an empty folder, made a new environment, installed only what "
                  "requirements.txt says, and ran every command in the README, plus bad inputs on purpose.")
    for i, (h, b, c) in enumerate([("1. Fresh clone", "From GitHub into an empty folder, new virtual environment, "
                                                      "pip install -r requirements.txt.", NAVY),
                                   ("2. Every README command", "Demo, scoring with and without AI, batch, baseline, "
                                                               "database, evaluation, experiment, tests.", ORANGE),
                                   ("3. Bad inputs on purpose", "Wrong numbers, unknown values, missing, empty and "
                                                                "binary files, missing columns.", RED)]):
        x = L + i * 4.1
        dk.card(sl, x, 1.5, 3.85, 2.6)
        dk.dot(sl, x + 0.3, 1.82, c)
        t(sl, x + 0.65, 1.75, 3.0, 0.4, h, size=17, bold=True)
        t(sl, x + 0.3, 2.4, 3.3, 1.7, b, size=14, color=MUTED, spacing=1.2)
    t(sl, L, 4.5, 12, 0.9, [(("Now one command: ", True), ("bash scripts/final_retest.sh repeats all of it and saves a "
                                                          "log, so the retest after corrections is the same test.",
                                                          False))], size=15)

    sl = dk.slide("Found 5 defects, fixed each, tested each",
                  "Five defects. The important one is DF-01: the AI changed its answer when the review date was "
                  "unknown, and its explanation hid that. Each fix has its own regression test.")
    dk.table(sl, L, 1.45, 12.1, ["ID", "Defect (before)", "Correction", "Retest"], [list(d) for d in DEFECTS],
             [0.9, 5.4, 4.6, 1.2], size=12)

    sl = dk.slide("DF-01: the AI hid an unknown value",
                  "Same cafe, no review date. Before: “a review in the last 3 months: no” and NOT A LEAD. With the "
                  "date it's GOOD LEAD at 0.88. After: the explanation says unknown, and a warning asks for the date. "
                  "I did not retrain the model: it is the one I tested in Week 5.")
    dk.picture(sl, SHOTS / "02_DF01_unknown_review_date_before_after.png", L, 1.25, h=5.55)
    dk.card(sl, 7.6, 1.5, 5.1, 3.9)
    t(sl, 7.9, 1.75, 4.6, 3.6, [(("Same cafe, no review date", True),),
                                (("Before: ", True), ("“a review in the last 3 months: no”, NOT A LEAD (0.34). With "
                                                     "the date: GOOD LEAD (0.88).", False)),
                                (("Why: ", True), ("all 63 businesses in training and test had a date; the model never "
                                                  "saw “unknown”.", False)),
                                (("After: ", True), ("“unknown (counted as no)” + a warning to add --months. Model "
                                                    "unchanged.", False))], size=14, spacing=1.3)

    sl = dk.slide(f"Retest after corrections: {ok}/{n} steps, {tests_passed()} tests",
                  f"The same retest on the fixed commit, from GitHub: {ok} of {n} steps gave the expected exit code. "
                  "Bad input is expected to fail with code 1 or 2, and the frozen test set must refuse to open again.")
    dk.picture(sl, SHOTS / "01_clean_retest_from_github.png", L, 1.3, w=8.4)
    dk.card(sl, 9.2, 1.5, 3.5, 3.8)
    t(sl, 9.5, 1.75, 3.0, 3.5, [(("Fresh clone: ", True), ("GitHub, commit " + SHA, False)),
                                (("Steps OK: ", True), (f"{ok}/{n}", False)),
                                (("Tests: ", True), (f"{tests_passed()} passed", False)),
                                (("Test log: ", True), (f"{N_PASS}/{N_CASES} cases PASS", False)),
                                (("Same numbers: ", True), ("synthetic data and CV metrics regenerate identically",
                                                            False))], size=14, spacing=1.35)

    sl = dk.slide("Final KPIs: every target met",
                  "All targets were written before any model was trained. Every one is met in cross-validation and on "
                  "the test set. But the stricter Week 5 rule still says promising, not proven.")
    dk.table(sl, L, 1.45, 12.1, ["ID", "KPI", "Cross-val. (W4)", "Test (W5) / measured", "Met"], kpi_rows(),
             [0.7, 5.6, 1.7, 2.6, 1.5], size=12)

    sl = dk.slide("Demonstration dataset",
                  "Six made-up businesses, one with a 7.5-star rating on purpose. Five are scored and ranked, the "
                  "broken one is rejected with the reason.")
    dk.picture(sl, SHOTS / "06_demo_dataset.png", L, 1.4, w=7.2)
    dk.card(sl, 8.2, 1.5, 4.5, 3.0)
    t(sl, 8.5, 1.75, 4.0, 2.8, ["data/demo/demo_leads.csv", "No real businesses, no names.",
                                "Spoken walkthrough: docs/weekly/week6/DEMO_SCRIPT.md"], size=14, spacing=1.4)

    sl = dk.slide("Limitations, ethics and privacy",
                  "What's still weak, and how I use it responsibly.")
    for i, (h, b, c) in enumerate([
            ("Limitations", ["50 training + 13 test businesses, one region", "One labeller (me)",
                             "Manual website checks, no “broken site” feature", "No real sales outcome"], RED),
            ("Ethics and privacy", ["Suggests only; I check every lead, it never contacts anyone",
                                    "Public features + IDs only; names/links in a private folder",
                                    "Score = website need, not business quality"], GREEN)]):
        x = L + i * 6.15
        dk.card(sl, x, 1.5, 5.95, 3.6)
        dk.dot(sl, x + 0.3, 1.82, c)
        t(sl, x + 0.65, 1.75, 5.0, 0.4, h, size=17, bold=True)
        t(sl, x + 0.3, 2.4, 5.4, 2.6, ["•  " + s for s in b], size=14, color=TEXT, spacing=1.35)

    sl = dk.slide("Next: final submission and defense",
                  "Next is the final submission: rewrite the report in my own words, record the demo, and practise the "
                  "live changes without AI. AI disclosure: Claude Code ran the retest, fixed the defects and drafted "
                  "these documents; the labels and data are mine.")
    dk.card(sl, L, 1.5, 7.4, 3.2)
    t(sl, L + 0.3, 1.75, 6.8, 0.4, "Before the final", size=17, bold=True, color=NAVY)
    t(sl, L + 0.3, 2.35, 6.8, 2.3, ["•  Rewrite the final report and slides in my own words",
                                     "•  Record the demonstration (DEMO_SCRIPT.md)",
                                     "•  Practise the live modifications (DEFENSE_NOTES.md)",
                                     "•  Personal-contribution declaration"], size=15, spacing=1.35)
    dk.card(sl, 8.25, 1.5, 4.45, 3.2)
    t(sl, 8.55, 1.75, 3.9, 0.4, "AI-assistance disclosure", size=17, bold=True, color=NAVY)
    t(sl, 8.55, 2.35, 3.9, 2.3, "Claude Code ran the retest, fixed the defects with tests, wrote the KPI and retest "
                                "scripts and drafted these documents. Labels and data are mine. Logged in "
                                "docs/ai_use_log.md.", size=14, color=MUTED, spacing=1.25)
    dk.save(OUT / "MuhamedIseni_Week6_Presentation.pptx", "Week 6: Final Verification")
    return dk.n


# ------------------------------------------------------------------ DRAFT final report
def final_report():
    ok, n = ok_steps()
    f = Form("Final Report (DRAFT)", when(2026, 12, 15))
    f.para([("ECS-609  ·  INTRODUCTION TO ARTIFICIAL INTELLIGENCE", True)], align=C, after=None)
    f.para([("Local Business Website-Lead Scorer", True)], align=C, before=Pt(18), after=None, size=18)
    f.para("Final Report  ·  DRAFT", align=C, after=None, size=13)
    f.para("Muhamed Iseni · 131939 · SEEU Tetovo · Fall 2026/2027", align=C, after=Pt(4))
    f.para([("Draft notes, AI-assisted (Claude Code). To be rewritten by the author in his own words before "
             "submission. Every number comes from a results file named next to it.", True)], align=C, after=Pt(12),
           size=10.5)

    def sec(title, rows=None, text=None):
        f.label(title, before=Pt(8), size=13)
        if text:
            f.para(text, color=DOC_NAVY)
        if rows:
            f.items("", rows)

    sec("1. Abstract", text=(
        "Finding local businesses that would buy a website takes hours of manual checking. This project ranks "
        "businesses from public listing and website facts and explains each score. A rule scorer I already used "
        "(the non-AI baseline) is compared with logistic regression trained on my own labels of 70 real businesses. "
        f"On 13 frozen test businesses opened once, the model was right on {TM['logreg']['correct']} and the rules on "
        f"{TM['baseline']['correct']} (balanced accuracy {f2(TM['logreg']['metrics']['balanced_accuracy'])} vs "
        f"{f2(TM['baseline']['metrics']['balanced_accuracy'])}); by a rule written before the test this is promising "
        "but not proven, because the 95% interval of the difference touches zero. The tool is used with the rule "
        "score shown next to the model and a human check of every lead."))
    sec("2. Problem and motivation", [("", "As a freelance web developer I open Maps listings and websites one by one "
        "to find businesses that need a website. Most are not worth contacting: they already have a good site, are a "
        "chain, or are too small. A ranked shortlist with reasons saves that time.")])
    sec("3. Target users and requirements", [
        ("User:", "one freelance web developer (me), doing local outreach in North Macedonia."),
        ("Functional:", "score one business or a CSV; reject invalid input with a clear message; explain every score; "
                        "rank a list."),
        ("Non-functional:", "under 1 s per lead, offline on a laptop, no personal data in the repository, "
                            "reproducible (fixed seeds, pinned versions), code I can explain.")])
    sec("4. Scope and exclusions", [("", "Out of scope: contacting businesses, finding contact details, scraping, "
        "writing messages, fetching websites live, judging how good a business is.")])
    sec("5. System architecture", [("", "input → validation (validate.py) → rule baseline (outreach_scoring.py) and, "
        "optionally, features (features.py) → model (model.py) → explanation and warnings (pipeline.py) → command line "
        "(cli.py) → human review. Exit codes: 0 scored, 1 file problem, 2 invalid input.")])
    arch = ROOT / "docs/weekly/week3/MuhamedIseni_Week3_Architecture_Diagram.png"
    if arch.exists():
        f.figure(arch, "architecture (Week 3)", 6.5)
    sec("6. Data and methodology", [
        ("Real data:", "70 businesses (B021–B090, 11 cities), public facts only, pseudonymous IDs; labelled by me with "
                       "rubric-v1: 40 good, 23 not, 7 unsure (unsure excluded)."),
        ("Split:", "frozen test set of 13 (9 good, 4 not), fixed on 30.11.2026 (tag tests-frozen-v1, sha256 in "
                   "MANIFEST.json); training set of 50 (31 good, 19 not)."),
        ("Other data:", "41 synthetic rows (seed 42, no labels) to test the rules and validation; 6 made-up demo rows."),
        ("Privacy:", "names and links only in data/private/, which is never committed.")])
    sec("7. Functional implementation", [("", "A command-line prototype: score (one business typed in), batch (a CSV "
        "→ ranked CSV + summary), demo. With --model logreg it adds the model's verdict and its three main reasons. "
        f"Final retest: {ok}/{n} README steps as expected from a fresh clone.")])
    sec("8. Non-AI baseline", [("", "baseline-v1: business strength (rating, reviews, category fit, completeness) and "
        "digital need (no website 95, social only 85, website 25 + failed checks, at most 75); opportunity = "
        "round(0.55 × strength + 0.45 × need); high ≥ 80, medium ≥ 65. As a classifier: good lead if ≥ 80. Six "
        "hand calculations match the code (results/manual_calc_check.csv).")])
    sec("9. AI component", [("", "Logistic regression (StandardScaler, C = 1.0, class_weight balanced) on 15 numeric "
        "features: rating, log reviews, recent review, photos, opening hours, chain, category fit, website, social "
        "only and five website checks. It outputs P(good lead); 0.5 is the cut-off. Each answer is explained by the "
        "three features with the largest coefficient × value. A depth-3 decision tree is a second model; an "
        "always-“good” dummy is the floor.")])
    sec("10. Experimental methodology", [
        ("Week 4:", "5-fold cross-validation repeated 10 times on the training set only (seed 42), with bootstrap "
                    "intervals; targets were committed before the first run."),
        ("Week 5:", "question, hypothesis and decision rule committed before the test set was opened (commit 4effac4); "
                    "one run on the 13 test businesses; paired bootstrap of the difference and exact McNemar test; "
                    "the script refuses to run twice."),
        ("Week 6:", "full retest from a fresh clone, defect log, regression tests, final KPI table.")])
    sec("11. Results and KPI evaluation")
    f.table(["Method", "CV bal. acc.", "CV F1", "CV AUC", "Test bal. acc.", "Test F1", "Test P@5", "Test correct"],
            cmp_rows(), widths=[1.9, 0.75, 0.6, 0.65, 0.85, 0.65, 0.7, 0.8], size=9.5)
    f.items("", [("Difference on the test set (LR − rules):", f"balanced accuracy {D['point']:+.2f}, 95% interval "
                  f"{D['ci95'][0]:.2f} to {D['ci95'][1]:+.2f}; {MC['a_right_b_wrong']} businesses only the model got "
                  f"right, {MC['b_right_a_wrong']} only the rules (McNemar p = {MC['p_value']})."),
                 ("Verdict (rule fixed in advance):", V["text"])])
    f.table(["ID", "KPI (target set before training)", "CV (W4)", "Test (W5) / measured", "Met"], kpi_rows(),
            widths=[0.45, 2.9, 1.0, 1.65, 0.95], size=9.5)
    f.figure(EXP / "fig_test_comparison.png", "comparison on the frozen test set", 6.5)
    sec("12. Error and failure analysis", [
        ("Rules:", "miss good leads that already have a website, because digital need is capped at 75 (B029, B069 "
                   "on the test set; 9 of 9 such leads in cross-validation)."),
        ("Model:", "no test errors, but known failures in cross-validation: sites that don't load (B075, B080), a thin "
                   "template passing every check (B078), old reviews (B021). B069 was right partly by luck: there is "
                   "no “broken site” feature."),
        ("Final retest:", "5 defects found and fixed (table below); the most important, DF-01, was the model counting "
                          "an unknown review date as “no recent review” without saying so.")])
    f.table(["ID", "Defect (before)", "Correction", "Retest"], [list(d) for d in DEFECTS],
            widths=[0.6, 2.9, 2.6, 0.8], size=9.5)
    sec("13. Privacy, ethics and human oversight", [
        ("Human oversight:", "every result ends with “check the listing and website yourself”; the tool never "
                             "contacts anyone; the final decision is always mine."),
        ("Privacy:", "public business facts and pseudonymous IDs only; the CLI refuses names, phones and links."),
        ("Fairness:", "the score is about website need, not business quality; small or new businesses can rank low "
                      "for reasons outside their control, so a low score is never shared or used against anyone.")])
    sec("14. Limitations", [
        ("Data:", "50 training and 13 test businesses, one region, one labeller whose rubric overlaps the features."),
        ("Features:", "website checks typed in by hand; no “broken site” feature; unknown review dates unseen in "
                      "training."),
        ("Outcome:", "“good lead” is my judgement; there is no sales outcome yet.")])
    sec("15. Conclusion and future work", [("", "The model ranked unseen businesses at least as well as my rules and "
        "fixed their main weakness (good leads with weak websites), but 13 test businesses cannot prove it. I will use "
        "the model with the rule score next to it and keep checking every lead. Next: a new test set of businesses I "
        "haven't seen, a “site is broken” feature, unknown dates in training, and real outcomes (who bought a site).")])
    sec("16. AI-use disclosure", [("", "Claude Code (Anthropic) was used to write most of the code, the tests and "
        "draft documents, to run the experiment and the final retest, and to draft this report; every action is "
        "logged in docs/ai_use_log.md. The problem, the labels, the data and the decisions are mine. "
        "TODO(Meti): confirm the accepted/verified columns.")])
    sec("17. References", [("", "scikit-learn, pandas, NumPy, SciPy, matplotlib (versions in requirements.txt); "
        "course materials ECS-609. TODO(Meti): add any other source you used.")])
    sec("18. Appendices", [("", "A: final test log (Final_Test_Log.xlsx). B: KPI table and invalid-input probe "
        "(results/final/). C: defect log with before/after output (DEFECTS.md). D: demonstration script. E: commits "
        "4effac4 (plan) → da040cd (code) → 7af0d6a (one test run) → " + SHA + " (final fixes).")])
    sec("Personal-contribution declaration", [("", "TODO(Meti): write this yourself.")])
    f.save(OUT / "MuhamedIseni_Final_Report_DRAFT.docx", rubric=False)


# ------------------------------------------------------------------ DRAFT final presentation
def final_presentation():
    ok, n = ok_steps()
    dk = Deck(FOOT + "  ·  Final (draft)")
    t = dk.text
    dk.title_slide("Local Business Website-Lead Scorer", "Final presentation (draft)",
                   "Muhamed Iseni · 131939 · ECS-609 Introduction to AI · SEEU Tetovo",
                   "DRAFT: rewrite these notes in your own words. My project ranks local businesses by how likely they "
                   "are to buy a website from me, and explains why.")

    sl = dk.slide("The problem: hours of checking, few good leads",
                  "I check businesses one by one. Most aren't worth it. I want a ranked shortlist with reasons.")
    for i, (h, b, c) in enumerate([("User", "Me: a freelance web developer doing local outreach in North Macedonia.",
                                    NAVY),
                                   ("Need", "“Which businesses should I contact first, and why?”", ORANGE),
                                   ("Out of scope", "Contacting anyone, scraping, contact details, writing messages, "
                                                    "live website fetching.", MUTED)]):
        x = L + i * 4.1
        dk.card(sl, x, 1.5, 3.85, 2.6)
        dk.dot(sl, x + 0.3, 1.82, c)
        t(sl, x + 0.65, 1.75, 3.0, 0.4, h, size=17, bold=True)
        t(sl, x + 0.3, 2.4, 3.3, 1.7, b, size=14, color=MUTED, spacing=1.2)

    arch = ROOT / "docs/weekly/week3/MuhamedIseni_Week3_Architecture_Diagram.png"
    sl = dk.slide("How it works", "Input is checked, scored by the rules and optionally by the model, explained, and "
                                  "always ends with a human check.")
    if arch.exists():
        dk.picture(sl, arch, L, 1.3, h=5.4)

    sl = dk.slide("Data: 70 real businesses, labelled by me",
                  "Public facts only, pseudonymous IDs. I labelled them with a fixed rubric. 13 were frozen as a test "
                  "set before any model was trained.")
    for i, (big, small, c) in enumerate([("70", "real businesses, 11 cities", NAVY),
                                         ("50", "training (31 good, 19 not)", ORANGE),
                                         ("13", "frozen test (9 good, 4 not), opened once", RED),
                                         ("0", "names or links in Git", GREEN)]):
        x = L + i * 3.06
        dk.card(sl, x, 1.5, 2.85, 2.3)
        t(sl, x + 0.3, 1.7, 2.3, 0.8, big, size=40, color=c, font="Cambria")
        t(sl, x + 0.3, 2.6, 2.3, 1.1, small, size=13, color=MUTED)

    sl = dk.slide("Rules vs AI", "The baseline is my existing rule scorer. The AI is logistic regression trained on "
                                 "my labels, explained by its three strongest reasons.")
    for i, (h, b, c) in enumerate([
            ("Rule baseline (non-AI)", ["opportunity = 0.55 × strength + 0.45 × need", "good lead if ≥ 80",
                                        "weakness: any website caps need at 75"], BLUE),
            ("Logistic regression (AI)", ["15 public features, trained on 50 labels", "good lead if P ≥ 0.5",
                                          "explains its top 3 reasons"], ORANGE)]):
        x = L + i * 6.15
        dk.card(sl, x, 1.5, 5.95, 3.0)
        dk.dot(sl, x + 0.3, 1.82, c)
        t(sl, x + 0.65, 1.75, 5.0, 0.4, h, size=17, bold=True)
        t(sl, x + 0.3, 2.4, 5.4, 2.0, ["•  " + s for s in b], size=15, color=TEXT, spacing=1.35)

    sl = dk.slide("Results: same data, same metrics",
                  "Cross-validation on the training set, then one run on the frozen test set. The model is ahead in "
                  "both.")
    dk.table(sl, L, 1.45, 12.1, ["Method", "CV bal. acc.", "CV F1", "CV AUC", "Test bal. acc.", "Test F1", "Test P@5",
                                 "Test correct"], cmp_rows(), [3.0, 1.3, 1.1, 1.1, 1.4, 1.1, 1.3, 1.8], size=13,
             highlight=3)
    dk.picture(sl, EXP / "fig_test_comparison.png", 1.6, 3.75, w=10.0)

    sl = dk.slide("Does the AI add value? Promising, not proven",
                  "I wrote the decision rule before opening the test set. The model wins on both metrics, but the "
                  "interval of the difference touches zero: only two businesses separate the methods.")
    for i, (big, small, c) in enumerate([(f"{D['point']:+.2f}", "balanced accuracy, AI minus rules", ORANGE),
                                         (f"{D['ci95'][0]:.2f} to {D['ci95'][1]:+.2f}", "95% interval: touches 0", RED),
                                         (f"{MC['a_right_b_wrong']} vs {MC['b_right_a_wrong']}",
                                          f"only-AI vs only-rules correct (p = {MC['p_value']})", NAVY)]):
        x = L + i * 4.1
        dk.card(sl, x, 1.5, 3.85, 2.1)
        t(sl, x + 0.3, 1.7, 3.3, 0.9, big, size=34, color=c, font="Cambria")
        t(sl, x + 0.3, 2.75, 3.3, 0.8, small, size=14, color=MUTED)
    dk.card(sl, L, 3.9, 12.1, 1.5, line=ORANGE)
    t(sl, L + 0.3, 4.1, 11.5, 1.2, [(("Decision: ", True), ("use the model as the main ranking, with the rule score "
                                                           "next to it and a human check of every lead.", False))],
      size=16)

    sl = dk.slide("Failure cases", "Where each method goes wrong, and what the final retest found.")
    for i, (h, b, c) in enumerate([
            ("Rules", "Miss good leads that already have a weak website (B029, B069 on the test set).", BLUE),
            ("Model", "Sites that don't load, thin templates, old reviews. B069 right partly by luck.", ORANGE),
            ("Final retest", "DF-01: an unknown review date counted as “no” without saying so. Now shown and "
                             "warned.", RED)]):
        x = L + i * 4.1
        dk.card(sl, x, 1.5, 3.85, 2.9)
        dk.dot(sl, x + 0.3, 1.82, c)
        t(sl, x + 0.65, 1.75, 3.0, 0.4, h, size=17, bold=True)
        t(sl, x + 0.3, 2.4, 3.3, 2.0, b, size=14, color=MUTED, spacing=1.2)

    sl = dk.slide("Final KPIs and testing", f"All targets met. Fresh-clone retest {ok}/{n} steps, "
                                            f"{tests_passed()} tests, {N_PASS}/{N_CASES} logged cases.")
    dk.table(sl, L, 1.45, 12.1, ["ID", "KPI", "Cross-val. (W4)", "Test (W5) / measured", "Met"], kpi_rows(),
             [0.7, 5.6, 1.7, 2.6, 1.5], size=12)

    sl = dk.slide("Ethics, privacy and limitations", "How I use it responsibly, and what is still weak.")
    for i, (h, b, c) in enumerate([
            ("Responsible use", ["Suggests only; I check every lead", "Never contacts anyone",
                                 "Public facts + IDs only; refuses names and links", "Score = website need, not "
                                                                                     "business quality"], GREEN),
            ("Limitations", ["13 test businesses, one region, one labeller", "Website checks typed by hand",
                             "No “broken site” feature", "No real sales outcome yet"], RED)]):
        x = L + i * 6.15
        dk.card(sl, x, 1.5, 5.95, 3.6)
        dk.dot(sl, x + 0.3, 1.82, c)
        t(sl, x + 0.65, 1.75, 5.0, 0.4, h, size=17, bold=True)
        t(sl, x + 0.3, 2.4, 5.4, 2.6, ["•  " + s for s in b], size=14, color=TEXT, spacing=1.35)

    sl = dk.slide("Conclusion and next steps", "Promising, used with care, and the next test needs new businesses.")
    dk.card(sl, L, 1.5, 7.4, 3.4)
    t(sl, L + 0.3, 1.75, 6.8, 0.4, "Next", size=17, bold=True, color=NAVY)
    t(sl, L + 0.3, 2.35, 6.8, 2.5, ["•  New test set of businesses I haven't seen", "•  “Site is broken” feature",
                                     "•  Unknown review dates in the training data",
                                     "•  Track real outcomes: who bought a website"], size=15, spacing=1.35)
    dk.card(sl, 8.25, 1.5, 4.45, 3.4)
    t(sl, 8.55, 1.75, 3.9, 0.4, "AI-assistance disclosure", size=17, bold=True, color=NAVY)
    t(sl, 8.55, 2.35, 3.9, 2.5, "Claude Code wrote most code, tests and drafts and ran the experiment and the retest. "
                                "The problem, labels, data and decisions are mine. Logged in docs/ai_use_log.md.",
      size=14, color=MUTED, spacing=1.25)
    dk.save(OUT / "MuhamedIseni_Final_Presentation_DRAFT.pptx", "Final presentation (draft)")
    return dk.n


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    screenshots()
    weekly_report()
    final_report()
    print("week 6 slides:", week6_presentation())
    print("final slides:", final_presentation())
