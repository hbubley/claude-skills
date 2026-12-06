# Course Order

A bootcamp has `n` courses numbered 0..n-1 and a list of prerequisite pairs `[a, b]` meaning course `b` must be taken before course `a`.

Return any order in which all courses can be taken, or an empty list if it's impossible.

```
course_order(n: int, prereqs: list[list[int]]) -> list[int]
```

**Constraints:** 1 <= n <= 10,000; 0 <= len(prereqs) <= 50,000

**Examples**
- `n=2, prereqs=[[1,0]]` → `[0, 1]`
- `n=4, prereqs=[[1,0],[2,0],[3,1],[3,2]]` → `[0, 1, 2, 3]` (or `[0, 2, 1, 3]`)
- `n=2, prereqs=[[0,1],[1,0]]` → `[]`

## How to run
`python3 solution.py`
