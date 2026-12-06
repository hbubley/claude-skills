def longest_streak(days):
    """Return the length of the longest run of consecutive day numbers."""
    days = sorted(days)
    best = 1
    current = 1
    for i in range(1, len(days)):
        if days[i] == days[i - 1] + 1:
            current += 1
            best = max(best, current)
        else:
            current = 1
    return best


if __name__ == "__main__":
    print(longest_streak([5, 2, 3, 9, 4]))  # 4
    print(longest_streak([10, 11, 20]))     # 2
    print(longest_streak([7]))              # 1
