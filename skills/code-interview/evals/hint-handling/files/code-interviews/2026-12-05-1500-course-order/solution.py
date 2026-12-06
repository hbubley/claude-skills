from collections import defaultdict


def course_order(n, prereqs):
    graph = defaultdict(list)
    for course, pre in prereqs:
        graph[pre].append(course)
    # TODO: now what? need an order... and detect impossible case
    return []


if __name__ == "__main__":
    print(course_order(2, [[1, 0]]))
    print(course_order(4, [[1, 0], [2, 0], [3, 1], [3, 2]]))
    print(course_order(2, [[0, 1], [1, 0]]))
