# Lesson template

Fill one block per lesson and hand it to Claude, who turns it into
`frontend/src/learn/lessons/<id>.json` (reviews: `reviews/<id>.json`, schema in
`frontend/src/learn/lesson.ts`), runs every query on DuckDB and opens the lesson in the app.
Write in Vietnamese or English; the text is kept as written. Several lessons can go in one
file, each starting with its own `# Lesson:` line.

## Where to put it
- One file per lesson in `docs/lessons/`, named by the unit id: `docs/lessons/basic-01.md`,
  `docs/lessons/intermediate-05.md`. A chapter review: `docs/lessons/basic-r1.md`.
- The unit id is the course and the lesson's number in the course (the address of the
  lesson: `#/lesson/basic-01`). The step bar shows which parts a lesson has: a theory lesson
  (such as basic-01) has Learn and Quiz only, so leave out its Practice.
- Tell Claude the file is ready ("basic-01 xong"); Claude reads it, writes the lesson file,
  draws any `[Figure]` and shows a preview. The draft stays in `docs/lessons/` as the source.

## Template

````markdown
# Lesson: basic-10
<!-- The unit id (basic-NN, intermediate-NN, advanced-NN), or the number and title as in
     the outline. -->

## Learn
<!-- Paragraphs and SQL examples, in the order they show on the page. -->

A first paragraph of explanation. One idea per paragraph, kept short.

```sql
SELECT name, city
FROM customers
WHERE city = 'Hanoi'
```
> Caption for the example (optional): which step or row the learner should look at.

[Figure]
Kind: two tables joined      <!-- tables and arrows, before / after a step, Venn, clause flow -->
Shows: customers on the left, orders on the right, joined on customer_id; the customer
       with no order keeps its row and the orders columns turn NULL.
Data: customers, orders      <!-- the sample tables, or "no real data" -->
Stress: the customer with no order and its NULL cells
Message: No match still keeps the row; what is missing is NULL.   <!-- the caption -->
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
- **Parts may be left out.** A lesson with no Quiz or no Practice has only the steps written.
