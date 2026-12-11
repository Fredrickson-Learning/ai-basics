# Learner review: a ChatGPT user whose rules keep getting ignored

Dec 9, 2026. Five Claude readers each took part of the course as the same learner. This learner is a Fredrickson employee who has used only the ChatGPT chat window. On longer projects, ChatGPT keeps dropping the rules they give it. Each reader answered three questions: where they wanted more examples, where the language lost them and what was missing.

The readers split the course this way: Lesson 1, Lesson 2, Lesson 3, Lessons 4 and 5, and the home page with the Skill Check. Every item below marked "checked" was confirmed against `new-look/course/index.html`.

## Lesson 2 Part 4 answers this learner's question, but the fixes need examples

This learner wants to know one thing: how do I make ChatGPT follow my rules? Lesson 2 Part 4 ("Find out why the AI seems to forget") is meant to answer it, and the Lesson 2 reader saw that. That reader called Part 4 "the right lesson for my problem."

- **What Part 4 misses:** it names the right causes, but it shows no example of the fixes. It also doesn't help the learner tell which cause they have.
- **What the rest of the course misses:** the other readers didn't make the link. Lesson 1 Part 6, Lesson 3 Part 2 and Lesson 4 Part 1 each hold part of the answer (custom instructions, a brief, a skill), and none of them points back to Part 4. The learner also calls the problem "it ignores my rules," and Part 4's heading calls it "forget."
- **The home page** never promises to cover it.

Emily confirmed on Dec 9, 2026 that Part 4 is meant to cover this problem.

## Fix these first

1. **Show a rule being followed.** Every custom-instructions example is a role ("I'm an instructional designer") or a check ("check dates"). None is a format rule like "Use these three headings" or "No bullets in the intro." Add one rule-style example, with the reply that obeys it. (Lessons 1, 2 and 3)
2. **Show the fixes in Lesson 2 Part 4.** "Repeat the rule at the end of your prompt" has no sample (checked). "Paste in a handoff note" never shows a handoff note or the prompt that writes one. Add a before-and-after prompt and a six-line sample note.
3. **Give ChatGPT users a way in.** Most worked examples run in Claude: the Dana stories, the Lesson 1 model and thinking demos, the Lesson 3 brief and undo steps. ChatGPT Projects get no click path anywhere. Custom GPTs are never mentioned (checked). Label the Claude examples as Claude, and add ChatGPT steps for projects.
4. **Put the plan limit first in Lesson 4.** The ChatGPT skill steps end with "Skills need a ChatGPT Business or Enterprise plan, and your workspace admin must turn them on" (checked). A learner follows every step, then finds out they can't. Move the limit to the top, and say what to do without it.
5. **Tell the learner the course works for ChatGPT.** The home page never says which apps the course covers. It also says "You don't need any experience with AI" (checked), while the Skill Check uses agent, context window, commit and plugin before any lesson teaches them.

## Where the learner wants more examples

### Lesson 1: Start in the right place

- **Part 5, the project row.** "The files and instructions are saved in the project" is one sentence. The learner wants sample project instructions, and the same task done in a chat and in a project.
- **Part 5, the flowchart.** The example task is one report from interview notes. The learner's problem is a long project that drifts. Add one long-project case that shows where drift starts and which choice fixes it.
- **Part 3, splitting work across models.** "Opus then checks the draft against all 20 rules" is the only place where following rules is the point. Show three of the rules and the flags that come back.
- **Part 6, the test prompt.** The test checks whether the AI knows your job title. Use a test that shows a rule being obeyed instead.

### Lesson 2: Give the AI what it needs

- **Part 4, the fixes.** See "Fix these first," item 2.
- **Part 4, the notes file.** The sample has Goal, Decisions, Done and Next. Add a Rules line, such as "Say 'associates', not 'employees'."
- **Part 4, the Dana branch.** "Dana asks Claude for a handoff note," but the note never appears. Show it with the missing rule, so the learner practices spotting the gap.
- **Part 3, one client's rules in its project.** Show what the project instructions box holds.

### Lesson 3: Let an agent do the work

- **Part 1, Plan, Act, Check, Repeat.** The learner has never seen an agent. Add one sample run of four or five lines, showing what appears on screen.
- **Part 2, the sample brief.** "Read the five team notes in the Acme > Week 46 folder" assumes a folder on your computer. Add a ChatGPT version with attached files, and say where the brief goes.
- **Part 2, the brief parts.** None of the four parts clearly holds format rules. Show where "use these headings" goes.
- **Part 4, Git.** The lesson shows how to read and undo changes in GitHub Desktop, but never how to make a commit (checked). The Knowledge Check and the Skill Check both assume you made one.

### Lesson 4: Make it repeatable

- **Part 1, what a skill is.** The learner never sees a skill file. Show one short skill, with its description and steps labeled.
- **Part 1, "A skill differs from the custom instructions."** Add a messy, real case: "ChatGPT forgets rule 7 of my 10-rule report format by page 3. Where does that go?"
- **Part 1, the description.** Show one weak description and one strong one, side by side.

### Lesson 5: Follow the Fredrickson AI rules

- **Part 3, the sample wording.** Show a filled-in version for one real-looking project, and say where it goes: the email, the deliverable or the handoff document.
- **Part 2, "wording ready to send the client."** Show the permission request, or link to it.
- **Part 4, step 1.** "Check that the tool is legitimate and safe" needs a short checklist: where on a vendor's site to look, and what a good answer looks like.

### Home page and Skill Check

- **Home page.** Show one wrong answer in a sentence, such as a table total that is off by eight hours, so the learner sees what the course fixes.
- **Skill Check 5-3.** The question asks which "sample wording" to keep, but the learner has never seen the wording. Show it in the question.

## Where the language is confusing

### Terms used before the course explains them

This is the biggest language problem. The terms below show up as answer choices or in instructions before their own lesson defines them.

- **agent:** home page, the Skill Check, Lesson 1 Part 5 and the Lesson 2 file map
- **connector:** Lesson 1 Part 2 and Lesson 3 Part 2
- **skill:** Lesson 2 Part 4 and Lesson 3 Part 4 ("edits the skill file")
- **context window and tokens:** the Skill Check, three terms in one paragraph in Lesson 2 Part 4
- **commit, Git and GitHub Desktop:** Skill Check question 3-4

The fix is one plain line at first use. A connector, for example, gets "a link that lets the AI reach another app, such as Outlook."

The Skill Check intro also needs a line telling learners they will meet words they don't know yet, and that guessing is fine.

### Specific phrases

- **Lesson 1 Part 3:** "Think of the app as a house and the models as the family that lives in it" (checked). The learner couldn't map a family to an AI. A suggested plain version: "The app is the window. The model is the AI that writes the reply. One app can offer several models."
- **Lesson 1 Part 3:** "how many adjustable numbers it holds." Say what size means for the learner instead: bigger models handle harder tasks and use up your plan faster.
- **Lesson 1 Part 4:** six app names for one idea ("Quick response," "Instant," "Low," "Standard," "Think deeper," "Extended"), while the demos say "effort." Pick one word, and put the app names in a small table.
- **Lesson 2 Part 4:** "The AI won't warn you, because it can't see what the app removed." This is the most useful sentence for the learner, but it reads as a technical point. A suggested plain version: "ChatGPT doesn't know it lost your rule, so it won't tell you."
- **Lesson 2 Part 4:** seven causes read as seven separate problems. Group them: too much in one chat, lost between chats, and instructions that conflict.
- **Lesson 2 Part 6:** "forcing-functions" and "To further add complication" (checked).
- **Lesson 3 Part 1:** the Chat row says Claude "searches the web once." That sounds like a step outside the chat, which is how the lesson defines an agent. The learner got stuck on this.
- **Lesson 3, Copilot tab:** Copilot Chat, a Copilot agent, Copilot Cowork and Agent Mode in Word all appear. The learner can't tell which one they have.
- **Lesson 4 Part 1:** "a file named SKILL.md, often saved inside a .zip file" scares a non-technical reader. Say that the AI makes the file and the learner only uploads it.
- **Lesson 4 Part 2:** ChatGPT calls connectors "apps," and the course also uses "app" for ChatGPT itself.
- **Lesson 5 Part 5:** the reminder line reads like "this rule won't work," then tells you to add it. A suggested plain version: "This reminder is a backup. Still get permission before you paste."
- **Skill Check:** the home page says "about 20 minutes," and the Skill Check intro says "About 15 minutes" (checked).

## What's missing

1. **Why long chats drift, in one place.** Lesson 2 Part 4 explains forgetting across a long chat. No lesson explains drift inside one long task, where section 1 follows your format and section 5 doesn't. The fix the learner wants is "ask for one section at a time, and repeat the rule each time."
2. **How to word a rule.** The course covers where a rule goes, but not how to write one so the AI keeps it. A before-and-after would do it: "Keep it professional" becomes "Use plain words, sentences under 20 words and no jargon."
3. **What to type when the AI breaks a rule.** The learner wants a reusable line, such as "Re-read my rules: [rules]. Redo your last answer."
4. **An honest limit.** Say once, plainly: none of these settings guarantees the AI follows a rule, so check the result. Lesson 3's "How strong each protection is" table says this well, but only about security.
5. **Which rule goes where.** Three places hold rules: a prompt or brief, custom instructions and a project. Add a three-row table that says what each place is for.
6. **Do I have this in ChatGPT?** The learner can't tell whether their plan includes ChatGPT Work, skills or schedules. Lesson 5 Part 1 could say which ChatGPT plan the work account uses and who to ask.
7. **Do skills, connectors and scheduled tasks fall under Lesson 5's rules?** Lesson 4's example is a scheduled task that reads client emails. Lesson 5 never says whether that needs client permission or Luke's review.
8. **What to do if you already slipped.** Lesson 5 has no path for "I pasted client content into my personal account."
9. **A home-page promise.** Add one line, such as "Why the AI forgets your rules on long projects, and how to keep it on track."
10. **A Skill Check choice for chat-only users.** The first question offers only "Yes" and "Not yet" (checked). Someone who has chatted but never used projects or settings has to pick one of two answers that don't fit.

## What the readers got wrong or couldn't check

- **The "[unconfirmed" notes.** Two readers flagged two editor notes as visible to learners. They aren't. The course code hides any note that starts with "[unconfirmed" (index.html, near line 3215). The gap behind one note is real, though: Lesson 5 Part 4 doesn't yet say how to ask Luke for a review.
- **Facts about ChatGPT.** Some suggestions describe how ChatGPT menus or memory work. Nobody checked those against ChatGPT, so confirm any menu name before it goes in the course.
- **The terms sheet.** The terms sheet is a PDF, so no reader reviewed it.
- **The setup page and lesson pictures.** The readers worked from the course text, so they didn't see the pictures or how the pages look.
