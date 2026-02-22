# PR Review - Payment gateway reconciliation (by Vikram Singh)

## Reviewer: Ravi Iyer
---

**Overall:** Good foundation but critical bugs need fixing before merge.

### `reconciler.py`

> **Bug #1:** Amount matching uses exact float comparison so 100.00 does not equal 100.001 due to floating point
> This is the higher priority fix. Check the logic carefully and compare against the design doc.

### `matchingEngine.py`

> **Bug #2:** Duplicate transaction detection compares only transaction ID not amount and date and misses partial dupes
> This is more subtle but will cause issues in production. Make sure to add a test case for this.

---

**Vikram Singh**
> Acknowledged. I have documented the issues for whoever picks this up.
