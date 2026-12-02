# Week 4 — Slides outline

1. **Title**: Week 4: Results, Metrics and Evaluation · Muhamed Iseni · 131939
2. **Data now**: 70 labelled businesses in 11 cities (40 / 23 / 7 unsure). B001–B020 dropped as bad data. Frozen test: 13 rows (untouched until Week 5). Training v2: 50 rows.
3. **Method**: 5-fold CV × 10 repeats on the training set only. Why the test set stays closed (D017).
4. **Models**: Dummy, rule baseline (≥ 80), logistic regression, depth-3 tree. No thresholds tuned (D018).
5. **Metrics and why**: the base rate (62% good in training v2) makes F1 misleading, so balanced accuracy is the headline. Precision because wrong leads cost me time. P@5 because that's how I'd use it.
6. **Targets (set before the run)**: T1–T7 from TARGETS.md. Point at the commit order.
7. **Results table (run 2)**: LR balanced accuracy 0.87 vs baseline 0.75; ROC-AUC 0.93 vs 0.77. *Screenshot 1 / fig_metrics_cv.png*
7b. **Run 1 → run 2**: run 1 showed the model couldn't judge websites (4 sites, all labelled no). I added 20 website businesses to training only, and the site features now carry weight. This is the correction loop working.
8. **Confusion matrices**: the baseline misses all 9 good leads that have a website. LR: 2 false alarms, 5 misses. *fig_confusion_cv.png*
9. **Targets vs measured**: all 7 met **on CV**, and the caveat: confirmed only after Week 5.
10. **What the model learned**: has website (−), no menu/booking (+), chain (−), recent review (+), outdated / not mobile / no HTTPS (+). *fig_logreg_weights.png*
11. **Error analysis**: baseline = chains, inactive, every website lead. LR = broken or dead sites (no feature for it), thin templates, B021 (D019: reviews are rare in MK).
12. **Explanation for the user**: the CLI chain example, baseline 95 vs model 0.10, with the reasons. *Screenshot 4*
13. **Human oversight**: rank only → I check → correct the label → new data version, retrain, log.
14. **Fairness, privacy, ethics**: uneven cities and categories, names only in the private folder, not for bulk messaging.
15. **Limitations**: 50 training rows, no broken-site feature, the rubric overlaps the features, one labeller, the website batch over-represents sites.
16. **Operational**: 0.53 ms per lead with the model. 70/70 pilot rows scored.
17. **Next (Week 5)**: one run on the frozen test set, comparison table, failure cases, an honest verdict.
18. **AI-assistance disclosure**: Claude Code wrote the split, models, evaluation, charts, tests and draft notes. I did the labelling, chose the decisions and wrote the final text.
