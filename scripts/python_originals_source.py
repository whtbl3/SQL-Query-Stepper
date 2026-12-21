"""More Python interview problems (2026-11-27), written for Chalkline from the owner's list of
common interview topics (heaps, linked lists, trees, graphs, union-find, greedy, intervals,
prefix sums, bits, parsing, small designs). Read by scripts/python_interviews_source.py.

Each problem is written compactly: the reference function, an optional brute-force `check`
function with the same name that must agree on every case, and the cases as argument lists.
`to_problem` turns one into the stdin/stdout shape the build expects: a hidden driver reads
the arguments as one JSON line, calls the function and prints the result as JSON (`show`
may canonicalize it first, e.g. `sorted(result)` for "any order")."""

import ast
import json
import random
import textwrap

_rng = random.Random(20261127)
QUESTIONS: list[dict] = []
MINUTES = {"Easy": 15, "Medium": 25, "Hard": 35}


def Q(**problem):
    QUESTIONS.append(problem)


def _name_and_params(function: str) -> tuple[str, list[str]]:
    tree = ast.parse(function)
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef))
    return node.name, [a.arg for a in node.args.args]


def _driver(name: str, show: str) -> str:
    # No import statement: the build's split would hand it to the learner's starter.
    return (
        'args = __import__("json").loads(input())\n'
        f"result = {name}(*args)\n"
        f'print(__import__("json").dumps({show}, sort_keys=True))\n'
    )


def to_problem(q: dict) -> tuple[dict, str]:
    function = textwrap.dedent(q["function"]).strip() + "\n"
    name, params = _name_and_params(function)
    driver = _driver(name, q.get("show", "result"))
    starter = f"def {name}({', '.join(params)}):\n    # TODO\n    pass\n"
    problem = {
        "id": q["id"],
        "title": q["title"],
        "topic": q["topic"],
        "pattern": q["pattern"],
        "difficulty": q["difficulty"],
        "minutes": MINUTES[q["difficulty"]],
        # Shared paragraphs (TREE_HELP) and the indented rest: strip every line, so no part
        # reads as a Markdown code block.
        "prompt": "\n".join(line.strip() for line in q["prompt"].strip().splitlines()),
        "hints": q["hints"],
        "explanation": q["explanation"],
        "starter": starter + "\n\n" + driver,
        "solution": function + "\n\n" + driver,
        "inputs": [json.dumps(list(args)) + "\n" for args in q["cases"]],
    }
    if q.get("signature"):
        problem["signature"] = q["signature"]
    if q.get("check"):
        problem["check"] = textwrap.dedent(q["check"]).strip() + "\n\n\n" + driver
    return problem, q["returns"]


def _ints(n, low, high):
    return [_rng.randint(low, high) for _ in range(n)]


def _tree(values_count, holes=0.15):
    """A random binary tree in level order (None for a missing child), trailing Nones cut."""
    out = [_rng.randint(-50, 50)]
    open_slots = 1
    while open_slots and len([v for v in out if v is not None]) < values_count:
        new_open = 0
        for _ in range(open_slots * 2):
            if _rng.random() < holes or len([v for v in out if v is not None]) >= values_count:
                out.append(None)
            else:
                out.append(_rng.randint(-50, 50))
                new_open += 1
        open_slots = new_open
    while out and out[-1] is None:
        out.pop()
    return out


TREE_HELP = """
Trees are given in level order, as on LeetCode: `[3, 9, 20, None, None, 15, 7]` is a root 3
with children 9 and 20, where 20 has children 15 and 7. `None` marks a missing child, and a
missing node's children are not listed. `[]` is the empty tree.
"""


def _chain(values, order=None):
    """A linked list as node dicts {"value", "next"} stored out of order, and its head index."""
    n = len(values)
    slots = list(range(n))
    _rng.shuffle(slots)
    nodes = [None] * n
    for i, value in enumerate(values):
        nodes[slots[i]] = {"value": value, "next": slots[i + 1] if i + 1 < n else -1}
    return [nodes, slots[0] if n else -1]


CHAIN_HELP = """
A linked list is given as `nodes`, a list of `{"value": v, "next": j}` dicts where `j` is the
index in `nodes` of the next node (`-1` ends the list), and `head`, the index of the first
node (`-1` for an empty list). The nodes are not stored in list order.
"""


# --------------------------------------------------------------------------- heaps

Q(
    id="pyi-kth-largest",
    title="The k-th largest latency",
    topic="Heaps",
    pattern="min-heap of size k",
    difficulty="Medium",
    prompt="""
        Given recorded latencies `values` and `k`, find the k-th largest value. Repeated
        values count separately: in `[5, 5, 3]` the 2nd largest is 5. `1 <= k <= len(values)`.
    """,
    returns="Return the k-th largest value. Aim for O(n log k) without sorting the whole list.",
    hints=[
        "Keep a min-heap of the k largest values seen so far (`heapq`).",
        "When the heap grows past k, pop its smallest; at the end the heap's top is the answer.",
    ],
    explanation=(
        "A min-heap of size k holds the k largest values; its root is the smallest of them, "
        "the k-th largest overall. Each value costs O(log k): O(n log k) in all."
    ),
    function="""
        import heapq


        def kth_largest(values, k):
            heap = []
            for value in values:
                heapq.heappush(heap, value)
                if len(heap) > k:
                    heapq.heappop(heap)
            return heap[0]
    """,
    check="""
        def kth_largest(values, k):
            return sorted(values, reverse=True)[k - 1]
    """,
    cases=[
        [[120, 80, 300, 95, 210], 2],
        [[5, 5, 3], 2],
        [[7], 1],
        [[4, -2, 9, -2, 0], 5],
        [[1, 1, 1, 1], 3],
        [_ints(5000, -10**6, 10**6), 37],
        [_ints(3000, 0, 50), 1500],
    ],
)

Q(
    id="pyi-merge-k-sorted",
    signature="def merge_k_sorted(lists: list[list[int]]) -> list[int]:",
    title="Merge k sorted streams",
    topic="Heaps",
    pattern="heap of each list's front",
    difficulty="Medium",
    prompt="""
        `lists` holds several lists of event ids, each sorted ascending. Merge them into one
        ascending list, keeping duplicates. Some lists may be empty.
    """,
    returns="Return the merged list, without concatenating everything and calling `sorted()`.",
    hints=[
        "Put the first value of every non-empty list in a heap, with the list it came from.",
        "Pop the smallest, then push the next value of the same list.",
    ],
    explanation=(
        "The heap only ever holds one value per list (the frontier), so each of the N values "
        "costs O(log k): O(N log k) with O(k) extra memory."
    ),
    function="""
        import heapq


        def merge_k_sorted(lists):
            heap = [(values[0], i, 0) for i, values in enumerate(lists) if values]
            heapq.heapify(heap)
            merged = []
            while heap:
                value, i, j = heapq.heappop(heap)
                merged.append(value)
                if j + 1 < len(lists[i]):
                    heapq.heappush(heap, (lists[i][j + 1], i, j + 1))
            return merged
    """,
    check="""
        def merge_k_sorted(lists):
            return sorted(v for values in lists for v in values)
    """,
    cases=[
        [[[1, 4, 9], [2, 3, 10], [4, 5]]],
        [[[], [], []]],
        [[[1, 1, 2], [1, 2, 2]]],
        [[[7, 8, 9]]],
        [[]],
        [[sorted(_ints(_rng.randint(0, 300), 0, 10**5)) for _ in range(40)]],
    ],
)

Q(
    id="pyi-running-median",
    signature="def running_medians(values: list[int]) -> list[float]:",
    title="Median after every reading",
    topic="Heaps",
    pattern="two heaps (low max-heap, high min-heap)",
    difficulty="Hard",
    prompt="""
        Readings arrive one by one in `values`. After each arrival, report the median of the
        readings so far: the middle value for an odd count, the mean of the two middle values
        for an even count.
    """,
    returns=(
        "Return the list of medians as numbers, one per reading (`[]` for no readings). "
        "Aim for O(log n) per reading."
    ),
    hints=[
        "Keep the smaller half in a max-heap (store negatives) and the larger half in a min-heap.",
        "Rebalance so the low heap has the same size as the high heap, or one more.",
    ],
    explanation=(
        "With the halves balanced, the median is the low heap's top (odd count) or the mean of "
        "both tops (even count). Each reading costs O(log n), instead of re-sorting each time."
    ),
    function="""
        import heapq


        def running_medians(values):
            low, high, out = [], [], []
            for value in values:
                if low and value > -low[0]:
                    heapq.heappush(high, value)
                else:
                    heapq.heappush(low, -value)
                if len(low) > len(high) + 1:
                    heapq.heappush(high, -heapq.heappop(low))
                elif len(high) > len(low):
                    heapq.heappush(low, -heapq.heappop(high))
                if len(low) > len(high):
                    out.append(float(-low[0]))
                else:
                    out.append((-low[0] + high[0]) / 2)
            return out
    """,
    check="""
        def running_medians(values):
            out = []
            for i in range(1, len(values) + 1):
                s = sorted(values[:i])
                out.append(s[i // 2] if i % 2 else (s[i // 2 - 1] + s[i // 2]) / 2)
            return out
    """,
    show="[float(x) for x in result]",
    cases=[
        [[5, 15, 1, 3]],
        [[]],
        [[2, 2, 2, 2]],
        [[-4, -1, -7, 10, 0]],
        [[1]],
        [_ints(1500, -1000, 1000)],
    ],
)

Q(
    id="pyi-merge-cost",
    title="Cheapest way to combine archives",
    topic="Heaps",
    pattern="greedy: always combine the two smallest",
    difficulty="Medium",
    prompt="""
        Archives of sizes `sizes` must be combined into one, two at a time. Combining two
        archives costs the sum of their sizes and gives one archive of that size. Find the
        smallest total cost. No archives, or one, costs 0.
    """,
    returns="Return the minimum total cost.",
    hints=[
        "Small archives should be combined first: their sizes are paid again in every later step.",
        "A min-heap gives the two smallest each time.",
    ],
    explanation=(
        "Each size is paid once per level it sits under, so the cheapest plan always merges "
        "the two smallest (the Huffman argument). With a heap: O(n log n)."
    ),
    function="""
        import heapq


        def min_merge_cost(sizes):
            heap = list(sizes)
            heapq.heapify(heap)
            total = 0
            while len(heap) > 1:
                merged = heapq.heappop(heap) + heapq.heappop(heap)
                total += merged
                heapq.heappush(heap, merged)
            return total
    """,
    check="""
        from functools import lru_cache


        def min_merge_cost(sizes):
            @lru_cache(maxsize=None)
            def best(state):
                if len(state) <= 1:
                    return 0
                options = []
                for i in range(len(state)):
                    for j in range(i + 1, len(state)):
                        merged = state[i] + state[j]
                        rest = state[:i] + state[i + 1:j] + state[j + 1:] + (merged,)
                        options.append(merged + best(tuple(sorted(rest))))
                return min(options)
            return best(tuple(sorted(sizes)))
    """,
    cases=[
        [[4, 3, 2, 6]],
        [[]],
        [[10]],
        [[5, 5, 5, 5]],
        [[0, 0, 7, 1]],
        [[8, 1, 3, 9, 2, 2, 7]],
    ],
)

# --------------------------------------------------------------------------- linked lists

Q(
    id="pyi-partition-chain",
    title="Partition a linked list around a pivot",
    topic="Linked lists",
    pattern="two chains, then join",
    difficulty="Medium",
    prompt=CHAIN_HELP
    + """
        Rewire the list so that every node whose value is less than `pivot` comes before every
        node whose value is `pivot` or more, keeping the original order inside each group.
    """,
    returns="Return the values of the rewired list, from its new head to its end.",
    hints=[
        "Walk the list once, appending each node to a 'before' chain or an 'after' chain.",
        "Link the end of 'before' to the start of 'after'.",
    ],
    explanation=(
        "Two chains built in one pass keep each group's order (a stable partition). Joining "
        "them and ending the 'after' chain with -1 gives the list: O(n) time, O(1) extra links."
    ),
    function="""
        def partition_chain(nodes, head, pivot):
            before, after = [], []
            i = head
            while i != -1:
                (before if nodes[i]["value"] < pivot else after).append(i)
                i = nodes[i]["next"]
            order = before + after
            for a, b in zip(order, order[1:] + [-1]):
                nodes[a]["next"] = b
            values, i = [], order[0] if order else -1
            while i != -1:
                values.append(nodes[i]["value"])
                i = nodes[i]["next"]
            return values
    """,
    check="""
        def partition_chain(nodes, head, pivot):
            values, i = [], head
            while i != -1:
                values.append(nodes[i]["value"])
                i = nodes[i]["next"]
            return [v for v in values if v < pivot] + [v for v in values if v >= pivot]
    """,
    cases=[
        [*_chain([1, 4, 3, 2, 5, 2]), 3],
        [*_chain([]), 0],
        [*_chain([7, 8, 9]), 1],
        [*_chain([7, 8, 9]), 100],
        [*_chain([3, 3, 1, 3]), 3],
        [*_chain(_ints(400, -50, 50)), 0],
    ],
)

Q(
    id="pyi-chain-palindrome",
    title="Does the linked list read the same both ways?",
    topic="Linked lists",
    pattern="walk the list, compare from both ends",
    difficulty="Easy",
    prompt=CHAIN_HELP
    + """
        Decide whether the values read the same from the head to the end as from the end back
        to the head. An empty list counts as a palindrome.
    """,
    returns=(
        "Return `True` or `False`. Follow-up: do it with O(1) extra memory by reversing the "
        "second half, and restore it before returning."
    ),
    hints=[
        "Collecting the values in a list and comparing it with its reverse is a fine first answer.",
        "For O(1) memory: find the middle with a slow and a fast pointer, reverse the second half.",
    ],
    explanation=(
        "Walk the `next` indices from `head`, collecting values, and compare with the reverse: "
        "O(n) time and memory. The two-pointer version reverses the second half in place."
    ),
    function="""
        def is_palindrome_chain(nodes, head):
            values, i = [], head
            while i != -1:
                values.append(nodes[i]["value"])
                i = nodes[i]["next"]
            return values == values[::-1]
    """,
    cases=[
        _chain([1, 2, 2, 1]),
        _chain([1, 2, 3]),
        _chain([]),
        _chain([5]),
        _chain([1, 2, 3, 2, 1]),
        _chain([1, 1, 2, 1]),
        _chain([4, 4]),
    ],
)

Q(
    id="pyi-cycle-entry",
    title="Where does the cycle start?",
    topic="Linked lists",
    pattern="Floyd's tortoise and hare",
    difficulty="Medium",
    prompt="""
        A linked structure is given as `next_index`: node `i` points to node `next_index[i]`,
        and `-1` means it points nowhere. Starting from `head`, follow the links. If the walk
        enters a cycle, find the first node of that cycle; nodes not reachable from `head`
        do not matter.
    """,
    returns="Return the index of the node where the cycle starts, or -1 if the walk ends. Aim for O(1) extra memory.",
    hints=[
        "A set of visited nodes works but uses O(n) memory.",
        "Floyd: a slow and a fast pointer meet inside the cycle; then one pointer restarted at "
        "head, both moving one step, meet at the entry.",
    ],
    explanation=(
        "If the tail before the cycle has length a and they meet b steps into the cycle of "
        "length c, then a = c − b (mod c): walking a steps from head and from the meeting "
        "point lands both on the entry. O(n) time, O(1) memory."
    ),
    function="""
        def cycle_entry(next_index, head):
            slow = fast = head
            while fast != -1 and next_index[fast] != -1:
                slow = next_index[slow]
                fast = next_index[next_index[fast]]
                if slow == fast:
                    slow = head
                    while slow != fast:
                        slow = next_index[slow]
                        fast = next_index[fast]
                    return slow
            return -1
    """,
    check="""
        def cycle_entry(next_index, head):
            seen, i = set(), head
            while i != -1 and i not in seen:
                seen.add(i)
                i = next_index[i]
            return i
    """,
    cases=[
        [[1, 2, 3, 1], 0],
        [[1, 2, -1], 0],
        [[0], 0],
        [[], -1],
        [[1, 2, 0], 0],
        [[-1, 2, 1, 4, 3], 0],
        [[3, -1, 1, 4, 5, 6, 4], 0],
        [list(range(1, 3000)) + [1200], 0],
    ],
)

Q(
    id="pyi-add-digit-lists",
    title="Add two numbers stored as digit lists",
    topic="Linked lists",
    pattern="carry through the digits",
    difficulty="Medium",
    prompt="""
        Two non-negative integers are stored as lists of digits, least significant digit
        first: `[2, 4, 3]` is 342. Add them digit by digit, as you would by hand. `[0]` is
        zero; there are no extra trailing zeros.
    """,
    returns="Return the sum in the same form. Do not convert the whole lists to `int`.",
    hints=[
        "Walk both lists together; a missing digit counts as 0.",
        "Keep the carry; a carry left at the end adds one more digit.",
    ],
    explanation=(
        "Each position adds two digits and the carry: the digit is `total % 10`, the new "
        "carry `total // 10`. O(max(m, n)), and it works for numbers of any length."
    ),
    function="""
        def add_digit_lists(left, right):
            out, carry, i = [], 0, 0
            while i < len(left) or i < len(right) or carry:
                total = carry + (left[i] if i < len(left) else 0) + (right[i] if i < len(right) else 0)
                out.append(total % 10)
                carry = total // 10
                i += 1
            return out
    """,
    check="""
        def add_digit_lists(left, right):
            value = int("".join(map(str, left[::-1]))) + int("".join(map(str, right[::-1])))
            return [int(d) for d in str(value)[::-1]]
    """,
    cases=[
        [[2, 4, 3], [5, 6, 4]],
        [[0], [0]],
        [[9, 9, 9], [1]],
        [[1], [9, 9]],
        [[5], [5]],
        [_ints(500, 0, 9) + [7], _ints(300, 0, 9) + [1]],
    ],
)

# --------------------------------------------------------------------------- trees

Q(
    id="pyi-tree-levels",
    signature="def level_values(tree: list[int | None]) -> list[list[int]]:",
    title="Tree values level by level",
    topic="Trees",
    pattern="BFS with a queue, one level at a time",
    difficulty="Medium",
    prompt=TREE_HELP
    + """
        Group the tree's values by depth: the root's level first, then its children's, and so
        on, each level from left to right.
    """,
    returns="Return a list of levels, each a list of values (`[]` for an empty tree).",
    hints=[
        "First rebuild the tree from the level-order list (each non-None value takes the next two slots as its children).",
        "Then a queue: process all nodes of one level before the next.",
    ],
    explanation=(
        "Reading the list: a queue of the nodes waiting for children, each taking the next two "
        "entries. Then BFS level by level, collecting values. Both steps are O(n)."
    ),
    function="""
        from collections import deque


        def level_values(tree):
            if not tree:
                return []
            nodes = [[tree[0], None, None]]
            waiting, i = deque([nodes[0]]), 1
            while waiting and i < len(tree):
                parent = waiting.popleft()
                for side in (1, 2):
                    if i < len(tree) and tree[i] is not None:
                        child = [tree[i], None, None]
                        parent[side] = child
                        waiting.append(child)
                    i += 1
            levels, level = [], [nodes[0]]
            while level:
                levels.append([node[0] for node in level])
                level = [child for node in level for child in node[1:] if child]
            return levels
    """,
    check="""
        def level_values(tree):
            if not tree:
                return []
            kids, i, queue = {}, 1, [0]
            while queue and i < len(tree):
                p = queue.pop(0)
                for side in (0, 1):
                    if i < len(tree) and tree[i] is not None:
                        kids.setdefault(p, [None, None])[side] = i
                        queue.append(i)
                    i += 1
            out = []
            def walk(n, d):
                if len(out) == d:
                    out.append([])
                out[d].append(tree[n])
                for c in kids.get(n, [None, None]):
                    if c is not None:
                        walk(c, d + 1)
            walk(0, 0)
            return out
    """,
    cases=[
        [[3, 9, 20, None, None, 15, 7]],
        [[]],
        [[1]],
        [[1, 2, None, 3, None, 4]],
        [[1, None, 2, None, 3]],
        [[5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1]],
        [_tree(300)],
    ],
)

Q(
    id="pyi-balanced-tree",
    signature="def is_balanced(tree: list[int | None]) -> bool:",
    title="Is the tree height-balanced?",
    topic="Trees",
    pattern="post-order heights, stop early on imbalance",
    difficulty="Medium",
    prompt=TREE_HELP
    + """
        A tree is height-balanced when, at every node, the heights of its left and right
        subtrees differ by at most one. The empty tree is balanced.
    """,
    returns="Return `True` or `False`. Aim for O(n): compute each height once.",
    hints=[
        "A helper that returns a subtree's height, or -1 when it is already unbalanced.",
        "Checking the root only is not enough: an imbalance can hide deep inside.",
    ],
    explanation=(
        "Post-order: a node's height is 1 + the larger child height, computed once. Returning "
        "a marker as soon as a subtree is unbalanced keeps it O(n), instead of O(n²) for "
        "recomputing heights at every node."
    ),
    function="""
        def is_balanced(tree):
            kids, i, queue = {}, 1, [0] if tree else []
            while queue and i < len(tree):
                parent = queue.pop(0)
                for side in (0, 1):
                    if i < len(tree) and tree[i] is not None:
                        kids.setdefault(parent, [None, None])[side] = i
                        queue.append(i)
                    i += 1

            def height(node):
                if node is None:
                    return 0
                left, right = kids.get(node, [None, None])
                a, b = height(left), height(right)
                if a < 0 or b < 0 or abs(a - b) > 1:
                    return -1
                return 1 + max(a, b)

            return not tree or height(0) >= 0
    """,
    cases=[
        [[3, 9, 20, None, None, 15, 7]],
        [[1, 2, 2, 3, 3, None, None, 4, 4]],
        [[]],
        [[1, 2, None, 3]],
        [[1, 2, 3, 4, None, None, 5, 6, None, None, 7]],
        [[1, 2, 3, 4, 5, 6, 7, 8]],
    ],
)

Q(
    id="pyi-mirror-tree",
    signature="def mirror_tree(tree: list[int | None]) -> list[int | None]:",
    title="Mirror a binary tree",
    topic="Trees",
    pattern="swap children recursively",
    difficulty="Easy",
    prompt=TREE_HELP
    + """
        Mirror the tree: every node's left and right children swap places, all the way down.
    """,
    returns="Return the mirrored tree in the same level-order form, without trailing `None`s.",
    hints=[
        "Rebuild the tree, swap the two children of every node, then write it out in level order.",
        "When writing level order, list `None` for a missing child of a present node only.",
    ],
    explanation=(
        "Mirroring is a swap at every node (recursive or with a queue). Writing level order "
        "back: BFS over present nodes, appending each child or None, then trimming the "
        "trailing Nones. O(n)."
    ),
    function="""
        from collections import deque


        def mirror_tree(tree):
            if not tree:
                return []
            root = [tree[0], None, None]
            waiting, i = deque([root]), 1
            while waiting and i < len(tree):
                parent = waiting.popleft()
                for side in (1, 2):
                    if i < len(tree) and tree[i] is not None:
                        parent[side] = [tree[i], None, None]
                        waiting.append(parent[side])
                    i += 1
            out, queue = [], deque([root])
            while queue:
                node = queue.popleft()
                if node is None:
                    out.append(None)
                    continue
                out.append(node[0])
                queue.append(node[2])
                queue.append(node[1])
            while out and out[-1] is None:
                out.pop()
            return out
    """,
    cases=[
        [[4, 2, 7, 1, 3, 6, 9]],
        [[]],
        [[1]],
        [[1, 2]],
        [[1, None, 2, None, 3]],
        [[2, 2, 2, 3, None, None, 3]],
        [_tree(120)],
    ],
)

# --------------------------------------------------------------------------- graphs

Q(
    id="pyi-network-components",
    title="Groups of connected machines",
    topic="Graphs",
    pattern="DFS/BFS from each unvisited node",
    difficulty="Medium",
    prompt="""
        A network has machines `0 .. n-1` and undirected links `edges` (pairs `[a, b]`). Two
        machines are in the same group when a path of links joins them. Links may repeat, and
        a machine may link to itself.
    """,
    returns=(
        "Return the groups, each sorted ascending, and the groups ordered by their smallest "
        "machine. A machine with no links is a group of its own."
    ),
    hints=[
        "Build an adjacency list, then start a DFS or BFS from every machine not yet seen.",
        "Visiting machines 0, 1, 2… in order gives the groups already ordered by their smallest member.",
    ],
    explanation=(
        "Each traversal collects one component; a visited set keeps every machine in exactly "
        "one. O(n + e). Sorting each group gives the required shape."
    ),
    function="""
        def network_components(n, edges):
            links = [[] for _ in range(n)]
            for a, b in edges:
                links[a].append(b)
                links[b].append(a)
            seen, groups = [False] * n, []
            for start in range(n):
                if seen[start]:
                    continue
                seen[start] = True
                stack, group = [start], []
                while stack:
                    node = stack.pop()
                    group.append(node)
                    for other in links[node]:
                        if not seen[other]:
                            seen[other] = True
                            stack.append(other)
                groups.append(sorted(group))
            return groups
    """,
    check="""
        def network_components(n, edges):
            parent = list(range(n))
            def find(x):
                while parent[x] != x:
                    x = parent[x]
                return x
            for a, b in edges:
                parent[find(a)] = find(b)
            groups = {}
            for x in range(n):
                groups.setdefault(find(x), []).append(x)
            return sorted(groups.values())
    """,
    cases=[
        [5, [[0, 1], [1, 2], [3, 4]]],
        [3, []],
        [0, []],
        [4, [[0, 0], [1, 2], [2, 1], [1, 2]]],
        [6, [[5, 0], [4, 1], [3, 5]]],
        [300, [[_rng.randrange(300), _rng.randrange(300)] for _ in range(220)]],
    ],
)

Q(
    id="pyi-warehouse-route",
    title="Shortest route through a warehouse",
    topic="Graphs",
    pattern="BFS on a grid",
    difficulty="Medium",
    prompt="""
        A warehouse floor is a grid: `0` is free, `1` is a shelf. A robot at `start` (`[row,
        col]`) moves up, down, left or right, one free cell per move, and must reach `finish`.
    """,
    returns="Return the fewest moves, or -1 if `finish` cannot be reached (or either end is a shelf).",
    hints=[
        "Breadth-first search from `start`: the first time a cell is reached is by a shortest path.",
        "Mark cells as seen when you add them to the queue, not when you take them out.",
    ],
    explanation=(
        "Every move costs the same, so BFS layers are distances. Each cell enters the queue "
        "at most once: O(rows × cols)."
    ),
    function="""
        from collections import deque


        def shortest_route(grid, start, finish):
            rows, cols = len(grid), len(grid[0])
            (sr, sc), (fr, fc) = start, finish
            if grid[sr][sc] or grid[fr][fc]:
                return -1
            dist = {(sr, sc): 0}
            queue = deque([(sr, sc)])
            while queue:
                r, c = queue.popleft()
                if (r, c) == (fr, fc):
                    return dist[(r, c)]
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and not grid[nr][nc] and (nr, nc) not in dist:
                        dist[(nr, nc)] = dist[(r, c)] + 1
                        queue.append((nr, nc))
            return -1
    """,
    check="""
        def shortest_route(grid, start, finish):
            rows, cols = len(grid), len(grid[0])
            INF = 10**9
            d = [[INF] * cols for _ in range(rows)]
            if grid[start[0]][start[1]] or grid[finish[0]][finish[1]]:
                return -1
            d[start[0]][start[1]] = 0
            changed = True
            while changed:
                changed = False
                for r in range(rows):
                    for c in range(cols):
                        if grid[r][c]:
                            continue
                        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                            if 0 <= nr < rows and 0 <= nc < cols and d[nr][nc] + 1 < d[r][c]:
                                d[r][c] = d[nr][nc] + 1
                                changed = True
            v = d[finish[0]][finish[1]]
            return -1 if v == INF else v
    """,
    cases=[
        [[[0, 0, 0], [1, 1, 0], [0, 0, 0]], [0, 0], [2, 0]],
        [[[0]], [0, 0], [0, 0]],
        [[[0, 1], [1, 0]], [0, 0], [1, 1]],
        [[[0, 0], [0, 1]], [0, 0], [1, 1]],
        [[[0, 0, 0, 0], [0, 1, 1, 0], [0, 0, 1, 0], [1, 0, 0, 0]], [3, 1], [0, 3]],
        [[[1 if _rng.random() < 0.25 else 0 for _ in range(30)] for _ in range(30)], [0, 0], [29, 29]],
    ],
)

Q(
    id="pyi-task-order",
    title="An order to run dependent tasks",
    topic="Graphs",
    pattern="Kahn's topological sort with a heap",
    difficulty="Medium",
    prompt="""
        `tasks` are named jobs; each pair `[a, b]` in `dependencies` means `a` must run before
        `b`. Find an order that runs every task after its prerequisites. When several tasks
        are ready, run the alphabetically smallest first. Pairs may repeat.
    """,
    returns="Return the task names in run order, or `[]` if a cycle makes it impossible.",
    hints=[
        "Count each task's unmet prerequisites; tasks at 0 are ready.",
        "Keep the ready tasks in a min-heap so the smallest name always runs next.",
    ],
    explanation=(
        "Kahn's algorithm: run a ready task, then lower its dependants' counts. If some task "
        "never reaches 0, there is a cycle. With a heap: O((n + e) log n). Duplicate pairs "
        "must count once."
    ),
    function="""
        import heapq


        def execution_order(tasks, dependencies):
            after = {task: set() for task in tasks}
            for a, b in dependencies:
                after[a].add(b)
            waiting = {task: 0 for task in tasks}
            for a in after:
                for b in after[a]:
                    waiting[b] += 1
            ready = [task for task in tasks if waiting[task] == 0]
            heapq.heapify(ready)
            order = []
            while ready:
                task = heapq.heappop(ready)
                order.append(task)
                for b in after[task]:
                    waiting[b] -= 1
                    if waiting[b] == 0:
                        heapq.heappush(ready, b)
            return order if len(order) == len(tasks) else []
    """,
    check="""
        def execution_order(tasks, dependencies):
            pairs = {tuple(p) for p in dependencies}
            done, order = set(), []
            while len(order) < len(tasks):
                ready = sorted(t for t in tasks if t not in done and all(a in done for a, b in pairs if b == t))
                if not ready:
                    return []
                order.append(ready[0])
                done.add(ready[0])
            return order
    """,
    cases=[
        [["build", "test", "deploy", "lint"], [["build", "test"], ["test", "deploy"], ["lint", "deploy"]]],
        [["b", "a", "c"], []],
        [["a", "b"], [["a", "b"], ["b", "a"]]],
        [["x"], [["x", "x"]]],
        [[], []],
        [["a", "b", "c", "d"], [["a", "c"], ["a", "c"], ["b", "c"], ["c", "d"]]],
        [[f"t{i:03d}" for i in range(120)], [[f"t{a:03d}", f"t{b:03d}"] for a, b in {tuple(sorted(_rng.sample(range(120), 2))) for _ in range(300)}]],
    ],
)

Q(
    id="pyi-merge-profiles",
    title="Merge profiles that share an email",
    topic="Graphs",
    pattern="union-find over emails",
    difficulty="Medium",
    prompt="""
        Each profile is `{"id": int, "emails": [str, ...]}`. Two profiles belong to the same
        person when they share an email, directly or through a chain of profiles. Merge each
        person's profiles. A profile without emails stays on its own.
    """,
    returns=(
        'Return one `{"id": ..., "emails": [...]}` per person: the smallest id of the merged '
        "profiles and all their emails, unique and sorted. Order the result by id."
    ),
    hints=[
        "Union-find on profile positions: join a profile with the first profile that used each of its emails.",
        "Then gather emails by the root of each profile.",
    ],
    explanation=(
        "A dict from email to the first profile that had it turns 'shares an email' into "
        "unions; path compression keeps finds cheap. Grouping by root then gives each person. "
        "Near O(total emails)."
    ),
    function="""
        def merge_profiles(profiles):
            parent = list(range(len(profiles)))

            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            owner = {}
            for i, profile in enumerate(profiles):
                for email in profile["emails"]:
                    if email in owner:
                        parent[find(i)] = find(owner[email])
                    else:
                        owner[email] = i
            groups = {}
            for i, profile in enumerate(profiles):
                group = groups.setdefault(find(i), {"id": profile["id"], "emails": set()})
                group["id"] = min(group["id"], profile["id"])
                group["emails"].update(profile["emails"])
            return sorted(
                ({"id": g["id"], "emails": sorted(g["emails"])} for g in groups.values()),
                key=lambda g: g["id"],
            )
    """,
    check="""
        def merge_profiles(profiles):
            groups = [[p["id"], set(p["emails"])] for p in profiles]
            changed = True
            while changed:
                changed = False
                for i in range(len(groups)):
                    for j in range(i + 1, len(groups)):
                        if groups[i][1] & groups[j][1]:
                            groups[i] = [min(groups[i][0], groups[j][0]), groups[i][1] | groups[j][1]]
                            del groups[j]
                            changed = True
                            break
                    if changed:
                        break
            return sorted(({"id": g, "emails": sorted(e)} for g, e in groups), key=lambda g: g["id"])
    """,
    cases=[
        [[{"id": 4, "emails": ["an@x.vn", "an@y.vn"]}, {"id": 2, "emails": ["an@y.vn"]}, {"id": 9, "emails": ["binh@x.vn"]}]],
        [[{"id": 1, "emails": ["a"]}, {"id": 2, "emails": ["b"]}, {"id": 3, "emails": ["b", "c"]}, {"id": 0, "emails": ["c", "a"]}]],
        [[{"id": 5, "emails": []}, {"id": 6, "emails": []}]],
        [[{"id": 7, "emails": ["z", "z"]}]],
        [[]],
        [[{"id": i, "emails": [f"m{_rng.randrange(150)}" for _ in range(_rng.randint(0, 3))]} for i in range(200)]],
    ],
)

Q(
    id="pyi-connection-replay",
    signature="def connection_answers(n: int, operations: list[list]) -> list[int]:",
    title="Are these two still connected?",
    topic="Graphs",
    pattern="union-find with path compression",
    difficulty="Medium",
    prompt="""
        Nodes `0 .. n-1` start unconnected. `operations` arrive in order: `["link", a, b]`
        connects two nodes, `["check", a, b]` asks whether they are connected (through any
        chain of links made so far). Links are never removed.
    """,
    returns="Return one answer per check, in order: `1` if connected, `0` if not. A node is connected to itself.",
    hints=[
        "Union-find: `find` returns a node's root; `link` joins two roots.",
        "Path compression (and union by size) make each operation almost O(1).",
    ],
    explanation=(
        "Re-running a graph search for each check would be O(n) per query. Union-find answers "
        "each in near-constant amortized time, which matters for many operations."
    ),
    function="""
        def connection_answers(n, operations):
            parent = list(range(n))

            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            answers = []
            for op, a, b in operations:
                if op == "link":
                    parent[find(a)] = find(b)
                else:
                    answers.append(1 if find(a) == find(b) else 0)
            return answers
    """,
    check="""
        def connection_answers(n, operations):
            links, out = [set() for _ in range(n)], []
            for op, a, b in operations:
                if op == "link":
                    links[a].add(b)
                    links[b].add(a)
                else:
                    seen, stack = {a}, [a]
                    while stack:
                        x = stack.pop()
                        for y in links[x]:
                            if y not in seen:
                                seen.add(y)
                                stack.append(y)
                    out.append(1 if b in seen else 0)
            return out
    """,
    cases=[
        [5, [["check", 0, 1], ["link", 0, 1], ["link", 1, 2], ["check", 0, 2], ["check", 3, 4], ["link", 3, 3], ["check", 3, 3]]],
        [2, [["link", 0, 1], ["link", 1, 0], ["check", 1, 0]]],
        [3, []],
        [4, [["check", 2, 3]]],
        [400, [[_rng.choice(["link", "check", "check"]), _rng.randrange(400), _rng.randrange(400)] for _ in range(1500)]],
    ],
)

# --------------------------------------------------------------------------- greedy & intervals

Q(
    id="pyi-reservation-removals",
    title="Fewest reservations to cancel",
    topic="Intervals",
    pattern="greedy by earliest end",
    difficulty="Medium",
    prompt="""
        Each reservation is `[start, end)`: it includes `start` and ends just before `end`, so
        `[1, 3]` and `[3, 5]` do not overlap. Cancel as few reservations as possible so that
        the remaining ones never overlap.
    """,
    returns="Return the smallest number of reservations to cancel.",
    hints=[
        "Keep as many as possible instead: that is the classic activity selection.",
        "Sort by end; keep a reservation when it starts at or after the end of the last one kept.",
    ],
    explanation=(
        "Choosing the reservation that ends first always leaves the most room for the rest, "
        "so the greedy keeps a maximum set; the answer is n minus that. O(n log n)."
    ),
    function="""
        def min_removals(reservations):
            kept, last_end = 0, None
            for start, end in sorted(reservations, key=lambda r: r[1]):
                if last_end is None or start >= last_end:
                    kept += 1
                    last_end = end
            return len(reservations) - kept
    """,
    check="""
        def min_removals(reservations):
            rs = sorted(reservations, key=lambda r: r[1])
            best = []
            for i, (s, e) in enumerate(rs):
                best.append(1 + max([best[j] for j in range(i) if rs[j][1] <= s], default=0))
            return len(rs) - max(best, default=0)
    """,
    cases=[
        [[[1, 2], [2, 3], [3, 4], [1, 3]]],
        [[[1, 2], [1, 2], [1, 2]]],
        [[[1, 2], [2, 3]]],
        [[]],
        [[[1, 10], [2, 3], [4, 5], [6, 7]]],
        [[[s, s + _rng.randint(1, 30)] for s in _ints(400, 0, 1000)]],
    ],
)

Q(
    id="pyi-insert-maintenance",
    title="Insert a maintenance window",
    topic="Intervals",
    pattern="one pass: before, overlapping, after",
    difficulty="Medium",
    prompt="""
        `schedule` is a list of maintenance windows `[start, end]`, sorted by start and not
        overlapping or touching. Insert `window`, merging it with every window it overlaps or
        touches (`[1, 3]` and `[3, 6]` merge into `[1, 6]`).
    """,
    returns="Return the new schedule, sorted and without overlaps. Aim for one pass, O(n).",
    hints=[
        "Copy the windows that end before the new one starts.",
        "Widen the new window with every window that touches it, then copy the rest.",
    ],
    explanation=(
        "Because the schedule is already sorted and disjoint, only one contiguous block of "
        "windows can touch the new one. Three phases of one pass: O(n), no sorting needed."
    ),
    function="""
        def insert_window(schedule, window):
            start, end = window
            out, i = [], 0
            while i < len(schedule) and schedule[i][1] < start:
                out.append(schedule[i])
                i += 1
            while i < len(schedule) and schedule[i][0] <= end:
                start = min(start, schedule[i][0])
                end = max(end, schedule[i][1])
                i += 1
            out.append([start, end])
            return out + schedule[i:]
    """,
    check="""
        def insert_window(schedule, window):
            merged = []
            for s, e in sorted(schedule + [window]):
                if merged and s <= merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], e)
                else:
                    merged.append([s, e])
            return merged
    """,
    cases=[
        [[[1, 3], [6, 9]], [2, 5]],
        [[[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]],
        [[], [5, 7]],
        [[[5, 6]], [1, 2]],
        [[[1, 2]], [5, 6]],
        [[[2, 3], [5, 6]], [0, 10]],
        [[[1, 3], [6, 9]], [3, 6]],
    ],
)

# --------------------------------------------------------------------------- prefix sums

Q(
    id="pyi-target-runs",
    title="Runs of days that add up to a target",
    topic="Prefix sums",
    pattern="prefix sums with a counter of earlier totals",
    difficulty="Medium",
    prompt="""
        `movements` are an account's signed daily changes. Count the runs of consecutive days
        (at least one day) whose changes add up exactly to `target`.
    """,
    returns="Return the number of such runs. Aim for O(n): values can be negative.",
    hints=[
        "A run i..j sums to target when prefix[j] − prefix[i−1] = target.",
        "Walk once, counting how many earlier prefix totals equal `current − target`.",
    ],
    explanation=(
        "With negatives a sliding window does not work. A Counter of prefix totals seen so far "
        "(starting with {0: 1}) answers 'how many runs end here' in O(1): O(n) in all."
    ),
    function="""
        from collections import Counter


        def count_target_runs(movements, target):
            seen, total, runs = Counter({0: 1}), 0, 0
            for value in movements:
                total += value
                runs += seen[total - target]
                seen[total] += 1
            return runs
    """,
    check="""
        def count_target_runs(movements, target):
            n = len(movements)
            return sum(1 for i in range(n) for j in range(i, n) if sum(movements[i:j + 1]) == target)
    """,
    cases=[
        [[1, 1, 1], 2],
        [[3, -1, 2, -2, 4], 2],
        [[0, 0, 0], 0],
        [[], 5],
        [[5], 5],
        [_ints(300, -5, 5), 3],
    ],
)

Q(
    id="pyi-divisible-run",
    title="A run whose sum divides evenly",
    topic="Prefix sums",
    pattern="prefix sums modulo k, first index of each remainder",
    difficulty="Medium",
    prompt="""
        Decide whether `values` has a run of at least two consecutive values whose sum is a
        multiple of `divisor` (`divisor` ≥ 1; 0 is a multiple of everything).
    """,
    returns="Return `True` or `False`. Aim for O(n).",
    hints=[
        "Two prefix sums with the same remainder mod `divisor` enclose a run divisible by it.",
        "Remember the first index of each remainder; the run must span at least two values.",
    ],
    explanation=(
        "Keep the first position of each prefix remainder, with remainder 0 at position −1. A "
        "repeat at least two positions later is the answer. Python's % is never negative, so "
        "negative values need no care. O(n)."
    ),
    function="""
        def has_divisible_run(values, divisor):
            first = {0: -1}
            total = 0
            for i, value in enumerate(values):
                total = (total + value) % divisor
                if total in first:
                    if i - first[total] >= 2:
                        return True
                else:
                    first[total] = i
            return False
    """,
    check="""
        def has_divisible_run(values, divisor):
            n = len(values)
            return any(sum(values[i:j + 1]) % divisor == 0 for i in range(n) for j in range(i + 1, n))
    """,
    cases=[
        [[23, 2, 4, 6, 7], 6],
        [[23, 2, 6, 4, 7], 13],
        [[5, 0], 3],
        [[6], 6],
        [[1, 2], 1],
        [[-3, 1, 2], 7],
        [[], 4],
        [_ints(400, 1, 10**6), 997],
    ],
)

Q(
    id="pyi-rectangle-totals",
    title="Many rectangle sums over one grid",
    topic="Prefix sums",
    pattern="2D prefix sums",
    difficulty="Medium",
    prompt="""
        `grid` is a matrix of integers. Each query `[r1, c1, r2, c2]` asks for the sum of the
        cells from row `r1` to `r2` and column `c1` to `c2`, all inclusive. Answer every query.
    """,
    returns="Return the sums, one per query in order. Build something once so that each query is O(1).",
    hints=[
        "P[r][c] = sum of the rectangle from (0, 0) to (r−1, c−1), with an extra row and column of zeros.",
        "A query is P[r2+1][c2+1] − P[r1][c2+1] − P[r2+1][c1] + P[r1][c1].",
    ],
    explanation=(
        "The 2D prefix table costs O(rows × cols) once; inclusion–exclusion then answers each "
        "query with four lookups, instead of summing the rectangle every time."
    ),
    function="""
        def rectangle_totals(grid, queries):
            rows, cols = len(grid), len(grid[0]) if grid else 0
            p = [[0] * (cols + 1) for _ in range(rows + 1)]
            for r in range(rows):
                for c in range(cols):
                    p[r + 1][c + 1] = grid[r][c] + p[r][c + 1] + p[r + 1][c] - p[r][c]
            return [p[r2 + 1][c2 + 1] - p[r1][c2 + 1] - p[r2 + 1][c1] + p[r1][c1] for r1, c1, r2, c2 in queries]
    """,
    check="""
        def rectangle_totals(grid, queries):
            return [sum(grid[r][c] for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)) for r1, c1, r2, c2 in queries]
    """,
    cases=[
        [[[3, 0, 1], [5, 6, 3], [1, 2, 0]], [[1, 1, 2, 2], [0, 0, 0, 0], [0, 0, 2, 2]]],
        [[[-1, -2], [3, 4]], [[0, 0, 1, 1], [0, 1, 1, 1]]],
        [[[7]], []],
        [[[1, 2, 3, 4]], [[0, 1, 0, 2], [0, 3, 0, 3]]],
        [[_ints(40, -9, 9) for _ in range(40)], [sorted(_rng.sample(range(40), 2))[:1] + sorted(_rng.sample(range(40), 2))[:1] + [39, 39] for _ in range(300)]],
    ],
)

Q(
    id="pyi-balance-position",
    title="The balance point of a list",
    topic="Prefix sums",
    pattern="running left sum against the total",
    difficulty="Easy",
    prompt="""
        Find the first position `i` where the sum of the values before `i` equals the sum of
        the values after `i` (the value at `i` belongs to neither side; an empty side sums
        to 0).
    """,
    returns="Return that position (from 0), or -1 if there is none.",
    hints=[
        "The right side is `total − left − values[i]`.",
        "Walk once, adding each value to `left` after checking its position.",
    ],
    explanation=(
        "Knowing the total, each position's right sum is one subtraction away, so one pass "
        "checks them all: O(n) instead of summing both sides every time."
    ),
    function="""
        def balance_position(values):
            total, left = sum(values), 0
            for i, value in enumerate(values):
                if left == total - left - value:
                    return i
                left += value
            return -1
    """,
    check="""
        def balance_position(values):
            for i in range(len(values)):
                if sum(values[:i]) == sum(values[i + 1:]):
                    return i
            return -1
    """,
    cases=[
        [[1, 7, 3, 6, 5, 6]],
        [[1, 2, 3]],
        [[2, 1, -1]],
        [[]],
        [[0]],
        [[-1, -1, 0, 1, 1, 0]],
        [[4, 0, 0, -4, 0]],
    ],
)

Q(
    id="pyi-circular-best-run",
    title="Best run on a circular list",
    topic="Dynamic programming",
    pattern="Kadane for the max and for the min",
    difficulty="Medium",
    prompt="""
        `values` is circular: after the last value comes the first again. Find the largest sum
        of a non-empty run of consecutive values, using each position at most once (a run may
        wrap around the end).
    """,
    returns="Return the largest sum. Aim for O(n).",
    hints=[
        "A run that does not wrap is the usual maximum subarray (Kadane).",
        "A run that wraps is the total minus a minimum subarray in the middle.",
    ],
    explanation=(
        "Answer = max(best run, total − worst run). When every value is negative the second "
        "form would pick the empty run, so then the answer is the best run alone. O(n)."
    ),
    function="""
        def best_circular_total(values):
            best = worst = current_best = current_worst = values[0]
            for value in values[1:]:
                current_best = max(value, current_best + value)
                current_worst = min(value, current_worst + value)
                best = max(best, current_best)
                worst = min(worst, current_worst)
            total = sum(values)
            return best if best < 0 else max(best, total - worst)
    """,
    check="""
        def best_circular_total(values):
            n = len(values)
            return max(sum(values[(i + k) % n] for k in range(length)) for i in range(n) for length in range(1, n + 1))
    """,
    cases=[
        [[1, -2, 3, -2]],
        [[5, -3, 5]],
        [[-3, -2, -3]],
        [[7]],
        [[0, 0, 0]],
        [[3, -1, 2, -1]],
        [_ints(120, -20, 20)],
    ],
)

# --------------------------------------------------------------------------- matrix & bits

Q(
    id="pyi-recolor-region",
    title="Recolor a region of pixels",
    topic="Graphs",
    pattern="flood fill (BFS/DFS)",
    difficulty="Easy",
    prompt="""
        `grid` holds pixel colors. Starting from the pixel `start` (`[row, col]`), recolor it
        and every pixel connected to it up, down, left or right through pixels of the same
        original color, to `new_color`.
    """,
    returns="Return the grid after recoloring.",
    hints=[
        "Remember the start's original color, then visit neighbours that have it.",
        "If `new_color` equals the original color, nothing changes (and a naive fill never stops).",
    ],
    explanation=(
        "A stack or queue of pixels to paint; painting a pixel before pushing its neighbours "
        "stops revisits. O(rows × cols)."
    ),
    function="""
        def recolor_region(grid, start, new_color):
            r0, c0 = start
            old = grid[r0][c0]
            if old == new_color:
                return grid
            stack = [(r0, c0)]
            grid[r0][c0] = new_color
            while stack:
                r, c = stack.pop()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] == old:
                        grid[nr][nc] = new_color
                        stack.append((nr, nc))
            return grid
    """,
    cases=[
        [[[1, 1, 1], [1, 1, 0], [1, 0, 1]], [1, 1], 2],
        [[[0, 0], [0, 0]], [0, 0], 0],
        [[[5]], [0, 0], 9],
        [[[1, 2, 1], [2, 1, 2], [1, 2, 1]], [1, 1], 7],
        [[[3, 3, 4], [4, 3, 4], [3, 3, 3]], [0, 0], 8],
    ],
)

Q(
    id="pyi-missing-identifier",
    title="The one missing identifier",
    topic="Bit manipulation",
    pattern="XOR of indexes and values",
    difficulty="Easy",
    prompt="""
        `ids` holds `n` distinct numbers taken from `0 .. n`, so exactly one number of that
        range is missing. Find it. The list is not sorted.
    """,
    returns="Return the missing number. Aim for O(n) time and O(1) extra memory.",
    hints=[
        "x ^ x = 0 and x ^ 0 = x: XOR all of 0..n together with all the values.",
        "Everything present cancels out; the missing number remains.",
    ],
    explanation=(
        "XOR-ing every index 0..n with every value leaves only the number without a partner. "
        "The sum formula n(n+1)/2 − sum also works. O(n), O(1) memory."
    ),
    function="""
        def missing_identifier(ids):
            missing = len(ids)
            for i, value in enumerate(ids):
                missing ^= i ^ value
            return missing
    """,
    check="""
        def missing_identifier(ids):
            return next(x for x in range(len(ids) + 1) if x not in set(ids))
    """,
    cases=[
        [[3, 0, 1]],
        [[0, 1]],
        [[1]],
        [[]],
        [[9, 6, 4, 2, 3, 5, 7, 0, 1]],
        [_rng.sample(range(3001), 3000)],
    ],
)

Q(
    id="pyi-differing-bits",
    title="How many bits differ?",
    topic="Bit manipulation",
    pattern="XOR, then count the ones",
    difficulty="Easy",
    prompt="""
        Given two non-negative integers, count the bit positions where their binary forms
        differ.
    """,
    returns="Return the number of differing bits.",
    hints=[
        "`left ^ right` has a 1 exactly where they differ.",
        "Count ones with `x & (x - 1)` (drops the lowest one) or `bin(x).count('1')`.",
    ],
    explanation=(
        "XOR marks the differing positions; counting its set bits is the Hamming distance. "
        "Brian Kernighan's trick loops once per set bit."
    ),
    function="""
        def differing_bits(left, right):
            x, count = left ^ right, 0
            while x:
                x &= x - 1
                count += 1
            return count
    """,
    cases=[[1, 4], [3, 1], [0, 0], [255, 0], [2**40, 1], [123456789, 987654321]],
)

Q(
    id="pyi-swap-bit-pairs",
    title="Swap neighbouring bits",
    topic="Bit manipulation",
    pattern="masks for even and odd positions",
    difficulty="Easy",
    prompt="""
        `value` is an unsigned 32-bit integer. Swap every pair of neighbouring bits: bit 0
        with bit 1, bit 2 with bit 3, and so on up to bit 30 with bit 31.
    """,
    returns="Return the new integer. Try it with a constant number of operations, without a loop.",
    hints=[
        "`0xAAAAAAAA` keeps the odd positions, `0x55555555` the even ones.",
        "Shift the odd bits right by one, the even bits left by one, and OR them.",
    ],
    explanation=(
        "((value & 0xAAAAAAAA) >> 1) | ((value & 0x55555555) << 1) moves all odd bits down and "
        "all even bits up at once. The masks keep the result within 32 bits."
    ),
    function="""
        def swap_bit_pairs(value):
            return ((value & 0xAAAAAAAA) >> 1) | ((value & 0x55555555) << 1)
    """,
    check="""
        def swap_bit_pairs(value):
            bits = [(value >> i) & 1 for i in range(32)]
            for i in range(0, 32, 2):
                bits[i], bits[i + 1] = bits[i + 1], bits[i]
            return sum(b << i for i, b in enumerate(bits))
    """,
    cases=[[2], [1], [0], [0xFFFFFFFF], [0x80000000], [10], [0x12345678]],
)

# --------------------------------------------------------------------------- parsing

Q(
    id="pyi-flatten-record",
    signature="def flatten_record(record: dict) -> dict:",
    title="Flatten a nested record",
    topic="Strings & parsing",
    pattern="recursive walk carrying the path",
    difficulty="Easy",
    prompt="""
        Flatten a nested JSON-like `record` (dicts, lists, and plain values) into one dict.
        Each plain value's key is its path: dict keys and list positions joined with `.`, as
        in `"user.tags.0"`. An empty dict or list is kept as a value at its own path. Keys
        never contain a `.`.
    """,
    returns="Return the flat dict (key order does not matter).",
    hints=[
        "A helper `walk(value, path)`: dicts and lists recurse with `path + '.' + key`.",
        "The first level has no leading dot.",
    ],
    explanation=(
        "Depth-first walk; containers recurse, anything else (including None) is a leaf "
        "stored at its path. Empty containers are leaves too, or they would vanish."
    ),
    function="""
        def flatten_record(record):
            flat = {}

            def walk(value, path):
                if isinstance(value, (dict, list)) and value:
                    items = value.items() if isinstance(value, dict) else enumerate(value)
                    for key, inner in items:
                        walk(inner, f"{path}.{key}" if path else str(key))
                else:
                    flat[path] = value

            for key, value in record.items():
                walk(value, str(key))
            return flat
    """,
    cases=[
        [{"user": {"name": "An", "tags": ["a", "b"]}, "active": True}],
        [{}],
        [{"a": {}, "b": [], "c": None}],
        [{"x": [[1, 2], [3]], "y": {"z": {"w": 0}}}],
        [{"order": {"lines": [{"sku": "A", "qty": 2}, {"sku": "B", "qty": 1}], "paid": False}}],
    ],
)

Q(
    id="pyi-gateway-logs",
    title="Summarize gateway logs by hour",
    topic="Strings & parsing",
    pattern="split, validate, count in nested dicts",
    difficulty="Easy",
    prompt="""
        Each line of `lines` should look like `2025-03-01T10:15:00Z|/api/orders|200`: a UTC
        time, a route and an HTTP status. A line is malformed when it does not have exactly
        three `|`-separated fields, the time is not a valid `YYYY-MM-DDTHH:MM:SSZ`, or the
        status is not a number from 100 to 599.
    """,
    returns=(
        'Return `{"hours": {...}, "malformed": n}` where `hours` maps each hour (`"2025-03-01T10"`) '
        'to a dict counting its statuses by class (`"2xx"`, `"4xx"`…), with only the classes seen.'
    ),
    hints=[
        "`datetime.strptime(text, '%Y-%m-%dT%H:%M:%SZ')` rejects impossible dates such as Feb 30.",
        "The hour key is the first 13 characters of a valid time.",
    ],
    explanation=(
        "Validate each line fully before counting it; a try/except around parsing keeps one bad "
        "line from stopping the rest. Nested `setdefault` (or defaultdict) does the counting."
    ),
    function="""
        from datetime import datetime


        def summarize_logs(lines):
            hours, malformed = {}, 0
            for line in lines:
                parts = line.split("|")
                try:
                    if len(parts) != 3:
                        raise ValueError
                    datetime.strptime(parts[0], "%Y-%m-%dT%H:%M:%SZ")
                    status = int(parts[2])
                    if not parts[2].isdigit() or not 100 <= status <= 599:
                        raise ValueError
                except ValueError:
                    malformed += 1
                    continue
                bucket = hours.setdefault(parts[0][:13], {})
                kind = f"{status // 100}xx"
                bucket[kind] = bucket.get(kind, 0) + 1
            return {"hours": hours, "malformed": malformed}
    """,
    cases=[
        [["2025-03-01T10:15:00Z|/api/orders|200", "2025-03-01T10:59:59Z|/api/orders|404", "2025-03-01T11:00:00Z|/api/pay|200", "garbage", "2025-03-01T10:20:00Z|/api/orders|201"]],
        [[]],
        [["2025-02-30T10:00:00Z|/x|200", "2025-03-01T10:00:00Z|/x|99", "2025-03-01T10:00:00Z|/x|abc", "2025-03-01T10:00:00Z|/x", "2025-03-01T10:00:00Z|/x|200|extra"]],
        [["2024-12-31T23:59:59Z|/a|503", "2025-01-01T00:00:00Z|/a|302", "2025-01-01T00:30:00Z|/a|302"]],
    ],
)

# --------------------------------------------------------------------------- designs

Q(
    id="pyi-lru-replay",
    signature="def replay_lru(capacity: int, operations: list[list]) -> list[int]:",
    title="Replay an LRU cache",
    topic="Design",
    pattern="OrderedDict (or dict + doubly linked list)",
    difficulty="Medium",
    prompt="""
        Simulate a cache that holds at most `capacity` keys and, when full, evicts the least
        recently used key. `operations` are `["put", key, value]` or `["get", key]`. Both a
        get that finds its key and a put touch the key (make it most recently used). Putting an
        existing key updates its value.
    """,
    returns="Return the result of every get in order: the value, or -1 when the key is not cached.",
    hints=[
        "`collections.OrderedDict` keeps keys in use order: `move_to_end` and `popitem(last=False)`.",
        "With capacity 0 nothing is ever stored.",
    ],
    explanation=(
        "An ordered dict gives O(1) lookup, touch and eviction of the oldest key: the same "
        "contract as a hash map plus a doubly linked list, which is what interviewers then ask "
        "you to build by hand."
    ),
    function="""
        from collections import OrderedDict


        def replay_lru(capacity, operations):
            cache, out = OrderedDict(), []
            for op in operations:
                if op[0] == "get":
                    if op[1] in cache:
                        cache.move_to_end(op[1])
                        out.append(cache[op[1]])
                    else:
                        out.append(-1)
                elif capacity > 0:
                    cache[op[1]] = op[2]
                    cache.move_to_end(op[1])
                    if len(cache) > capacity:
                        cache.popitem(last=False)
            return out
    """,
    check="""
        def replay_lru(capacity, operations):
            order, values, out = [], {}, []
            for op in operations:
                if op[0] == "get":
                    if op[1] in values:
                        order.remove(op[1])
                        order.append(op[1])
                        out.append(values[op[1]])
                    else:
                        out.append(-1)
                elif capacity > 0:
                    if op[1] in values:
                        order.remove(op[1])
                    values[op[1]] = op[2]
                    order.append(op[1])
                    if len(order) > capacity:
                        del values[order.pop(0)]
            return out
    """,
    cases=[
        [2, [["put", 1, 1], ["put", 2, 2], ["get", 1], ["put", 3, 3], ["get", 2], ["put", 4, 4], ["get", 1], ["get", 3], ["get", 4]]],
        [0, [["put", 1, 1], ["get", 1]]],
        [1, [["put", 1, 10], ["put", 1, 11], ["get", 1], ["put", 2, 20], ["get", 1], ["get", 2]]],
        [2, [["get", 5]]],
        [50, [["get", _rng.randrange(80)] if _rng.random() < 0.5 else ["put", _rng.randrange(80), _rng.randrange(1000)] for _ in range(2000)]],
    ],
)

Q(
    id="pyi-rate-limiter",
    title="A sliding-window rate limiter",
    topic="Design",
    pattern="a deque of accepted times per client",
    difficulty="Medium",
    prompt="""
        Requests `events` arrive in time order as `{"client": str, "t": seconds}`. A client may
        have at most `limit` accepted requests in any window of `window` seconds: a request at
        time `t` is accepted when fewer than `limit` of that client's accepted requests have a
        time greater than `t - window`. Rejected requests use no capacity.
    """,
    returns="Return one flag per request, in order: `1` accepted, `0` rejected.",
    hints=[
        "Keep, per client, a deque of the times of its accepted requests.",
        "Before deciding, drop times that are `<= t - window`.",
    ],
    explanation=(
        "Each accepted time enters and leaves its deque once, so the whole replay is O(n). "
        "Counting only accepted requests is what makes a rejected burst not lock a client out."
    ),
    function="""
        from collections import deque


        def rate_limit(events, limit, window):
            recent, flags = {}, []
            for event in events:
                times = recent.setdefault(event["client"], deque())
                while times and times[0] <= event["t"] - window:
                    times.popleft()
                if len(times) < limit:
                    times.append(event["t"])
                    flags.append(1)
                else:
                    flags.append(0)
            return flags
    """,
    check="""
        def rate_limit(events, limit, window):
            accepted, flags = [], []
            for e in events:
                used = sum(1 for c, t in accepted if c == e["client"] and t > e["t"] - window)
                if used < limit:
                    accepted.append((e["client"], e["t"]))
                    flags.append(1)
                else:
                    flags.append(0)
            return flags
    """,
    cases=[
        [[{"client": "a", "t": 1}, {"client": "a", "t": 2}, {"client": "a", "t": 3}, {"client": "b", "t": 3}, {"client": "a", "t": 11}], 2, 10],
        [[{"client": "a", "t": 0}, {"client": "a", "t": 10}], 1, 10],
        [[{"client": "a", "t": 5}, {"client": "a", "t": 5}, {"client": "a", "t": 5}], 2, 1],
        [[{"client": "x", "t": 1}], 0, 60],
        [[], 3, 10],
        [[{"client": _rng.choice("abc"), "t": t} for t in sorted(_ints(800, 0, 2000))], 4, 30],
    ],
)

Q(
    id="pyi-bloom-filter",
    signature="def bloom_replay(operations: list[list], bit_count: int, hashes: list[list[int]]) -> list[int]:",
    title="Replay a Bloom filter",
    topic="Design",
    pattern="k hash positions in a bit array",
    difficulty="Medium",
    prompt="""
        A Bloom filter is an array of `bit_count` bits, all 0 at first. Hash `j` maps a key `x`
        to position `(a_j * x + b_j) % bit_count`, with `[a_j, b_j]` taken from `hashes`.
        `["add", x]` sets the bits at all of `x`'s positions; `["check", x]` answers whether
        all of them are set. False positives are expected: that is how the structure works.
    """,
    returns="Return one answer per check, in order: `1` if every position is set, else `0`.",
    hints=[
        "One integer can be the bit array: set a bit with `bits |= 1 << p`, test with `bits >> p & 1`.",
        "Never store the keys themselves.",
    ],
    explanation=(
        "Adding sets k bits; a check is 'maybe present' only if all k are set. Different keys "
        "can set the same bits, so a check can say 1 for a key never added, but never 0 for "
        "one that was."
    ),
    function="""
        def bloom_replay(operations, bit_count, hashes):
            bits, answers = 0, []
            for op, key in operations:
                positions = [(a * key + b) % bit_count for a, b in hashes]
                if op == "add":
                    for p in positions:
                        bits |= 1 << p
                else:
                    answers.append(1 if all(bits >> p & 1 for p in positions) else 0)
            return answers
    """,
    cases=[
        [[["add", 3], ["check", 3], ["check", 4], ["add", 4], ["check", 4]], 16, [[1, 0], [3, 5]]],
        [[["check", 1]], 8, [[1, 1]]],
        [[["add", 1], ["check", 9]], 8, [[1, 0]]],
        [[["add", 7], ["add", 7], ["check", 7], ["check", 0]], 32, [[5, 1], [7, 2], [11, 3]]],
        [[[_rng.choice(["add", "check"]), _rng.randrange(1000)] for _ in range(600)], 512, [[31, 7], [17, 3], [101, 11]]],
    ],
)

Q(
    id="pyi-setting-at-time",
    signature="def settings_at(versions: list[dict], queries: list[dict]) -> list[str | None]:",
    title="Which setting was in effect?",
    topic="Design",
    pattern="per-key sorted versions + binary search",
    difficulty="Medium",
    prompt="""
        `versions` are configuration changes `{"key": str, "t": int, "value": str}`. A version
        is in effect from its time `t` on, until a later version of the same key. For each
        query `{"key": str, "t": int}`, find the value in effect at time `t`. When two versions
        of a key have the same `t`, the one later in `versions` wins.
    """,
    returns="Return one value per query, in order, or `None` when no version of that key existed yet.",
    hints=[
        "Group versions by key and sort each group by time (a stable sort keeps the later one last on ties).",
        "`bisect_right` on the times finds the last version with time `<= t`.",
    ],
    explanation=(
        "Sorting once per key costs O(n log n); each query is then a binary search, O(log n), "
        "instead of scanning every version."
    ),
    function="""
        from bisect import bisect_right


        def settings_at(versions, queries):
            by_key = {}
            for v in versions:
                by_key.setdefault(v["key"], []).append((v["t"], v["value"]))
            times = {}
            for key, items in by_key.items():
                items.sort(key=lambda item: item[0])
                times[key] = [t for t, _ in items]
            out = []
            for q in queries:
                items = by_key.get(q["key"], [])
                i = bisect_right(times.get(q["key"], []), q["t"])
                out.append(items[i - 1][1] if i else None)
            return out
    """,
    check="""
        def settings_at(versions, queries):
            out = []
            for q in queries:
                found = None
                best = None
                for v in versions:
                    if v["key"] == q["key"] and v["t"] <= q["t"] and (best is None or v["t"] >= best):
                        best, found = v["t"], v["value"]
                out.append(found)
            return out
    """,
    cases=[
        [[{"key": "theme", "t": 5, "value": "light"}, {"key": "theme", "t": 9, "value": "dark"}, {"key": "lang", "t": 1, "value": "vi"}], [{"key": "theme", "t": 4}, {"key": "theme", "t": 5}, {"key": "theme", "t": 100}, {"key": "lang", "t": 3}, {"key": "tz", "t": 3}]],
        [[{"key": "a", "t": 2, "value": "x"}, {"key": "a", "t": 2, "value": "y"}], [{"key": "a", "t": 2}]],
        [[], [{"key": "a", "t": 1}]],
        [[{"key": "a", "t": 9, "value": "late"}, {"key": "a", "t": 1, "value": "early"}], [{"key": "a", "t": 5}]],
        [[{"key": f"k{_rng.randrange(5)}", "t": _rng.randrange(1000), "value": f"v{i}"} for i in range(400)], [{"key": f"k{_rng.randrange(6)}", "t": _rng.randrange(1100)} for _ in range(300)]],
    ],
)

Q(
    id="pyi-autocomplete",
    signature="def suggest(terms: list[dict], prefixes: list[str], k: int) -> list[list[str]]:",
    title="Autocomplete suggestions",
    topic="Design",
    pattern="trie (or sorted terms + binary search)",
    difficulty="Medium",
    prompt="""
        `terms` are `{"term": str, "freq": int}` with distinct terms. For each prefix in
        `prefixes`, suggest up to `k` terms that start with it, most frequent first and
        alphabetically on ties. A term equal to the prefix counts; the empty prefix matches
        every term.
    """,
    returns="Return one list of suggestions per prefix, in order (an empty list when nothing matches).",
    hints=[
        "A trie node can keep the terms below it; or sort the terms and binary-search the prefix range.",
        "Rank with the key `(-freq, term)`.",
    ],
    explanation=(
        "Sorted terms put every match of a prefix in one contiguous range, found with two "
        "binary searches; ranking that range by (-freq, term) gives the top k. A trie does the "
        "same walk character by character."
    ),
    function="""
        from bisect import bisect_left


        def suggest(terms, prefixes, k):
            ordered = sorted(terms, key=lambda t: t["term"])
            words = [t["term"] for t in ordered]
            out = []
            for prefix in prefixes:
                start = bisect_left(words, prefix)
                end = start
                while end < len(words) and words[end].startswith(prefix):
                    end += 1
                ranked = sorted(ordered[start:end], key=lambda t: (-t["freq"], t["term"]))
                out.append([t["term"] for t in ranked[:k]])
            return out
    """,
    check="""
        def suggest(terms, prefixes, k):
            return [[t["term"] for t in sorted((t for t in terms if t["term"].startswith(p)), key=lambda t: (-t["freq"], t["term"]))[:k]] for p in prefixes]
    """,
    cases=[
        [[{"term": "data", "freq": 9}, {"term": "database", "freq": 12}, {"term": "date", "freq": 9}, {"term": "dog", "freq": 3}], ["da", "dat", "data", "x", "d"], 2],
        [[{"term": "b", "freq": 1}, {"term": "a", "freq": 1}], [""], 5],
        [[], ["a"], 3],
        [[{"term": "sql", "freq": 5}], ["sql", "sqlx"], 1],
        [[{"term": "".join(_rng.choice("abc") for _ in range(_rng.randint(1, 6))), "freq": _rng.randint(1, 20)} for _ in range(300)], ["a", "ab", "ca", "bbb", ""], 4],
    ],
)

Q(
    id="pyi-shard-ring",
    signature="def route_keys(shards: list[dict], events: list[dict], ring_size: int) -> list[str | None]:",
    title="Route keys on a consistent-hash ring",
    topic="Design",
    pattern="sorted tokens + bisect, with wraparound",
    difficulty="Hard",
    prompt="""
        A ring has positions `0 .. ring_size-1`. Each shard owns some token positions:
        `shards` lists the starting ones as `{"name": str, "tokens": [int, ...]}`. Then
        `events` happen in order: `{"op": "join", "name", "tokens"}` adds a shard,
        `{"op": "leave", "name"}` removes one, `{"op": "route", "key": int}` asks which shard
        serves a key. A key sits at `key % ring_size` and is served by the shard owning the
        first token at or after that position, wrapping to the smallest token. When shards
        share a token position, the alphabetically smallest name owns it.
    """,
    returns="Return the shard name for each route event, in order, or `None` when no shard is on the ring.",
    hints=[
        "Keep a sorted list of (token, name); `bisect_left` finds the first token at or after a position.",
        "Rebuild or update the sorted list on join and leave; an index past the end wraps to 0.",
    ],
    explanation=(
        "Consistent hashing: adding or removing a shard only moves the keys between it and its "
        "neighbouring tokens. Sorting (token, name) pairs makes the alphabetical tie rule fall "
        "out of the ordering. Each route is O(log t)."
    ),
    function="""
        from bisect import bisect_left


        def route_keys(shards, events, ring_size):
            owners = {s["name"]: list(s["tokens"]) for s in shards}
            ring = sorted((t, name) for name, tokens in owners.items() for t in tokens)
            out = []
            for event in events:
                if event["op"] == "join":
                    owners[event["name"]] = list(event["tokens"])
                elif event["op"] == "leave":
                    owners.pop(event["name"], None)
                else:
                    if not ring:
                        out.append(None)
                        continue
                    i = bisect_left(ring, (event["key"] % ring_size, ""))
                    out.append(ring[i % len(ring)][1])
                    continue
                ring = sorted((t, name) for name, tokens in owners.items() for t in tokens)
            return out
    """,
    check="""
        def route_keys(shards, events, ring_size):
            owners = {s["name"]: list(s["tokens"]) for s in shards}
            out = []
            for e in events:
                if e["op"] == "join":
                    owners[e["name"]] = list(e["tokens"])
                elif e["op"] == "leave":
                    owners.pop(e["name"], None)
                else:
                    pairs = [(t, n) for n, ts in owners.items() for t in ts]
                    if not pairs:
                        out.append(None)
                        continue
                    pos = e["key"] % ring_size
                    after = [p for p in pairs if p[0] >= pos]
                    out.append(min(after or pairs)[1])
            return out
    """,
    cases=[
        [[{"name": "s1", "tokens": [10, 60]}, {"name": "s2", "tokens": [30]}], [{"op": "route", "key": 5}, {"op": "route", "key": 35}, {"op": "route", "key": 61}, {"op": "join", "name": "s3", "tokens": [40]}, {"op": "route", "key": 35}, {"op": "leave", "name": "s1"}, {"op": "route", "key": 61}], 100],
        [[], [{"op": "route", "key": 3}], 10],
        [[{"name": "b", "tokens": [5]}, {"name": "a", "tokens": [5]}], [{"op": "route", "key": 2}, {"op": "leave", "name": "a"}, {"op": "route", "key": 15}], 10],
        [[{"name": "only", "tokens": [7]}], [{"op": "leave", "name": "only"}, {"op": "route", "key": 7}, {"op": "join", "name": "back", "tokens": [1, 2]}, {"op": "route", "key": 7}], 8],
        [[{"name": f"n{i}", "tokens": _rng.sample(range(1000), 3)} for i in range(8)], [{"op": "route", "key": _rng.randrange(10**6)} if _rng.random() < 0.8 else {"op": "leave", "name": f"n{_rng.randrange(8)}"} for _ in range(300)], 1000],
    ],
)

Q(
    id="pyi-expiring-credits",
    title="Spend credits that expire",
    topic="Design",
    pattern="min-heap by expiry, atomic spend",
    difficulty="Hard",
    prompt="""
        Replay `events` in order (times never decrease). `{"t", "op": "grant", "id", "amount",
        "expires"}` adds credits usable while `t < expires`. `{"t", "op": "use", "amount"}`
        spends credits, taking from the grant that expires soonest first (ties: smaller `id`);
        if the usable credits are fewer than `amount`, the use is rejected and nothing changes.
        `{"t", "op": "balance"}` asks for the usable credits at time `t`.
    """,
    returns="Return one result per use (`1` done, `0` rejected) and per balance (the amount), in event order.",
    hints=[
        "A min-heap of [expires, id, remaining]; drop grants whose `expires <= t` before each event.",
        "Check the usable total first, so a rejected use changes nothing.",
    ],
    explanation=(
        "Spending the soonest-expiring credit first wastes the least. Popping expired grants "
        "lazily keeps the heap correct, and checking the total before spending makes a use "
        "all-or-nothing. O(log n) per grant consumed."
    ),
    function="""
        import heapq


        def replay_credits(events):
            heap, out = [], []
            for event in events:
                t = event["t"]
                while heap and heap[0][0] <= t:
                    heapq.heappop(heap)
                if event["op"] == "grant":
                    if t < event["expires"]:
                        heapq.heappush(heap, [event["expires"], event["id"], event["amount"]])
                elif event["op"] == "balance":
                    out.append(sum(item[2] for item in heap))
                else:
                    need = event["amount"]
                    if sum(item[2] for item in heap) < need:
                        out.append(0)
                        continue
                    while need:
                        take = min(need, heap[0][2])
                        heap[0][2] -= take
                        need -= take
                        if heap[0][2] == 0:
                            heapq.heappop(heap)
                    out.append(1)
            return out
    """,
    check="""
        def replay_credits(events):
            grants, out = [], []
            for e in events:
                live = [g for g in grants if g[0] > e["t"] and g[2] > 0]
                if e["op"] == "grant":
                    grants.append([e["expires"], e["id"], e["amount"]])
                elif e["op"] == "balance":
                    out.append(sum(g[2] for g in live))
                else:
                    if sum(g[2] for g in live) < e["amount"]:
                        out.append(0)
                        continue
                    need = e["amount"]
                    for g in sorted(live):
                        take = min(need, g[2])
                        g[2] -= take
                        need -= take
                    out.append(1)
            return out
    """,
    cases=[
        [[{"t": 0, "op": "grant", "id": 1, "amount": 10, "expires": 5}, {"t": 1, "op": "grant", "id": 2, "amount": 5, "expires": 3}, {"t": 2, "op": "use", "amount": 7}, {"t": 2, "op": "balance"}, {"t": 3, "op": "balance"}, {"t": 4, "op": "use", "amount": 9}, {"t": 5, "op": "balance"}]],
        [[{"t": 0, "op": "use", "amount": 1}, {"t": 0, "op": "balance"}]],
        [[{"t": 0, "op": "grant", "id": 2, "amount": 3, "expires": 10}, {"t": 0, "op": "grant", "id": 1, "amount": 3, "expires": 10}, {"t": 1, "op": "use", "amount": 4}, {"t": 1, "op": "balance"}, {"t": 10, "op": "balance"}]],
        [[{"t": 5, "op": "grant", "id": 1, "amount": 9, "expires": 5}, {"t": 5, "op": "balance"}]],
        [[{"t": 0, "op": "grant", "id": 1, "amount": 4, "expires": 9}, {"t": 1, "op": "use", "amount": 5}, {"t": 2, "op": "balance"}]],
        [sorted(
            [{"t": t, "op": "grant", "id": i, "amount": _rng.randint(1, 20), "expires": t + _rng.randint(1, 60)} for i, t in enumerate(_ints(150, 0, 500))]
            + [{"t": t, "op": "use", "amount": _rng.randint(1, 30)} for t in _ints(150, 0, 500)]
            + [{"t": t, "op": "balance"} for t in _ints(60, 0, 500)],
            key=lambda e: e["t"],
        )],
    ],
)

# --------------------------------------------------------------------------- hard classics

Q(
    id="pyi-shortest-cover",
    title="Shortest stretch containing every required letter",
    topic="Sliding window",
    pattern="expand right, shrink left while still covering",
    difficulty="Hard",
    prompt="""
        Find the shortest contiguous part of `text` that contains every character of
        `required`, counting repeats (`"aab"` needs two `a`s and one `b`). Letters are
        case-sensitive. If several shortest parts exist, take the one that starts first.
    """,
    returns='Return that part, or `""` when none exists or `required` is empty. Aim for O(len(text)).',
    hints=[
        "Count what is still missing; move the right end until nothing is missing.",
        "Then move the left end as far as possible while still covering, and record the window.",
    ],
    explanation=(
        "Each end only moves forward, so the window slides in O(n). A single 'missing' counter "
        "tells in O(1) whether the window covers `required`."
    ),
    function="""
        from collections import Counter


        def shortest_cover(text, required):
            if not required:
                return ""
            need, missing = Counter(required), len(required)
            best, left = None, 0
            for right, char in enumerate(text):
                if need[char] > 0:
                    missing -= 1
                need[char] -= 1
                while missing == 0:
                    if best is None or right - left + 1 < best[1] - best[0]:
                        best = (left, right + 1)
                    need[text[left]] += 1
                    if need[text[left]] > 0:
                        missing += 1
                    left += 1
            return text[best[0]:best[1]] if best else ""
    """,
    check="""
        from collections import Counter


        def shortest_cover(text, required):
            if not required:
                return ""
            need = Counter(required)
            for length in range(1, len(text) + 1):
                for i in range(len(text) - length + 1):
                    if not need - Counter(text[i:i + length]):
                        return text[i:i + length]
            return ""
    """,
    cases=[
        ["ADOBECODEBANC", "ABC"],
        ["a", "aa"],
        ["aa", "aa"],
        ["abc", ""],
        ["xyz", "a"],
        ["abAB", "ab"],
        ["bbaac", "abc"],
        ["".join(_rng.choice("abcdef") for _ in range(160)), "fedcba"],
    ],
)

Q(
    id="pyi-retained-water",
    title="Rain water between walls",
    topic="Two pointers",
    pattern="two pointers with running maxima",
    difficulty="Hard",
    prompt="""
        `heights` describes an elevation profile of unit-width columns. After rain, water
        settles above each column up to the lower of the highest walls on its left and right.
        Compute the total water held.
    """,
    returns="Return the total units of water. Aim for O(n) time and O(1) extra memory.",
    hints=[
        "Water above column i = min(highest left, highest right) − heights[i], when positive.",
        "Two pointers: move the side with the lower running maximum; that side's water is known.",
    ],
    explanation=(
        "The side with the smaller maximum bounds the water there, whatever lies in between, "
        "so it can be settled and the pointer moved. O(n) time, O(1) memory, instead of "
        "two O(n) arrays of maxima."
    ),
    function="""
        def trapped_water(heights):
            left, right = 0, len(heights) - 1
            left_max = right_max = water = 0
            while left < right:
                if heights[left] < heights[right]:
                    left_max = max(left_max, heights[left])
                    water += left_max - heights[left]
                    left += 1
                else:
                    right_max = max(right_max, heights[right])
                    water += right_max - heights[right]
                    right -= 1
            return water
    """,
    check="""
        def trapped_water(heights):
            return sum(max(0, min(max(heights[:i + 1]), max(heights[i:])) - h) for i, h in enumerate(heights))
    """,
    cases=[
        [[0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]],
        [[4, 2, 0, 3, 2, 5]],
        [[]],
        [[3]],
        [[1, 2, 3, 4]],
        [[5, 5, 5]],
        [[5, 0, 5, 0, 5]],
        [_ints(800, 0, 100)],
    ],
)

Q(
    id="pyi-largest-rectangle",
    title="Largest rectangle under a histogram",
    topic="Stacks",
    pattern="monotonic stack of increasing heights",
    difficulty="Hard",
    prompt="""
        `heights` are the bars of a histogram, each one unit wide. Find the area of the largest
        rectangle that fits under the bars (it spans adjacent bars and is as tall as the
        lowest of them).
    """,
    returns="Return the largest area (0 for no bars). Aim for O(n).",
    hints=[
        "For each bar, the widest rectangle of its height reaches the nearest lower bar on each side.",
        "A stack of indexes with increasing heights finds those limits when a lower bar pops them.",
    ],
    explanation=(
        "When bar i is popped by a lower bar at j, its rectangle spans from just after the new "
        "stack top to j − 1. Every bar is pushed and popped once: O(n). A sentinel 0 at the end "
        "flushes the stack."
    ),
    function="""
        def largest_rectangle(heights):
            stack, best = [], 0
            for i, height in enumerate(heights + [0]):
                while stack and heights[stack[-1]] >= height:
                    top = stack.pop()
                    width = i if not stack else i - stack[-1] - 1
                    best = max(best, heights[top] * width)
                stack.append(i)
            return best
    """,
    check="""
        def largest_rectangle(heights):
            best = 0
            for i in range(len(heights)):
                low = heights[i]
                for j in range(i, len(heights)):
                    low = min(low, heights[j])
                    best = max(best, low * (j - i + 1))
            return best
    """,
    cases=[
        [[2, 1, 5, 6, 2, 3]],
        [[2, 4]],
        [[]],
        [[0, 0]],
        [[3, 3, 3, 3]],
        [[1, 2, 3, 4, 5]],
        [[6, 2, 5, 4, 5, 1, 6]],
        [_ints(600, 0, 1000)],
    ],
)

Q(
    id="pyi-smallest-distinct-subsequence",
    title="Smallest subsequence with each letter once",
    topic="Stacks",
    pattern="greedy monotonic stack with last positions",
    difficulty="Hard",
    prompt="""
        `text` has lowercase letters. Choose a subsequence (letters kept in their order) that
        contains every distinct letter of `text` exactly once and is alphabetically smallest
        among all such subsequences.
    """,
    returns="Return that subsequence.",
    hints=[
        "Record each letter's last position.",
        "Build the answer on a stack: pop a larger letter on top if it appears again later.",
    ],
    explanation=(
        "A larger letter before a smaller one can be dropped only if a later copy exists; the "
        "stack enforces that greedily, and a 'used' set keeps each letter once. O(n)."
    ),
    function="""
        def smallest_distinct_subsequence(text):
            last = {char: i for i, char in enumerate(text)}
            stack, used = [], set()
            for i, char in enumerate(text):
                if char in used:
                    continue
                while stack and stack[-1] > char and last[stack[-1]] > i:
                    used.discard(stack.pop())
                stack.append(char)
                used.add(char)
            return "".join(stack)
    """,
    check="""
        from itertools import combinations


        def smallest_distinct_subsequence(text):
            letters = set(text)
            best = None
            for idx in combinations(range(len(text)), len(letters)):
                s = "".join(text[i] for i in idx)
                if set(s) == letters and (best is None or s < best):
                    best = s
            return best or ""
    """,
    cases=[["bcabc"], ["cbacdcbc"], ["aaaa"], [""], ["abc"], ["ecbacba"], ["bbcaac"], ["leetcodeai"]],
)

Q(
    id="pyi-edit-distance",
    title="Edit distance between identifiers",
    topic="Dynamic programming",
    pattern="DP over prefixes, one row at a time",
    difficulty="Hard",
    prompt="""
        Find the fewest single-character edits that turn `left` into `right`. An edit inserts
        one character, deletes one, or replaces one.
    """,
    returns="Return the number of edits. Aim for O(len(left) × len(right)) time and O(len(right)) memory.",
    hints=[
        "d[i][j] = edits between the first i characters of `left` and the first j of `right`.",
        "If the characters match, d[i][j] = d[i-1][j-1]; else 1 + min of the three neighbours.",
    ],
    explanation=(
        "Each cell depends on the cell to the left, above and diagonally above-left, so one "
        "previous row is enough. The first row and column are the costs of building from or "
        "to the empty string."
    ),
    function="""
        def edit_distance(left, right):
            previous = list(range(len(right) + 1))
            for i, a in enumerate(left, start=1):
                current = [i]
                for j, b in enumerate(right, start=1):
                    current.append(previous[j - 1] if a == b else 1 + min(previous[j - 1], previous[j], current[j - 1]))
                previous = current
            return previous[-1]
    """,
    check="""
        from functools import lru_cache


        def edit_distance(left, right):
            @lru_cache(maxsize=None)
            def d(i, j):
                if i == 0 or j == 0:
                    return i + j
                if left[i - 1] == right[j - 1]:
                    return d(i - 1, j - 1)
                return 1 + min(d(i - 1, j - 1), d(i - 1, j), d(i, j - 1))
            return d(len(left), len(right))
    """,
    cases=[
        ["horse", "ros"],
        ["intention", "execution"],
        ["", "abc"],
        ["same", "same"],
        ["order_id", "orderid"],
        ["aaaa", "aa"],
        ["".join(_rng.choice("ab_") for _ in range(250)), "".join(_rng.choice("ab_") for _ in range(240))],
    ],
)

Q(
    id="pyi-integer-square-root",
    title="Largest square that fits",
    topic="Binary search",
    pattern="binary search on the answer",
    difficulty="Easy",
    prompt="""
        Given a non-negative integer `area`, find the largest integer `side` with
        `side * side <= area`.
    """,
    returns="Return `side`. Do it without `math.isqrt`, `math.sqrt` or `** 0.5`; aim for O(log area).",
    hints=[
        "The answer lies between 0 and `area`; binary search on it.",
        "Keep `low` as a side that fits and look for a bigger one.",
    ],
    explanation=(
        "`mid * mid <= area` is true up to the answer and false after it, so binary search "
        "finds the boundary in O(log area) steps, exact even for huge integers (floats are not)."
    ),
    function="""
        def fitting_side(area):
            low, high = 0, area
            while low < high:
                mid = (low + high + 1) // 2
                if mid * mid <= area:
                    low = mid
                else:
                    high = mid - 1
            return low
    """,
    check="""
        import math


        def fitting_side(area):
            return math.isqrt(area)
    """,
    cases=[[8], [16], [0], [1], [15], [2147395599], [10**30 + 12345]],
)

Q(
    id="pyi-reading-bounds",
    title="First and last position of a reading",
    topic="Binary search",
    pattern="two binary searches (lower and upper bound)",
    difficulty="Medium",
    prompt="""
        `readings` is sorted ascending and may repeat values. Find the first and last positions
        of `target` in it.
    """,
    returns="Return `[first, last]`, or `[-1, -1]` when the target is absent. Aim for O(log n).",
    hints=[
        "Search for the first position whose value is >= target, then for the first > target.",
        "`bisect_left` and `bisect_right` do exactly that; try writing one by hand.",
    ],
    explanation=(
        "Two lower-bound searches give the range in O(log n) even when the whole list is the "
        "target, where scanning outward from one match would be O(n)."
    ),
    function="""
        def reading_bounds(readings, target):
            def first_at_least(value):
                low, high = 0, len(readings)
                while low < high:
                    mid = (low + high) // 2
                    if readings[mid] < value:
                        low = mid + 1
                    else:
                        high = mid
                return low

            start = first_at_least(target)
            if start == len(readings) or readings[start] != target:
                return [-1, -1]
            return [start, first_at_least(target + 1) - 1]
    """,
    check="""
        def reading_bounds(readings, target):
            spots = [i for i, v in enumerate(readings) if v == target]
            return [spots[0], spots[-1]] if spots else [-1, -1]
    """,
    cases=[
        [[5, 7, 7, 8, 8, 10], 8],
        [[5, 7, 7, 8, 8, 10], 6],
        [[], 0],
        [[2, 2, 2, 2], 2],
        [[1], 1],
        [[1, 3], 4],
        [sorted(_ints(5000, 0, 400)), 200],
    ],
)
