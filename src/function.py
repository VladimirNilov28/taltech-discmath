"""
Partially defined Boolean function of four variables (individual assignment).

Calculations only. Formatting lives in ``src/latex.py``; verification and
proofs live in ``tests/``. The procedure follows the homework (Estonian
source) and the lecturer's notation (V^{1}, V^{0}, V^{-}; dash ``—``).

``student_code`` is the student's own value and stays hardcoded for now.
"""

from dataclasses import dataclass

from sympy import (
    Complement,
    EmptySet,
    Eq,
    FiniteSet,
    Integer,
    Intersection,
    Symbol,
    Union,
)

# Student data
student_code = "266257TAF"

# Extract numeric characters and select the last five digits.
digits = "".join(char for char in student_code if char.isdigit())

last_five = digits[-5:]
matriculation_number = int(last_five)
matriculation_hex = format(matriculation_number, "X")

VOLATILE_VALUE = Symbol("—")


def multiply_until_hex_length(number: int, length: int) -> int:
    """
    Multiply a number by 7 until its hexadecimal representation
    reaches the required number of digits.

    Args:
        number: Initial decimal integer.
        length: Required hexadecimal representation length.

    Returns:
        The first number whose hexadecimal representation has
        at least the required length.
    """
    while len(format(number, "X")) < length:
        number *= 7

    return number


@dataclass(frozen=True)
class Procedure:
    """All intermediate results of the homework procedure for one start value."""

    start: int
    seven_source: int
    nine_source: int
    one_symbols: frozenset
    nine_symbols: frozenset
    volatile_symbols: frozenset
    one: FiniteSet
    volatile: FiniteSet
    zero: FiniteSet


def run_procedure(number: int) -> Procedure:
    """Run the 1-, volatile- and 0-domain construction for a start value."""
    seven_source = multiply_until_hex_length(number, 7)
    nine_source = multiply_until_hex_length(seven_source, 9)

    one_symbols = frozenset(format(seven_source, "X"))
    nine_symbols = frozenset(format(nine_source, "X"))
    volatile_symbols = nine_symbols - one_symbols

    one = FiniteSet(*(int(symbol, 16) for symbol in one_symbols))
    volatile = FiniteSet(*(int(symbol, 16) for symbol in volatile_symbols))
    zero_values = set(range(16)) - {
        int(symbol, 16) for symbol in one_symbols | volatile_symbols
    }
    zero = FiniteSet(*zero_values)

    return Procedure(
        start=number,
        seven_source=seven_source,
        nine_source=nine_source,
        one_symbols=one_symbols,
        nine_symbols=nine_symbols,
        volatile_symbols=volatile_symbols,
        one=one,
        volatile=volatile,
        zero=zero,
    )


_procedure = run_procedure(matriculation_number)

# Generate the one-domain (first seven-digit hexadecimal number).
one_domain_source = _procedure.seven_source
one_domain_hex = format(one_domain_source, "X")
one_domain_symbols = set(one_domain_hex)
one_domain = _procedure.one

# Generate the volatile-domain (first nine-digit hexadecimal number).
dont_care_source = _procedure.nine_source
dont_care_hex = format(dont_care_source, "X")
dont_care_hex_symbols = set(dont_care_hex)
dont_care_symbols = dont_care_hex_symbols - one_domain_symbols
dont_care = _procedure.volatile

# Generate the zero-domain.
universe = FiniteSet(*range(16))
zero_domain = _procedure.zero


# Mathematical relations used to verify the domains. They are kept unevaluated
# (evaluate=False) so that the structure can be formatted as LaTeX, while
# ``.doit()`` evaluates them to ``true``.
domain_disjointness = (
    Eq(
        Intersection(one_domain, zero_domain, evaluate=False),
        EmptySet,
        evaluate=False,
    ),
    Eq(
        Intersection(one_domain, dont_care, evaluate=False),
        EmptySet,
        evaluate=False,
    ),
    Eq(
        Intersection(zero_domain, dont_care, evaluate=False),
        EmptySet,
        evaluate=False,
    ),
)

domain_completeness = Eq(
    Union(one_domain, zero_domain, dont_care, evaluate=False),
    universe,
    evaluate=False,
)

zero_domain_complement = Eq(
    zero_domain,
    Complement(
        universe,
        Union(one_domain, dont_care, evaluate=False),
        evaluate=False,
    ),
    evaluate=False,
)

VALIDATION_EXPRESSIONS = {
    "one_zero_disjoint": domain_disjointness[0],
    "one_dont_care_disjoint": domain_disjointness[1],
    "dont_care_zero_disjoint": domain_disjointness[2],
    "domains_cover_universe": domain_completeness,
    "zero_domain_complement": zero_domain_complement,
}


def generate_truth_table():
    """
    Generate the truth table for the partially defined Boolean function.

    Returns:
        A list of rows containing the decimal index, four input variables,
        and the corresponding function value (``1``, ``0`` or ``—``).
    """
    table = []

    for index in range(16):
        binary = format(index, "04b")

        if index in one_domain:
            value = Integer(1)
        elif index in zero_domain:
            value = Integer(0)
        else:
            value = VOLATILE_VALUE

        row = {
            "index": index,
            "variables": tuple(int(bit) for bit in binary),
            "value": value,
        }

        table.append(row)

    return table
