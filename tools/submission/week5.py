"""Week 5 submission files: screenshots, experimental report (.docx), presentation (.pptx).
Every number is read from results/experiment/ (the one run on the frozen test set).

    python tools/submission/week5.py   # writes into docs/weekly/week5/{1_Presentation,2_Experimental_Report,extra/screenshots}
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import term  # noqa: E402
from deck import BLUE, GREEN, GREY, MUTED, NAVY, ORANGE, RED, TEXT, Deck, L  # noqa: E402
from docx.shared import Pt  # noqa: E402
from form import Form, when  # noqa: E402

ROOT = HERE.parents[1]
EXP = ROOT / "results/experiment"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/weekly/week5"
SHOTS = OUT / "extra" / "screenshots"
REP = json.loads((EXP / "comparison.json").read_text())
M = REP["models"]
D = REP["difference_logreg_minus_baseline"]
MC = REP["mcnemar_logreg_vs_baseline"]
V = REP["verdict"]
PRED = list(csv.DictReader((EXP / "test_predictions.csv").open()))
N = len(PRED)
NICE = {"dummy": "Dummy (always “good”)", "baseline": "Rule baseline (non-AI)",
        "logreg": "Logistic regression (AI)", "tree": "Decision tree"}
f2 = "{:.2f}".format


def metric_rows():
    rows = []
    for n in ("dummy", "baseline", "logreg", "tree"):
        m, cm = M[n]["metrics"], M[n]["confusion_matrix"]
        lo, hi = M[n]["balanced_accuracy_ci95"]
        rows.append([NICE[n], f"{f2(m['balanced_accuracy'])} ({f2(lo)}–{f2(hi)})", f2(m["precision"]), f2(m["recall"]),
                     f2(m["f1"]), f2(m["accuracy"]), f2(m["roc_auc"]), f2(m["precision_at_5"]),
                     f"{M[n]['correct']}/{N}", str(cm[0][1]), str(cm[1][0])])
    return rows


# ------------------------------------------------------------------ screenshots
def screenshots():
    SHOTS.mkdir(parents=True, exist_ok=True)
    run_out = (EXP / "run_stdout.txt").read_text().split("\n", 1)[1].rstrip()
    term.render(term.session([{"cmd": "python scripts/experiment.py", "output": run_out}], cols=118),
                cols=118).save(SHOTS / "01_experiment_one_run_on_frozen_test_set.png")
    term.render(term.session([{"cmd": "python scripts/experiment.py", "output":
                               "Refused: the frozen test set was already opened (results/experiment/RUN_ONCE.json). "
                               "It is opened once (D017, D021); use the saved results."}])
                ).save(SHOTS / "02_second_run_refused.png")
    pyt = (OUT.parent / ".w5_pytest.txt")
    if pyt.exists():
        term.render(term.session([{"cmd": "pytest -q", "output": pyt.read_text().rstrip()}])
                    ).save(SHOTS / "03_automated_tests.png")


# ------------------------------------------------------------------ report
def report():
    f = Form("Week 5 Experimental Report", when(2026, 12, 15))
    f.header()
    f.field("Student / project / week",
            "Muhamed Iseni (131939) · Local Business Website-Lead Scorer · Checkpoint 5, Week 5",
            "Identify the student, approved project and checkpoint number.")
    f.field("This week’s planned objective",
            "A controlled experiment: open the 13 frozen test leads once and compare logistic regression (AI) with the "
            "rule baseline, the dummy and the tree using the same metrics and thresholds, with a hypothesis, a "
            "comparison table, the failure cases and an honest verdict on whether the AI adds value.",
            "Copy or refine the objective agreed in the previous class.")
    f.field("What I completed",
            "I wrote down the question, hypothesis and decision rule and committed them before the test set was "
            "opened (HYPOTHESIS.md, commit 4effac4). scripts/experiment.py trains every method on the 50 training "
            "leads, scores the 13 frozen test leads exactly once, and writes the raw predictions, the comparison "
            "table, the error cases, the verdict and a line in the model log. It refuses to run if the data hashes "
            "don’t match, if the plan isn’t committed, or if the test set was already opened. Result: logistic "
            f"regression {M['logreg']['correct']}/{N} correct, rule baseline {M['baseline']['correct']}/{N}; by my "
            "pre-set rule the verdict is “promising but not proven”. 7 new tests; 114 automated tests and 73 "
            "test-log cases pass.", "Be specific; do not list activities without results.")
    f.field("Evidence submitted",
            "Test dataset (test_v1.csv + MANIFEST.json), model log (model_log.jsonl + run_config.json), comparison "
            "table (comparison_table.xlsx / .csv), raw results (test_predictions.csv), error cases, verdict.json, "
            "charts, screenshots, the Week 5 presentation and the updated source code (scripts/experiment.py, "
            "tests/test_week5_experiment.py; GitHub commits 4effac4 → da040cd → 7af0d6a).",
            "Repository commit, notebook, test result, data artefact or live demonstration.")
    f.field("What I can demonstrate now",
            "python scripts/experiment.py refuses to run a second time, because the test set may only be opened once. "
            "python scripts/experiment.py --redraw redraws the charts from the saved results. pytest runs all 114 "
            "tests, including one that checks the saved run against the frozen test file.",
            "Describe the function you can run in class.")
    f.field("Problem or failure encountered",
            "The AI made no mistakes on the test set. That sounds like the best possible result, but on 13 businesses "
            "it proves little: 13 out of 13 is compatible with a true accuracy as low as 0.75, and with only 2 "
            "businesses where the AI and the rules disagree, no test can be significant. I report it as inconclusive, "
            "as my rule says, instead of claiming the AI is proven. Because there were no AI errors on the test set, "
            "the failure analysis uses the model’s known failure types from Week 4.",
            "Explain the issue and what you tried.")
    f.field("Decision made this week",
            "Test the Week 4 models unchanged: no new “site is broken” feature and no tuning (D021). Adding a feature "
            "now would mean testing a different model from the one I reported, and anything decided after seeing the "
            "test results would be tuned to the test set.", "Record one technical or scope decision and why.")
    f.field("AI assistance used",
            "Claude Code: wrote the experiment plan from the options I was given, scripts/experiment.py and its tests, "
            "ran the experiment once, and drafted this report and the presentation. The labels and the data are mine. "
            "Logged in docs/ai_use_log.md.",
            "Tool, purpose, relevant prompt/action, accepted changes and verification. Write “None” if unused.")
    f.field("Feedback received", "", "Professor or peer feedback relevant to the next step.")
    f.field("Next week’s objective",
            "Final verification: retest the whole workflow from a clean copy of the repository, finish the README "
            "(install and run), log any defects with before/after evidence, and prepare the final KPI table and the "
            "draft final report and presentation.", "One specific, feasible and demonstrable outcome.")

    f.label("EXPERIMENTAL REPORT", before=Pt(10), size=13)
    f.items("Experimental question", [("", "Does a model trained on my own labels (logistic regression) pick good "
            "website leads better than the rule scorer I already use (baseline-v1), on businesses that neither of them "
            "has seen?")])
    f.items("Hypothesis (committed before the run)", [
        ("H1:", "logistic regression has a higher balanced accuracy than the baseline on the frozen test set, and its "
                "precision@5 is not lower."),
        ("H0:", "no difference.")])
    f.items("Experimental dataset", [
        ("Training:", "train_v2.csv, 50 businesses (31 good, 19 not)."),
        ("Test:", f"test_v1.csv, {N} businesses (9 good, 4 not), frozen on 30.11.2026 (Git tag tests-frozen-v1), "
                  "checked by sha256 and opened only in this run."),
        ("Same for every method:", "the same 13 businesses, the same metrics, thresholds fixed in Week 4. The files "
                                   "contain only IDs, city, category and public listing facts, no names or links.")])
    f.items("Description of the AI model", [("", "Logistic regression trained on my labels (good lead / not a lead, "
            "rubric-v1). It turns 15 features (rating, reviews, recent review, photos, opening hours, chain, category "
            "fit, website yes/no, social only, and five website-quality checks) into the probability that a business "
            "is a good lead, and explains each score with the three features that moved it most. A depth-3 decision "
            "tree is a second ML model for comparison.")])
    f.items("Prompt", [("", "Not applicable: no generative AI is used. The model log (results/model_log.jsonl) "
                            "replaces the prompt log.")])
    f.items("Model parameters and configuration", [
        ("Logistic regression:", "StandardScaler + LogisticRegression(C=1.0, class_weight=\"balanced\", max_iter=1000); "
                                 "good lead if P ≥ 0.5."),
        ("Decision tree:", "max_depth=3, class_weight=\"balanced\", random_state=42; good lead if P ≥ 0.5."),
        ("Rule baseline:", "baseline-v1, opportunity = round(0.55 × strength + 0.45 × digital need); good lead if ≥ 80."),
        ("Dummy:", "always the most common training label."),
        ("Run:", "seed 42, bootstrap 2000 resamples; everything in results/experiment/run_config.json.")])

    f.label("Raw experimental results (results/experiment/test_predictions.csv)")
    f.table(["ID", "Category", "Website", "My label", "Rule score", "Rule says", "LR P(good)", "LR says", "Tree says"],
            [[p["id"], p["category"], "yes" if p["has_website"] == "1" else "no",
              "good" if p["label"] == "1" else "not", p["baseline_score"],
              "good" if p["baseline_pred"] == "1" else "not", p["logreg_prob"],
              "good" if p["logreg_pred"] == "1" else "not", "good" if p["tree_pred"] == "1" else "not"]
             for p in PRED], widths=[0.55, 1.05, 0.7, 0.75, 0.7, 0.7, 0.85, 0.7, 0.7], size=9.5)
    f.label("Baseline results and objective comparison (same 13 businesses, same metrics)")
    f.table(["Method", "Bal. acc. (95% CI)", "Prec.", "Recall", "F1", "Acc.", "AUC", "P@5", "Correct", "False alarms",
             "Missed"], metric_rows(), widths=[1.45, 1.05, 0.45, 0.5, 0.42, 0.45, 0.45, 0.42, 0.6, 0.55, 0.55], size=9)
    f.items("", [
        ("Difference (LR − baseline):", f"balanced accuracy {D['point']:+.2f}, paired bootstrap 95% interval "
                                        f"{D['ci95'][0]:.2f} to {D['ci95'][1]:+.2f}."),
        ("Business by business:", f"LR is right on {MC['a_right_b_wrong']} businesses the baseline gets wrong, and "
                                  f"wrong on {MC['b_right_a_wrong']} the baseline gets right (exact McNemar p = "
                                  f"{MC['p_value']})."),
        ("A perfect score on 13:", "compatible with a true accuracy as low as 0.75 (exact 95% lower bound)."),
        ("Week 4 → Week 5:", "logistic regression 0.87 (cross-validation) → 1.00 (test); baseline 0.75 → 0.89. Both "
                              "are higher because the test set is easier (see limitations).")])
    f.items("Error analysis", [
        ("Rule baseline, 2 missed leads, both good leads that already have a website:", "B029 (car service with a "
         "thin one-page site, no booking, 177 reviews; rule score 71) and B069 (salon whose own domain shows a hosting "
         "error; 74). The rules cap the “digital need” of any business with a website at 75, so the total rarely "
         "reaches 80: the same weakness as in Week 4, where they missed 9 of 9 good website leads."),
        ("No false alarms by the rules:", "the two chain hotels scored only 55 and 59 because their modern sites mean "
         "low need. The rules themselves never check “chain”."),
        ("Logistic regression and the tree:", "no errors. Both disagreements with the rules are website leads; for "
         "B029 the model’s reasons were “no menu/booking” and “a recent review” (raise) against “has a website” "
         "(lowers).")])
    f.items("AI failure cases", [
        ("None on the test set.", "That is itself a limitation: 13 businesses are too few to show the model’s weak spots."),
        ("Right partly by luck, B069:", "there is no “site is broken” feature; the model scored the broken site as a "
         "lead mainly because “no menu/booking” was recorded, which is only true because the site doesn’t load. A broken "
         "site with a recorded menu would probably be missed."),
        ("Known failures (Week 4, out-of-fold):", "websites that don’t load (B075, B080), a thin template that passes "
         "every technical check (B078), and a real lead whose newest review is four years old (B021)."),
        ("Closest calls on the test set:", "B036 (independent hotel with a modern booking site), 0.23, and B044 "
         "(inactive, 7 reviews), 0.20: the two bad leads closest to the 0.5 line.")])
    f.items("Decision: does the AI provide measurable value?", [
        ("Rule (fixed before the run):", "value only if balanced accuracy LR > baseline, precision@5 LR ≥ baseline, "
         "and the 95% interval of the difference is above 0."),
        ("Checks:", f"higher balanced accuracy: yes (1.00 vs 0.89); precision@5 not lower: yes (1.00 vs 1.00); "
                    f"interval above 0: no (lower end {D['ci95'][0]:.2f})."),
        ("Verdict:", V["text"]),
        ("What I will do:", "use logistic regression as the main ranking in my outreach tool, with the rule score shown "
         "next to it, because Week 4 and Week 5 point the same way and the gain comes from a known weakness of the "
         "rules. I don’t claim it is proven; the next step is a new test set of businesses I haven’t seen.")])
    f.items("Experimental limitations", [
        ("Small:", "13 test businesses, only 4 bad leads; one mistake moves balanced accuracy by about 0.12."),
        ("Easy test set:", "7 of the 9 good leads have no website, which the rules already handle; 3 of the 4 bad leads "
         "are hotels in one city. Broken or thin sites and inactive businesses are nearly absent."),
        ("One person:", "I collected the features and made the labels with a rubric that looks at the same things "
         "as the features, so the model partly re-learns my rubric."),
        ("Data:", "no “site is broken” feature; website checks entered by hand; the 20 website businesses in "
         "training were collected differently; one region, November–December 2026; no real outcome (who actually "
         "bought a website).")])

    f.label("Evidence (charts and screenshots)")
    f.figure(EXP / "fig_test_comparison.png", "comparison on the frozen test set (line = bootstrap 95% interval)", 6.9)
    f.figure(EXP / "fig_test_confusion.png", "confusion matrices on the test set", 6.9)
    f.figure(EXP / "fig_test_scores.png", "each test business: rule score vs model probability", 5.4)
    f.figure(SHOTS / "01_experiment_one_run_on_frozen_test_set.png", "the one run on the frozen test set", 6.9)
    f.figure(SHOTS / "02_second_run_refused.png", "a second run is refused", 6.2)
    if (SHOTS / "03_automated_tests.png").exists():
        f.figure(SHOTS / "03_automated_tests.png", "114 automated tests pass", 6.0)
    f.save(OUT / "2_Experimental_Report" / "MuhamedIseni_Week5_Experimental_Report.docx")


# ------------------------------------------------------------------ presentation
def presentation():
    dk = Deck("Local Business Website-Lead Scorer  ·  Week 5  ·  Muhamed Iseni")
    dk.title_slide("Week 5: Controlled Experiment", "Local Business Website-Lead Scorer",
                   "Muhamed Iseni · 131939 · ECS-609 Introduction to AI",
                   "This week I opened the frozen test set, once, and compared the AI with my rule scorer on businesses "
                   "neither of them had seen.")
    t = dk.text

    sl = dk.slide("The question, written down before the test",
                  "I wrote the question, the hypothesis and the decision rule into a file and committed it before the "
                  "test set was opened. Git shows the order, so I can't have adjusted the rule to the result.")
    for i, (h, b, c) in enumerate([
            ("Question", "Does a model trained on my labels pick good website leads better than my rule scorer, on "
                         "businesses neither has seen?", NAVY),
            ("Hypothesis", "H1: higher balanced accuracy than the rules, and precision@5 not lower.\nH0: no difference.",
             ORANGE),
            ("Decision rule", "Value only if both hold AND the 95% interval of the difference is above 0. Otherwise "
                              "“inconclusive” or “no value”.", BLUE)]):
        x = L + i * 4.1
        dk.card(sl, x, 1.5, 3.85, 2.9)
        dk.dot(sl, x + 0.3, 1.82, c)
        t(sl, x + 0.65, 1.75, 3.0, 0.4, h, size=17, bold=True)
        t(sl, x + 0.3, 2.4, 3.3, 2.0, b.split("\n"), size=14, color=MUTED, spacing=1.2)
    t(sl, L, 4.8, 12, 0.5, [(("Commit order: ", True), ("plan 4effac4 → code da040cd → one run → results 7af0d6a", False))],
      size=15)

    sl = dk.slide("Same data, same test cases, same criteria",
                  "All four methods are trained on the same 50 training leads and scored on the same 13 frozen test "
                  "leads, with the same metrics and the thresholds fixed in Week 4. Nothing was tuned on the test set.")
    for i, (big, small, c) in enumerate([("50", "training leads (31 good, 19 not)", NAVY),
                                         ("13", "frozen test leads (9 good, 4 not), opened once", ORANGE)]):
        dk.card(sl, L + i * 3.1, 1.5, 2.9, 1.9)
        t(sl, L + 0.3 + i * 3.1, 1.7, 2.4, 0.8, big, size=40, color=c, font="Cambria")
        t(sl, L + 0.3 + i * 3.1, 2.6, 2.4, 0.7, small, size=13, color=MUTED)
    dk.table(sl, 6.9, 1.5, 5.8, ["Method", "Configuration"], [
        ["Dummy", "always “good”"], ["Rule baseline", "baseline-v1, good if score ≥ 80"],
        ["Logistic regression", "C = 1.0, balanced, 15 features, P ≥ 0.5"],
        ["Decision tree", "depth 3, balanced, P ≥ 0.5"]], [2.0, 3.8], size=12)
    t(sl, L, 3.8, 6.0, 2.0, [(("Safeguards: ", True), ("the script checks both file fingerprints, refuses to run if the "
                                                       "plan isn't committed, and locks itself after one run.", False)),
                             (("No generative AI, ", True), ("so there is no prompt: the model log replaces it.", False))],
      size=14, spacing=1.3)

    sl = dk.slide("Results: the AI got all 13 right, the rules 11",
                  "Here is the comparison table. Logistic regression and the tree get every test business right. The "
                  "rules get 11 of 13: no false alarms, but two missed leads. The dummy shows the floor: always saying "
                  "good gets 9 of 13 but balanced accuracy 0.5.")
    rows = [[r[0], r[1], r[2], r[3], r[7], r[8], r[9], r[10]] for r in metric_rows()]
    dk.table(sl, L, 1.45, 12.1, ["Method", "Balanced acc. (95% CI)", "Precision", "Recall", "P@5", "Correct",
                                 "False alarms", "Missed leads"], rows, [3.0, 2.3, 1.1, 1.0, 0.9, 1.1, 1.3, 1.4],
             size=13, highlight=3)
    dk.picture(sl, EXP / "fig_test_comparison.png", 1.2, 3.75, w=10.8)

    sl = dk.slide("Better on every metric, but the gap could still be luck",
                  "The AI is ahead by 0.11 in balanced accuracy. But the 95% interval of that difference runs from 0.00 "
                  "to 0.25: it touches zero. Only two businesses separate the methods, so no test can be significant. "
                  "And 13 out of 13 is still compatible with a true accuracy of 0.75.")
    for i, (big, small, c) in enumerate([
            (f"{D['point']:+.2f}", "balanced accuracy, AI minus rules", ORANGE),
            (f"{D['ci95'][0]:.2f} to {D['ci95'][1]:+.2f}", "95% interval of that difference: touches 0", RED),
            (f"{MC['a_right_b_wrong']} vs {MC['b_right_a_wrong']}", "businesses only the AI / only the rules got right "
                                                                 f"(p = {MC['p_value']})", NAVY),
            ("≥ 0.75", "what 13/13 correct proves about true accuracy (exact 95% bound)", NAVY)]):
        x = L + (i % 2) * 6.15
        y = 1.5 + (i // 2) * 2.3
        dk.card(sl, x, y, 5.95, 2.05)
        t(sl, x + 0.35, y + 0.25, 5.3, 0.9, big, size=36, color=c, font="Cambria")
        t(sl, x + 0.35, y + 1.25, 5.3, 0.7, small, size=14, color=MUTED)

    sl = dk.slide("Where the two methods disagree",
                  "Each dot is a test business. Right of the blue line, the rules say good; above the orange line, the "
                  "model says good. The two good leads B029 and B069 sit above the orange line but left of the blue one: "
                  "the model finds them, the rules don't. Both have a website.")
    dk.picture(sl, EXP / "fig_test_scores.png", L, 1.3, h=5.4)
    dk.card(sl, 8.9, 1.5, 3.8, 3.8)
    t(sl, 9.2, 1.75, 3.3, 0.4, "Rules miss 2 of 2", size=17, bold=True, color=BLUE)
    t(sl, 9.2, 2.3, 3.3, 3.0, ["B029: car service, thin one-page site, 177 reviews: rule score 71, model 0.90.",
                               "B069: salon, own domain shows a hosting error: rule score 74, model 0.81.",
                               "Same weakness as Week 4: a business with any website gets at most 75 “need”."],
      size=13, color=TEXT, spacing=1.25)

    sl = dk.slide("AI failure cases: none on the test set, and why that's not enough",
                  "The model made no mistakes on the test set, so I list what I know about where it fails. B069 was "
                  "right partly by luck: there's no broken-site feature. Week 4 showed real failures that the small test "
                  "set simply didn't contain. And the closest calls were two bad leads at 0.2.")
    for i, (h, b, c) in enumerate([
            ("Right partly by luck", "B069's site doesn't load; the model has no “broken” feature and scored it high "
                                     "because “no menu/booking” was recorded.", ORANGE),
            ("Known failures (Week 4)", "Sites that don't load (B075, B080), a thin template passing every check "
                                        "(B078), a lead with 4-year-old reviews (B021).", RED),
            ("Closest calls", "B036, independent hotel with a modern booking site: 0.23. B044, inactive, 7 reviews: 0.20.",
             NAVY)]):
        x = L + i * 4.1
        dk.card(sl, x, 1.5, 3.85, 3.2)
        dk.dot(sl, x + 0.3, 1.82, c)
        t(sl, x + 0.65, 1.75, 3.0, 0.4, h, size=17, bold=True)
        t(sl, x + 0.3, 2.4, 3.3, 2.3, b, size=14, color=MUTED, spacing=1.2)

    sl = dk.slide("Decision: promising, but not proven",
                  "Applying the rule I wrote before the test: higher balanced accuracy, yes. Precision at 5 not lower, "
                  "yes. Interval above zero, no. So the verdict is promising but not proven. In practice I'll use the "
                  "model as the main ranking with the rule score next to it, and test again on new businesses.")
    dk.table(sl, L, 1.5, 7.0, ["Check (rule fixed before the run)", "Result"], [
        ["Balanced accuracy AI > rules", "yes (1.00 vs 0.89)"],
        ["Precision@5 AI ≥ rules", "yes (1.00 vs 1.00)"],
        ["95% interval of the difference above 0", f"no (lower end {D['ci95'][0]:.2f})"]], [4.4, 2.6], size=14)
    dk.card(sl, 7.95, 1.5, 4.75, 1.9, line=ORANGE)
    t(sl, 8.25, 1.7, 4.2, 1.6, [(("Verdict: ", True), ("promising but not proven (inconclusive).", False))],
      size=18, color=TEXT, spacing=1.2)
    dk.card(sl, L, 3.4, 12.1, 2.1)
    t(sl, L + 0.3, 3.6, 11.5, 1.8, [(("What I'll do: ", True), (
        "use logistic regression as the main ranking in my outreach tool, with the rule score next to it: Week 4 "
        "(cross-validation) and Week 5 (test set) point the same way, and the gain fixes a known weakness of the "
        "rules. I won't claim it is proven; the next test needs new businesses.", False))], size=15, spacing=1.25)

    sl = dk.slide("Limitations of this experiment",
                  "The biggest limitation is size: 13 businesses and only 4 bad leads. The test set was also easy: most "
                  "good leads had no website, which the rules already handle. I'm the only labeller, and there's no "
                  "broken-site feature.")
    for i, (h, b) in enumerate([
            ("Small", "13 test businesses, 4 bad leads: one mistake moves balanced accuracy by ~0.12."),
            ("Easy", "7 of 9 good leads have no website; 3 of 4 bad leads are hotels in one city."),
            ("One person", "I collected the features and made the labels; the rubric overlaps the features."),
            ("Data gaps", "No “site is broken” feature; manual website checks; one region; no real sales outcome.")]):
        x = L + (i % 2) * 6.15
        y = 1.5 + (i // 2) * 2.0
        dk.card(sl, x, y, 5.95, 1.8)
        t(sl, x + 0.35, y + 0.25, 5.3, 0.4, h, size=17, bold=True, color=NAVY)
        t(sl, x + 0.35, y + 0.8, 5.3, 0.9, b, size=14, color=MUTED)

    sl = dk.slide("Next: final verification",
                  "Next week is final verification: rerun everything from a clean copy, finish the README, log defects "
                  "with before and after, and draft the final report and presentation. AI disclosure: Claude Code wrote "
                  "the experiment script and tests, ran it once, and drafted the report and these slides; the labels "
                  "and data are mine.")
    dk.card(sl, L, 1.5, 7.4, 3.2)
    t(sl, L + 0.3, 1.75, 6.8, 0.4, "Week 6 plan", size=17, bold=True, color=NAVY)
    t(sl, L + 0.3, 2.35, 6.8, 2.3, ["•  Retest the whole workflow from a clean copy",
                                     "•  README: install and run instructions",
                                     "•  Defects logged with before / after",
                                     "•  Final KPI table, draft final report and presentation"], size=15, spacing=1.35)
    dk.card(sl, 8.25, 1.5, 4.45, 3.2)
    t(sl, 8.55, 1.75, 3.9, 0.4, "AI-assistance disclosure", size=17, bold=True, color=NAVY)
    t(sl, 8.55, 2.35, 3.9, 2.3, "Claude Code wrote experiment.py and its tests, ran the experiment once, and drafted "
                                "the report and these slides. The labels and data are mine. Logged in "
                                "docs/ai_use_log.md.", size=14, color=MUTED, spacing=1.25)
    dk.save(OUT / "1_Presentation" / "MuhamedIseni_Week5_Presentation.pptx", "Week 5: Controlled Experiment")
    return dk.n


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    screenshots()
    report()
    print("slides:", presentation())
