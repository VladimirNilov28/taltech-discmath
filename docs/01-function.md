# Individual Partially Defined Boolean Function

## 1.1 Objective

The objective of this assignment is to construct an individual partially defined Boolean function of four variables using the procedure specified in the homework instructions.

The function is divided into three domains:

- **One-domain** ($V_1$): input indices for which the function has value $1$.
- **Zero-domain** ($V_0$): input indices for which the function has value $0$.
- **Volatile-domain** ($V_-$): input indices for which the function is not initially defined and may be assigned either $0$ or $1$.

The complete domain of a Boolean function with four variables contains sixteen possible input combinations:

$$
V = \{0,1,\ldots,15\}
$$

The resulting domains must form a complete and mutually disjoint partition of this set.

## 1.2 Extracting the Student Code

The calculation begins with the student's matriculation number. All non-numeric characters are removed, the last five digits are selected, and the resulting decimal number is converted into hexadecimal representation:

- Student code: `266257TAF`
- Extracted digits: $266257$
- Last five digits (decimal): $66257$
- Hexadecimal value: `102D1`

This hexadecimal value is the starting point for the multiplication procedure described in the assignment.

## 1.3 Constructing the One-domain

The initial hexadecimal number is repeatedly multiplied by $7$ until the first seven-digit hexadecimal number is obtained.

Let $H_7$ denote the set of unique hexadecimal digits appearing in this number. Converting each digit of $H_7$ to its decimal value gives the One-domain $V_1$:

- First seven-digit hexadecimal number: `15AC607`

$$
\begin{aligned}
H_7 &= \{0, 1, 5, 6, 7, A, C\} \\
V_1 &= \{0, 1, 5, 6, 7, 10, 12\}
\end{aligned}
$$

The One-domain is represented as a SymPy `FiniteSet`.

## 1.4 Constructing the Volatile-domain

Starting from the first seven-digit hexadecimal number, multiplication by $7$ continues until the first nine-digit hexadecimal number is obtained.

Let $H_9$ denote the set of unique hexadecimal digits appearing in this number. The volatile-domain is constructed from the digits of $H_9$ that were not already included in $H_7$:

$$
H_- = H_9 \setminus H_7
$$

Excluding the digits of $H_7$ keeps the volatile-domain disjoint from the One-domain. Converting the remaining digits to decimal values gives the volatile-domain $V_-$:

- First nine-digit hexadecimal number: `1D09F5361`

$$
\begin{aligned}
H_9 &= \{0, 1, 3, 5, 6, 9, D, F\} \\
H_- &= \{3, 9, D, F\} \\
V_- &= \{3, 9, 13, 15\}
\end{aligned}
$$

## 1.5 Constructing the Zero-domain

The Zero-domain consists of all indices of the complete domain $V$ that have been assigned neither to the One-domain nor to the volatile-domain.

It is therefore calculated as the complement of their union within $V$:

$$
V_0 = V \setminus (V_1 \cup V_-)
$$

Substituting the calculated domains gives:

$$
V_0 = \left\{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15\right\} \setminus \left(\left\{0, 1, 5, 6, 7, 10, 12\right\} \cup \left\{3, 9, 13, 15\right\}\right) = \{2, 4, 8, 11, 14\}
$$

This construction ensures that every possible input index is assigned to exactly one of the three domains.

## 1.6 Verification of the Domains

To verify the calculated domains, I implemented automated tests in Python using `pytest`. They check the mathematical properties of the SymPy sets directly through set operations and equality comparisons, rather than relying on manual inspection.

The following properties are verified:

**1. Pairwise disjointness**

The three domains must not contain common elements:

$$
\begin{aligned}
V_1 \cap V_0 &= \emptyset \\
\left\{0, 1, 5, 6, 7, 10, 12\right\} \cap \left\{2, 4, 8, 11, 14\right\} &= \emptyset
\end{aligned}
$$

$$
\begin{aligned}
V_1 \cap V_- &= \emptyset \\
\left\{0, 1, 5, 6, 7, 10, 12\right\} \cap \left\{3, 9, 13, 15\right\} &= \emptyset
\end{aligned}
$$

$$
\begin{aligned}
V_0 \cap V_- &= \emptyset \\
\left\{2, 4, 8, 11, 14\right\} \cap \left\{3, 9, 13, 15\right\} &= \emptyset
\end{aligned}
$$

**2. Completeness of the domain partition**

The union of all three domains must contain every possible index:

$$
\begin{aligned}
V_1 \cup V_0 \cup V_- &= V \\
\left\{0, 1, 5, 6, 7, 10, 12\right\} \cup \left\{2, 4, 8, 11, 14\right\} \cup \left\{3, 9, 13, 15\right\} &= \left\{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15\right\}
\end{aligned}
$$

**3. Correctness of the Zero-domain**

The Zero-domain must equal the complement of the union of the One-domain and the volatile-domain within the complete domain:

$$
\left\{2, 4, 8, 11, 14\right\} = \left\{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15\right\} \setminus \left(\left\{0, 1, 5, 6, 7, 10, 12\right\} \cup \left\{3, 9, 13, 15\right\}\right)
$$

**4. Truth table consistency**

The generated truth table must contain all sixteen argument vectors in incremental binary order, with values corresponding to their domain membership.

The tests are executed with:

```bash
uv run pytest -v
```

Successful execution confirms that the calculated domains and the truth table satisfy all four properties. Since the tests are automated, the verification can be repeated after any change to the implementation.

## 1.7 Decimal Representations of the Function

A partially defined Boolean function can be represented using its One-domain or Zero-domain.

The representation based on the One-domain uses the summation notation $\Sigma$. The representation based on the Zero-domain uses the product notation $\Pi$.

Both representations also include the volatile-domain, marked with an em dash (—).

$$
f(x_{1},x_{2},x_{3},x_{4}) = Σ(0,1,5,6,7,10,12)\;1\;(3,9,13,15)\;—
$$

$$
f(x_{1},x_{2},x_{3},x_{4}) = Π(2,4,8,11,14)\;0\;(3,9,13,15)\;—
$$

These two expressions represent the same partially defined Boolean function. They describe the same assignment of defined values and the same set of initially undefined input combinations.

## 1.8 Truth Table

The truth table provides an explicit representation of the function for all sixteen possible input combinations.

The argument vectors are arranged in incremental binary order, beginning with $0000$ and ending with $1111$. Each vector corresponds to its decimal index, which determines its membership in one of the three domains. Volatile values are marked with an em dash (—).

$$
\begin{array}{c|c|c|c|c|c}
\hline
N & x_1 & x_2 & x_3 & x_4 & f \\
\hline
0 & 0 & 0 & 0 & 0 & 1 \\
1 & 0 & 0 & 0 & 1 & 1 \\
2 & 0 & 0 & 1 & 0 & 0 \\
3 & 0 & 0 & 1 & 1 & — \\
4 & 0 & 1 & 0 & 0 & 0 \\
5 & 0 & 1 & 0 & 1 & 1 \\
6 & 0 & 1 & 1 & 0 & 1 \\
7 & 0 & 1 & 1 & 1 & 1 \\
8 & 1 & 0 & 0 & 0 & 0 \\
9 & 1 & 0 & 0 & 1 & — \\
10 & 1 & 0 & 1 & 0 & 1 \\
11 & 1 & 0 & 1 & 1 & 0 \\
12 & 1 & 1 & 0 & 0 & 1 \\
13 & 1 & 1 & 0 & 1 & — \\
14 & 1 & 1 & 1 & 0 & 0 \\
15 & 1 & 1 & 1 & 1 & — \\
\hline
\end{array}
$$

The table is generated from the calculated domains by `generate_truth_table()` instead of being typed manually, so it reflects the actual mathematical data. Its row count, ordering and values are checked by the tests described in Section 1.6.

## 1.9 Conclusion

The individual partially defined Boolean function was constructed from the student code according to the prescribed procedure.

It consists of the One-domain $V_1$, the Zero-domain $V_0$ and the volatile-domain $V_-$ determined in Sections 1.3–1.5. These domains are pairwise disjoint and together cover the complete domain $V$, so every input index is assigned exactly one of the values $1$, $0$ or an em dash (—).

The function is described by its decimal representations using $\Sigma$ and $\Pi$ and by a truth table of sixteen rows in incremental binary order. The verification in Section 1.6 confirmed disjointness, completeness, the definition of the Zero-domain and the consistency of the truth table.

These results are the starting point for the subsequent minimization and analysis of the function.
