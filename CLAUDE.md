# AI Basics course: rules for every session

This repo holds the AI Basics course for Fredrickson staff. The live site is built from `main`.

## Read the course plan first

The course plan is one source of truth, split into three short files. They live outside this repo because the repo is public, so they don't load on their own. All three are in this folder:

`%USERPROFILE%/OneDrive - Fredrickson Learning/Documents/executive-assistant-repo/ai-basics-planning/`

`%USERPROFILE%` is the Windows home folder of whoever is signed in.

- `COURSE-PLAN.md` holds the lesson status and the work queue. Before you do anything else in a session, read all of it.
- `DECISIONS.md` holds the audience, the outline, the objectives and every settled decision, with who decided and the date. Read the parts your queue item needs.
- `QUESTIONS.md` holds every open question, grouped by who answers it. Read it before you ask the user anything.

If `COURSE-PLAN.md` is missing, say so and stop.

## Start every session the same way

1. Take the top open item in the work queue whose owner is "none" and that doesn't wait on someone else, unless the user names another job. Say which item you're on in one line.
2. Before you start, write your session name and branch in the item's `Owner:` field. Each item has one owner. If you stop before the item is done, set the owner back to "none" and say what is left.
3. Work in your own worktree. The main folder stays on `main`.
4. Check the lesson's status in the plan before you change the lesson. Change a lesson's look only when its status is "Content locked" or later. If the user asks for look work on an open lesson, say so in one line and ask whether to go ahead.
5. Before you ask the user a question, check `QUESTIONS.md`. If the question is there and still has no answer, don't ask it again. Say in one line that it's waiting there, and work on what it doesn't block. If it isn't there, add it under the person who answers it. Ask the user directly only when the question blocks your work.

## Sign off lessons one at a time

- Run one session per lesson, one at a time, in this order: Lessons 1 to 5, then the Skill Check. Each session edits only that lesson in `preview.html`.
- Emily gives the official sign-off on each lesson. Record feedback from Mark, Robin, Zach and Heather as gathered. Only her sign-off changes a lesson's status.

## Keep two copies of the course

The repo root holds two copies of the course. Never make a third copy or a draft file.

- `preview.html` is the working copy. Make every course change in this file. ChatGPT edits it too, through its own pull requests. The file has a noindex tag, so search engines skip it. It saves learner progress under its own storage keys, which start with "ai-basics-preview:", so progress in the working copy stays apart from the live course.
- `index.html` is the live copy that staff see at the main course link. Change it only when you publish.

Run `git fetch` before you start, and start each branch from `origin/main`, because other sessions and ChatGPT may have merged new changes.

The course editor (`new-look/editor/edit_copy.py`) saves to `preview.html`, and the style guide builder (`new-look/make_style_guide.py`) reads it.

### Publish the working copy

Publish only when the user says so. Then follow these steps in order:

1. Check every fact about models, plans and products in `preview.html` against the vendor's own pages.
2. Copy `preview.html` into `index.html`.
3. In `index.html`, delete the noindex tag (`<meta name="robots" content="noindex,nofollow">`) and remove "ai-basics-preview:" from the start of every storage key. Leave `preview.html` as it is.
4. Set up xAPI in `index.html`. In `const XAPI`, set `endpoint`, `key` and `secret` to the live LRS values, and set `version` to the publish date, such as "2026-12-21". The user pastes the keys. Claude never types them. Ask the user to confirm that the key's "Write xAPI Permission" is on and its "Read xAPI Permission" is off, because anyone who opens the page can read the key. If the live LRS isn't ready, set `endpoint`, `key` and `secret` to empty strings (`""`) in `index.html`, and the course sends nothing. `index.html` must never keep the test LRS values. Leave `preview.html` as it is, pointing at the test LRS.
5. Commit on its own branch. Put the date you checked the facts in the commit message.
6. Open a pull request. The user merges it in GitHub.

## Label unsettled details as open questions

Start a note about an unsettled detail with "Open question." or "Open questions." and say what to do for now. Each open question goes on an AI Governance Committee meeting agenda. An open question never blocks the course, so don't list it as waiting on a person.

## Work on one change at a time

- Make one branch per change. Merging to `main` deploys the live site, so nothing goes to `main` without the user's OK.
- Before you open a pull request, run `/code-review --include-nits` on the branch. Fix what it finds, or tell the user why you left a finding.
- You can't merge to `main`. `.claude/settings.json` blocks the merge commands, and a GitHub ruleset on `main` refuses every push that doesn't come through a pull request. The user merges each pull request in GitHub. Don't remove or work around these rules.
- At the start of every session, clean up merged work on this computer without asking. In the main folder, run `git fetch --prune` and `git pull --ff-only`. Then, for each branch other than `main` that `git branch --merged main` lists, remove its worktree with `git worktree remove` (never `--force`) and delete the branch with `git branch -d` (never `-D`). Git refuses both when work would be lost, so skip anything git refuses. List what you deleted. Ask before you delete any other branch or worktree.
- This repo and its live site are public. Never commit client names, the three course plan files, handoff notes or review files. The `.gitignore` blocks those files. Never force-add one.
- To preview the course, start the server in `.claude/launch.json`. It runs on port 8765. The working copy is at `/preview.html`. The server is `new-look/range_server.py`, which answers range requests, so the Listen progress line can jump inside a recording.

## Write and check the course content

- Load the `clear-copy` skill before you write or edit learner copy.
- Write learner copy at an 8th-grade reading level, in active voice.
- Use literal words. Don't use idioms or metaphors, and don't describe tools as people.
- A comparison the course teaches on purpose, such as working memory in Lesson 2 Part 1, is listed in `copy-lint-allow.txt` with its reason. The course defines it once and says where the comparison stops. Don't remove it as a metaphor.
- Never use client names or client data. Worked cases use Dana and "the client." Don't give a client a name, even an invented one.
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

## Add a recording for Listen

Listen plays a recorded voice for any Part that has an entry in `LISTEN_FILES` in `preview.html`. Emily decided on Dec 22, 2026 that no computer voice reads any part of the course, so a Part without a current recording has no Listen button. Never add the browser voice back. Emily decided on Dec 20, 2026 to record every Part in Lessons 1 to 5 in Clipchamp, one lesson at a time. Lesson 1 Parts 2 to 5, Lesson 2 Parts 1 to 7, Lesson 3 Parts 1 to 4, Lesson 4 Parts 1 and 2 and Lesson 5 Parts 1, 2, 4 and 6 are recorded. Lesson 5 Part 3 changed after it was recorded, so it needs a new recording. Lesson 1 Part 1 opens with a narrated video and setup-list Parts are self-directed, so neither has a Listen button or needs a recording.

Record a lesson only after it is Content locked. A text change after a recording means recording that Part again, except in the case step 7 describes. The repo is public, so its history keeps every copy of every file. Keep re-recording rare.

1. Open one branch and one pull request for the lesson. Add all of that lesson's recordings in it.
2. Write a script for each Part from the Part's text, in a spoken style:
   - Put a full stop or a question mark after each heading, so the voice pauses.
   - Tell the learner where they are, such as "In Part 2, you chose an app. In this part, you’ll choose a model." Count items aloud, such as "Step one."
   - Read a short table as sentences, such as "To fix a sentence, choose a smaller model."
   - For tabs, a large table or an activity, ask the learner to pause and use the page: "Pause the audio and select your app on the page. When you’ve found the setting, resume the audio." Don't summarize what the tabs hold.
   - Follow the order of the page. End with the key point and what comes next.
3. Emily makes each file in Clipchamp. Compare the recording with its script. Then lengthen the pauses in the file, without changing the speaking speed: 2 seconds after each "resume the audio," 1.5 seconds before each heading and 1 second after each heading. When a heading comes right after "resume the audio," use only the 2 seconds. Add silence only inside a gap that is already there, and check the words on each side of every pause. Save it as `audio/lesson-L-part-P.mp3`, such as `audio/lesson-2-part-3.mp3`. An `.m4a` file also works. Keep each file under 50 MB and all the files together under 250 MB.
4. Start the preview from `.claude/launch.json`, open `/preview.html` and run `listenCheck()` in the browser console. It lists every Part in Lessons 1 to 5 with its key (such as `l2-p3`) and its fingerprint.
5. Add one line to `LISTEN_FILES` for each file, with the key and the fingerprint from that list: `"l2-p3": {fp:"8a6dfc5c", src:"audio/lesson-2-part-3.mp3?v=1a2b3c4d"},`
   - After `?v=`, put the first 8 characters of `git hash-object audio/lesson-2-part-3.mp3`. Change them each time the file changes, so browsers don't play an old copy.
   - Add `endAtPractice:true` only when the script ends by sending the learner to the practice. When the recording ends, Listen then moves the learner to that practice. It works only for a practice block of type `pq`, so let the recording end in the preview and check the move. Leave it out when the script continues past the practice.
6. Run `listenCheck()` again. It gives each recording's size, length and bit rate. The last column names any problem: a changed Part, a missing file, a file over the limit or a key that matches no Part. Fix every problem. Then click Listen on each recorded Part. Check that the file plays, the progress line jumps to a new spot and stays there, and the speed menu changes the speed.
7. If a Part is renumbered, rename its file with `git mv` and change its key and `src` to match. If a Part's text changes, its fingerprint no longer matches, so the Part loses its Listen button and the console logs a warning. Record that Part again. If the change leaves the spoken words true, such as a new label on a note, ask Emily whether to keep the recording and update the fingerprint.

Preview with the server in `.claude/launch.json`, not with `python -m http.server`. The `launch.json` server (`new-look/range_server.py`) answers range requests, as GitHub Pages does. The built-in server doesn't, so on it a jump in the progress line sends a recording back to 0:00.

Nothing goes into `index.html` until a publish. The live site is built from `main`, so a recording is public at its address once its pull request merges. No page plays it until a publish copies `LISTEN_FILES` into `index.html`.

## End every session the same way

1. Update the three course plan files:
   - Add each new decision to `DECISIONS.md` under its heading, with who decided and the date.
   - Rewrite or delete any decision a new one replaces. Don't add "(Changed ...)" notes.
   - Add each new open question to `QUESTIONS.md` under the person who answers it, with an empty `Answer:` line. When the user answers one, write the answer and the date, move it into `DECISIONS.md` as a decision, and delete the question.
   - In `COURSE-PLAN.md`, mark finished queue items done with the date, and add new items at the end. Keep each item to one line, and put long histories in the handoff note. Keep the file under about 150 lines.
   - Change any lesson status that moved.
2. Keep the handoff note short: what changed, what's next and open questions. Point to the plan files for decisions and questions. Don't copy them into the note.
