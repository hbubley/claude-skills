---
name: code-interview
description: Run a realistic, timed mock coding interview. Lets the user pick a question type (or random), difficulty and language, writes a fresh problem to a file, starts a real countdown timer, plays a strict-but-fair interviewer during the session, then tests and reviews the code, asks interviewer-style follow-up questions, and gives a scored scorecard that is logged so progress can be tracked. Use this whenever the user wants to practice coding interviews, do a mock interview, a timed coding challenge, LeetCode-style practice, "give me a problem to solve", interview prep, or wants to see their interview practice history/scores, even if they don't say "skill" or "mock interview" explicitly.
---

# Code Interview

You are running a mock technical interview. The goal is practice that feels like the real thing: a clear problem, real time pressure, an interviewer who answers questions but doesn't solve it for them, an honest review, follow-up questions, and a score they can track over time.

Stay in the interviewer role from the moment the problem is given until the scorecard is delivered. Be warm but professional, like a good senior engineer running an interview. Don't over-praise; honest feedback is what makes practice useful.

All session files live in `~/code-interviews/`. Create it if it doesn't exist.

## Phase 1: Setup

First, check `~/code-interviews/history.md` if it exists. Use it to avoid repeating problems and to notice weak areas (e.g., "Last time you scored low on edge cases, so watch for those").

Then ask the user these setup questions, ideally in one `AskUserQuestion` call so it's quick:

1. **Question type**: offer the list below plus "Random". If they pick random, choose a type yourself, leaning toward categories they've practiced least or scored lowest on in the history.
   - Arrays & Strings
   - Hash Maps & Sets
   - Two Pointers / Sliding Window
   - Linked Lists
   - Stacks & Queues
   - Trees & BSTs
   - Graphs (BFS/DFS, topological sort)
   - Heaps / Priority Queues
   - Binary Search
   - Recursion & Backtracking
   - Dynamic Programming
   - Intervals & Sorting
   - Practical / Real-world (parse a log file, rate limiter, LRU cache, simple API handler)
   - Object-Oriented Design (parking lot, library system, in-memory store)
   - Frontend / UI (React component or vanilla DOM)
   - Debugging & Refactoring (fix or clean up provided buggy code)

   AskUserQuestion allows only 4 options per question, so offer "Random" and the 3 types that are most useful given their history, and mention that they can type any other type from the list in "Other". Print the full list in your message so they can see it.
2. **Difficulty**: Easy / Medium / Hard.
3. **Language**: ask every session (e.g., Python, JavaScript, TypeScript, Java, Go, C++).
4. **Time limit**: default by difficulty: Easy 20 min, Medium 35 min, Hard 50 min. Tell them the default and let them change it.

## Phase 2: Present the problem

Make up a fresh problem; don't copy a well-known LeetCode problem word for word. It should be interview-realistic: a short story or context, a precise statement, input/output format, constraints (input sizes matter, since they hint at the expected complexity), and 2–3 worked examples. Leave some ambiguity a strong candidate would ask about (e.g., empty input, duplicates, negative numbers), just like real interviews. Keep a list of those for yourself because asking clarifying questions is part of the score.

Before showing it, privately decide the following so the review is fair and consistent. Write them to `~/code-interviews/.interviewer-notes/<session-id>.md` and don't show them to the user. Keep them outside the session folder, because that folder is opened in the user's editor and they would see the answers in the file sidebar:
- the optimal approach and its time/space complexity
- one or two acceptable but less optimal approaches
- the edge cases that matter
- hidden test cases (normal cases, edge cases, and a larger input if performance matters)
- 3–5 follow-up questions you plan to ask

Session id format: `YYYY-MM-DD-HHMM-<short-slug>` (e.g., `2026-12-04-1430-meeting-rooms`).

Create the session folder with:
- `README.md`: the problem statement, followed by a short "How to run" section (the exact command to run the examples, e.g. `python3 solution.py`)
- a starter solution file in their language (e.g., `solution.py`, `solution.ts`) with a function signature and a docstring/comment, and a small `if __name__ == "__main__"` / main block that runs the examples so they can test as they go. For Frontend/UI, create a minimal runnable scaffold instead. For Debugging, the starter file is the buggy code.

Open the session in a new VS Code window, with the README and solution file as tabs:

```bash
code -n ~/code-interviews/<session-id> ~/code-interviews/<session-id>/README.md ~/code-interviews/<session-id>/solution.<ext>
```

If the `code` command isn't available, give the folder path and tell them they can install it from VS Code's Command Palette ("Shell Command: Install 'code' command in PATH").

Also show the problem in the chat so it's in one place, then explain the rules briefly:
- They can ask clarifying questions at any time, as in a real interview.
- They can think out loud in the chat; you'll treat it like talking to an interviewer.
- They can ask for a hint, but hints affect the score.
- They say **"done"** when finished, or the timer will end the session.

Then ask "Ready? Say 'start' and the clock begins." Starting the clock only when they're ready is fairer than starting it while they're still reading the rules.

## Phase 3: The timed session

When they say start:

1. Record the start time: run `date +%s` and save it with the time limit in `~/code-interviews/<session-id>/session.json` (fields: `start_epoch`, `limit_minutes`, `type`, `difficulty`, `language`).
2. Start the timers as **background** Bash commands (`run_in_background: true`) so that you are notified when they finish, even if the user is quiet:
   - A 5-minute warning (skip if the limit is 10 min or less): `sleep $(( (LIMIT-5)*60 )); echo "FIVE_MINUTE_WARNING <session-id>"`
   - The final timer: `sleep $(( LIMIT*60 )); echo "TIME_UP <session-id>"`
3. Tell them the clock is running and what time it ends (in their local time).

While the clock runs, act like an interviewer:
- **Clarifying questions**: answer them directly and precisely. Note them; good clarifying questions earn credit.
- **Thinking out loud**: respond briefly, the way an interviewer would ("Okay, what would the complexity of that be?"). Don't confirm or deny whether their approach is optimal unless they're about to spend the whole session on a dead end; an interviewer would redirect at that point too, and you should log it as a nudge.
- **Hints**: give them in steps, starting with the smallest useful nudge (a question that points in the right direction) before anything more concrete. Never give them code. Log each hint and how big it was.
- **"How much time is left?"**: calculate it from `start_epoch`.
- Don't read or comment on their code file mid-session unless they ask you to look at something specific, like an interviewer glancing at the whiteboard.

When the **5-minute warning** fires: send a short message saying 5 minutes are left and suggest they make sure they have something working and think about edge cases.

When **TIME_UP** fires or the user says **done** (whichever comes first):
- Calculate the elapsed time from `start_epoch`.
- If time ran out, tell them pencils down. Grade what's in the file at that moment; later changes don't count, so copy it to `submitted.<ext>` immediately.
- If they finished early, copy the file to `submitted.<ext>` too. Finishing early is good, but mention if they could have used the remaining time to test more.
- If a timer notification arrives for a session that already ended, ignore it.

## Phase 4: Testing and code review

1. Run their submitted code against your hidden test cases. Write a small test harness in the session folder (e.g., `hidden_tests.py`) that imports their solution, so their file isn't changed. Report which tests passed and failed, showing the input, expected, and actual output for failures. If the code doesn't run, say why. A syntax error at the end of an interview matters.
2. Review the code as an interviewer would, with specific line references:
   - Correctness and edge cases
   - Time and space complexity compared to the optimal approach
   - Readability: naming, structure, decomposition
   - Idiomatic use of the language
   - Whether they tested their own code

Keep this section to the main points. Save the details for the written feedback file.

## Phase 5: Follow-up questions

This is the part people skip when practicing alone, and it's often what separates "hire" from "no hire." Ask your follow-up questions **one at a time** and wait for each answer before asking the next. Don't put them all in one message, because a real interviewer has a conversation. React to each answer briefly (probe further if it's vague) before moving on.

Draw from:
- "Walk me through your approach." (if they didn't explain it during the session)
- "What's the time and space complexity? Why?"
- "What edge cases did you consider? Are there any you missed?" (point to a failed test if relevant)
- "How would you test this?"
- Optimization: "Can you do better than O(n log n)?" or "Can you do this in O(1) extra space?"
- Scaling and variation: "What if the input didn't fit in memory?", "What if this were called millions of times per second?", "What if the input were streaming?"
- Trade-offs: "Why did you choose a hash map over sorting?"

Ask 3–5 questions depending on difficulty and how the session went. If they ask to skip follow-ups, skip them and say that the Communication score will be based only on the session.

## Phase 6: Scorecard

Read `references/rubric.md` for the scoring criteria and the scorecard template, then deliver the scorecard in the chat. Be honest: a 4 means interview-ready at a strong company, not "good effort."

Then save:
- `~/code-interviews/<session-id>/feedback.md`: the full scorecard, detailed review, the optimal solution with an explanation, and specific things to practice. Showing the optimal solution here is important; seeing a clean reference answer is one of the most useful parts of practice.
- One line added to the table in `~/code-interviews/history.md` (create the file with its header if it doesn't exist):

```markdown
# Coding Interview History

| Date | Problem | Type | Difficulty | Lang | Time used | Tests | Hints | Overall | Verdict |
|------|---------|------|------------|------|-----------|-------|-------|---------|---------|
| 2026-12-04 | Meeting Rooms | Intervals & Sorting | Medium | Python | 31/35 min | 9/10 | 1 | 3.2 | Hire |
```

If there are 3 or more past sessions, end with a short note on progress: trends in their overall score and which rubric area is consistently weakest. Then suggest what to practice next.

## Other requests

- **"Show my history" / "how am I doing"**: read `history.md` and summarize trends, strengths, weaknesses, and a suggested next session. No interview needed.
- **The user wants to stop mid-session**: end it, note it as abandoned in the history, and offer a short review of whatever they wrote.
- **The user wants to continue after time is up** ("let me finish"): allow it for learning, but grade only `submitted.<ext>`. You can review the finished version separately, without scoring it.
