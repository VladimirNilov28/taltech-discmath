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

<!-- GENERATED: student-code -->

This hexadecimal value is the starting point for the multiplication procedure described in the assignment.

## 1.3 Constructing the One-domain

The initial hexadecimal number is repeatedly multiplied by $7$ until the first seven-digit hexadecimal number is obtained.

Let $H_7$ denote the set of unique hexadecimal digits appearing in this number. Converting each digit of $H_7$ to its decimal value gives the One-domain $V_1$:

<!-- GENERATED: one-domain-calculation -->

The One-domain is represented as a SymPy `FiniteSet`.

## 1.4 Constructing the Volatile-domain

Starting from the first seven-digit hexadecimal number, multiplication by $7$ continues until the first nine-digit hexadecimal number is obtained.

Let $H_9$ denote the set of unique hexadecimal digits appearing in this number. The volatile-domain is constructed from the digits of $H_9$ that were not already included in $H_7$:

$$
H_- = H_9 \setminus H_7
$$

Excluding the digits of $H_7$ keeps the volatile-domain disjoint from the One-domain. Converting the remaining digits to decimal values gives the volatile-domain $V_-$:

<!-- GENERATED: volatile-domain-calculation -->

## 1.5 Constructing the Zero-domain

The Zero-domain consists of all indices of the complete domain $V$ that have been assigned neither to the One-domain nor to the volatile-domain.

It is therefore calculated as the complement of their union within $V$:

$$
V_0 = V \setminus (V_1 \cup V_-)
$$

Substituting the calculated domains gives:

<!-- GENERATED: zero-domain-calculation -->

This construction ensures that every possible input index is assigned to exactly one of the three domains.

## 1.6 Verification of the Domains

To verify the calculated domains, I implemented automated tests in Python using `pytest`. They check the mathematical properties of the SymPy sets directly through set operations and equality comparisons, rather than relying on manual inspection.

The following properties are verified:

**1. Pairwise disjointness**

The three domains must not contain common elements:

<!-- GENERATED: domain-disjointness -->

**2. Completeness of the domain partition**

The union of all three domains must contain every possible index:

<!-- GENERATED: domain-completeness -->

**3. Correctness of the Zero-domain**

The Zero-domain must equal the complement of the union of the One-domain and the volatile-domain within the complete domain:

<!-- GENERATED: zero-domain-complement -->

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

<!-- GENERATED: decimal-representations -->

These two expressions represent the same partially defined Boolean function. They describe the same assignment of defined values and the same set of initially undefined input combinations.

## 1.8 Truth Table

The truth table provides an explicit representation of the function for all sixteen possible input combinations.

The argument vectors are arranged in incremental binary order, beginning with $0000$ and ending with $1111$. Each vector corresponds to its decimal index, which determines its membership in one of the three domains. Volatile values are marked with an em dash (—).

<!-- GENERATED: truth-table -->

The table is generated from the calculated domains by `generate_truth_table()` instead of being typed manually, so it reflects the actual mathematical data. Its row count, ordering and values are checked by the tests described in Section 1.6.

## 1.9 Conclusion

The individual partially defined Boolean function was constructed from the student code according to the prescribed procedure.

It consists of the One-domain $V_1$, the Zero-domain $V_0$ and the volatile-domain $V_-$ determined in Sections 1.3–1.5. These domains are pairwise disjoint and together cover the complete domain $V$, so every input index is assigned exactly one of the values $1$, $0$ or an em dash (—).

The function is described by its decimal representations using $\Sigma$ and $\Pi$ and by a truth table of sixteen rows in incremental binary order. The verification in Section 1.6 confirmed disjointness, completeness, the definition of the Zero-domain and the consistency of the truth table.

These results are the starting point for the subsequent minimization and analysis of the function.
