from decimal import Decimal
import pytest
from app.core.calculations import schedule, convert_amount


def test_parallel_schedule_and_shared_ancestor():
    steps = [
        {"position": 1, "duration_minutes": 3, "predecessors": []},
        {"position": 2, "duration_minutes": 5, "predecessors": [1]},
        {"position": 3, "duration_minutes": 7, "predecessors": [1]},
        {"position": 4, "duration_minutes": 2, "predecessors": [2, 3]},
    ]
    total, ancestors = schedule(steps)
    assert total == 12
    assert ancestors[4] == {1, 2, 3}


@pytest.mark.parametrize(
    "steps",
    [
        [{"position": 1, "duration_minutes": 1, "predecessors": [1]}],
        [
            {"position": 1, "duration_minutes": 1, "predecessors": [2]},
            {"position": 2, "duration_minutes": 1, "predecessors": [1]},
        ],
        [{"position": 1, "duration_minutes": 1, "predecessors": [9]}],
    ],
)
def test_invalid_graph(steps):
    with pytest.raises(ValueError):
        schedule(steps)


def test_conversion():
    assert convert_amount(2, 25, 1) == Decimal("50")
    assert convert_amount(180, 1, 180) == Decimal("1")


@pytest.mark.parametrize("q,a,b", [(0, 1, 1), (-1, 1, 1), (1, 0, 1), (1, 1, 0)])
def test_invalid_conversion(q, a, b):
    with pytest.raises(ValueError):
        convert_amount(q, a, b)
