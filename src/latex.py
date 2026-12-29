"""
Shared LaTeX formatting for the homework.

This module only *formats* mathematical objects. All calculations live in
the other modules (e.g. ``src/function.py``); nothing is computed here
except sorting of indices and string assembly.

Standard expressions, sets and Boolean formulas are printed with SymPy's
LaTeX printer. The teacher's notation for partially defined Boolean
functions (V^{1}, V^{0}, V^{-}, Sigma/Pi decimal forms, "—" for volatile values)
is implemented explicitly.
"""

from collections.abc import Iterable, Mapping, Sequence
from typing import Any

from sympy import Integer, Symbol
from sympy import latex as sympy_latex
from sympy.logic.boolalg import BooleanFalse, BooleanTrue
from sympy.printing.latex import LatexPrinter

VOLATILE = "—"

DOMAIN_ONE = "V^{1}"
DOMAIN_ZERO = "V^{0}"
DOMAIN_VOLATILE = "V^{-}"
DOMAIN_UNIVERSE = "V"
HEX_DIGITS = "0123456789ABCDEF"


def _markdown_safe(body: str) -> str:
    """Spell the braces with the letter commands lbrace and rbrace.

    GitHub Markdown drops the backslash before an ASCII punctuation mark, so
    a brace command would lose its backslash. The letter commands survive the
    Markdown step.
    """
    return body.replace("\\{", "\\lbrace ").replace("\\}", "\\rbrace ")


def inline(body: str) -> str:
    """Wrap a LaTeX body into Obsidian-compatible inline math: ``$body$``."""
    return f"${body}$"


def display(body: str) -> str:
    """Wrap a LaTeX body into display math, ``$$`` on separate lines.

    Obsidian requires multi-line bodies (e.g. ``array``) to be delimited this
    way.
    """
    return f"$$\n{body}\n$$"


def expression(expr: Any) -> str:
    """Format any SymPy object (expression, set, relation, Boolean) as LaTeX.

    Boolean constants (Python ``True``/``False`` and SymPy ``true``/``false``)
    are always printed as ``1``/``0``.
    """
    if _is_boolean_constant(expr):
        return boolean_constant(expr)
    return _markdown_safe(sympy_latex(expr))


def _is_boolean_constant(value: Any) -> bool:
    return isinstance(value, (bool, BooleanTrue, BooleanFalse))


def boolean_constant(value: bool | BooleanTrue | BooleanFalse) -> str:
    """Format a Boolean constant as ``1`` or ``0``.

    Raises:
        TypeError: If ``value`` is not a Python or SymPy Boolean constant.
    """
    if not _is_boolean_constant(value):
        raise TypeError(f"Not a Boolean constant: {value!r}")
    return "1" if value else "0"


def boolean_expression(expr: Any) -> str:
    """Format a SymPy Boolean expression; constants become ``1``/``0``."""
    return expression(expr)


def mdnf(expr: Any) -> str:
    """Format a minimal disjunctive normal form (already computed)."""
    return boolean_expression(expr)


def mknf(expr: Any) -> str:
    """Format a minimal conjunctive normal form (already computed)."""
    return boolean_expression(expr)


class _NamedSetPrinter(LatexPrinter):
    """SymPy LaTeX printer that prints known finite sets by their name."""

    def __init__(self, names: Mapping[Any, str]) -> None:
        super().__init__()
        self._names = names

    def _print_FiniteSet(self, s: Any) -> str:
        return self._names.get(s) or super()._print_FiniteSet(s)


def named_expression(expr: Any, names: Mapping[Any, str]) -> str:
    """Format a SymPy set expression, printing known sets by symbol.

    ``names`` maps SymPy finite sets to their LaTeX symbols, e.g.
    ``{one_domain: "V^{1}"}``. The structure (``\\cap``, ``\\cup``, ``\\setminus``,
    ``=``) comes from the SymPy expression itself.
    """
    return _markdown_safe(_NamedSetPrinter(names).doprint(expr))


def definition(symbol: str, body: str) -> str:
    """Format ``symbol = body`` from already formatted LaTeX parts."""
    return f"{symbol} = {body}"


def aligned(rows: Sequence[tuple[str, str]]) -> str:
    """Format ``(lhs, rhs)`` pairs as an ``aligned`` block, one per line."""
    body = " \\\\\n".join(f"{lhs} &= {rhs}" for lhs, rhs in rows)
    return f"\\begin{{aligned}}\n{body}\n\\end{{aligned}}"


def relation(equation: Any, names: Mapping[Any, str]) -> str:
    """Format a SymPy ``Eq`` twice in an ``aligned`` block.

    The first line uses the symbols from ``names``; the second shows the
    same relation with the actual sets spelled out.
    """
    return aligned(
        [
            (
                named_expression(equation.lhs, names),
                named_expression(equation.rhs, names),
            ),
            (expression(equation.lhs), expression(equation.rhs)),
        ]
    )


def sorted_indices(domain: Iterable[Any]) -> list[int]:
    """Return the elements of a set/iterable as ascending Python integers.

    Accepts Python ``int`` and SymPy ``Integer`` values.

    Raises:
        ValueError: If an element is not an integer (``bool``, floats,
            rationals, strings, ... are rejected, never truncated).
    """
    result = []
    for item in domain:
        if isinstance(item, bool) or not isinstance(item, (int, Integer)):
            raise ValueError(f"Index must be an integer, got {item!r}")
        result.append(int(item))
    return sorted(result)


def finite_set(domain: Iterable[Any]) -> str:
    """Format a finite set with sorted elements, e.g. ``\\{1, 2, 3\\}``.

    An empty set is formatted as ``\\emptyset``.
    """
    items = sorted_indices(domain)
    if not items:
        return r"\emptyset"
    return r"\lbrace " + ", ".join(map(str, items)) + r" \rbrace"


def hex_digit_set(digits: Iterable[str]) -> str:
    """Format a set of hexadecimal digits, ordered by value, e.g. ``\\{0, A\\}``.

    Raises:
        ValueError: If an element is not a single hexadecimal digit.
    """
    items = []
    for digit in digits:
        if not (isinstance(digit, str) and len(digit) == 1 and digit in HEX_DIGITS):
            raise ValueError(f"Not a hexadecimal digit: {digit!r}")
        items.append(digit)
    if not items:
        return r"\emptyset"
    return (
        r"\lbrace " + ", ".join(sorted(set(items), key=HEX_DIGITS.index)) + r" \rbrace"
    )


def domain_symbol(kind: str) -> str:
    """Return the symbol for ``"one"``, ``"zero"``, ``"volatile"`` or ``"universe"``."""
    symbols = {
        "one": DOMAIN_ONE,
        "zero": DOMAIN_ZERO,
        "volatile": DOMAIN_VOLATILE,
        "universe": DOMAIN_UNIVERSE,
    }
    try:
        return symbols[kind]
    except KeyError:
        raise ValueError(f"Unknown domain kind: {kind!r}") from None


def domain_definition(kind: str, domain: Iterable[Any]) -> str:
    """Format ``V_k = {…}`` for the given domain kind."""
    return f"{domain_symbol(kind)} = {finite_set(domain)}"


def domains(one: Iterable[Any], zero: Iterable[Any], volatile: Iterable[Any]) -> str:
    """Format the three domain definitions, one per line, as inline math."""
    return "\n".join(
        inline(domain_definition(kind, domain))
        for kind, domain in (("one", one), ("zero", zero), ("volatile", volatile))
    )


def _function_head(variable_count: int, name: str) -> str:
    if (
        isinstance(variable_count, bool)
        or not isinstance(variable_count, int)
        or variable_count < 1
    ):
        raise ValueError(
            f"variable_count must be a positive integer, got {variable_count!r}"
        )
    variables = ",".join(f"x_{{{i}}}" for i in range(1, variable_count + 1))
    return f"{name}({variables})"


def _indices(domain: Iterable[Any]) -> str:
    return ",".join(map(str, sorted_indices(domain)))


def sigma_form(
    one_domain: Iterable[Any],
    volatile_domain: Iterable[Any],
    variable_count: int,
    name: str = "f",
) -> str:
    """Teacher's decimal form: ``f(x_{1},...,x_{n}) = Σ(ones) 1 (volatile) —``.

    The three components are separated by LaTeX spaces.
    """
    return (
        f"{_function_head(variable_count, name)} = "
        rf"Σ({_indices(one_domain)})\ 1\ ({_indices(volatile_domain)})\ {VOLATILE}"
    )


def pi_form(
    zero_domain: Iterable[Any],
    volatile_domain: Iterable[Any],
    variable_count: int,
    name: str = "f",
) -> str:
    """Teacher's decimal form: ``f(x_{1},...,x_{n}) = Π(zeros) 0 (volatile) —``.

    The three components are separated by LaTeX spaces.
    """
    return (
        f"{_function_head(variable_count, name)} = "
        rf"Π({_indices(zero_domain)})\ 0\ ({_indices(volatile_domain)})\ {VOLATILE}"
    )


def truth_value(value: Any) -> str:
    """Format a truth-table value.

    Accepts ``0``, ``1`` (Python or SymPy integers), ``"X"``, ``"—"`` and
    ``"—"``; all volatile spellings are normalized to ``"—"``.

    Raises:
        ValueError: For any other value.
    """
    if isinstance(value, str) and value in {"X", "—", VOLATILE}:
        return VOLATILE
    if isinstance(value, Symbol) and value.name in {"X", "—", VOLATILE}:
        return VOLATILE
    if not isinstance(value, bool) and isinstance(value, (int, Integer)):
        if value in (0, 1):
            return str(int(value))
    raise ValueError(
        f"Invalid truth-table value {value!r}; expected 0, 1, 'X' or '{VOLATILE}'"
    )


_ROW_KEYS = ("index", "variables", "value")


def _validate_rows(rows: Sequence[Mapping[str, Any]]) -> int:
    """Check row structure and return the common number of variables."""
    count: int | None = None
    for position, row in enumerate(rows):
        missing = [key for key in _ROW_KEYS if key not in row]
        if missing:
            raise ValueError(f"Row {position} is missing keys: {missing}")
        bits = row["variables"]
        if count is None:
            count = len(bits)
        elif len(bits) != count:
            raise ValueError(
                f"Row {position} has {len(bits)} variables, expected {count}"
            )
        if any(bit not in (0, 1) or isinstance(bit, bool) for bit in bits):
            raise ValueError(f"Row {position} has non-binary variables: {bits!r}")
        index = row["index"]
        if isinstance(index, bool) or not isinstance(index, (int, Integer)):
            raise ValueError(f"Row {position} has invalid index: {index!r}")
    if not count:
        raise ValueError("Rows must contain at least one variable")
    return count


def truth_table(
    rows: Sequence[Mapping[str, Any]],
    variable_names: Sequence[str] | None = None,
    function_name: str = "f",
) -> str:
    """Format truth-table rows as a LaTeX ``tabular``.

    Rows use the layout produced by ``src.function.generate_truth_table``:
    ``{"index": int, "variables": tuple[int, ...], "value": 0 | 1 | "—"}``.
    """
    if not rows:
        return r"\begin{tabular}{c}" "\n" r"\end{tabular}"

    count = _validate_rows(rows)
    if variable_names is None:
        variable_names = [f"x_{i}" for i in range(1, count + 1)]
    names = list(variable_names)
    if len(names) != count:
        raise ValueError(f"Got {len(names)} variable names for {count} variables")

    header_cells = ["N", *(f"${cell}$" for cell in [*names, function_name])]
    lines = [
        r"\begin{tabular}{" + "|".join("c" * (count + 2)) + "}",
        r"\hline",
        " & ".join(header_cells) + r" \\",
        r"\hline",
    ]
    for row in rows:
        cells = [str(row["index"]), *map(str, row["variables"])]
        cells.append(truth_value(row["value"]))
        lines.append(" & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}"]
    return "\n".join(lines)


def markdown_table(header: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    """Format a Markdown table: a header row, a divider and one line per row.

    Cells are used as given; inline math is written as ``$...$``. A cell must
    not contain ``|`` or a line break, because either would split the table.
    """
    for row in [header, *rows]:
        if len(row) != len(header):
            raise ValueError(f"Row has {len(row)} cells, expected {len(header)}")
    for cell in [*header, *(cell for row in rows for cell in row)]:
        if "|" in cell or "\n" in cell:
            raise ValueError(f"Table cell must not contain '|' or a newline: {cell!r}")

    def line(cells: Sequence[str]) -> str:
        return "| " + " | ".join(cells) + " |"

    divider = "| " + " | ".join("---" for _ in header) + " |"
    return "\n".join([line(header), divider, *(line(row) for row in rows)])


def truth_table_markdown(
    rows: Sequence[Mapping[str, Any]],
    variable_names: Sequence[str] | None = None,
    function_name: str = "f",
) -> str:
    """Format truth-table rows as a Markdown table, which GitHub draws with borders.

    Same row layout and checks as ``truth_table``. The LaTeX array with rules
    is not used in the documents, because GitHub's math renderer drops the
    rules and breaks the line breaks in front of them.
    """
    if not rows:
        raise ValueError("A truth table needs at least one row")
    count = _validate_rows(rows)
    if variable_names is None:
        variable_names = [f"x_{i}" for i in range(1, count + 1)]
    names = list(variable_names)
    if len(names) != count:
        raise ValueError(f"Got {len(names)} variable names for {count} variables")

    header = ["N", *(f"${name}$" for name in [*names, function_name])]
    body = []
    for row in rows:
        cells = [str(row["index"]), *map(str, row["variables"])]
        body.append([*cells, truth_value(row["value"])])
    return markdown_table(header, body)
