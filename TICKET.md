# FINSERV-4195: Fix payment reconciliation mismatch detector

**Status:** In Progress · **Priority:** Critical
**Sprint:** Sprint 27 · **Story Points:** 5
**Reporter:** Meera Sharma (FinOps Lead) · **Assignee:** You (Intern)
**Due:** End of sprint (Friday)
**Labels:** `backend`, `python`, `payments`, `reconciliation`
**Task Type:** Bug Fix

---

## Description

The payment reconciliation engine matches payment gateway records against our internal ledger to find discrepancies. Two bugs are causing legitimate payments to be flagged as mismatches and real mismatches to be missed. Bugs are marked with `# BUG:` comments.

## Acceptance Criteria

- [ ] Bug #1 fixed: Amount comparison fails on floating-point precision (0.1 + 0.2 != 0.3)
- [ ] Bug #2 fixed: Timestamp matching uses exact match instead of tolerance window, missing valid pairs
- [ ] All unit tests pass
