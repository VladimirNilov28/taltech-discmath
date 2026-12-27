
"""
Generation of a partially defined Boolean function of four variables.

The function is constructed according to the individual assignment procedure:
1. Extract the last five digits of the student code.
2. Convert the decimal number to hexadecimal and repeatedly multiply it by 7.
3. Use the unique hexadecimal digits of the first seven-digit number
   to determine the one-domain.
4. Continue multiplication until the first nine-digit hexadecimal number
   is reached. New unique digits determine the don't-care region.
5. Assign all remaining values from 0 to 15 to the zero-domain.

SymPy FiniteSet objects are used to represent the mathematical domains.
"""

from sympy import Complement, EmptySet, Eq, FiniteSet, Intersection, Union

# Student data
student_code = "266257TAF"

# Extract numeric characters and select the last five digits.
digits = "".join(char for char in student_code if char.isdigit())

last_five = digits[-5:]
matriculation_number = int(last_five)
matriculation_hex = format(matriculation_number, "X")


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


# Generate the one-domain.
# Find the first number with a seven-digit hexadecimal representation.
one_domain_source = multiply_until_hex_length(matriculation_number, 7)
one_domain_hex = format(one_domain_source, "X")

# Extract unique hexadecimal digits and convert them to decimal values.
one_domain_symbols = set(one_domain_hex)
one_domain = FiniteSet(*(int(symbol, 16) for symbol in one_domain_symbols))


# Generate the don't-care region.
dont_care_source = multiply_until_hex_length(one_domain_source, 9)
dont_care_hex = format(dont_care_source, "X")

# Extract unique hexadecimal digits and convert them to decimal values.
dont_care_hex_symbols = set(dont_care_hex)
dont_care_symbols = dont_care_hex_symbols - one_domain_symbols
dont_care = FiniteSet(
    *(int(symbol, 16) for symbol in dont_care_symbols)
)


# Generate the zero-domain.
universe = FiniteSet(*range(16))
zero_domain = universe - one_domain - dont_care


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
        and the corresponding function value.
    """
    table = []

    for index in range(16):
        binary = format(index, "04b")

        if index in one_domain:
            value = 1
        elif index in zero_domain:
            value = 0
        else:
            value = "—"

        row = {
            "index": index,
            "variables": tuple(int(bit) for bit in binary),
            "value": value,
        }

        table.append(row)

    return table
