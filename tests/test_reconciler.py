"""Tests for Payment gateway reconciliation."""
import pytest, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from reconciler import Reconciler
from matchingEngine import MatchingEngine

class TestMain:
    def test_basic(self):
        obj = Reconciler()
        assert obj.process({"key": "val"}) is not None
    def test_empty(self):
        obj = Reconciler()
        assert obj.process(None) is None
    def test_stats(self):
        obj = Reconciler()
        obj.process({"x": 1})
        assert obj.get_stats()["processed"] == 1

class TestSupport:
    def test_basic(self):
        obj = MatchingEngine()
        assert obj.process({"key": "val"}) is not None

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
