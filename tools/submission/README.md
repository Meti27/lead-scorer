# Submission builders

Scripts that turn the repo's results into the weekly submission files (reports, slides, screenshots).
They only read results that scripts in `scripts/` already produced; they never compute new numbers.

```bash
pip install python-docx python-pptx pillow openpyxl   # not in requirements.txt (submission only)
python tools/submission/week5.py   # writes into docs/weekly/week5/
```
- `form.py`: the Weekly Progress Form layout (taken from my Week 4 report; its content is removed first)
- `deck.py`: slide helpers in the Week 3–5 style
- `term.py`: draws **real** captured terminal output as a screenshot image
- `week5.py`: Week 5 screenshots, experimental report and presentation
