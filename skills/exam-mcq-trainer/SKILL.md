---
name: exam-mcq-trainer
description: Build a final-exam prep page (red-tab newspaper booklet; Quizzes & open questions tab with practice / exam simulation / review my mistakes, score panel, topic filters, notes drawer and an open-question bank with model answers; Theory cheatsheet tab) from a course's slides, as one HTML file that works offline (also published as an artifact when the artifacts tools are available). Use when the user asks for MCQs, a quiz, practice questions, a mock exam, exam prep, or a study page with MCQs and a cheatsheet, for any course or topics.
---

# Exam prep page (MCQ + open questions + cheatsheet)

`template.html` is a finished exam prep page with its content swapped for placeholders. Don't restyle it: every course's prep page should look and behave the same. You write only the content, in one JSON spec, and `build.py` fills the template.

## Gold rules (never break these)

1. **All four options are the same length.** Keep them within about ±25% of each other, so the correct one never stands out as the longest or the most detailed (or as the shortest). The builder enforces this.
2. **Everything is reshuffled each time the user restarts.** Question order and option order change on every new round, mode switch, topic change and page load. The template already does this in `build()`, and `check.mjs` tests it. Never add a fixed order or a seed.
3. **Everything asked is in the cheatsheet notes.** Every question's answer, and every fact it relies on (definitions, numbers, names, articles, cases), must be in the theory section of its topic, in words a student would recognise. Then the notes drawer can always answer it. The builder flags questions whose answer it can't find in the notes. Check each one, and add the missing fact to the notes (or drop the question). Don't just reword it to get past the check.

## Steps

1. **Ask about the exam first, before writing anything.** Use AskUserQuestion. Skip only the questions the user has already answered in this conversation:
   - **How many questions is the exam?** (the number of MCQs, plus any open questions)
   - **How much is a correct answer worth, and how much is taken off for a wrong one?** (for example +1 / −0.33, or +0.5 / 0; also ask whether the grade is out of 10)
   - **Which topics are on the exam?** Ask only if they're unknown. A "joker" or backup topic gets its own topic chip labelled "(joker)".
   Use exactly the topics the user chose.
2. **Find the sources.** Look in the course folder the user points to (ask if you don't know it) for `.pptx`, `.pdf`, `.docx`, `.html`, `.md`, and in files they attached. Decks are often still in `~/Downloads` (on macOS, search with `mdfind -name`). iCloud files can fail with "Resource deadlock avoided": skip them and tell the user.
   **If you don't have the material for every chosen topic, stop and tell the user.** Name the topics that are missing material, and ask them to drop everything for the subject into the chat or the course folder: slides, PDFs, notes, past exams, and the exam format or rules. Don't write questions from general knowledge to fill the gap: the page is only useful if it matches what their course teaches.
3. **Extract the text with slide numbers** into the scratchpad. Use python-pptx for slides (shapes, grouped shapes, tables, notes) and `pdftotext -layout` for PDFs. Every question, answer and cheatsheet line must come from this text.
4. **Write the spec** (`<Course>_MCQ_spec.json` in the course folder). The full format is in the `build.py` docstring, and `example_spec.json` is a complete Technoethics example.
   - `questions`: about 4× the exam's MCQ count, spread by how much material each topic has (fewer for the joker).
   - `open`: 1–2 per topic, written like exam questions. Each has a prompt with (a)/(b)/(c), a model answer, and a `<p class="kbd">Marking guide…</p>` line.
   - `theory.sections`: one per topic, and it must contain everything the topic's questions ask (gold rule 3). Write the notes first, then the questions from the notes. The `key` must equal the topic key (the notes drawer opens it). Use `<div class="cols">` with two `<div>` columns. Use tables (add `class="stack"` for ones with 3+ columns), `.trap` boxes for exam traps, `.flow` chains (`<span>A</span><i>→</i><span>B</span>`) and `ul.tight` lists.
   - `theory.scope_html`: the exam format, and each topic with its decks and slides.
   - Scoring, from the answers in step 1: `sim_n` = the number of MCQs in the exam, `right` = points per correct answer, `wrong` = points taken off per wrong answer (0 = no penalty). `outof` is the grade scale: `sim_n*right` shows raw points, and `10` shows a grade out of 10 (net points are rescaled). Explain the marking in `side_note`, including how many right answers it takes to pass.
5. **Build:** run `python3 ~/.claude/skills/exam-mcq-trainer/build.py spec.json "<course folder>/<Course>_Exam_Prep.html"`. Fix every ERROR and every WARN you can, then rebuild. The builder rejects a spec when the correct option is the longest in more than 32% of questions (a fair spec has about 25%), or when more than 5% of questions use slide-recall wording. Run `build.py spec.json` with no output file to check a spec without building it.
6. **Check it runs:** copy `check.mjs` into a scratch folder that has `playwright` installed (`npm i playwright`; Node resolves it next to the script), then run `node check.mjs <abs html path> <scratch>/shot` there. It finds the installed headless shell on its own (`CHROME=` overrides). It answers a question, runs a full exam simulation, and checks the grade and that saved mistakes survive a reload. It must print `errors: [] | fails: []` and exit 0. Look at the four screenshots (`_quiz`, `_notes`, `_exam`, `_theory`).
7. **Deliver.** The built HTML file works offline in any browser, and it's the result. If the Claude artifacts tools are available (`publish_files`), also publish it: read the artifacts `guide` "pages" topic first (once per session), then `publish_files` with `index.html` set to the built file, a title of "<Course> final exam prep", and icon `quiz`. To update it later, rebuild and republish with the slug and base_version. Give the user the link, or the file path if there's no artifact.

## Question style

- 4 options, one correct. `a` is the 0-based index; options are shuffled at runtime.
- **Test concepts, not memory of the slides.** The exam is about understanding. Don't write "according to the course", "in the slides" or "what does the course call…", and don't ask about comparison-table cells, class activities or principle→benefit lists. Ask about the idea itself, or give a scenario to apply it to. The source still goes in `s`.
- **Options of similar length and grammar,** within about ±25% of each other. The correct one must not be the longest or most detailed. If the builder flags this, fix it by shortening the correct option or giving the distractors equal detail. Don't overcorrect so that the correct option is always the shortest: that gives answers away too.
- Distractors are real concepts from the same course (authentication vs authorization, pseudonymisation vs anonymisation), never joke options.
- No "all/none of the above".
- Mix question types: definitions, "which example is…", short scenarios ("A company…, which measure…?"), "which is NOT…", paired-concept distinctions, and numbers and names from course cases.
- `e`: 1–2 plain sentences on why it's right (and why the tempting distractor is wrong). `s`: the exact source, e.g. `Deck 5, slide 29`. The page shows it in brackets after the explanation.
- Topic keys are short (`pers`, `anon`, `sec`, `threats`); ids go in blocks per topic (101…, 201…).
- The `store` key is unique per course (e.g. `teth_prep_v1`), so saved progress doesn't mix between courses. Saved mistakes are keyed by question `id`, so never reuse or renumber ids when you update a spec: add new ones instead.
