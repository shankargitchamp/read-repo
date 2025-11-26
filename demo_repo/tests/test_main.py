# tests/test_main.py
import pytest
from src.main import compute_average


def test_average_normal():
    assert compute_average('1,2,3') == pytest.approx(2.0)


def test_average_with_spaces():
    assert compute_average(' 4 , 6 , 10 ') == pytest.approx(20/3)


def test_average_with_empty_value():
    # Expectation: empty segments should raise ValueError (project rule)
    with pytest.raises(ValueError):
        compute_average('1, ,3')
