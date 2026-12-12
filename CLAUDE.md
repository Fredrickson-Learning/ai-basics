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

## Work on one change at a time

- Keep one course file only: `index.html` at the repo root. Never make a second copy or a draft file.
- Make one branch per change. Merging to `main` deploys the live site, so nothing goes to `main` without the user's OK.
- After a branch is merged, delete the branch and its worktree, with the user's OK.
- This repo and its live site are public. Never commit client names, the course plan, handoff notes or review files. The `.gitignore` blocks those files. Never force-add one.
- To preview the course, start the server in `.claude/launch.json`. It runs on port 8765.

## Write and check the course content

- Load the `clear-copy` skill before you write or edit learner copy.
- Write learner copy at an 8th-grade reading level, in active voice.
- Use literal words. Don't use idioms or metaphors, and don't describe tools as people.
- Never use client names or client data. Worked cases use Dana or Acme.
- Don't add warm-up questions.
- Before you publish, check every fact about models, plans and products against the vendor's own pages. Put the date you checked in the commit message.

## End every session the same way

1. Update the course plan:
   - Add each new decision under its heading, with who decided and the date.
   - Rewrite or delete any decision a new one replaces. Don't add "(Changed ...)" notes.
   - Mark finished queue items done, and add new items in order.
   - Change any lesson status that moved.
2. Keep the handoff note short: what changed, what's next and open questions. Point to the plan for decisions. Don't copy the decisions list into the note.
