"""Tests for the joined Word document: array tables, citations, reference list."""

import pytest

import build_docs as build
from build_docs import AssignmentError

ARRAY = r"""\begin{array}{c|cc}
\hline
N & a & b \\
\hline
0 & 1 & \text{—} \\
\end{array}"""


def test_array_becomes_a_table_with_the_same_cells():
    table = build.array_to_pipe_table(ARRAY)
    assert table.split("\n") == [
        "| $N$ | $a$ | $b$ |",
        "|:---:|:---:|:---:|",
        r"| $0$ | $1$ | $\text{—}$ |",
    ]


def test_array_row_with_a_wrong_cell_count_is_rejected():
    broken = ARRAY.replace(r"0 & 1 & \text{—} \\", r"0 & 1 \\")
    with pytest.raises(AssignmentError):
        build.array_to_pipe_table(broken)


def test_citations_must_be_numbered_in_order_of_first_use():
    build.check_citations("see [1], then [2] and [2] again", count=2)
    with pytest.raises(AssignmentError):
        build.check_citations("first [2], then [1]", count=2)


def test_combined_markdown_has_no_array_and_lists_every_reference():
    cited = ", ".join(f"[{number}]" for number in range(1, len(build.REFERENCES) + 1))
    part = f"# 1. Part\n\n$$\n{ARRAY}\n$$\n\nSee {cited}."
    combined = build.combine_markdown([part])
    assert "begin{array}" not in combined
    assert "# References" in combined
    for entry in build.REFERENCES:
        assert entry in combined
