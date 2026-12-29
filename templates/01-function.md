# 1. Individual Partially Defined Boolean Function

## 1.1 Objective

The objective of this assignment is to construct my individual partially defined Boolean function of four variables. I follow the procedure in the homework instructions [1] and the notation of the lecture material [2].

The function is divided into three domains:

- **One-domain** ($V^{1}$): input indices for which the function has value $1$.
- **Zero-domain** ($V^{0}$): input indices for which the function has value $0$.
- **Volatile-domain** ($V^{-}$): input indices for which the function is not initially defined and may be assigned either $0$ or $1$. In decimal forms and truth tables it is marked with an em dash (—).

The complete domain of a Boolean function with four variables contains sixteen possible input combinations:

$$
V = \lbrace 0,1,\ldots,15 \rbrace
$$

The resulting domains must form a complete and mutually disjoint partition of this set.

## 1.2 Extracting the Student Code

I start from my matriculation number. I remove all non-numeric characters, keep the last five digits, and convert the result to hexadecimal:

<!-- GENERATED: student-code -->

The check of this extraction is recorded below.

<!-- GENERATED: proof-code-extraction -->

This hexadecimal value is the starting point of the multiplication procedure.

## 1.3 Constructing the One-domain

I multiply the starting value by $7$ until the first seven-digit hexadecimal number is obtained. Let $H_7$ denote the set of unique hexadecimal digits of this number. Converting each digit of $H_7$ to its decimal value gives the One-domain $V^{1}$:

<!-- GENERATED: one-domain-calculation -->

The multiplication chain continues until the first nine-digit number, which is needed in Section 1.4:

<!-- GENERATED: proof-hex-chain -->

## 1.4 Constructing the Volatile-domain

I continue multiplying by $7$ from the first seven-digit number until the first nine-digit hexadecimal number is obtained. Let $H_9$ denote the set of unique hexadecimal digits of that number. The volatile-domain is built from the digits of $H_9$ that were not already in $H_7$:

$$
H^{-} = H_9 \setminus H_7
$$

Excluding the digits of $H_7$ keeps the volatile-domain disjoint from the One-domain. Converting the remaining digits to decimal values gives $V^{-}$:

<!-- GENERATED: volatile-domain-calculation -->

## 1.5 Constructing the Zero-domain

The Zero-domain consists of all indices of the complete domain $V$ that belong neither to the One-domain nor to the volatile-domain:

$$
V^{0} = V \setminus (V^{1} \cup V^{-})
$$

Substituting the calculated domains gives:

<!-- GENERATED: zero-domain-calculation -->

## 1.6 Verification

I verified the calculations with automated `pytest` tests written in Python. Each test checks one mathematical property with SymPy and writes its proof as LaTeX. The formulas below are therefore the ones the tests have just checked. The document is built[^python] by `build_docs.py`, which runs the whole test suite first and does not write the document if any test fails.

The following properties are verified.

**1. Student code and hexadecimal chain.** The code is reduced to its last five digits. Each multiplication step is a power of $7$ times the start value, and the first seven-digit and nine-digit numbers are the first multiples with that many digits.

**2. Cardinality.** The three domains contain $16$ indices in total.

<!-- GENERATED: proof-cardinality -->

**3. Pairwise disjointness.** The three domains share no elements:

<!-- GENERATED: proof-one-zero-disjoint -->

<!-- GENERATED: proof-one-dont-care-disjoint -->

<!-- GENERATED: proof-dont-care-zero-disjoint -->

**4. Completeness.** The union of the three domains is the complete domain:

<!-- GENERATED: proof-domains-cover-universe -->

**5. Correctness of the Zero-domain.** The Zero-domain equals the complement of the union of the One-domain and the volatile-domain in $V$:

<!-- GENERATED: proof-zero-domain-complement -->

**6. Worked example from the homework.** The homework gives a worked example that starts from $135678$ and lists every intermediate value. The same procedure reproduces all of them:

<!-- GENERATED: proof-worked-example -->

**7. Truth table.** The table contains all sixteen argument vectors in binary order, and its values agree with the domains:

<!-- GENERATED: proof-truth-table -->

## 1.7 Decimal Representations of the Function

A partially defined Boolean function can be written with its One-domain, using the summation notation $\Sigma$, or with its Zero-domain, using the product notation $\Pi$. Both forms also list the volatile-domain, marked with an em dash (—):

<!-- GENERATED: decimal-representations -->

Both expressions describe the same partially defined function: the same defined values and the same undefined inputs.

## 1.8 Truth Table

The truth table gives the value of the function for all sixteen input combinations. The argument vectors are in binary order from $0000$ to $1111$. The value is $1$ on $V^{1}$, $0$ on $V^{0}$, and an em dash on $V^{-}$.

<!-- GENERATED: truth-table -->

The table is generated from the calculated domains, not typed by hand. The tests in Section 1.6 check its row count, its order and its values.

## 1.9 Conclusion

I constructed my individual partially defined Boolean function from my student code by the prescribed procedure. It consists of the One-domain $V^{1}$, the Zero-domain $V^{0}$ and the volatile-domain $V^{-}$. These domains are pairwise disjoint and cover the complete domain $V$, so each input index receives exactly one of the values $1$, $0$ or —.

The function is described by its decimal representations with $\Sigma$ and $\Pi$ and by a truth table of sixteen rows. The tests confirmed the procedure on my code and on the worked example, the disjointness and completeness of the domains, the definition of the Zero-domain and the consistency of the truth table.

These results are the starting point for the minimization and analysis of the function in the next part.

[^python]: The calculations, checks and formulas in this document were produced with Python (SymPy for the sets, pytest for the checks) so that every formula is rendered from the same verified data and not typed by hand.
