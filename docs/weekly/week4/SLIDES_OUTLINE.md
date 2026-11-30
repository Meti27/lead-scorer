# Week 4 — Slides outline

1. **Title**: Week 4: Results, Metrics and Evaluation · Muhamed Iseni · 131939
2. **Data now**: 50 labelled businesses in 7 cities (31 / 12 / 7 unsure). B001–B020 dropped as bad data. Frozen split: 30 train / 13 test (untouched until Week 5).
3. **Method**: 5-fold CV × 10 repeats on the training set only. Why the test set stays closed (D017).
4. **Models**: Dummy, rule baseline (≥ 80), logistic regression, depth-3 tree. No thresholds tuned (D018).
5. **Metrics and why**: the 73% base rate makes F1 misleading, so balanced accuracy is the headline. Precision because wrong leads cost me time. P@5 because that's how I'd use it.
6. **Targets (set before the run)**: T1–T7 from TARGETS.md. Point at the commit order.
7. **Results table**: the metrics table. *Screenshot 1 / fig_metrics_cv.png*
8. **Confusion matrices**: baseline 4 false alarms, LR 1 miss. *fig_confusion_cv.png*
9. **Targets vs measured**: all 7 met **on CV**, and the caveat: confirmed only after Week 5.
10. **What the model learned**: has website (−), chain (−), recent review (+). *fig_logreg_weights.png*
11. **Error analysis**: the 4 baseline misses (2 chains, 2 inactive) and the 1 model miss (B021, a 4-year-old review).
12. **Explanation for the user**: the CLI chain example, baseline 95 vs model 0.17, with the reasons. *Screenshot 4*
13. **Human oversight**: rank only → I check → correct the label → new data version, retrain, log.
14. **Fairness, privacy, ethics**: uneven cities and categories, names only in the private folder, not for bulk messaging.
15. **Limitations**: 30 rows, website quality can't be learned yet (4 sites, all labelled no), the rubric overlaps the features, one labeller, 14% unsure.
16. **Operational**: 0.45 ms per lead with the model. 100% of valid rows scored.
17. **Next (Week 5)**: one run on the frozen test set, comparison table, failure cases, an honest verdict.
18. **AI-assistance disclosure**: Claude Code wrote the split, models, evaluation, charts, tests and draft notes. I did the labelling, chose the decisions and wrote the final text.
