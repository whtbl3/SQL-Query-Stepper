---
schema_version: 1
title: "Allocate stock and payments with FIFO"
description: "A warehouse receives 3 units at 10 in lot L1 and 4 at 12 in L2"
---

# Allocate stock and payments with FIFO

## One sale can draw from several lots

A warehouse receives 3 units at 10 in lot L1 and 4 at 12 in L2. Sale S1 uses 2 units. S2 uses 4. Under FIFO, S1 uses the first two from L1. S2 takes L1’s last unit and three from L2. Accounting needs one row per sale, with matched units and costs of 20 and 46.

![Each interval represents positions in the cumulative quantity stream. Overlap gives the amount supplied by each lot.](/images/lessons/sql-advanced-fifo.svg)

## SUM OVER and interval joins

### Place receipts and sales on the same quantity axis

Calculate cumulative quantity in order on each side. From endpoint e, subtract qty to locate the beginning. Read both sets of intervals before joining. For S2 and L2 the smaller end is 6 and the larger start is 3, so overlap is 3. Each joined row is a lot-sale pair. Sum overlap and cost to return to one row per sale.

In the hypothetical sample, L means a received lot and S means a sale. Read both number lines before joining. S1 ends at 2, so it cannot reach L2, which begins at 3. S2 intersects both supply intervals and creates two allocation rows.

| source | id | quantity_start | quantity_end |
| --- | ---: | ---: | ---: |
| L | 1 | 0 | 3 |
| L | 2 | 3 | 7 |
| S | 1 | 0 | 2 |
| S | 2 | 2 | 6 |

| sale_id | lot_id | units | unit_cost | cost |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 2 | 10 | 20 |
| 2 | 1 | 1 | 10 | 10 |
| 2 | 2 | 3 | 12 | 36 |

```sql
WITH lots(lot_id, qty, unit_cost) AS (VALUES (1, 3, 10), (2, 4, 12)),
sales(sale_id, qty) AS (VALUES (1, 2), (2, 4)),
supply AS (
  SELECT *, SUM(qty) OVER (ORDER BY lot_id ROWS UNBOUNDED PRECEDING) AS e FROM lots
), demand AS (
  SELECT *, SUM(qty) OVER (ORDER BY sale_id ROWS UNBOUNDED PRECEDING) AS e FROM sales
), allocations AS (
  SELECT d.sale_id, s.unit_cost, LEAST(d.e, s.e) - GREATEST(d.e-d.qty, s.e-s.qty) AS units
  FROM demand d JOIN supply s ON d.e-d.qty < s.e AND s.e-s.qty < d.e
)
SELECT sale_id, SUM(units) AS matched, SUM(units * unit_cost) AS cost
FROM allocations GROUP BY sale_id ORDER BY sale_id;
```

| sale_id | matched | cost |
| ---: | ---: | ---: |
| 1 | 2 | 20 |
| 2 | 4 | 46 |

After grouping by sale, S2 has a cost of 46. Adding unit costs and multiplying by four would ignore that each lot supplies a different number of units. Compute a cost for each overlap first.

Add a third sale requesting 3 units after S2. Before running it, compare the last supply position, 7, with the new demand endpoint, 9. Only one unit from L2 matches. If the report must include sales with zero allocated units, left-join from `demand` to the grouped result and show the unallocated quantity explicitly.

Both lots already exist before sales, and there is one product. For many products, partition cumulative totals and join by product as well as overlap. If sales can precede receipts, define how shortages should be handled first. In invoice allocation, the axis is cumulative currency per customer, so partition by customer and currency. Reconcile total allocated on both sides to find unmatched units or amounts still open.

## FLOOR and whole-batch capacity

### Allocate the capacity left after the priority type

A warehouse with capacity 25 stocks priority batches containing two items of sizes 4 and 6. A full batch uses 10. A standard batch contains sizes 2 and 3 and uses 5. Priority gets FLOOR(25/10) = 2 batches, or four items occupying 20. The remaining five units hold one standard batch and two items. Dividing 25 independently by 4 and 6 ignores the requirement to include one of each item per batch.

Aggregate inventory by batch type to get SUM(size) and COUNT(*) per batch. Compute priority batches and remaining capacity, then multiply each batch count by its items per batch. This is whole-batch allocation in priority order. The FIFO cost above can split supply lots and therefore does not round with FLOOR.

## Calculate inventory cost for two products

In Practice, start by printing the supply and demand intervals alone. Each row at this stage is a lot or a sale. Check that both axes restart from 0 for the next product. After joining, each row carries a lot–sale pair, overlapping quantity, and lot cost. Only then roll up to one row per sale.

Try a sale that ends exactly on the boundary between two lots. It should use only the lot with positive overlap. If your Interview library includes sp-fifo-03, extend cost of goods sold into revenue and profit, using date plus ID as the ordering key.

<!-- dc:exercise id="sql-advanced-fifo-ex1" -->
