# 5. Residual Functions

## 5.1 Objective

This part covers item 9 of the homework. I take the minimal disjunctive normal form MDNK from Section 2 and find three residual functions (subfunctions). A residual function is the function that remains when some variables are fixed to constants:

- at $x_2 = 0$, as a truth table;
- at $x_4 = 1$, as a minimal DNF;
- at $x_1 = 1$, as a truth table.

The homework asks for an eight-row truth table in both table cases, even when the residual function has fewer than three essential variables. A variable is **essential** if changing its value changes the function for some row.

## 5.2 Residual function at $x_2 = 0$

Fixing $x_2 = 0$ leaves three free variables $x_1$, $x_3$ and $x_4$. All three are essential, so the table has eight rows:

Residual function of MDNK at x2 = 0, as a truth table over x1, x3, x4. It has eight rows, as the homework asks.

| $x_1$ | $x_3$ | $x_4$ | $f$ |
| --- | --- | --- | --- |
| 0 | 0 | 0 | 1 |
| 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |
| 1 | 1 | 1 | 0 |

$$
\begin{aligned}
\text{essential variables} &= x_1,\ x_3,\ x_4
\end{aligned}
$$

The residual function is $\bar{x_1}\bar{x_3} \vee x_1x_3\bar{x_4}$.

## 5.3 Residual function at $x_4 = 1$

Fixing $x_4 = 1$ leaves $x_1$, $x_2$ and $x_3$. I go through the four terms of MDNK:

- $x_1x_3\bar{x_2}\bar{x_4}$ vanishes, because it contains $\bar{x_4}$;
- $x_2x_4$ becomes $x_2$;
- $x_1x_2\bar{x_3}$ and $x_2x_3\bar{x_1}$ are absorbed by $x_2$;
- $\bar{x_1}\bar{x_2}\bar{x_3}$ stays.

So the residual is $x_2 \vee \bar{x_1}\bar{x_2}\bar{x_3}$. The literal $\bar{x_2}$ is useless next to $x_2$, because $x \vee \bar{x}y = x \vee y$. This gives $x_2 \vee \bar{x_1}\bar{x_3}$, the minimal DNF of the residual function:

Residual function of MDNK at x4 = 1 in minimal DNF.

$$
\begin{aligned}
f\mid_{x_4=1} &= x_{2} \vee \left(\neg x_{1} \wedge \neg x_{3}\right)
\end{aligned}
$$

I checked that this DNF is minimal: it has the fewest terms and then the fewest literals among all covers of the residual function.

Each residual DNF was checked against all covers by brute force. The number of terms and literals agree.

$$
\begin{aligned}
f\mid_{x_2=0} &= 2\text{ terms, }5\text{ literals (McCluskey) = brute force} \\
f\mid_{x_4=1} &= 2\text{ terms, }3\text{ literals (McCluskey) = brute force} \\
f\mid_{x_1=1} &= 3\text{ terms, }7\text{ literals (McCluskey) = brute force}
\end{aligned}
$$

## 5.4 Residual function at $x_1 = 1$

Fixing $x_1 = 1$ leaves $x_2$, $x_3$ and $x_4$. All three are essential, so again the table has eight rows:

Residual function of MDNK at x1 = 1, as a truth table over x2, x3, x4. It has eight rows.

| $x_2$ | $x_3$ | $x_4$ | $f$ |
| --- | --- | --- | --- |
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 0 |
| 0 | 1 | 0 | 1 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 1 |
| 1 | 0 | 1 | 1 |
| 1 | 1 | 0 | 0 |
| 1 | 1 | 1 | 1 |

## 5.5 Conclusion

I found three residual functions of MDNK. Two of them are given as eight-row truth tables, as the homework requires. The residual at $x_4 = 1$ is given as a minimal DNF, and it is simpler than MDNK because it has only three variables.
