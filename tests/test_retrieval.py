import pytest
from evaluation.evaluate_retrieval import main as run_eval

def test_retrieval_meets_threshold():
    """System test validating production threshold enforcement."""
    try:
        run_eval()
    except SystemExit as e:
        assert e.code == 0, "Retrieval evaluation failed to cross the required baseline threshold!"