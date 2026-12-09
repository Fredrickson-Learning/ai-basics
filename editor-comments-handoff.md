# Handoff: editor comments, Dec 9, 2026

Continue the brief at `C:\Users\EmilyHoffmann\GitHub\working-with-ai\.claude\worktrees\magical-murdock-133b67\editor-comments-brief.md`. This note holds what changed since the brief was written, what's done, and the plan for the rest. Load `clear-copy` first.

## What changed after the brief was written (read this first)
- Another session committed **abdd634** (4:51 pm) and **495228f** after it. abdd634 removed every part-start question (`pcheck`). The Skill Check is now one assessment: `CK_Q` (about line 2820), where each question has a `part` key such as `"1-3"` or `"4-2b"`. Lesson pages show "Start here" or "Skim" per part from those keys.
- So comment 1 (the May 12 vs May 19 `pcheck`) has no item left. Plan: add Emily's point to the `why` of Skill Check question `"1-1b"` (approval limits): "The AI can help you trace the conflict: ask it to show where each number appears and when each file changed. The person who knows still settles the number."
- Comments 13 to 15 asked for a new `pcheck` opener for Lesson 2 Part 1. Plan: add one Skill Check question with part `"2-1"` instead (example: a project with 30 old Acme files, and the summary mixes in last year's decision; right answer is a chat with only this week's notes and the brief, and the reader named).
- Every renumbered part needs its `CK_Q` keys and `partName` changed, the moved questions reordered within `CK_Q`, and `CK_VERSION` bumped from 15 to 16.
- **Check with Emily that the other session is finished before editing.** Edits from two sessions in one file can overwrite each other.

## Done (uncommitted, in `new-look/course/index.html`)
- Comment 11: removed the step-checklist `frd` job aid block from L1 Part 1. The PDF is kept.
- Comment 1: added "The AI can show you where each one appears." to the "Sources that disagree" row of the L1 Part 1 table.
- "In Part 7, you save a line" and "Part 7 of this lesson shows you how" changed to Part 6.
- Comment 4: confirmed. In `course/img/in-your-app.svg`, the arrow stroke went from 22 to 13, and the sparkles and squiggles are gone (commit 3ea26ce).
- Comments 6 and 8: no change (brief says the colours show in the learner view).

## Still to do
**Lesson 1**
- Comment 11: add a 7th `kc` question after the "best fit" question. Example: "Claude pulls six themes from three expert interview transcripts. Before you build on the themes, what does your check look for?" The right answer is each theme against the quotes it came from. Change "Answer all six" to "Answer all seven", and set `score pass` to 6.
- Comment 10: move L4 Part 5 (sh, 2 p, note, pq, statement) to the end of L1 Part 3, after its statement. Change "Lesson 1 showed how to choose one model" to "So far, you chose one model for a task". Skills aren't taught yet, so the pq's "Save the method as a skill" becomes "Write the method down, with the style rules and the model for each step". Add "Lesson 4 shows how to save a method like this as a skill." Move CK `"4-5"` to `"1-3c"` (partName "Choose the model"), and drop the skill wording from its `sum`.
- Comment 12: cut Part 6 (habits) and renumber Part 7 to Part 6.
- `builds`: "...the model for each step...". `end`: "choose a model for each step and how long it thinks". Re-estimate `min`.

**Lesson 2**
- Comments 13 to 15: put `{t:"h", text:"Part 1. See what the AI reads", why:""}` before the opening content. Rename that part's `sh` to "Learn what the context is". Add `{t:"gate"}` after its statement. Change "Parts 1 to 3 show where each part goes" to "Parts 2 to 4 show where each piece of the context goes". Keep the context list, which is now the core of Part 1. Old Parts 1 to 5 become 2 to 7, with habits as Part 6 and the setup list as Part 7.
- References: "which Part 2 covers" becomes Part 3. "web search from Part 2" becomes Part 3. "add the Part 5 lines" becomes Part 7. In the ci intro, "Part 4 showed" becomes Part 5, "(Part 2)" becomes (Part 3), and "(Part 4)" becomes (Part 5).
- Comment 12 and comment 3: the habits part goes in as Part 6, keeping Emily's intro paragraph word for word. Change "the thinking setting in Part 4" to "in Lesson 1, Part 4". Add that nobody knows which tips will last, and that a tip such as asking an agent to split a big job among helper agents (subagents) helps today. Say to use today's tips but not to build your setup on them. Make the test explicit: "would this help a new colleague as much as it helps the AI?" CK `"1-6"` becomes `"2-6"` and moves after `"2-5b"`.
- Update `builds`, `end` and `min`.

**Lesson 4** (comments 9 and 10: focus on skills)
- Comment 5: Claude tab steps. In the sidebar, select Plugins (or go to claude.ai/plugins), then Add > Upload plugin, then upload the .zip. If the sidebar still shows Customize, the steps are Customize > Skills > + > Upload a skill. Keep "As of December 2026".
- Replace Parts 2 to 5 with one Part 2, "Learn what plugins, connectors and scheduled tasks do". It needs:
  - a 3-column table (piece, what it is, when you'd meet it) for connector, plugin, scheduled task and hook, with "connector" defined in its first use;
  - comment 7's guidance: start with a skill, don't build a plugin by hand, and ask the AI whether a plugin fits when you need several skills shared or a connector or script, because the AI can package one;
  - a short frd note that Luke reviews any part that runs or connects;
  - the line "read a scheduled task's first three results";
  - a 4-pile sort;
  - a statement.
- Setup list becomes Part 3. In KC q5, change "the way Part 3 showed" to Part 2.
- Update `builds`, `intro`, `end` and `min`. Change CK keys `"4-2"`, `"4-3"`, `"4-4"` and `"4-4b"` to `"4-2"`, `"4-2b"`, `"4-2c"` and `"4-2d"` with the new partName.
- The ladder block goes, so the style guide loses its ladder example.

**Lesson 5**: "Lesson 2, Part 4" in the start-to-finish table becomes "Lesson 2, Part 5".

**Then**: run `python new-look/make_style_guide.py`. Preview and check every changed spot, the part numbers in L1, L2 and L4, the KC score and the Skill Check pathway. Run `clear-copy`'s checker on the new text. Commit on `design/new-look` without pushing. Run the checker subagent. Give Emily the table with one row per comment. Clear `rewrite-requests.json` only after the checker passes.
