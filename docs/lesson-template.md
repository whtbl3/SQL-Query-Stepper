# Lesson template

Write one lesson per file and hand it to Claude, who turns it into
`frontend/src/learn/lessons/<id>.json` (schema in `frontend/src/learn/lesson.ts`) with `uv run python -m sqlstepper.lesson_md <id>` (from
`backend/`), draws its figures, runs every query on DuckDB and opens the lesson in the app.
Write in Vietnamese or English, labels included; the text is kept as written. A check keeps
each draft and its lesson file the same, so a later edit goes in the draft.

## Where to put it
- One file per unit in `docs/lessons/`, named by the unit id: `docs/lessons/basic-01.md`,
  `docs/lessons/intermediate-05.md`.
- The unit id is the course and the unit's number in `docs/syllabus.md`, the outline (B17 is
  `basic-17`, at `#/lesson/basic-17`); the outline's notes for each unit are there too. A
  unit is one of three kinds, and its draft holds only that kind's parts:
  - a lesson: `## Learn`, `## Quiz`, `## Practice` (a theory lesson such as basic-01 has
    Learn and Quiz only, so leave out its Practice);
  - a chapter quiz ("Quiz: …", such as basic-11): `## Quiz` only, questions over the chapter;
  - a chapter practice ("Thực hành: …", such as basic-12): `## Practice` only, exercises
    that combine the chapter's lessons.
- Tell Claude the file is ready ("basic-01 xong"); Claude reads it, writes the lesson file,
  draws any `[Figure]` and shows a preview. The draft stays in `docs/lessons/` as the source.
- **Changing text yourself** (no new figure): run `make lesson-dev`, open
  http://127.0.0.1:5173, and edit the draft; each save rebuilds the lesson and the page
  shows it at once. Errors print in that terminal and leave the lesson as it was. Without
  it: `make lesson ID=basic-01`, then reload the page (after `make dev` again if you use
  port 8000). Check a draft any time with `make lesson-check ID=basic-01`.
- Only a new or changed `[Figure]` needs Claude: until it is drawn, its place says the
  figure could not be shown, and the rest of the lesson is already there.
- Figures named by a picture's file live in `docs/lessons/images/<id>/`; `[Figure]` blocks
  are saved as `frontend/src/learn/figures/<id>-<n>.svg` (n counts the lesson's
  figures from 1), or by the `Name:` you give; the script that drew them is kept in
  `docs/lessons/figures/<id>.py`.

## Your own format (plain Markdown)

Write the draft as an ordinary Markdown article, as `docs/lessons/basic-01.md` does. The
template's labels below still work, and both can be mixed.

- The file name is the unit: `B07-and-or-not.md` in its chapter folder under
  `docs/lessons/1-basic/` (or `2-intermediate/`, `3-advanced/`) is `basic-07`. The `# Title`
  line is the outline's; `*5 phút đọc*` under it shows as the unit's reading time.
- Queries run on the course's tables, `docs/lessons/du-lieu/seed.sql`; after editing it,
  run `make course-data`. A `**Kết quả:**` table is checked against DuckDB (cut short with
  `*… và N dòng nữa*`); `**Lỗi**` and a ```` ```text ```` error after a query mark a query
  that must fail. CREATE, INSERT, UPDATE and the like are shown, not run, and an exercise
  solved with them is read as a worked example.
- Everything before `## Quiz` / `## Thực hành` is Learn. Text before the first `##` is the
  opening; each `## Title` after it is a section in the contents.
- A picture: `![what it shows](images/basic-01/fig-01-name.svg)`, then `*Hình 1. Caption.*`
  on its own line. Claude draws it into `docs/lessons/images/basic-01/`, so the draft's own
  preview shows it too.
- `> **Bạn có biết?** …` is an aside; a `>` line alone splits its paragraphs.
- A Markdown table (`| a | b |`) is shown as a table. Short lines after a sentence ending in
  ":" (a file's contents) are shown as written.
- `**bold**`, `*italic*` and `` `code` `` work inside the text.
- Quiz: `### Câu 1`, the question on the next lines, options `- A. …`, then
  `**Đáp án: B.** why`, one explanation for every option.
- Practice: `### Bài 1. Title`, the task (a query in it is shown as code; `Gợi ý: …` is the
  hint), then `**Lời giải**` and the query, `**Kết quả:**` and its table, then what the
  result shows, which appears once the learner solves it. The tables come from the query.
  The stated result is checked against DuckDB, so a wrong cell fails the checks; new tables
  are added to the samples from it.
- Questions about the result (asked once the learner's query is right): a block
  `**Câu hỏi về kết quả**` just above `**Lời giải**`, then each question with either
  `**Đáp án:** 20` (a value to type) or `- A.` options and `**Đáp án: B.**` (one to pick).
- Checking is fair to the learner: columns may come in any order; a column's name counts
  only when the task names it (`so_don`); the row order counts only when the task asks for
  one (sắp, tăng dần, cao nhất…). Say so in the task when a value must be rounded.

## Template

````markdown
# Lesson: basic-10
<!-- The unit id (basic-NN, intermediate-NN, advanced-NN), or the number and title as in
     the outline. -->

## Learn
<!-- Paragraphs, SQL examples, lists and figures, in the order they show on the page.
     A blank line ends a paragraph. -->

### A section title
<!-- A "### " line inside Learn starts a section; the sections are listed in the lesson's
     contents beside the text. Start Learn with one, then one every few paragraphs. -->

A first paragraph of explanation. One idea per paragraph, kept short. **Bold** marks a new
term, `backticks` mark a column, table or keyword.

- A list is a paragraph whose every line starts with "- ".
- Use it for a short summary, such as the roles to remember.

```sql
SELECT name, city
FROM customers
WHERE city = 'Hanoi'
```
> Caption for the example (optional): which step or row the learner should look at.

[Figure]
Kind: two tables joined      <!-- tables and arrows, before / after, Venn, flow, roles -->
Shows: customers on the left, orders on the right, joined on customer_id; the customer
       with no order keeps its row and the orders columns turn NULL.
Data: customers, orders      <!-- the sample tables, or "no real data" -->
Stress: the customer with no order and its NULL cells
Message: No match still keeps the row; what is missing is NULL.   <!-- the caption -->
Name: (optional) a short file name, such as left-join-null
Sketch: (optional) a hand sketch or a reference picture, sent along

The next paragraph…

## Quiz
<!-- Exactly one correct option per question, marked [x]; every option has a "Why". -->

### Question 1: Which customers does this query keep?
```sql
SELECT name FROM customers WHERE city <> 'Hanoi'
```
- [ ] Every customer not in Hanoi, including those with no city
  Why: NULL <> 'Hanoi' is NULL, so WHERE drops that row.
- [x] Every customer whose city is known and is not Hanoi
  Why: …
- [ ] No one
  Why: …
Hint: (optional) one sentence that points the way without giving the answer.

### Question 2: …
(leave out the sql block when the question needs none)

## Practice

### Exercise 1: A short title
Task: List the name of every customer who is not in Hanoi, unknown cities included.
Tables: customers
Starter: (optional, what the editor opens with)
```sql
SELECT name
FROM customers
```
Reference:
```sql
SELECT name FROM customers WHERE city <> 'Hanoi' OR city IS NULL
```
Ordered: no        <!-- "yes" when the task asks for a row order (ORDER BY) -->
Hint: (optional)
````

## Rules

- **Sample tables.** Queries and exercises use these tables. To use a new one, paste it as
  a Markdown table (`| col | col |`) with the lesson and it is added to the samples.

  | Table | Columns | Rows |
  |---|---|---|
  | `customers` | customer_id, name, city | 6 |
  | `orders` | order_id, customer_id, amount, status, ordered_at | 10 |
  | `products` | product_id, name, category, price | 6 |
  | `payments` | payment_id, order_id, paid | 6 |
  | `employees` | employee_id, name, department, salary, manager_id | 8 |
  | `sales` | sale_id, category, product, amount, sold_at | 12 |
  | `customer_rfm` | customer_id, recency_days, frequency, monetary, r_score, f_score | 10 |

- **No results are written.** DuckDB computes every example's result and the reference's;
  a learner's answer is checked against the reference's result.
- **Only SELECT runs in the Stepper.** Theory lessons (DDL, INSERT / UPDATE, transactions,
  indexes) have Learn and Quiz only; their SQL is shown, not run.
- **Figures are drawn by Claude** in the page's look, from the `[Figure]` block. A figure of
  sample data is drawn from DuckDB's result of its query, never from made-up values. Each
  one is shown as a preview first and goes into the lesson once approved (spec 044).
- **Labels in either language.** The draft reads both columns alike:

  | English | Tiếng Việt |
  |---|---|
  | `# Lesson:` | `# Bài:` |
  | `### Question N:` / `Why:` / `Hint:` | `### Câu N:` / `Vì:` / `Gợi ý:` |
  | `[Figure]` `Kind` `Shows` `Data` `Stress` `Message` `Name` `Sketch` | `[Vẽ]` `Loại` `Nội dung` `Dữ liệu` `Nhấn mạnh` `Thông điệp` `Tên` `Phác thảo` |
  | `### Exercise N:` `Task` `Tables` `Starter` `Reference` `Ordered` | `### Bài N:` `Đề` `Bảng` `Code gợi ý sẵn` `Đáp án mẫu` `Thứ tự dòng quan trọng` |

- **What a figure block becomes.** `Shows` / `Nội dung` is read aloud in the figure's place
  for those who cannot see it, so write what the picture shows, not how to draw it; put
  drawing advice in `Stress` or `Sketch`. `Message` / `Thông điệp` is the caption under it.
  Words that must appear in the picture go in quotes ("Họp lúc 9h"). A figure that shows
  real rows (such as customer names) is checked against DuckDB, so name the table in `Data`.
- **Your own labels in a figure block** (Bố cục, Cột trái, Cột phải, Mũi tên, Nhánh Có…)
  are read too, in order, as the drawing brief; `Chú thích dưới hình` is the caption.
  Without a `Nội dung` line, Claude writes the figure's spoken description when drawing it.
- **SQL without a fence** is read as an example when every line is a clause (SELECT, FROM,
  WHERE…); a ```` ```sql ```` fence is still the surest way.
- **One figure, one idea.** A figure is drawn for the text column (about 480 px wide); a
  side-by-side of four columns or more is drawn as two rows instead.
- **Quiz answers.** Move the correct option around between questions: the app shows them in
  the order written, and a learner soon notices when it is always the second.
- **The Stepper opens when asked.** Learn starts with the text and its contents; the
  learner opens the Stepper with Show Stepper or by running an example. Practice always has it.
- **Parts may be left out.** A lesson with no Quiz or no Practice has only the steps written.
