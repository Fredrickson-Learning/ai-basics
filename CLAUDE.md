# AI Basics course: rules for every session

This repo holds the AI Basics course for Fredrickson staff. The live site is built from `main`.

## Read the course plan first

The course plan is the one source of truth: audience, lessons and their status, settled decisions and the work queue. It lives outside this repo because the repo is public, so it doesn't load on its own.

Before you do anything else in a session, read the whole plan from this path:

`%USERPROFILE%/OneDrive - Fredrickson Learning/Documents/executive-assistant-repo/ai-basics-planning/COURSE-PLAN.md`

`%USERPROFILE%` is the Windows home folder of whoever is signed in.

If the file is missing, say so and stop.

## Start every session the same way

1. Take the top open item in the plan's work queue, unless the user names another job. Say which item you're on in one line.
2. Check the lesson's status in the plan before you change the lesson. Change a lesson's look only when its status is "Content locked" or later. If the user asks for look work on an open lesson, say so in one line and ask whether to go ahead.

## Keep two copies of the course

The repo root holds two copies of the course. Never make a third copy or a draft file.

- `preview.html` is the working copy. Make every course change in this file. ChatGPT edits it too, and pushes its changes straight to `main`. The file has a noindex tag, so search engines skip it. It saves learner progress under its own storage keys, which start with "ai-basics-preview:", so progress in the working copy stays apart from the live course.
- `index.html` is the live copy that staff see at the main course link. Change it only when you publish.

Run `git fetch` before you start, and start each branch from `origin/main`, because ChatGPT may have pushed new changes.

The course editor (`new-look/editor/edit_copy.py`) still saves to `index.html`, the live copy. Don't use the editor to change the course until it saves to `preview.html`. The style guide builder (`new-look/make_style_guide.py`) also still reads `index.html`.

### Publish the working copy

Publish only when the user says so. Then follow these steps in order:

1. Check every fact about models, plans and products in `preview.html` against the vendor's own pages.
2. Copy `preview.html` into `index.html`.
3. In `index.html`, delete the noindex tag (`<meta name="robots" content="noindex,nofollow">`) and remove "ai-basics-preview:" from the start of every storage key. Leave `preview.html` as it is.
4. Commit on its own branch. Put the date you checked the facts in the commit message.
5. Merge to `main` only with the user's OK.

## Work on one change at a time

- Make one branch per change. Merging to `main` deploys the live site, so nothing goes to `main` without the user's OK.
- After a branch is merged, delete the branch and its worktree, with the user's OK.
- This repo and its live site are public. Never commit client names, the course plan, handoff notes or review files. The `.gitignore` blocks those files. Never force-add one.
- To preview the course, start the server in `.claude/launch.json`. It runs on port 8765. The working copy is at `/preview.html`.

## Write and check the course content

- Load the `clear-copy` skill before you write or edit learner copy.
- Write learner copy at an 8th-grade reading level, in active voice.
- Use literal words. Don't use idioms or metaphors, and don't describe tools as people.
- A comparison the course teaches on purpose, such as working memory in Lesson 2 Part 1, is listed in `copy-lint-allow.txt` with its reason. The course defines it once and says where the comparison stops. Don't remove it as a metaphor.
- Never use client names or client data. Worked cases use Dana or Acme.
- Don't add warm-up questions.

## Write in a warm, spoken tone (pilot)

As of Dec 12, 2026, this tone is a pilot on Lesson 2 Part 1 only. Use it in other parts only after the user says so.

Write the way a colleague talks a learner through the work. Every rule above still applies: the 8th-grade reading level, active voice, literal words, no idioms or metaphors, no tools described as people, no warm-up questions and every clear-copy ban.

- **Talk to the learner as "you."**
- **Use contractions,** such as "you'll," "don't" and "here's." Use the curly apostrophe (’), like the rest of the course.
- **Say "let's" for a step you and the learner take together,** such as "Let's look at what the app sends." Use it once or twice in a part, not at the start of every paragraph.
- **Open each part with one sentence** that tells the learner what the part is about. Put this sentence in the first paragraph under the part heading, never in the heading's grey line. Example: "When you prompt AI, your prompt is only one part of the context that helps the model decide how to respond."
- **End each part with a short recap,** two or three sentences long, just before the Key point. Say what the learner can now do. Don't repeat the Key point word for word.
- **Make the text warm by talking to the learner, not by praising them.** Don't add "Great job," exclamation marks or jokes.

## End every session the same way

1. Update the course plan:
   - Add each new decision under its heading, with who decided and the date.
   - Rewrite or delete any decision a new one replaces. Don't add "(Changed ...)" notes.
   - Mark finished queue items done, and add new items in order.
   - Change any lesson status that moved.
2. Keep the handoff note short: what changed, what's next and open questions. Point to the plan for decisions. Don't copy the decisions list into the note.
