# Longest Login Streak

A fitness app stores the days a user opened the app as integers (day numbers since signup). The list is **unsorted** and may contain the **same day more than once** (several logins on one day).

Return the length of the longest run of consecutive days.

```
longest_streak(days: list[int]) -> int
```

**Constraints:** 0 <= len(days) <= 100,000; 0 <= days[i] <= 10^9

**Examples**
- `[5, 2, 3, 9, 4]` → `4` (2, 3, 4, 5)
- `[10, 11, 20]` → `2`
- `[7]` → `1`

## How to run
`python3 solution.py`
