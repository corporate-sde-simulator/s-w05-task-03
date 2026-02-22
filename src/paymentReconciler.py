"""
Payment Reconciler — matches gateway payments against internal ledger.

Compares transaction records from the payment gateway (Stripe/Razorpay)
against our internal database to find discrepancies.

Author: Meera Sharma (FinOps team)
Last Modified: 2026-03-05
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from decimal import Decimal


class Transaction:
    def __init__(self, txn_id: str, amount: float, currency: str,
                 timestamp: str, status: str, metadata: Optional[Dict] = None):
        self.txn_id = txn_id
        self.amount = amount
        self.currency = currency
        self.timestamp = datetime.fromisoformat(timestamp)
        self.status = status
        self.metadata = metadata or {}


class ReconciliationResult:
    def __init__(self):
        self.matched: List[Tuple[Transaction, Transaction]] = []
        self.gateway_only: List[Transaction] = []
        self.ledger_only: List[Transaction] = []
        self.amount_mismatches: List[Tuple[Transaction, Transaction, float]] = []
        self.status_mismatches: List[Tuple[Transaction, Transaction]] = []


class PaymentReconciler:
    def __init__(self, amount_tolerance: float = 0.01,
                 time_tolerance_seconds: int = 300):
        self.amount_tolerance = amount_tolerance
        self.time_tolerance = timedelta(seconds=time_tolerance_seconds)

    def reconcile(self, gateway_txns: List[Transaction],
                  ledger_txns: List[Transaction]) -> ReconciliationResult:
        """Match gateway transactions against ledger entries."""
        result = ReconciliationResult()

        # Build lookup by transaction ID
        ledger_map = {txn.txn_id: txn for txn in ledger_txns}
        matched_ledger_ids = set()

        for g_txn in gateway_txns:
            if g_txn.txn_id in ledger_map:
                l_txn = ledger_map[g_txn.txn_id]
                matched_ledger_ids.add(l_txn.txn_id)

                # Check amount match
                if not self._amounts_match(g_txn.amount, l_txn.amount):
                    diff = abs(g_txn.amount - l_txn.amount)
                    result.amount_mismatches.append((g_txn, l_txn, diff))
                # Check timestamps match within tolerance
                elif not self._times_match(g_txn.timestamp, l_txn.timestamp):
                    result.gateway_only.append(g_txn)
                # Check status match
                elif g_txn.status != l_txn.status:
                    result.status_mismatches.append((g_txn, l_txn))
                else:
                    result.matched.append((g_txn, l_txn))
            else:
                result.gateway_only.append(g_txn)

        for l_txn in ledger_txns:
            if l_txn.txn_id not in matched_ledger_ids:
                result.ledger_only.append(l_txn)

        return result

    def _amounts_match(self, gateway_amount: float, ledger_amount: float) -> bool:
        """Check if two amounts are equal within tolerance."""
        # BUG: Uses == for float comparison. Fails on floating-point precision:
        # 0.1 + 0.2 == 0.3 returns False in Python.
        # Fix: Use abs(gateway_amount - ledger_amount) <= self.amount_tolerance
        return gateway_amount == ledger_amount

    def _times_match(self, gateway_time: datetime, ledger_time: datetime) -> bool:
        """Check if timestamps are within the tolerance window."""
        # BUG: Uses exact equality instead of tolerance window.
        # Gateway and ledger record timestamps at different moments (network delay),
        # so two records for the same payment will have slightly different times.
        # Fix: Use abs(gateway_time - ledger_time) <= self.time_tolerance
        return gateway_time == ledger_time

    def generate_report(self, result: ReconciliationResult) -> Dict:
        """Generate a summary report of reconciliation results."""
        total = (len(result.matched) + len(result.gateway_only) +
                 len(result.ledger_only) + len(result.amount_mismatches) +
                 len(result.status_mismatches))
        return {
            'total_processed': total,
            'matched': len(result.matched),
            'gateway_only': len(result.gateway_only),
            'ledger_only': len(result.ledger_only),
            'amount_mismatches': len(result.amount_mismatches),
            'status_mismatches': len(result.status_mismatches),
            'match_rate': round(len(result.matched) / max(total, 1) * 100, 2),
        }
