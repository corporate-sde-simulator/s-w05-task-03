"""
Ledger Manager — manages the internal payment ledger.

Tracks payment records, handles idempotency, and provides history lookup.

Author: Meera Sharma (FinOps team)
Last Modified: 2026-03-05
"""

from typing import Dict, List, Optional
from datetime import datetime


class LedgerEntry:
    def __init__(self, txn_id: str, amount: float, currency: str,
                 customer_id: str, description: str, status: str = 'pending'):
        self.txn_id = txn_id
        self.amount = amount
        self.currency = currency
        self.customer_id = customer_id
        self.description = description
        self.status = status
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()


class LedgerManager:
    def __init__(self):
        self.entries: Dict[str, LedgerEntry] = {}
        self.history: List[Dict] = []

    def record_payment(self, txn_id: str, amount: float, currency: str,
                       customer_id: str, description: str) -> LedgerEntry:
        """Record a payment in the ledger. Idempotent by txn_id."""
        if txn_id in self.entries:
            return self.entries[txn_id]

        entry = LedgerEntry(txn_id, amount, currency, customer_id, description)
        self.entries[txn_id] = entry
        self.history.append({
            'action': 'create',
            'txn_id': txn_id,
            'amount': amount,
            'timestamp': datetime.utcnow().isoformat(),
        })
        return entry

    def update_status(self, txn_id: str, status: str) -> bool:
        """Update the status of a ledger entry."""
        if txn_id not in self.entries:
            return False
        self.entries[txn_id].status = status
        self.entries[txn_id].updated_at = datetime.utcnow()
        self.history.append({
            'action': 'status_update',
            'txn_id': txn_id,
            'new_status': status,
            'timestamp': datetime.utcnow().isoformat(),
        })
        return True

    def get_entry(self, txn_id: str) -> Optional[LedgerEntry]:
        return self.entries.get(txn_id)

    def get_by_customer(self, customer_id: str) -> List[LedgerEntry]:
        return [e for e in self.entries.values() if e.customer_id == customer_id]

    def get_total(self, currency: str = 'INR') -> float:
        return sum(e.amount for e in self.entries.values()
                   if e.currency == currency and e.status == 'completed')
