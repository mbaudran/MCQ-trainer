<div align="center">

<img src=".claude-plugin/icon.png" alt="" width="96">

# MCQ trainer

**Turn your course slides into an exam-prep page you actually want to study with.**

A [Claude](https://claude.com) skill that reads a course's slides and builds a single HTML page:<br>
MCQ practice, an exam simulation with your real marking, open questions with model answers, and a cheatsheet.

![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-D97757)
![Claude.ai skill](https://img.shields.io/badge/Claude.ai-skill-D97757)
![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-3776AB?logo=python&logoColor=white)
![One HTML file](https://img.shields.io/badge/output-one%20HTML%20file-555)
![Works offline](https://img.shields.io/badge/works-offline-555)
![Light and dark](https://img.shields.io/badge/theme-light%20%C2%B7%20dark-555)

```
/plugin marketplace add mbaudran/MCQ-trainer
/plugin install mcq-trainer@mcq-trainer
```

<img alt="Demo: answering practice questions with instant feedback, looking up an answer in the notes drawer, starting an exam simulation, then reading the theory cheatsheet" src="docs/demo.gif" width="760">

**[Download the example page](https://github.com/mbaudran/MCQ-trainer/raw/main/docs/example/index.html)** (a Git basics course) and open it in your browser.

</div>

---

## Why

Most AI-made quizzes are easy to game: the right answer is the longest one, the order never changes, and half the questions ask about things you never studied. **MCQ trainer** builds practice that feels like the real exam, and it **refuses to build** a page that gives answers away.

- 🎯 **Fair questions**: all four options are the same length, so you can't guess by shape
- 🔀 **Reshuffled every round**: question order and option order change each time you restart
- 📒 **Everything is in the notes**: every answer can be found in the cheatsheet
- 🧮 **Your real marking**: points per right answer, penalty per wrong one, grade out of 10
- 🧠 **Concepts, not slide recall**: no "according to slide 12" questions
- 📴 **One file, offline**: no account, no server, your progress is saved in the browser

---

## What you get

### 1. Practice with instant feedback

Pick topics, answer, and see why each answer is right or wrong, with the exact source. Your accuracy per topic builds up as you go.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/quiz-dark.png">
  <img alt="Practice mode: a question with the correct answer highlighted, the explanation and its source, and the score panel with accuracy by topic" src="docs/screenshots/quiz.png" width="760">
</picture>
</p>

### 2. Stuck? Look it up in the notes

The notes drawer opens on the question's topic, with words from the question ready to search. Questions you looked up are saved to **Review my mistakes**, so you answer them later from memory.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/notes-dark.png">
  <img alt="A wrong answer, with the notes drawer open on the Branches and merging section" src="docs/screenshots/notes.png" width="760">
</picture>
</p>

### 3. Exam simulation with your real marking

The same number of questions as your exam, no feedback until you finish, blanks allowed, and the grade calculated the way your exam is marked (e.g. +1 / −0.25, out of 10). Then you review every miss.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/exam-dark.png">
  <img alt="Exam simulation result: 7.08 out of 10, with 9 right, 2 wrong, 1 blank, and a review of the missed questions" src="docs/screenshots/exam.png" width="760">
</picture>
</p>

### 4. A cheatsheet for every topic

Two-column notes with tables, step-by-step flows and **Trap** boxes for the classic exam mistakes. Every question on the page is answered here.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/theory-dark.png">
  <img alt="Theory cheatsheet: Branches and merging, with command tables, a fast-forward vs merge commit table and a Trap box" src="docs/screenshots/theory.png" width="760">
</picture>
</p>

### 5. Open questions with model answers

Written like real exam questions, with (a)/(b)/(c) parts. Answer on paper, then open the model answer and mark yourself with the marking guide.

### 6. Works on your phone

<p align="center">
<img alt="The quiz on a phone screen" src="docs/screenshots/mobile.png" width="300">
</p>

---

## Gold rules

These are enforced by the builder, not just suggested:

| Rule | How it's enforced |
|---|---|
| **All four options are the same length** (±25%) | `build.py` fails if the correct option is the longest in more than 32% of questions (a fair spec has about 25%) |
| **Everything is reshuffled every round** | The page shuffles on every restart; `check.mjs` plays several rounds and fails if they match |
| **Everything asked is in the cheatsheet** | `build.py` lists any answer it can't find in the notes, to fix before publishing |
| **Concepts, not slide recall** | `build.py` fails if more than 5% of questions say "according to the course" or similar |

---

## Installation

### Claude Code, as a plugin (recommended)

```
/plugin marketplace add mbaudran/MCQ-trainer
/plugin install mcq-trainer@mcq-trainer
```

You get updates with `/plugin marketplace update mcq-trainer`.

### Claude Code, manually

```bash
git clone https://github.com/mbaudran/MCQ-trainer.git ~/MCQ-trainer
ln -s ~/MCQ-trainer/skills/exam-mcq-trainer ~/.claude/skills/exam-mcq-trainer
```

### Claude.ai (web or desktop app)

Zip the `skills/exam-mcq-trainer` folder and upload it in **Settings → Capabilities → Skills**. Code execution must be on.

**Requirements:** Python 3.8+ (standard library only). For reading slides and PDFs: `python-pptx` and `pdftotext` (poppler). Optional, for the browser check: Node.js and `npm i playwright`.

---

## Usage

Ask Claude something like:

> *Make me an exam prep page for Marketing, topics 1 to 4. The slides are in ~/Documents/Marketing.*

Claude will:

1. **Ask about your exam**: how many questions, and how much a right and a wrong answer are worth.
2. **Read your material.** If something is missing for a topic, it stops and asks you to drop everything for the subject (slides, PDFs, notes, past exams). It doesn't invent content to fill the gap.
3. **Write the notes, then the questions from the notes**, about 4× as many MCQs as your exam has.
4. **Build and test the page**: `build.py` checks the gold rules, and `check.mjs` plays it in a headless browser.
5. **Give you the file.** Open it in any browser, on any device. In Claude.ai it's also published as an artifact you can share.

---

## How it works

| File | What it is |
|---|---|
| [`SKILL.md`](skills/exam-mcq-trainer/SKILL.md) | The instructions Claude follows |
| [`template.html`](skills/exam-mcq-trainer/template.html) | The page, with placeholders for the content |
| [`build.py`](skills/exam-mcq-trainer/build.py) | Checks a spec (fair options, wording, notes coverage, scoring) and fills the template |
| [`check.mjs`](skills/exam-mcq-trainer/check.mjs) | Browser test: practice, full exam, reshuffle, saved mistakes |
| [`example_spec.json`](skills/exam-mcq-trainer/example_spec.json) | A complete example spec (Git basics) |

Claude writes only the content, as one JSON spec. You can also run the builder yourself:

```bash
python3 skills/exam-mcq-trainer/build.py my_spec.json            # check only
python3 skills/exam-mcq-trainer/build.py my_spec.json page.html  # check and build
```

```
Per topic: {'commit': 9, 'branch': 9, 'remote': 9, 'conflict': 7} · total 34 · open 4
Correct option longest: 18% · shortest: 11% (fair ≈ 25%) · recall-worded: 0
Built page.html
```

---

## License

[MIT](LICENSE)
