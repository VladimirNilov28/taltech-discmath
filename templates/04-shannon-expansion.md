# 4. Shannon Expansion

## 4.1 Objective

This part covers items 7 and 8 of the homework. I take the minimal disjunctive normal form MDNK from Section 2 and expand it with the Shannon disjunctive expansion [5]. Item 7 uses the most frequent variable of MDNK. Item 8 uses two variables that I choose freely.

## 4.2 Subfunctions

A **subfunction** (cofactor) is obtained by fixing some variables to constants. For a function $f$ and a variable $x_i$ the two subfunctions are $f\mid_{x_i=0}$ and $f\mid_{x_i=1}$. Each is a function of fewer variables. I simplify each subfunction to a DNF.

## 4.3 Disjunctive Shannon expansion

For one variable the expansion is

$$
f = \bar{x}_i \cdot f\mid_{x_i=0} \vee x_i \cdot f\mid_{x_i=1}
$$

Exactly one of the two terms is active for every assignment of $x_i$. For $x_i=0$ the formula equals $f\mid_{x_i=0}$, and for $x_i=1$ it equals $f\mid_{x_i=1}$. So the formula is the same function as $f$.

For $k$ variables the expansion has $2^k$ terms, one for each assignment of the chosen variables. Each term is the literals of the assignment joined by AND with the subfunction at that assignment.

## 4.4 Item 7: the most frequent variable

I count how many terms of MDNK contain each variable. A variable and its negation count as one variable:

<!-- GENERATED: proof-shannon-counts -->

The variable $x_2$ occurs in all five terms, more often than any other variable. So item 7 expands over $x_2$. The expansion has two terms, one for $x_2=0$ and one for $x_2=1$. I show the two subfunctions and the expansion:

<!-- GENERATED: proof-shannon-one-variable -->

The rule of item 7 for ties is: if two, three or four variables occur equally often and most often, I expand over all of them together. In this function $x_2$ is unique, so the expansion uses one variable.

<!-- GENERATED: proof-shannon-item7 -->

## 4.5 Item 8: two free variables

Item 8 expands over two variables that I choose freely. Item 7 used one variable, so item 8 uses two. I choose $x_1$ and $x_3$: each of them occurs in four terms, the second most often after $x_2$. The expansion has four terms, one for each assignment of $x_1$ and $x_3$:

<!-- GENERATED: proof-shannon-two-variables -->

## 4.6 Check

Both expansions are the same function as MDNK. I checked this on all sixteen rows:

<!-- GENERATED: proof-shannon-check -->

## 4.7 Conclusion

I expanded MDNK over the most frequent variable $x_2$ (item 7) and over the two free variables $x_1$ and $x_3$ (item 8). In both cases the subfunctions are simpler functions of the remaining variables, and both expansions equal MDNK on all rows.
