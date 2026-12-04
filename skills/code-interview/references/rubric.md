# Scoring Rubric

Score each area from 1 to 4. These anchors are based on how real tech companies calibrate interviewers, so a score here should mean the same thing from one session to the next.

| Score | Meaning |
|-------|---------|
| 4 | Strong hire: excellent, would stand out |
| 3 | Hire: solid, with minor gaps |
| 2 | Lean no hire: real gaps that an interviewer would flag |
| 1 | No hire: significant problems |

## Areas and weights

### 1. Problem Solving (25%)
- **4**: Found the optimal approach independently, explained why it works, and considered alternatives.
- **3**: Found a good approach with little or no help. Might have started brute-force and improved it.
- **2**: Only found a brute-force approach, or needed significant hints to get to a good one.
- **1**: Couldn't find a working approach.

### 2. Correctness (25%)
Based mostly on the hidden test results.
- **4**: Passes all tests, including edge cases.
- **3**: Passes the main cases. Misses one minor edge case.
- **2**: Works on the examples but fails several edge cases, or has a logic bug.
- **1**: Doesn't run or fails the basic examples.

### 3. Code Quality (15%)
- **4**: Clean, idiomatic, well named, and well decomposed. Easy to read.
- **3**: Readable, with small issues such as unclear names or one long function.
- **2**: Hard to follow, repetitive, or not idiomatic for the language.
- **1**: Very hard to read or understand.

### 4. Complexity Analysis (10%)
Based on the session and follow-up answers.
- **4**: Stated time and space correctly without being asked and explained the reasoning.
- **3**: Correct when asked.
- **2**: Partly correct, or couldn't justify the answer.
- **1**: Incorrect or couldn't answer.

### 5. Testing & Edge Cases (10%)
- **4**: Asked about edge cases up front, tested their own code during the session, and caught their own bugs.
- **3**: Considered the main edge cases and did some testing.
- **2**: Edge cases came up only when you prompted them. Little or no self-testing.
- **1**: No consideration of edge cases.

### 6. Communication (15%)
Based on clarifying questions, thinking out loud, and follow-up answers.
- **4**: Asked good clarifying questions, explained their thinking clearly throughout, and handled follow-ups well, including the harder ones.
- **3**: Communicated reasonably. Follow-up answers were mostly clear.
- **2**: Mostly silent or unclear. Struggled with follow-ups.
- **1**: Couldn't explain the solution.

If the user coded silently (common when practicing in a terminal), base Communication mostly on the follow-up answers and say so. Don't score it as if they refused to talk.

## Adjustments
- **Hints**: a small nudge has no penalty if they ran with it well. Each larger hint lowers Problem Solving by 0.5 (the minimum is 1). Mention every hint in the scorecard.
- **Ran out of time without working code**: Correctness is at most 2.
- **Overall score** = weighted average, rounded to one decimal place.

## Verdict
- **≥ 3.5**: Strong Hire
- **3.0 – 3.4**: Hire
- **2.5 – 2.9**: Lean Hire / Borderline
- **2.0 – 2.4**: Lean No Hire
- **< 2.0**: No Hire

Adjust expectations to the difficulty level only through the verdict note, not the scores themselves. For example: "A 2.8 on a Hard DP problem is a respectable result."

## Scorecard template (in the chat)

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 INTERVIEW SCORECARD: <Problem name>
 <Type> · <Difficulty> · <Language> · <time used>/<limit> min
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 Problem Solving       ███░  3/4
 Correctness           ████  4/4   (10/10 tests)
 Code Quality          ███░  3/4
 Complexity Analysis   ██░░  2/4
 Testing & Edge Cases  ███░  3/4
 Communication         ███░  3/4
─────────────────────────────────────────
 Hints used: 1 (small nudge)
 OVERALL: 3.1 / 4  →  HIRE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Follow it with:
- **What went well**: 2–3 specific points
- **What to improve**: 2–3 specific, actionable points
- **What an interviewer would write**: 1–2 sentences, as written in a real hiring packet
- The path to `feedback.md`, which has the optimal solution
