# Validation

- Original catalogue generator executes and verifies all 16 SQL solutions.
- Backend regression tests execute all solutions, reject external/table-function/write/
  multi-statement requests, and cover API payload limits, unknown IDs, and sample verdicts.
- Offline crawler tests cover SSR link metadata, body/table/code extraction, solution
  exclusion, locked/challenge pages, HTTP retries, robots, redirect boundaries, and resume.
- Frontend route tests cover stable interview URLs; browser tests cover VI/EN, filters,
  real query execution, solution reveal, draft persistence, sample success, Results
  expansion, unknown exercises, and mobile overflow.
- Full live DataLemur crawl verified on 2026-11-12 (106/106 downloaded, no errors) after
  switching to the page data embedded in the HTML. LeetData remains unverified live.
- Commit remains paused after the user's Results follow-up. Preserve unrelated changes.
