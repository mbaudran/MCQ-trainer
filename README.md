# MCQ trainer

A Claude skill that turns a course's slides into an **exam-prep page**: one HTML file that works offline in any browser.

- **Quizzes & open questions** tab: practice mode with instant feedback, an exam simulation scored with your exam's real marking (points per right answer, penalty per wrong one, grade out of 10 if you want), "Review my mistakes", accuracy per topic, and a notes drawer to look things up.
- **Open questions** written like exam questions, with model answers and a marking guide.
- **Theory cheatsheet** tab: one section per topic.

## Gold rules

1. **All four options are the same length**, so the right answer never stands out. The builder rejects a spec that gives answers away by length.
2. **Everything is reshuffled every round**: question order and option order.
3. **Everything asked is in the cheatsheet notes.** The builder flags any answer it can't find in the notes.

Questions test concepts, not memory of the slides.

## Install

**Claude Code, as a plugin:**
```
/plugin marketplace add mbaudran/MCQ-trainer
/plugin install mcq-trainer@mcq-trainer
```

**Claude Code, as a plain skill:**
```
git clone https://github.com/mbaudran/MCQ-trainer.git
cp -r MCQ-trainer/skills/exam-mcq-trainer ~/.claude/skills/
```
Then restart Claude Code. (Or clone it somewhere and symlink the folder into `~/.claude/skills/` so `git pull` updates it.)

**Claude.ai (web or desktop app):** zip the `skills/exam-mcq-trainer` folder and upload it in Settings → Capabilities → Skills. Code execution must be on.

## Use

Ask Claude something like *"Make me an exam prep page for Marketing, topics 1–4"*. It will:

1. Ask how many questions the exam has, and how much a right and a wrong answer are worth.
2. Look for your slides. If material is missing for a topic, it asks you to drop everything for the subject (slides, PDFs, notes, past exams).
3. Write the notes and questions, build the page with `build.py`, test it in a headless browser (`check.mjs`), and give you the file.

## Requirements

- Python 3.8+ (`build.py`, no extra packages). `python-pptx` and `pdftotext` (poppler) for reading slides and PDFs.
- Optional, for the browser check: Node.js and `npm i playwright`.

## Files

| File | What it is |
|---|---|
| `skills/exam-mcq-trainer/SKILL.md` | The instructions Claude follows |
| `template.html` | The page, with placeholders for the content |
| `build.py` | Validates a spec (fair options, wording, notes coverage, scoring) and fills the template |
| `check.mjs` | Headless-browser smoke test: practice, full exam, reshuffle, saved mistakes |
| `example_spec.json` | A complete example spec |
