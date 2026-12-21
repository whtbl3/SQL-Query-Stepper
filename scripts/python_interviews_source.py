"""Source of the Python interview problems (built by scripts/build_python_interviews.py).

Classic interview patterns, written for Chalkline in our own words: each problem reads stdin
and prints to stdout. `solution` is the reference program (private); `check`, when given, is a
slower brute-force program that must agree with it on every input; `inputs` are the test
inputs, the first being the public example. Expected outputs are computed by running the
reference, never typed by hand. Set optional `published_at` to an ISO 8601 timestamp with a
time zone when first publishing a problem to show it in the new-problem notifications."""

import random

_rng = random.Random(20261115)


def _nums(n, low, high):
    return " ".join(str(_rng.randint(low, high)) for _ in range(n))


def _two_sum_big():
    nums = _rng.sample(range(-10_000, 10_000), 2000)
    i, j = sorted(_rng.sample(range(2000), 2))
    target = nums[i] + nums[j]
    # Make the pair unique: drop any other pair that reaches the target.
    seen, keep = set(), []
    for k, value in enumerate(nums):
        if k in (i, j) or (target - value) not in seen:
            keep.append(value)
            seen.add(value)
    return " ".join(map(str, keep)) + f"\n{target}\n"


def _sorted_unique(n, low, high):
    return sorted(_rng.sample(range(low, high), n))


def _rotated(n):
    values = _sorted_unique(n, -5000, 5000)
    k = _rng.randrange(n)
    return values[k:] + values[:k]


PROBLEMS = [
    # ---------------------------------------------------------------- Arrays & hashing
    dict(
        id="pyi-two-sum",
        title="Two numbers that add up to a target",
        topic="Arrays & hashing",
        pattern="hash map lookup",
        difficulty="Easy",
        minutes=15,
        prompt=(
            "Given a list of integers and a target, find the two positions whose values add up "
            "to the target. Exactly one such pair exists, and the same position cannot be used "
            "twice.\n\n"
            "Input: the first line holds the integers separated by spaces; the second line "
            "holds the target.\n\n"
            "Output: the two indices (counting from 0), smaller first, separated by a space.\n\n"
            "A nested loop works, but interviewers expect one pass over the list (O(n)): aim for that."
        ),
        hints=[
            "For each value `x`, the partner you need is `target - x`.",
            "Keep a dict from value to index of everything seen so far.",
        ],
        explanation=(
            "Walk the list once, keeping `seen[value] = index`. For each `x`, if `target - x` "
            "is already in `seen`, the pair is found. O(n) time, O(n) memory."
        ),
        starter=(
            "def two_sum(nums, target):\n"
            "    # TODO: return [i, j] with i < j and nums[i] + nums[j] == target\n"
            "    return []\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "target = int(input())\n"
            "print(*two_sum(nums, target))\n"
        ),
        solution=(
            "def two_sum(nums, target):\n"
            "    seen = {}\n"
            "    for i, x in enumerate(nums):\n"
            "        if target - x in seen:\n"
            "            return [seen[target - x], i]\n"
            "        seen[x] = i\n"
            "    return []\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "target = int(input())\n"
            "print(*two_sum(nums, target))\n"
        ),
        check=(
            "nums = list(map(int, input().split()))\n"
            "target = int(input())\n"
            "print(*next([i, j] for j in range(len(nums)) for i in range(j) "
            "if nums[i] + nums[j] == target))\n"
        ),
        inputs=[
            "2 7 11 15\n9\n",
            "3 2 4\n6\n",
            "3 3\n6\n",
            "-1 -2 -3 -4 -5\n-8\n",
            "0 4 3 0\n0\n",
            "5 75 25\n100\n",
            _two_sum_big(),
        ],
    ),
    dict(
        id="pyi-contains-duplicate",
        title="Does any value repeat?",
        topic="Arrays & hashing",
        pattern="set membership",
        difficulty="Easy",
        minutes=10,
        prompt=(
            "Read a list of integers and print `True` if any value appears at least twice, "
            "otherwise `False`.\n\n"
            "Input: one line of integers separated by spaces (it may be empty).\n\n"
            "Output: `True` or `False`."
        ),
        hints=[
            "A `set` keeps each value once.",
            "Compare `len(set(nums))` with `len(nums)`, or stop at the first repeat.",
        ],
        explanation=(
            "A set drops repeats, so the list has a duplicate exactly when the set is smaller: "
            "`len(set(nums)) < len(nums)`. O(n)."
        ),
        starter=(
            "def contains_duplicate(nums):\n"
            "    # TODO\n"
            "    return None\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "print(contains_duplicate(nums))\n"
        ),
        solution=(
            "def contains_duplicate(nums):\n"
            "    return len(set(nums)) < len(nums)\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "print(contains_duplicate(nums))\n"
        ),
        check=(
            "nums = list(map(int, input().split()))\n"
            "print(any(nums[i] == nums[j] for j in range(len(nums)) for i in range(j)))\n"
        ),
        inputs=[
            "1 2 3 1\n",
            "1 2 3 4\n",
            "\n",
            "7\n",
            "-1 -1\n",
            _nums(3000, 0, 10**9) + "\n",
        ],
    ),
    dict(
        id="pyi-valid-anagram",
        title="Are two words anagrams?",
        topic="Arrays & hashing",
        pattern="character counting",
        difficulty="Easy",
        minutes=10,
        prompt=(
            "Two words are anagrams when one uses exactly the same letters as the other, each "
            "the same number of times (`listen` and `silent`).\n\n"
            "Input: two lines, one lowercase word on each.\n\n"
            "Output: `True` if they are anagrams, otherwise `False`."
        ),
        hints=[
            "Count each letter: `collections.Counter`.",
            "Or compare `sorted(a)` with `sorted(b)`.",
        ],
        explanation=(
            "`Counter(a) == Counter(b)` compares how many times each letter appears; it is "
            "O(n). Sorting both words works too in O(n log n)."
        ),
        starter=(
            "def is_anagram(a, b):\n"
            "    # TODO\n"
            "    return None\n\n\n"
            "a = input().strip()\n"
            "b = input().strip()\n"
            "print(is_anagram(a, b))\n"
        ),
        solution=(
            "from collections import Counter\n\n\n"
            "def is_anagram(a, b):\n"
            "    return Counter(a) == Counter(b)\n\n\n"
            "a = input().strip()\n"
            "b = input().strip()\n"
            "print(is_anagram(a, b))\n"
        ),
        check="a = input().strip()\nb = input().strip()\nprint(sorted(a) == sorted(b))\n",
        inputs=[
            "listen\nsilent\n",
            "rat\ncar\n",
            "a\na\n",
            "aab\nabb\n",
            "abc\nabcd\n",
            "\n\n",
        ],
    ),
    dict(
        id="pyi-group-anagrams",
        title="Group the anagrams",
        topic="Arrays & hashing",
        pattern="hash map of keys",
        difficulty="Medium",
        minutes=20,
        prompt=(
            "Group words that are anagrams of each other.\n\n"
            "Input: one line of lowercase words separated by spaces.\n\n"
            "Output: one group per line. Inside a group, words are sorted alphabetically and "
            "separated by spaces (a repeated word appears as many times as it was given). The "
            "lines are sorted alphabetically by their first word."
        ),
        hints=[
            "Two words are anagrams when their sorted letters are equal: use that as a dict key.",
            "`''.join(sorted(word))` gives a hashable key.",
        ],
        explanation=(
            "Map each word to the key `''.join(sorted(word))` in a `defaultdict(list)`. Each "
            "value is a group; sort inside each group, then sort the groups. O(n·k log k) for "
            "n words of length k."
        ),
        starter=(
            "def group_anagrams(words):\n"
            "    # TODO: return a list of groups (lists of words)\n"
            "    return []\n\n\n"
            "words = input().split()\n"
            "groups = sorted(sorted(group) for group in group_anagrams(words))\n"
            "for group in groups:\n"
            "    print(*group)\n"
        ),
        solution=(
            "from collections import defaultdict\n\n\n"
            "def group_anagrams(words):\n"
            "    groups = defaultdict(list)\n"
            "    for word in words:\n"
            "        groups[''.join(sorted(word))].append(word)\n"
            "    return list(groups.values())\n\n\n"
            "words = input().split()\n"
            "groups = sorted(sorted(group) for group in group_anagrams(words))\n"
            "for group in groups:\n"
            "    print(*group)\n"
        ),
        check=(
            "words = input().split()\n"
            "groups = []\n"
            "for w in words:\n"
            "    for g in groups:\n"
            "        if sorted(g[0]) == sorted(w):\n"
            "            g.append(w)\n"
            "            break\n"
            "    else:\n"
            "        groups.append([w])\n"
            "for g in sorted(sorted(g) for g in groups):\n"
            "    print(*g)\n"
        ),
        inputs=[
            "eat tea tan ate nat bat\n",
            "a\n",
            "abc bca cab xyz zyx\n",
            "dog god dog\n",
            "one two three\n",
        ],
    ),
    dict(
        id="pyi-top-k-frequent",
        title="The k most frequent values",
        topic="Arrays & hashing",
        pattern="counting + sorting",
        difficulty="Medium",
        minutes=20,
        prompt=(
            "Print the `k` values that appear most often in a list.\n\n"
            "Input: the first line holds integers separated by spaces; the second line holds "
            "`k` (at least 1 and at most the number of distinct values).\n\n"
            "Output: the `k` values on one line separated by spaces, most frequent first. When "
            "two values appear equally often, the smaller value comes first."
        ),
        hints=[
            "`collections.Counter` counts every value in one pass.",
            "Sort the distinct values by `(-count, value)`.",
        ],
        explanation=(
            "Count with `Counter`, then `sorted(counts, key=lambda v: (-counts[v], v))[:k]`: "
            "the negative count puts the most frequent first and the value breaks ties."
        ),
        starter=(
            "def top_k(nums, k):\n"
            "    # TODO\n"
            "    return []\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "k = int(input())\n"
            "print(*top_k(nums, k))\n"
        ),
        solution=(
            "from collections import Counter\n\n\n"
            "def top_k(nums, k):\n"
            "    counts = Counter(nums)\n"
            "    return sorted(counts, key=lambda v: (-counts[v], v))[:k]\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "k = int(input())\n"
            "print(*top_k(nums, k))\n"
        ),
        check=(
            "nums = list(map(int, input().split()))\n"
            "k = int(input())\n"
            "values = sorted(set(nums), key=lambda v: (-nums.count(v), v))\n"
            "print(*values[:k])\n"
        ),
        inputs=[
            "1 1 1 2 2 3\n2\n",
            "1\n1\n",
            "4 4 5 5 6\n2\n",
            "-1 -1 2 2 3 3 3\n3\n",
            _nums(2000, 0, 50) + "\n5\n",
        ],
    ),
    dict(
        id="pyi-product-except-self",
        title="Product of every other element",
        topic="Arrays & hashing",
        pattern="prefix and suffix products",
        difficulty="Medium",
        minutes=25,
        prompt=(
            "For each position, print the product of all the other numbers in the list. Do it "
            "without division (the list may contain zeros).\n\n"
            "Input: one line of at least two integers separated by spaces.\n\n"
            "Output: the products on one line, in order, separated by spaces."
        ),
        hints=[
            "The answer at `i` is (product of everything left of `i`) × (product of everything "
            "right of `i`).",
            "Fill the left products in one pass, then multiply by a running right product in a "
            "second pass from the end.",
        ],
        explanation=(
            "First pass: `out[i]` = product of `nums[:i]`. Second pass from the right, keeping "
            "`right` = product of `nums[i+1:]`, multiply it in. O(n) time, no division, so "
            "zeros need no special case."
        ),
        starter=(
            "def product_except_self(nums):\n"
            "    # TODO\n"
            "    return []\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "print(*product_except_self(nums))\n"
        ),
        solution=(
            "def product_except_self(nums):\n"
            "    out = [1] * len(nums)\n"
            "    left = 1\n"
            "    for i, x in enumerate(nums):\n"
            "        out[i] = left\n"
            "        left *= x\n"
            "    right = 1\n"
            "    for i in range(len(nums) - 1, -1, -1):\n"
            "        out[i] *= right\n"
            "        right *= nums[i]\n"
            "    return out\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "print(*product_except_self(nums))\n"
        ),
        check=(
            "import math\n"
            "nums = list(map(int, input().split()))\n"
            "print(*[math.prod(nums[:i] + nums[i + 1:]) for i in range(len(nums))])\n"
        ),
        inputs=[
            "1 2 3 4\n",
            "-1 1 0 -3 3\n",
            "0 0\n",
            "5 7\n",
            "2 3 0 4\n",
            _nums(300, -3, 3) + "\n",
        ],
    ),
    dict(
        id="pyi-longest-consecutive",
        title="Longest run of consecutive numbers",
        topic="Arrays & hashing",
        pattern="set + sequence starts",
        difficulty="Medium",
        minutes=25,
        prompt=(
            "Find the length of the longest run of consecutive integers that can be formed from "
            "the values in a list, in any order (`100 4 200 1 3 2` contains 1, 2, 3, 4: "
            "length 4).\n\n"
            "Input: one line of integers separated by spaces (it may be empty).\n\n"
            "Output: the length. Aim for O(n): sorting is not needed."
        ),
        hints=[
            "Put the values in a set.",
            "Only start counting at a value `x` when `x - 1` is not in the set: it begins a run.",
        ],
        explanation=(
            "With a set, a run starts at `x` only if `x - 1` is absent. From each start, count "
            "upward while `x + 1` is present. Every value is visited at most twice: O(n)."
        ),
        starter=(
            "def longest_consecutive(nums):\n"
            "    # TODO\n"
            "    return -1\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "print(longest_consecutive(nums))\n"
        ),
        solution=(
            "def longest_consecutive(nums):\n"
            "    values = set(nums)\n"
            "    best = 0\n"
            "    for x in values:\n"
            "        if x - 1 not in values:\n"
            "            end = x\n"
            "            while end + 1 in values:\n"
            "                end += 1\n"
            "            best = max(best, end - x + 1)\n"
            "    return best\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "print(longest_consecutive(nums))\n"
        ),
        check=(
            "nums = sorted(set(map(int, input().split())))\n"
            "best = run = 0\n"
            "for i, x in enumerate(nums):\n"
            "    run = run + 1 if i and nums[i - 1] == x - 1 else 1\n"
            "    best = max(best, run)\n"
            "print(best)\n"
        ),
        inputs=[
            "100 4 200 1 3 2\n",
            "0 3 7 2 5 8 4 6 0 1\n",
            "\n",
            "5\n",
            "1 2 0 1\n",
            "-3 -2 -1 10\n",
            _nums(5000, -20000, 20000) + "\n",
        ],
    ),
    dict(
        id="pyi-majority-element",
        title="The majority value",
        topic="Arrays & hashing",
        pattern="Boyer–Moore voting",
        difficulty="Easy",
        minutes=15,
        prompt=(
            "A list is guaranteed to contain one value that appears more than half of the time. "
            "Print it.\n\n"
            "Input: one line of integers separated by spaces.\n\n"
            "Output: the majority value. Try it with O(1) extra memory."
        ),
        hints=[
            "Pair each majority value with a different value and cancel them: the majority still "
            "remains.",
            "Keep a `candidate` and a `count`; when `count` is 0, take the current value.",
        ],
        explanation=(
            "Boyer–Moore voting: keep a candidate and a count; an equal value adds 1, a "
            "different one subtracts 1, and at 0 the next value becomes the candidate. The "
            "majority survives every cancellation. O(n) time, O(1) memory."
        ),
        starter=(
            "def majority(nums):\n"
            "    # TODO\n"
            "    return None\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "print(majority(nums))\n"
        ),
        solution=(
            "def majority(nums):\n"
            "    candidate, count = None, 0\n"
            "    for x in nums:\n"
            "        if count == 0:\n"
            "            candidate = x\n"
            "        count += 1 if x == candidate else -1\n"
            "    return candidate\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "print(majority(nums))\n"
        ),
        check=(
            "from collections import Counter\n"
            "print(Counter(input().split()).most_common(1)[0][0])\n"
        ),
        inputs=["3 2 3\n", "2 2 1 1 1 2 2\n", "7\n", "-5 -5 4\n", "1 9 1 9 1\n"],
    ),
    # ---------------------------------------------------------------- Two pointers
    dict(
        id="pyi-valid-palindrome",
        title="Is the sentence a palindrome?",
        topic="Two pointers",
        pattern="pointers from both ends",
        difficulty="Easy",
        minutes=15,
        prompt=(
            "A sentence is a palindrome when, keeping only letters and digits and ignoring "
            "case, it reads the same forwards and backwards (`A man, a plan, a canal: "
            "Panama`).\n\n"
            "Input: one line of text.\n\n"
            "Output: `True` or `False`."
        ),
        hints=[
            "`ch.isalnum()` tells you whether to keep a character; `ch.lower()` ignores case.",
            "Two indices, one from each end, moving towards each other.",
        ],
        explanation=(
            "Move `i` from the left and `j` from the right, skipping characters that are not "
            "`isalnum()`, and compare `lower()` forms. Any mismatch is `False`. O(n), O(1) "
            "extra memory."
        ),
        starter=(
            "def is_palindrome(text):\n"
            "    # TODO\n"
            "    return None\n\n\n"
            "print(is_palindrome(input()))\n"
        ),
        solution=(
            "def is_palindrome(text):\n"
            "    i, j = 0, len(text) - 1\n"
            "    while i < j:\n"
            "        if not text[i].isalnum():\n"
            "            i += 1\n"
            "        elif not text[j].isalnum():\n"
            "            j -= 1\n"
            "        elif text[i].lower() != text[j].lower():\n"
            "            return False\n"
            "        else:\n"
            "            i, j = i + 1, j - 1\n"
            "    return True\n\n\n"
            "print(is_palindrome(input()))\n"
        ),
        check=(
            "kept = [c.lower() for c in input() if c.isalnum()]\nprint(kept == kept[::-1])\n"
        ),
        inputs=[
            "A man, a plan, a canal: Panama\n",
            "race a car\n",
            " \n",
            "0P\n",
            "No 'x' in Nixon\n",
            "ab_a\n",
        ],
    ),
    dict(
        id="pyi-move-zeroes",
        title="Move the zeros to the end",
        topic="Two pointers",
        pattern="write pointer",
        difficulty="Easy",
        minutes=15,
        prompt=(
            "Move every 0 in a list to the end, keeping the other values in their original "
            "order. Change the list in place.\n\n"
            "Input: one line of integers separated by spaces.\n\n"
            "Output: the list after the move, on one line separated by spaces."
        ),
        hints=[
            "Keep a `write` index: the next place a non-zero value should go.",
            "Copy each non-zero value to `write`, then fill the rest with zeros.",
        ],
        explanation=(
            "A write pointer copies each non-zero value forward in order; everything after it "
            "becomes 0. One pass, in place, O(1) extra memory."
        ),
        starter=(
            "def move_zeroes(nums):\n"
            "    # TODO: change nums in place\n"
            "    pass\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "move_zeroes(nums)\n"
            "print(*nums)\n"
        ),
        solution=(
            "def move_zeroes(nums):\n"
            "    write = 0\n"
            "    for x in nums:\n"
            "        if x != 0:\n"
            "            nums[write] = x\n"
            "            write += 1\n"
            "    for i in range(write, len(nums)):\n"
            "        nums[i] = 0\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "move_zeroes(nums)\n"
            "print(*nums)\n"
        ),
        check=(
            "nums = list(map(int, input().split()))\n"
            "print(*([x for x in nums if x] + [0] * nums.count(0)))\n"
        ),
        inputs=["0 1 0 3 12\n", "0\n", "1 2 3\n", "0 0 1\n", "-1 0 0 -2 5\n"],
    ),
    dict(
        id="pyi-container-most-water",
        title="The container that holds the most water",
        topic="Two pointers",
        pattern="shrink the shorter side",
        difficulty="Medium",
        minutes=25,
        prompt=(
            "Vertical lines stand at positions 0, 1, 2, … with the given heights. Two lines and "
            "the ground form a container; it holds `(j - i) × min(height[i], height[j])` units "
            "of water. Find the largest amount.\n\n"
            "Input: one line of at least two non-negative integers.\n\n"
            "Output: the largest amount. Aim for O(n)."
        ),
        hints=[
            "Start with the widest container: the first and the last line.",
            "Moving the taller line inward can never help; move the shorter one.",
        ],
        explanation=(
            "Two pointers at both ends. The area is limited by the shorter line, so moving the "
            "taller one only loses width; move the shorter one and keep the best area. O(n)."
        ),
        starter=(
            "def max_area(height):\n"
            "    # TODO\n"
            "    return 0\n\n\n"
            "height = list(map(int, input().split()))\n"
            "print(max_area(height))\n"
        ),
        solution=(
            "def max_area(height):\n"
            "    i, j, best = 0, len(height) - 1, 0\n"
            "    while i < j:\n"
            "        best = max(best, (j - i) * min(height[i], height[j]))\n"
            "        if height[i] < height[j]:\n"
            "            i += 1\n"
            "        else:\n"
            "            j -= 1\n"
            "    return best\n\n\n"
            "height = list(map(int, input().split()))\n"
            "print(max_area(height))\n"
        ),
        check=(
            "h = list(map(int, input().split()))\n"
            "print(max((j - i) * min(h[i], h[j]) for j in range(len(h)) for i in range(j)))\n"
        ),
        inputs=[
            "1 8 6 2 5 4 8 3 7\n",
            "1 1\n",
            "4 3 2 1 4\n",
            "1 2 1\n",
            "0 0 5\n",
            _nums(800, 0, 10000) + "\n",
        ],
    ),
    dict(
        id="pyi-three-sum",
        title="Three numbers that sum to zero",
        topic="Two pointers",
        pattern="sort + two pointers",
        difficulty="Medium",
        minutes=30,
        prompt=(
            "Find every distinct triple of values from the list (at three different positions) "
            "that sums to 0.\n\n"
            "Input: one line of integers separated by spaces.\n\n"
            "Output: each triple on its own line, its values in ascending order separated by "
            "spaces; the lines sorted in ascending order. Print each distinct triple once. If "
            "there is none, print `none`."
        ),
        hints=[
            "Sort the list. Fix the first value, then look for the other two with two pointers.",
            "Skip a value equal to the one before it to avoid repeated triples.",
        ],
        explanation=(
            "After sorting, for each `i` move `lo` and `hi` towards each other: a sum below 0 "
            "moves `lo` right, above 0 moves `hi` left. Skipping equal neighbours keeps triples "
            "distinct. O(n²)."
        ),
        starter=(
            "def three_sum(nums):\n"
            "    # TODO: return a list of triples [a, b, c] with a <= b <= c\n"
            "    return []\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "triples = sorted(three_sum(nums))\n"
            "for triple in triples:\n"
            "    print(*triple)\n"
            "if not triples:\n"
            "    print('none')\n"
        ),
        solution=(
            "def three_sum(nums):\n"
            "    nums = sorted(nums)\n"
            "    found = []\n"
            "    for i in range(len(nums) - 2):\n"
            "        if i and nums[i] == nums[i - 1]:\n"
            "            continue\n"
            "        lo, hi = i + 1, len(nums) - 1\n"
            "        while lo < hi:\n"
            "            total = nums[i] + nums[lo] + nums[hi]\n"
            "            if total < 0:\n"
            "                lo += 1\n"
            "            elif total > 0:\n"
            "                hi -= 1\n"
            "            else:\n"
            "                found.append([nums[i], nums[lo], nums[hi]])\n"
            "                lo += 1\n"
            "                while lo < hi and nums[lo] == nums[lo - 1]:\n"
            "                    lo += 1\n"
            "    return found\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "triples = sorted(three_sum(nums))\n"
            "for triple in triples:\n"
            "    print(*triple)\n"
            "if not triples:\n"
            "    print('none')\n"
        ),
        check=(
            "from itertools import combinations\n"
            "nums = list(map(int, input().split()))\n"
            "found = sorted({tuple(sorted(c)) for c in combinations(nums, 3) if sum(c) == 0})\n"
            "for t in found:\n"
            "    print(*t)\n"
            "if not found:\n"
            "    print('none')\n"
        ),
        inputs=[
            "-1 0 1 2 -1 -4\n",
            "0 1 1\n",
            "0 0 0 0\n",
            "-2 0 1 1 2\n",
            "3 -2 1 0\n",
            _nums(120, -15, 15) + "\n",
        ],
    ),
    dict(
        id="pyi-merge-sorted-lists",
        title="Merge two sorted lists",
        topic="Two pointers",
        pattern="merge step",
        difficulty="Easy",
        minutes=15,
        prompt=(
            "Merge two lists that are each sorted in ascending order into one sorted list, "
            "without calling `sorted()`.\n\n"
            "Input: two lines, each holding a sorted list of integers (either may be empty).\n\n"
            "Output: the merged list on one line separated by spaces (an empty line if both "
            "are empty)."
        ),
        hints=[
            "Compare the fronts of the two lists and take the smaller.",
            "When one list runs out, append the rest of the other.",
        ],
        explanation=(
            "The merge step of merge sort: two indices, always take the smaller front value, "
            "then add what is left. O(n + m)."
        ),
        starter=(
            "def merge(a, b):\n"
            "    # TODO: do not call sorted()\n"
            "    return []\n\n\n"
            "a = list(map(int, input().split()))\n"
            "b = list(map(int, input().split()))\n"
            "print(*merge(a, b))\n"
        ),
        solution=(
            "def merge(a, b):\n"
            "    i = j = 0\n"
            "    out = []\n"
            "    while i < len(a) and j < len(b):\n"
            "        if a[i] <= b[j]:\n"
            "            out.append(a[i])\n"
            "            i += 1\n"
            "        else:\n"
            "            out.append(b[j])\n"
            "            j += 1\n"
            "    return out + a[i:] + b[j:]\n\n\n"
            "a = list(map(int, input().split()))\n"
            "b = list(map(int, input().split()))\n"
            "print(*merge(a, b))\n"
        ),
        check=(
            "a = list(map(int, input().split()))\n"
            "b = list(map(int, input().split()))\n"
            "print(*sorted(a + b))\n"
        ),
        inputs=["1 2 4\n1 3 4\n", "\n0\n", "\n\n", "-5 10\n-6 -5 11\n", "1 1 1\n1\n"],
    ),
    # ---------------------------------------------------------------- Sliding window
    dict(
        id="pyi-best-time-stock",
        title="Best day to buy and sell",
        topic="Sliding window",
        pattern="running minimum",
        difficulty="Easy",
        minutes=15,
        prompt=(
            "Given a stock's price on each day, choose one day to buy and a later day to sell. "
            "Print the largest profit possible, or 0 if no profit can be made.\n\n"
            "Input: one line of prices (non-negative integers).\n\n"
            "Output: the largest profit."
        ),
        hints=[
            "The best sale on day `i` buys at the lowest price before `i`.",
            "Keep the lowest price seen so far while walking the days.",
        ],
        explanation=(
            "Walk the days once, keeping the minimum price so far; the profit of selling today "
            "is `price - lowest`. Keep the best. O(n), O(1) memory."
        ),
        starter=(
            "def max_profit(prices):\n"
            "    # TODO\n"
            "    return -1\n\n\n"
            "prices = list(map(int, input().split()))\n"
            "print(max_profit(prices))\n"
        ),
        solution=(
            "def max_profit(prices):\n"
            "    lowest, best = float('inf'), 0\n"
            "    for price in prices:\n"
            "        lowest = min(lowest, price)\n"
            "        best = max(best, price - lowest)\n"
            "    return best\n\n\n"
            "prices = list(map(int, input().split()))\n"
            "print(max_profit(prices))\n"
        ),
        check=(
            "p = list(map(int, input().split()))\n"
            "print(max([0] + [p[j] - p[i] for j in range(len(p)) for i in range(j)]))\n"
        ),
        inputs=[
            "7 1 5 3 6 4\n",
            "7 6 4 3 1\n",
            "5\n",
            "2 4 1\n",
            "3 3 3\n",
            _nums(1500, 0, 100000) + "\n",
        ],
    ),
    dict(
        id="pyi-longest-unique-substring",
        title="Longest stretch without a repeated character",
        topic="Sliding window",
        pattern="window with last-seen positions",
        difficulty="Medium",
        minutes=25,
        prompt=(
            "Find the length of the longest substring (a contiguous part) in which no character "
            "appears twice.\n\n"
            "Input: one line of text (it may be empty; spaces count as characters).\n\n"
            "Output: the length."
        ),
        hints=[
            "Keep a window `[start, i]` with no repeats.",
            "Remember each character's last position; when a repeat falls inside the window, "
            "move `start` just past it.",
        ],
        explanation=(
            "Slide `i` over the text with a dict of last positions. If the current character "
            "was last seen at or after `start`, jump `start` to one past it. The answer is the "
            "largest `i - start + 1`. O(n)."
        ),
        starter=(
            "def longest_unique(text):\n"
            "    # TODO\n"
            "    return -1\n\n\n"
            "text = input()\n"
            "print(longest_unique(text))\n"
        ),
        solution=(
            "def longest_unique(text):\n"
            "    last = {}\n"
            "    start = best = 0\n"
            "    for i, ch in enumerate(text):\n"
            "        if last.get(ch, -1) >= start:\n"
            "            start = last[ch] + 1\n"
            "        last[ch] = i\n"
            "        best = max(best, i - start + 1)\n"
            "    return best\n\n\n"
            "text = input()\n"
            "print(longest_unique(text))\n"
        ),
        check=(
            "t = input()\n"
            "print(max([0] + [j - i for i in range(len(t)) for j in range(i + 1, len(t) + 1) "
            "if len(set(t[i:j])) == j - i]))\n"
        ),
        inputs=[
            "abcabcbb\n",
            "bbbbb\n",
            "pwwkew\n",
            "\n",
            "a b c a\n",
            "abba\n",
            "dvdf\n",
        ],
    ),
    dict(
        id="pyi-max-subarray",
        title="Largest sum of a contiguous part",
        topic="Sliding window",
        pattern="Kadane's algorithm",
        difficulty="Medium",
        minutes=20,
        prompt=(
            "Find the largest sum of a non-empty contiguous part of a list of integers.\n\n"
            "Input: one line of integers separated by spaces (at least one).\n\n"
            "Output: the largest sum. Aim for one pass."
        ),
        hints=[
            "The best part ending at `i` either extends the best part ending at `i - 1` or "
            "starts fresh at `i`.",
            "`current = max(x, current + x)`; keep the best `current` seen.",
        ],
        explanation=(
            "Kadane: `current = max(x, current + x)` is the best sum ending here; a negative "
            "running sum is dropped. The answer is the maximum `current`. Starting from the "
            "first value handles an all-negative list. O(n)."
        ),
        starter=(
            "def max_subarray(nums):\n"
            "    # TODO\n"
            "    return 0\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "print(max_subarray(nums))\n"
        ),
        solution=(
            "def max_subarray(nums):\n"
            "    current = best = nums[0]\n"
            "    for x in nums[1:]:\n"
            "        current = max(x, current + x)\n"
            "        best = max(best, current)\n"
            "    return best\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "print(max_subarray(nums))\n"
        ),
        check=(
            "n = list(map(int, input().split()))\n"
            "print(max(sum(n[i:j]) for i in range(len(n)) for j in range(i + 1, len(n) + 1)))\n"
        ),
        inputs=[
            "-2 1 -3 4 -1 2 1 -5 4\n",
            "1\n",
            "5 4 -1 7 8\n",
            "-3 -1 -2\n",
            "0 -1 0\n",
            _nums(300, -50, 50) + "\n",
        ],
    ),
    # ---------------------------------------------------------------- Stack
    dict(
        id="pyi-valid-parentheses",
        title="Are the brackets balanced?",
        topic="Stack",
        pattern="matching with a stack",
        difficulty="Easy",
        minutes=15,
        prompt=(
            "A string of the characters `()[]{}` is valid when every opening bracket is closed "
            "by the same kind of bracket, in the right order.\n\n"
            "Input: one line of brackets (it may be empty).\n\n"
            "Output: `True` or `False`."
        ),
        hints=[
            "Push each opening bracket on a list used as a stack.",
            "A closing bracket must match the top of the stack; at the end the stack must be "
            "empty.",
        ],
        explanation=(
            "Push openers; for a closer, the stack must be non-empty and its top the matching "
            "opener (a dict `{')': '(', …}`). Valid when the stack ends empty. O(n)."
        ),
        starter=(
            "def is_valid(brackets):\n"
            "    # TODO\n"
            "    return None\n\n\n"
            "print(is_valid(input().strip()))\n"
        ),
        solution=(
            "def is_valid(brackets):\n"
            "    pairs = {')': '(', ']': '[', '}': '{'}\n"
            "    stack = []\n"
            "    for ch in brackets:\n"
            "        if ch in pairs:\n"
            "            if not stack or stack.pop() != pairs[ch]:\n"
            "                return False\n"
            "        else:\n"
            "            stack.append(ch)\n"
            "    return not stack\n\n\n"
            "print(is_valid(input().strip()))\n"
        ),
        check=(
            "s = input().strip()\n"
            "while '()' in s or '[]' in s or '{}' in s:\n"
            "    s = s.replace('()', '').replace('[]', '').replace('{}', '')\n"
            "print(s == '')\n"
        ),
        inputs=[
            "()[]{}\n",
            "(]\n",
            "([)]\n",
            "{[]}\n",
            "\n",
            "((\n",
            "]\n",
            "(([]){})\n",
        ],
    ),
    dict(
        id="pyi-daily-temperatures",
        title="Days until a warmer day",
        topic="Stack",
        pattern="monotonic stack",
        difficulty="Medium",
        minutes=25,
        prompt=(
            "For each day's temperature, print how many days you must wait for a strictly "
            "warmer day, or 0 if none comes.\n\n"
            "Input: one line of integer temperatures.\n\n"
            "Output: the waits on one line separated by spaces. Aim for O(n)."
        ),
        hints=[
            "Keep a stack of the days still waiting for a warmer one.",
            "When today is warmer than the day on top of the stack, that day's wait is over: "
            "pop it and record `today - day`.",
        ],
        explanation=(
            "A stack of indices whose temperatures decrease from bottom to top. Each new day "
            "pops every colder day and answers it. Each index is pushed and popped once: O(n)."
        ),
        starter=(
            "def wait_days(temps):\n"
            "    # TODO\n"
            "    return []\n\n\n"
            "temps = list(map(int, input().split()))\n"
            "print(*wait_days(temps))\n"
        ),
        solution=(
            "def wait_days(temps):\n"
            "    out = [0] * len(temps)\n"
            "    stack = []\n"
            "    for i, t in enumerate(temps):\n"
            "        while stack and temps[stack[-1]] < t:\n"
            "            day = stack.pop()\n"
            "            out[day] = i - day\n"
            "        stack.append(i)\n"
            "    return out\n\n\n"
            "temps = list(map(int, input().split()))\n"
            "print(*wait_days(temps))\n"
        ),
        check=(
            "t = list(map(int, input().split()))\n"
            "print(*[next((j - i for j in range(i + 1, len(t)) if t[j] > t[i]), 0) "
            "for i in range(len(t))])\n"
        ),
        inputs=[
            "73 74 75 71 69 72 76 73\n",
            "30 40 50 60\n",
            "30 60 90\n",
            "50\n",
            "70 70 70\n",
            _nums(1200, 30, 100) + "\n",
        ],
    ),
    dict(
        id="pyi-eval-rpn",
        title="Evaluate a postfix expression",
        topic="Stack",
        pattern="operand stack",
        difficulty="Medium",
        minutes=20,
        prompt=(
            "Evaluate an expression in reverse Polish (postfix) notation: `2 1 + 3 *` means "
            "`(2 + 1) * 3`. Operators are `+`, `-`, `*` and `/`; division truncates towards "
            "zero (`-7 / 2` is `-3`). The expression is always valid and never divides by 0.\n\n"
            "Input: one line of tokens separated by spaces.\n\n"
            "Output: the integer result."
        ),
        hints=[
            "Numbers go on a stack; an operator pops two, applies itself, pushes the result.",
            "The first value popped is the right operand. Truncate with `int(a / b)`, not `//`.",
        ],
        explanation=(
            "Push numbers; on an operator pop `b` then `a` and push `a op b`. Python's `//` "
            "rounds towards negative infinity, so use `int(a / b)` to truncate towards zero."
        ),
        starter=(
            "def evaluate(tokens):\n"
            "    # TODO\n"
            "    return 0\n\n\n"
            "print(evaluate(input().split()))\n"
        ),
        solution=(
            "def evaluate(tokens):\n"
            "    stack = []\n"
            "    for token in tokens:\n"
            "        if token in {'+', '-', '*', '/'}:\n"
            "            b, a = stack.pop(), stack.pop()\n"
            "            if token == '+':\n"
            "                stack.append(a + b)\n"
            "            elif token == '-':\n"
            "                stack.append(a - b)\n"
            "            elif token == '*':\n"
            "                stack.append(a * b)\n"
            "            else:\n"
            "                stack.append(int(a / b))\n"
            "        else:\n"
            "            stack.append(int(token))\n"
            "    return stack[0]\n\n\n"
            "print(evaluate(input().split()))\n"
        ),
        inputs=[
            "2 1 + 3 *\n",
            "4 13 5 / +\n",
            "10 6 9 3 + -11 * / * 17 + 5 +\n",
            "-7 2 /\n",
            "42\n",
            "3 4 - 5 *\n",
        ],
    ),
    # ---------------------------------------------------------------- Binary search
    dict(
        id="pyi-binary-search",
        title="Find a value in a sorted list",
        topic="Binary search",
        pattern="halving the range",
        difficulty="Easy",
        minutes=15,
        prompt=(
            "Find the position of a target in a list sorted in ascending order with distinct "
            "values. Print -1 if it is not there. Do not use `index()` or `in`: halve the range "
            "instead.\n\n"
            "Input: the first line holds the sorted list; the second line holds the target.\n\n"
            "Output: the index (from 0) or -1."
        ),
        hints=[
            "Keep a range `lo..hi`; look at the middle element.",
            "If the middle is too small, the target can only be to its right, and vice versa.",
        ],
        explanation=(
            "While `lo <= hi`, compare `nums[mid]` with the target and discard the half that "
            "cannot hold it. O(log n)."
        ),
        starter=(
            "def search(nums, target):\n"
            "    # TODO\n"
            "    return None\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "target = int(input())\n"
            "print(search(nums, target))\n"
        ),
        solution=(
            "def search(nums, target):\n"
            "    lo, hi = 0, len(nums) - 1\n"
            "    while lo <= hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        if nums[mid] == target:\n"
            "            return mid\n"
            "        if nums[mid] < target:\n"
            "            lo = mid + 1\n"
            "        else:\n"
            "            hi = mid - 1\n"
            "    return -1\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "target = int(input())\n"
            "print(search(nums, target))\n"
        ),
        check=(
            "n = input().split()\nt = input().strip()\nprint(n.index(t) if t in n else -1)\n"
        ),
        inputs=[
            "-1 0 3 5 9 12\n9\n",
            "-1 0 3 5 9 12\n2\n",
            "5\n5\n",
            "\n4\n",
            "1 3\n1\n",
            " ".join(map(str, _sorted_unique(5000, -100000, 100000))) + "\n7\n",
        ],
    ),
    dict(
        id="pyi-search-rotated",
        title="Search a rotated sorted list",
        topic="Binary search",
        pattern="which half is sorted",
        difficulty="Medium",
        minutes=30,
        prompt=(
            "A list of distinct integers was sorted ascending and then rotated (`0 1 2 4 5 6 7` "
            "may become `4 5 6 7 0 1 2`). Find the target's index, or -1. Aim for O(log n).\n\n"
            "Input: the first line holds the rotated list; the second the target.\n\n"
            "Output: the index (from 0) or -1."
        ),
        hints=[
            "At any middle point, at least one half (`lo..mid` or `mid..hi`) is sorted.",
            "Check whether the target lies inside the sorted half; if so search there, "
            "otherwise search the other half.",
        ],
        explanation=(
            "Binary search where each step first finds the sorted half by comparing "
            "`nums[lo]` with `nums[mid]`, then keeps the half whose range can contain the "
            "target. O(log n)."
        ),
        starter=(
            "def search(nums, target):\n"
            "    # TODO\n"
            "    return None\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "target = int(input())\n"
            "print(search(nums, target))\n"
        ),
        solution=(
            "def search(nums, target):\n"
            "    lo, hi = 0, len(nums) - 1\n"
            "    while lo <= hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        if nums[mid] == target:\n"
            "            return mid\n"
            "        if nums[lo] <= nums[mid]:\n"
            "            if nums[lo] <= target < nums[mid]:\n"
            "                hi = mid - 1\n"
            "            else:\n"
            "                lo = mid + 1\n"
            "        else:\n"
            "            if nums[mid] < target <= nums[hi]:\n"
            "                lo = mid + 1\n"
            "            else:\n"
            "                hi = mid - 1\n"
            "    return -1\n\n\n"
            "nums = list(map(int, input().split()))\n"
            "target = int(input())\n"
            "print(search(nums, target))\n"
        ),
        check=(
            "n = input().split()\nt = input().strip()\nprint(n.index(t) if t in n else -1)\n"
        ),
        inputs=[
            "4 5 6 7 0 1 2\n0\n",
            "4 5 6 7 0 1 2\n3\n",
            "1\n0\n",
            "3 1\n1\n",
            "5 1 3\n5\n",
            " ".join(map(str, (r := _rotated(3000)))) + f"\n{r[1234]}\n",
            " ".join(map(str, _rotated(3000))) + "\n5001\n",
        ],
    ),
    # ---------------------------------------------------------------- Strings
    dict(
        id="pyi-fizzbuzz",
        title="FizzBuzz",
        topic="Strings",
        pattern="conditions in the right order",
        difficulty="Easy",
        minutes=10,
        prompt=(
            "Print the numbers from 1 to `n`, one per line, but print `Fizz` for multiples of "
            "3, `Buzz` for multiples of 5, and `FizzBuzz` for multiples of both.\n\n"
            "Input: `n` (0 or more).\n\n"
            "Output: `n` lines."
        ),
        hints=[
            "`i % 3 == 0` tests a multiple of 3.",
            "Test the multiple of 15 first, or build the word from both tests.",
        ],
        explanation=(
            "Check 15 before 3 and 5 (or concatenate `'Fizz' * (i % 3 == 0) + 'Buzz' * (i % 5 "
            "== 0)` and fall back to the number)."
        ),
        starter="n = int(input())\nfor i in range(1, n + 1):\n    pass  # TODO\n",
        solution=(
            "n = int(input())\n"
            "for i in range(1, n + 1):\n"
            "    word = 'Fizz' * (i % 3 == 0) + 'Buzz' * (i % 5 == 0)\n"
            "    print(word or i)\n"
        ),
        inputs=["15\n", "1\n", "0\n", "5\n", "31\n"],
    ),
    dict(
        id="pyi-reverse-words",
        title="Reverse the words of a sentence",
        topic="Strings",
        pattern="split and join",
        difficulty="Easy",
        minutes=10,
        prompt=(
            "Reverse the order of the words in a sentence. Words are separated by one or more "
            "spaces; the output separates them by exactly one space, with no space at either "
            "end.\n\n"
            "Input: one line of text.\n\n"
            "Output: the words in reverse order."
        ),
        hints=[
            "`split()` with no argument drops every run of spaces.",
            "`' '.join(reversed(words))`.",
        ],
        explanation=(
            "`text.split()` (no argument) splits on any run of whitespace and ignores leading "
            "and trailing spaces; join the reversed list with single spaces."
        ),
        starter="def reverse_words(text):\n    # TODO\n    return text\n\n\nprint(reverse_words(input()))\n",
        solution=(
            "def reverse_words(text):\n"
            "    return ' '.join(reversed(text.split()))\n\n\n"
            "print(reverse_words(input()))\n"
        ),
        inputs=[
            "the sky is blue\n",
            "  hello world  \n",
            "a good   example\n",
            "one\n",
            "   \n",
        ],
    ),
    dict(
        id="pyi-longest-common-prefix",
        title="Longest common prefix",
        topic="Strings",
        pattern="compare column by column",
        difficulty="Easy",
        minutes=15,
        prompt=(
            "Print the longest prefix that every word in a list starts with.\n\n"
            "Input: one line of words separated by spaces (at least one word).\n\n"
            "Output: the prefix (an empty line if there is none)."
        ),
        hints=[
            "The prefix can be no longer than the shortest word.",
            "`zip(*words)` gives the first letters of all words, then the second letters…",
        ],
        explanation=(
            "Walk the columns of `zip(*words)` while all letters in a column are equal "
            "(`len(set(column)) == 1`). Alternatively, the common prefix of `min(words)` and "
            "`max(words)` is the answer."
        ),
        starter="def common_prefix(words):\n    # TODO\n    return None\n\n\nprint(common_prefix(input().split()))\n",
        solution=(
            "def common_prefix(words):\n"
            "    prefix = []\n"
            "    for column in zip(*words):\n"
            "        if len(set(column)) != 1:\n"
            "            break\n"
            "        prefix.append(column[0])\n"
            "    return ''.join(prefix)\n\n\n"
            "print(common_prefix(input().split()))\n"
        ),
        check="import os\nprint(os.path.commonprefix(input().split()))\n",
        inputs=[
            "flower flow flight\n",
            "dog racecar car\n",
            "alone\n",
            "abc abc abc\n",
            "ab a\n",
        ],
    ),
    dict(
        id="pyi-roman-to-integer",
        title="Roman numeral to integer",
        topic="Strings",
        pattern="look one symbol ahead",
        difficulty="Easy",
        minutes=15,
        prompt=(
            "Convert a Roman numeral to an integer. The symbols are I=1, V=5, X=10, L=50, "
            "C=100, D=500, M=1000. A smaller symbol before a larger one is subtracted (`IV` is "
            "4, `CM` is 900); otherwise values are added.\n\n"
            "Input: one valid Roman numeral (1 to 3999).\n\n"
            "Output: its value."
        ),
        hints=[
            "Look at each symbol and the one after it.",
            "If the next symbol is larger, subtract the current one; otherwise add it.",
        ],
        explanation=(
            "Add each symbol's value, except subtract it when the following symbol is larger. "
            "O(n)."
        ),
        starter="def roman_to_int(text):\n    # TODO\n    return 0\n\n\nprint(roman_to_int(input().strip()))\n",
        solution=(
            "VALUES = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}\n\n\n"
            "def roman_to_int(text):\n"
            "    total = 0\n"
            "    for i, ch in enumerate(text):\n"
            "        value = VALUES[ch]\n"
            "        if i + 1 < len(text) and VALUES[text[i + 1]] > value:\n"
            "            total -= value\n"
            "        else:\n"
            "            total += value\n"
            "    return total\n\n\n"
            "print(roman_to_int(input().strip()))\n"
        ),
        inputs=["MCMXCIV\n", "III\n", "LVIII\n", "IX\n", "MMMCMXCIX\n", "XLIV\n"],
    ),
    dict(
        id="pyi-run-length-encoding",
        title="Compress repeated characters",
        topic="Strings",
        pattern="group consecutive runs",
        difficulty="Easy",
        minutes=15,
        prompt=(
            "Compress a string by writing each run of the same character as the character "
            "followed by the run's length: `aaabccdddd` becomes `a3b1c2d4`.\n\n"
            "Input: one line of letters (it may be empty).\n\n"
            "Output: the compressed string."
        ),
        hints=[
            "Walk the string and count how long the current run is.",
            "`itertools.groupby` groups consecutive equal characters for you.",
        ],
        explanation=(
            "`groupby(text)` yields each character with an iterator over its run; write the "
            "character and the run's length. O(n)."
        ),
        starter="def compress(text):\n    # TODO\n    return text\n\n\nprint(compress(input().strip()))\n",
        solution=(
            "from itertools import groupby\n\n\n"
            "def compress(text):\n"
            "    return ''.join(f'{ch}{len(list(run))}' for ch, run in groupby(text))\n\n\n"
            "print(compress(input().strip()))\n"
        ),
        check=(
            "t = input().strip()\n"
            "out, i = '', 0\n"
            "while i < len(t):\n"
            "    j = i\n"
            "    while j < len(t) and t[j] == t[i]:\n"
            "        j += 1\n"
            "    out += t[i] + str(j - i)\n"
            "    i = j\n"
            "print(out)\n"
        ),
        inputs=["aaabccdddd\n", "abc\n", "\n", "zzzzzzzzzzzz\n", "aabbaa\n"],
    ),
    # ---------------------------------------------------------------- Dynamic programming
    dict(
        id="pyi-climbing-stairs",
        title="Ways to climb the stairs",
        topic="Dynamic programming",
        pattern="Fibonacci recurrence",
        difficulty="Easy",
        minutes=15,
        prompt=(
            "You climb a staircase of `n` steps, taking 1 or 2 steps at a time. Print the "
            "number of different ways to reach the top.\n\n"
            "Input: `n` (1 to 90).\n\n"
            "Output: the number of ways."
        ),
        hints=[
            "The last move to step `n` came from step `n - 1` or step `n - 2`.",
            "`ways(n) = ways(n - 1) + ways(n - 2)`; keep only the last two values.",
        ],
        explanation=(
            "`ways(n) = ways(n-1) + ways(n-2)` with `ways(1) = 1`, `ways(2) = 2`: a Fibonacci "
            "sequence. Iterate with two variables; plain recursion repeats work exponentially."
        ),
        starter="def climb(n):\n    # TODO\n    return 0\n\n\nprint(climb(int(input())))\n",
        solution=(
            "def climb(n):\n"
            "    a, b = 1, 1\n"
            "    for _ in range(n):\n"
            "        a, b = b, a + b\n"
            "    return a\n\n\n"
            "print(climb(int(input())))\n"
        ),
        check=(
            "from functools import lru_cache\n"
            "@lru_cache(None)\n"
            "def w(n):\n"
            "    return 1 if n < 2 else w(n - 1) + w(n - 2)\n"
            "print(w(int(input())))\n"
        ),
        inputs=["3\n", "1\n", "2\n", "10\n", "45\n", "90\n"],
    ),
    dict(
        id="pyi-house-robber",
        title="Largest sum without neighbours",
        topic="Dynamic programming",
        pattern="take or skip",
        difficulty="Medium",
        minutes=20,
        prompt=(
            "Houses stand in a row, each holding some money. You may take money from any houses "
            "except two that are next to each other. Print the largest total you can take.\n\n"
            "Input: one line of non-negative integers (it may be empty).\n\n"
            "Output: the largest total."
        ),
        hints=[
            "For each house: take it (plus the best up to two houses back) or skip it (the best "
            "up to the previous house).",
            "Two running values are enough.",
        ],
        explanation=(
            "`best[i] = max(best[i-1], best[i-2] + money[i])`. Keep only the last two bests: "
            "O(n) time, O(1) memory."
        ),
        starter=(
            "def rob(money):\n"
            "    # TODO\n"
            "    return -1\n\n\n"
            "print(rob(list(map(int, input().split()))))\n"
        ),
        solution=(
            "def rob(money):\n"
            "    skip = take = 0\n"
            "    for m in money:\n"
            "        skip, take = max(skip, take), skip + m\n"
            "    return max(skip, take)\n\n\n"
            "print(rob(list(map(int, input().split()))))\n"
        ),
        check=(
            "from itertools import product\n"
            "m = list(map(int, input().split()))\n"
            "best = 0\n"
            "for pick in product([0, 1], repeat=len(m)):\n"
            "    if all(not (pick[i] and pick[i + 1]) for i in range(len(m) - 1)):\n"
            "        best = max(best, sum(x for x, p in zip(m, pick) if p))\n"
            "print(best)\n"
        ),
        inputs=[
            "1 2 3 1\n",
            "2 7 9 3 1\n",
            "\n",
            "5\n",
            "2 1 1 2\n",
            _nums(14, 0, 50) + "\n",
        ],
    ),
    dict(
        id="pyi-coin-change",
        title="Fewest coins for an amount",
        topic="Dynamic programming",
        pattern="unbounded knapsack",
        difficulty="Medium",
        minutes=30,
        prompt=(
            "Given coin values (each usable any number of times) and an amount, print the "
            "fewest coins that add up to exactly that amount, or -1 if it cannot be made.\n\n"
            "Input: the first line holds the coin values (positive integers); the second line "
            "holds the amount (0 to 10 000).\n\n"
            "Output: the fewest number of coins, or -1."
        ),
        hints=[
            "Taking the largest coin first does not always work (coins 1 3 4, amount 6).",
            "`fewest[a] = 1 + min(fewest[a - c])` over every coin `c ≤ a`; build it from 0 up.",
        ],
        explanation=(
            "Bottom-up DP: `fewest[0] = 0`, and each amount takes one coin plus the best for "
            "what remains. Unreachable amounts stay infinite and print -1. O(amount × coins)."
        ),
        starter=(
            "def coin_change(coins, amount):\n"
            "    # TODO\n"
            "    return 0\n\n\n"
            "coins = list(map(int, input().split()))\n"
            "amount = int(input())\n"
            "print(coin_change(coins, amount))\n"
        ),
        solution=(
            "def coin_change(coins, amount):\n"
            "    fewest = [0] + [float('inf')] * amount\n"
            "    for a in range(1, amount + 1):\n"
            "        for c in coins:\n"
            "            if c <= a and fewest[a - c] + 1 < fewest[a]:\n"
            "                fewest[a] = fewest[a - c] + 1\n"
            "    return fewest[amount] if fewest[amount] != float('inf') else -1\n\n\n"
            "coins = list(map(int, input().split()))\n"
            "amount = int(input())\n"
            "print(coin_change(coins, amount))\n"
        ),
        check=(
            "from collections import deque\n"
            "coins = list(map(int, input().split()))\n"
            "amount = int(input())\n"
            "dist = {0: 0}\n"
            "queue = deque([0])\n"
            "while queue:\n"
            "    a = queue.popleft()\n"
            "    for c in coins:\n"
            "        if a + c <= amount and a + c not in dist:\n"
            "            dist[a + c] = dist[a] + 1\n"
            "            queue.append(a + c)\n"
            "print(dist.get(amount, -1))\n"
        ),
        inputs=[
            "1 2 5\n11\n",
            "2\n3\n",
            "1\n0\n",
            "1 3 4\n6\n",
            "186 419 83 408\n6249\n",
            "7 11\n10000\n",
        ],
    ),
    dict(
        id="pyi-longest-increasing-subsequence",
        title="Longest increasing subsequence",
        topic="Dynamic programming",
        pattern="patience sorting with bisect",
        difficulty="Medium",
        minutes=30,
        prompt=(
            "A subsequence keeps some values of a list in their original order (not necessarily "
            "next to each other). Print the length of the longest strictly increasing "
            "subsequence.\n\n"
            "Input: one line of integers (it may be empty).\n\n"
            "Output: the length. The largest test has 1 500 values: O(n²) passes, O(n log n) "
            "is the classic follow-up."
        ),
        hints=[
            "`length[i]` = 1 + the longest `length[j]` with `j < i` and `nums[j] < nums[i]`.",
            "Faster: keep `tails[k]` = the smallest possible last value of an increasing "
            "subsequence of length `k + 1`, updated with `bisect_left`.",
        ],
        explanation=(
            "For each value, `bisect_left(tails, x)` finds the first tail ≥ x: replace it, or "
            "append when x is larger than every tail. `len(tails)` is the answer. O(n log n)."
        ),
        starter=(
            "def lis(nums):\n"
            "    # TODO\n"
            "    return -1\n\n\n"
            "print(lis(list(map(int, input().split()))))\n"
        ),
        solution=(
            "from bisect import bisect_left\n\n\n"
            "def lis(nums):\n"
            "    tails = []\n"
            "    for x in nums:\n"
            "        i = bisect_left(tails, x)\n"
            "        if i == len(tails):\n"
            "            tails.append(x)\n"
            "        else:\n"
            "            tails[i] = x\n"
            "    return len(tails)\n\n\n"
            "print(lis(list(map(int, input().split()))))\n"
        ),
        check=(
            "n = list(map(int, input().split()))\n"
            "L = []\n"
            "for i, x in enumerate(n):\n"
            "    L.append(1 + max([L[j] for j in range(i) if n[j] < x], default=0))\n"
            "print(max(L, default=0))\n"
        ),
        inputs=[
            "10 9 2 5 3 7 101 18\n",
            "0 1 0 3 2 3\n",
            "7 7 7 7\n",
            "\n",
            "5\n",
            _nums(1500, 0, 100000) + "\n",
        ],
    ),
    # ---------------------------------------------------------------- Intervals & matrices
    dict(
        id="pyi-merge-intervals",
        title="Merge overlapping intervals",
        topic="Intervals & matrices",
        pattern="sort by start",
        difficulty="Medium",
        minutes=25,
        prompt=(
            "Merge all overlapping intervals. Two intervals overlap when they share at least "
            "one point (`1 4` and `4 5` merge into `1 5`).\n\n"
            "Input: the first line holds the number of intervals `n`; each of the next `n` "
            "lines holds a start and an end (start ≤ end).\n\n"
            "Output: the merged intervals, one `start end` per line, in ascending order."
        ),
        hints=[
            "Sort by start; then an interval can only overlap the last merged one.",
            "If it starts at or before the last end, extend that end; otherwise start a new one.",
        ],
        explanation=(
            "After sorting by start, sweep once: overlapping intervals extend the last merged "
            "end with `max`, others are appended. O(n log n)."
        ),
        starter=(
            "def merge(intervals):\n"
            "    # TODO\n"
            "    return []\n\n\n"
            "n = int(input())\n"
            "intervals = [list(map(int, input().split())) for _ in range(n)]\n"
            "for start, end in merge(intervals):\n"
            "    print(start, end)\n"
        ),
        solution=(
            "def merge(intervals):\n"
            "    merged = []\n"
            "    for start, end in sorted(intervals):\n"
            "        if merged and start <= merged[-1][1]:\n"
            "            merged[-1][1] = max(merged[-1][1], end)\n"
            "        else:\n"
            "            merged.append([start, end])\n"
            "    return merged\n\n\n"
            "n = int(input())\n"
            "intervals = [list(map(int, input().split())) for _ in range(n)]\n"
            "for start, end in merge(intervals):\n"
            "    print(start, end)\n"
        ),
        check=(
            "n = int(input())\n"
            "iv = [list(map(int, input().split())) for _ in range(n)]\n"
            "changed = True\n"
            "while changed:\n"
            "    changed = False\n"
            "    for i in range(len(iv)):\n"
            "        for j in range(i + 1, len(iv)):\n"
            "            a, b = iv[i], iv[j]\n"
            "            if a[0] <= b[1] and b[0] <= a[1]:\n"
            "                iv[i] = [min(a[0], b[0]), max(a[1], b[1])]\n"
            "                del iv[j]\n"
            "                changed = True\n"
            "                break\n"
            "        if changed:\n"
            "            break\n"
            "for s, e in sorted(iv):\n"
            "    print(s, e)\n"
        ),
        inputs=[
            "4\n1 3\n2 6\n8 10\n15 18\n",
            "2\n1 4\n4 5\n",
            "1\n3 3\n",
            "3\n5 7\n1 2\n3 4\n",
            "3\n1 10\n2 3\n4 5\n",
            "0\n",
        ],
    ),
    dict(
        id="pyi-spiral-matrix",
        title="Read a matrix in a spiral",
        topic="Intervals & matrices",
        pattern="shrinking boundaries",
        difficulty="Medium",
        minutes=25,
        prompt=(
            "Print the values of a matrix in clockwise spiral order, starting at the top-left "
            "corner.\n\n"
            "Input: the first line holds the number of rows `r` and columns `c` (both ≥ 1); "
            "each of the next `r` lines holds `c` integers.\n\n"
            "Output: the values in spiral order on one line separated by spaces."
        ),
        hints=[
            "Keep four boundaries: top, bottom, left, right.",
            "Walk the top row, the right column, the bottom row (reversed), the left column "
            "(reversed), then move each boundary inward.",
        ],
        explanation=(
            "Peel the matrix layer by layer with four boundaries, checking after each side that "
            "rows/columns remain so a single row or column is not read twice. O(r·c)."
        ),
        starter=(
            "def spiral(matrix):\n"
            "    # TODO\n"
            "    return []\n\n\n"
            "r, c = map(int, input().split())\n"
            "matrix = [list(map(int, input().split())) for _ in range(r)]\n"
            "print(*spiral(matrix))\n"
        ),
        solution=(
            "def spiral(matrix):\n"
            "    out = []\n"
            "    top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1\n"
            "    while top <= bottom and left <= right:\n"
            "        out += matrix[top][left:right + 1]\n"
            "        top += 1\n"
            "        out += [matrix[i][right] for i in range(top, bottom + 1)]\n"
            "        right -= 1\n"
            "        if top <= bottom:\n"
            "            out += matrix[bottom][left:right + 1][::-1]\n"
            "            bottom -= 1\n"
            "        if left <= right:\n"
            "            out += [matrix[i][left] for i in range(bottom, top - 1, -1)]\n"
            "            left += 1\n"
            "    return out\n\n\n"
            "r, c = map(int, input().split())\n"
            "matrix = [list(map(int, input().split())) for _ in range(r)]\n"
            "print(*spiral(matrix))\n"
        ),
        check=(
            "r, c = map(int, input().split())\n"
            "m = [list(map(int, input().split())) for _ in range(r)]\n"
            "out = []\n"
            "while m:\n"
            "    out += m.pop(0)\n"
            "    m = [list(row) for row in zip(*m)][::-1]\n"
            "print(*out)\n"
        ),
        inputs=[
            "3 3\n1 2 3\n4 5 6\n7 8 9\n",
            "3 4\n1 2 3 4\n5 6 7 8\n9 10 11 12\n",
            "1 1\n7\n",
            "1 4\n1 2 3 4\n",
            "4 1\n1\n2\n3\n4\n",
            "2 3\n1 2 3\n4 5 6\n",
        ],
    ),
    dict(
        id="pyi-number-of-islands",
        title="Count the islands",
        topic="Intervals & matrices",
        pattern="flood fill",
        difficulty="Medium",
        minutes=30,
        prompt=(
            "A map is a grid of `1` (land) and `0` (water). An island is a group of land cells "
            "connected up, down, left or right (not diagonally). Print the number of islands.\n\n"
            "Input: the first line holds the number of rows `r`; each of the next `r` lines is "
            "a string of `0` and `1` of the same length.\n\n"
            "Output: the number of islands."
        ),
        hints=[
            "Scan every cell; each land cell not yet visited starts a new island.",
            "From it, visit all connected land with a stack or queue (avoid deep recursion on "
            "the large test) and mark it as water.",
        ],
        explanation=(
            "For each unvisited `1`, count one island and flood-fill it with an explicit stack, "
            "turning its cells into `0`. Every cell is visited a constant number of times: "
            "O(r·c)."
        ),
        starter=(
            "def count_islands(grid):\n"
            "    # TODO\n"
            "    return -1\n\n\n"
            "r = int(input())\n"
            "grid = [list(input().strip()) for _ in range(r)]\n"
            "print(count_islands(grid))\n"
        ),
        solution=(
            "def count_islands(grid):\n"
            "    islands = 0\n"
            "    for i in range(len(grid)):\n"
            "        for j in range(len(grid[i])):\n"
            "            if grid[i][j] != '1':\n"
            "                continue\n"
            "            islands += 1\n"
            "            stack = [(i, j)]\n"
            "            grid[i][j] = '0'\n"
            "            while stack:\n"
            "                a, b = stack.pop()\n"
            "                for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):\n"
            "                    if 0 <= x < len(grid) and 0 <= y < len(grid[x]) and grid[x][y] == '1':\n"
            "                        grid[x][y] = '0'\n"
            "                        stack.append((x, y))\n"
            "    return islands\n\n\n"
            "r = int(input())\n"
            "grid = [list(input().strip()) for _ in range(r)]\n"
            "print(count_islands(grid))\n"
        ),
        check=(
            "r = int(input())\n"
            "g = [input().strip() for _ in range(r)]\n"
            "parent = {}\n"
            "def find(x):\n"
            "    while parent[x] != x:\n"
            "        parent[x] = parent[parent[x]]\n"
            "        x = parent[x]\n"
            "    return x\n"
            "for i in range(r):\n"
            "    for j in range(len(g[i])):\n"
            "        if g[i][j] == '1':\n"
            "            parent[(i, j)] = (i, j)\n"
            "            for p in ((i - 1, j), (i, j - 1)):\n"
            "                if p in parent:\n"
            "                    parent[find(p)] = find((i, j))\n"
            "print(len({find(x) for x in parent}))\n"
        ),
        inputs=[
            "4\n11110\n11010\n11000\n00000\n",
            "4\n11000\n11000\n00100\n00011\n",
            "1\n0\n",
            "1\n1\n",
            "3\n101\n010\n101\n",
            str(120)
            + "\n"
            + "\n".join(
                "".join(_rng.choice("0001") for _ in range(120)) for _ in range(120)
            )
            + "\n",
            "200\n" + "\n".join("1" * 200 for _ in range(200)) + "\n",
        ],
    ),
    # ---------------------------------------------------------------- Recursion
    dict(
        id="pyi-permutations",
        title="All orderings of a list",
        topic="Recursion & backtracking",
        pattern="backtracking",
        difficulty="Medium",
        minutes=25,
        prompt=(
            "Print every ordering (permutation) of a list of distinct integers, without using "
            "`itertools`.\n\n"
            "Input: one line of 1 to 6 distinct integers.\n\n"
            "Output: one permutation per line, values separated by spaces, the lines in "
            "lexicographic (dictionary) order of the values."
        ),
        hints=[
            "Choose the first value, then permute the rest; undo the choice and try the next.",
            "Sort the input first, and choose values in that order: the output is then already "
            "in lexicographic order.",
        ],
        explanation=(
            "Backtracking: grow a path by choosing each unused value, recurse, then remove it. "
            "Sorting the input first makes the order lexicographic. n! results."
        ),
        starter=(
            "def permutations(nums):\n"
            "    # TODO: do not use itertools\n"
            "    return []\n\n\n"
            "for p in permutations(list(map(int, input().split()))):\n"
            "    print(*p)\n"
        ),
        solution=(
            "def permutations(nums):\n"
            "    nums = sorted(nums)\n"
            "    out, path, used = [], [], [False] * len(nums)\n\n"
            "    def grow():\n"
            "        if len(path) == len(nums):\n"
            "            out.append(path[:])\n"
            "            return\n"
            "        for i, x in enumerate(nums):\n"
            "            if not used[i]:\n"
            "                used[i] = True\n"
            "                path.append(x)\n"
            "                grow()\n"
            "                path.pop()\n"
            "                used[i] = False\n\n"
            "    grow()\n"
            "    return out\n\n\n"
            "for p in permutations(list(map(int, input().split()))):\n"
            "    print(*p)\n"
        ),
        check=(
            "from itertools import permutations\n"
            "for p in permutations(sorted(map(int, input().split()))):\n"
            "    print(*p)\n"
        ),
        inputs=["1 2 3\n", "5\n", "2 1\n", "-1 0 1 2\n", "6 3 5 1 2 4\n"],
    ),
    dict(
        id="pyi-flatten-nested",
        title="Flatten a nested list",
        topic="Recursion & backtracking",
        pattern="recursion on structure",
        difficulty="Easy",
        minutes=15,
        prompt=(
            "A list may contain integers and other lists, nested to any depth "
            "(`[1, [2, [3, 4]], 5]`). Print all the integers in order.\n\n"
            "Input: one line with the list written in Python syntax (the starter reads it with "
            "`ast.literal_eval`).\n\n"
            "Output: the integers on one line separated by spaces (an empty line if there are "
            "none)."
        ),
        hints=[
            "`isinstance(item, list)` tells a sub-list from an integer.",
            "Flatten a sub-list the same way: call the function on it.",
        ],
        explanation=(
            "Recurse: an integer is yielded as is, a list is flattened by the same function "
            "(`yield from flatten(item)`). The depth of recursion is the depth of nesting."
        ),
        starter=(
            "import ast\n\n\n"
            "def flatten(items):\n"
            "    # TODO\n"
            "    return []\n\n\n"
            "print(*flatten(ast.literal_eval(input())))\n"
        ),
        solution=(
            "import ast\n\n\n"
            "def flatten(items):\n"
            "    for item in items:\n"
            "        if isinstance(item, list):\n"
            "            yield from flatten(item)\n"
            "        else:\n"
            "            yield item\n\n\n"
            "print(*flatten(ast.literal_eval(input())))\n"
        ),
        check=("import re\nprint(*re.findall(r'-?\\d+', input()))\n"),
        inputs=[
            "[1, [2, [3, 4]], 5]\n",
            "[]\n",
            "[[[]]]\n",
            "[[1], [2], [[3]], -4]\n",
            "[7]\n",
        ],
    ),
]


# ----------------------------------------------------------------- the function's contract
# 2026-11-27 (owner: "làm giống như leetcode hay hackerrank"): learners write the function
# only; the reading of input and printing of output above stay as the hidden driver. Each
# problem's brief loses its "Input:" and "Output:" paragraphs and says what to return.
RETURNS = {
    "pyi-two-sum": "Return the two indices (counting from 0) as `[i, j]`, smaller first. "
    "A nested loop works, but interviewers expect one pass over the list (O(n)): aim for that.",
    "pyi-contains-duplicate": "Return `True` if some value appears at least twice, else `False`.",
    "pyi-valid-anagram": "Return `True` if the two words are anagrams, otherwise `False`.",
    "pyi-group-anagrams": "Return the groups as a list of lists of words. Any order of groups "
    "and of words inside a group is accepted; a repeated word appears as often as it was given.",
    "pyi-top-k-frequent": "Return the `k` most frequent values, most frequent first; when two "
    "values appear equally often, the smaller value comes first.",
    "pyi-product-except-self": "Return the list of products, in order. Do it without division.",
    "pyi-longest-consecutive": "Return the length of the longest run. Aim for O(n): sorting is "
    "not needed.",
    "pyi-majority-element": "Return the majority value. Try it with O(1) extra memory.",
    "pyi-valid-palindrome": "Return `True` or `False`.",
    "pyi-move-zeroes": "Change `nums` in place and return nothing; the list after the call is "
    "what is checked.",
    "pyi-container-most-water": "Return the largest amount of water. Aim for O(n).",
    "pyi-three-sum": "Return every distinct triple `[a, b, c]` with `a <= b <= c` that sums to "
    "0, each once, in any order.",
    "pyi-merge-sorted-lists": "Return the merged sorted list, without calling `sorted()`.",
    "pyi-best-time-stock": "Return the largest profit (0 if no profit is possible).",
    "pyi-longest-unique-substring": "Return the length of the longest substring without a "
    "repeated character.",
    "pyi-max-subarray": "Return the largest sum. Aim for one pass.",
    "pyi-valid-parentheses": "Return `True` or `False`.",
    "pyi-daily-temperatures": "Return the list of waits, one per day. Aim for O(n).",
    "pyi-eval-rpn": "Return the integer result.",
    "pyi-binary-search": "Return the index (from 0) of the target, or -1. Aim for O(log n).",
    "pyi-search-rotated": "Return the index (from 0) of the target, or -1. Aim for O(log n).",
    "pyi-fizzbuzz": "Return a list of `n` strings: `\"Fizz\"`, `\"Buzz\"`, `\"FizzBuzz\"` or "
    "the number itself as text.",
    "pyi-reverse-words": "Return the words in reverse order, joined by single spaces.",
    "pyi-longest-common-prefix": "Return the longest common prefix (`\"\"` if there is none).",
    "pyi-roman-to-integer": "Return its value as an integer.",
    "pyi-run-length-encoding": "Return the compressed string.",
    "pyi-climbing-stairs": "Return the number of ways.",
    "pyi-house-robber": "Return the largest total.",
    "pyi-coin-change": "Return the fewest number of coins, or -1 if the amount cannot be made.",
    "pyi-longest-increasing-subsequence": "Return the length. The largest test has 1 500 "
    "values: O(n²) passes, O(n log n) is the classic follow-up.",
    "pyi-merge-intervals": "Return the merged intervals as `[start, end]` lists, in ascending "
    "order.",
    "pyi-spiral-matrix": "Return the values in spiral order.",
    "pyi-number-of-islands": "Return the number of islands.",
    "pyi-permutations": "Return every permutation as a list, in any order, without itertools.",
    "pyi-flatten-nested": "Return the integers as a flat list, in order.",
}

# FizzBuzz had no function: it read n and printed. Now it returns the lines.
for _problem in PROBLEMS:
    if _problem["id"] == "pyi-fizzbuzz":
        _problem["prompt"] = (
            "For each number from 1 to `n`, give `Fizz` for multiples of 3, `Buzz` for "
            "multiples of 5, `FizzBuzz` for multiples of both, and the number itself otherwise."
            "\n\nInput: `n` (0 or more).\n\nOutput: `n` lines."
        )
        _problem["starter"] = (
            "def fizzbuzz(n):\n"
            "    # TODO\n"
            "    return []\n\n\n"
            "n = int(input())\n"
            "for line in fizzbuzz(n):\n"
            "    print(line)\n"
        )
        _problem["solution"] = (
            "def fizzbuzz(n):\n"
            "    lines = []\n"
            "    for i in range(1, n + 1):\n"
            "        word = 'Fizz' * (i % 3 == 0) + 'Buzz' * (i % 5 == 0)\n"
            "        lines.append(word or str(i))\n"
            "    return lines\n\n\n"
            "n = int(input())\n"
            "for line in fizzbuzz(n):\n"
            "    print(line)\n"
        )


# 2026-11-27: more problems, written compactly (reference function + cases) in
# scripts/python_originals_source.py and turned into the same shape here.
def _load_originals():
    import importlib.util
    import pathlib

    path = pathlib.Path(__file__).with_name("python_originals_source.py")
    spec = importlib.util.spec_from_file_location("python_originals_source", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for question in module.QUESTIONS:
        problem, returns = module.to_problem(question)
        PROBLEMS.append(problem)
        RETURNS[problem["id"]] = returns


_load_originals()
