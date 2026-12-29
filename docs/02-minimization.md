# 2. Minimization

## 2.1 Objective

My student code ends with the digit $7$, which is odd. For the odd case the homework asks for two minimal forms of the partially defined function:

- **MDNK** (minimal disjunctive normal form, MDNF) found with a Karnaugh map;
- **MKNK** (minimal conjunctive normal form, MCNF) found with the McCluskey method.

Each form assigns the volatile-domain $V^{-}$ on its own. Finally I check whether the two forms are logically equal.

## 2.2 Karnaugh map for MDNK

The rows are $x_1x_2$ and the columns are $x_3x_4$, both in Gray order. Each cell shows its value and its index in brackets. A volatile cell is marked with an em dash (—).

$$
\begin{array}{c|cccc}
x_1x_2 \backslash x_3x_4 & 00 & 01 & 11 & 10 \\
\hline
00 & 1\ (0) & 1\ (1) & \text{—}\ (3) & 0\ (2) \\
01 & 0\ (4) & 1\ (5) & 1\ (7) & 1\ (6) \\
11 & 1\ (12) & \text{—}\ (13) & \text{—}\ (15) & 0\ (14) \\
10 & 0\ (8) & \text{—}\ (9) & 0\ (11) & 1\ (10) \\
\end{array}
$$

A **group** is a rectangle of $1$, $2$, $4$, $8$ or $16$ cells. A group may wrap around the edges of the map. It may contain only ones and volatile cells, never zeros. Each group gives one term: a variable that has the same value in all cells of the group stays in the term, and a variable that changes disappears.

The map has 7 prime groups. Each group is a term; its cells are listed.

$$
\begin{aligned}
P_{1} &= x_{1} \wedge x_{2} \wedge \neg x_{3} \quad \text{cells} \lbrace 12, 13 \rbrace \\
P_{2} &= x_{1} \wedge x_{3} \wedge \neg x_{2} \wedge \neg x_{4} \quad \text{cells} \lbrace 10 \rbrace \\
P_{3} &= x_{2} \wedge x_{3} \wedge \neg x_{1} \quad \text{cells} \lbrace 6, 7 \rbrace \\
P_{4} &= x_{2} \wedge x_{4} \quad \text{cells} \lbrace 5, 7, 13, 15 \rbrace \\
P_{5} &= x_{4} \wedge \neg x_{1} \quad \text{cells} \lbrace 1, 3, 5, 7 \rbrace \\
P_{6} &= x_{4} \wedge \neg x_{3} \quad \text{cells} \lbrace 1, 5, 9, 13 \rbrace \\
P_{7} &= \neg x_{1} \wedge \neg x_{2} \wedge \neg x_{3} \quad \text{cells} \lbrace 0, 1 \rbrace
\end{aligned}
$$

I choose the smallest set of groups that covers all ones. Smallest means the fewest terms first, and then the fewest literals.

$$
\begin{aligned}
\text{MDNK} &= \left(x_{2} \wedge x_{4}\right) \vee \left(x_{1} \wedge x_{2} \wedge \neg x_{3}\right) \vee \left(x_{2} \wedge x_{3} \wedge \neg x_{1}\right) \vee \left(\neg x_{1} \wedge \neg x_{2} \wedge \neg x_{3}\right) \vee \left(x_{1} \wedge x_{3} \wedge \neg x_{2} \wedge \neg x_{4}\right) \\
\text{terms} &= 5 \\
\text{literals} &= 15
\end{aligned}
$$

To check the minimality I tested every set of groups that covers the ones:

I checked all 127 subsets of the prime groups that cover the ones. No cover has fewer terms, and none with the same number of terms has fewer literals.

$$
\begin{aligned}
\min |\text{terms}| &= 5 \\
\min |\text{literals}| &= 15
\end{aligned}
$$

The minimal form is not unique. Several covers have the same number of terms and literals, and the homework allows any of them:

There are 3 minimal forms with 5 terms and 15 literals. The homework allows any of them. I chose the one in Section 2.2, which is M_1 below.

$$
\begin{aligned}
M_{1} &= \left(x_{2} \wedge x_{4}\right) \vee \left(x_{1} \wedge x_{2} \wedge \neg x_{3}\right) \vee \left(x_{2} \wedge x_{3} \wedge \neg x_{1}\right) \vee \left(\neg x_{1} \wedge \neg x_{2} \wedge \neg x_{3}\right) \vee \left(x_{1} \wedge x_{3} \wedge \neg x_{2} \wedge \neg x_{4}\right) \\
M_{2} &= \left(x_{4} \wedge \neg x_{1}\right) \vee \left(x_{1} \wedge x_{2} \wedge \neg x_{3}\right) \vee \left(x_{2} \wedge x_{3} \wedge \neg x_{1}\right) \vee \left(\neg x_{1} \wedge \neg x_{2} \wedge \neg x_{3}\right) \vee \left(x_{1} \wedge x_{3} \wedge \neg x_{2} \wedge \neg x_{4}\right) \\
M_{3} &= \left(x_{4} \wedge \neg x_{3}\right) \vee \left(x_{1} \wedge x_{2} \wedge \neg x_{3}\right) \vee \left(x_{2} \wedge x_{3} \wedge \neg x_{1}\right) \vee \left(\neg x_{1} \wedge \neg x_{2} \wedge \neg x_{3}\right) \vee \left(x_{1} \wedge x_{3} \wedge \neg x_{2} \wedge \neg x_{4}\right)
\end{aligned}
$$

## 2.3 McCluskey method for MKNK

For the zero side the region is the zero-domain together with the volatile-domain. I merge neighbouring terms that differ in exactly one variable, as in the McCluskey method. The terms that cannot be merged further are the prime implicants of the negation of $f$. Their minimal cover is a DNF of $\neg f$. By De Morgan's law its negation is a CNF of $f$, which is the MKNK.

The merging goes level by level. Level $0$ holds the minterms. Two terms merge when they differ in exactly one variable, and that variable is replaced by a dash in the result:

McCluskey merging of the zero side. Level 0 holds the minterms of V^{0} and V^{-}. Two terms merge when they differ in one variable.

$$
\begin{aligned}
L_{0} &= 9 \text{ terms} \\
L_{1} &= 8 \text{ terms} \\
L_{2} &= 1 \text{ terms}
\end{aligned}
$$

The terms that never merge are the prime implicants. The prime implicant table shows which zeros each prime implicant covers:

Prime implicant table of the zero side: a cross marks each zero that a prime implicant covers. Every zero is covered.

$$
\begin{array}{c|ccccc}
\text{prime} & 2 & 4 & 8 & 11 & 14 \\
\hline
P_{1} &  &  &  &  & \times \\
P_{2} &  &  &  & \times &  \\
P_{3} &  &  & \times &  &  \\
P_{4} &  & \times &  &  &  \\
P_{5} &  &  &  & \times &  \\
P_{6} & \times &  &  &  &  \\
\end{array}
$$

$$
\begin{aligned}
P_{1} &= x_{1} \wedge x_{2} \wedge x_{3} \\
P_{2} &= x_{1} \wedge x_{4} \\
P_{3} &= x_{1} \wedge \neg x_{2} \wedge \neg x_{3} \\
P_{4} &= x_{2} \wedge \neg x_{1} \wedge \neg x_{3} \wedge \neg x_{4} \\
P_{5} &= x_{3} \wedge x_{4} \wedge \neg x_{2} \\
P_{6} &= x_{3} \wedge \neg x_{1} \wedge \neg x_{2}
\end{aligned}
$$

Their minimal cover gives MKNK. The cover is checked by brute force, as above:

McCluskey merging on the zero side gives 6 prime implicants of the negation. Their minimal cover gives MKNK by De Morgan.

$$
\begin{aligned}
V^{0} \cup V^{-} &= \lbrace 2, 3, 4, 8, 9, 11, 13, 14, 15 \rbrace \\
\text{MKNK} &= \left(\neg x_{1} \vee \neg x_{4}\right) \wedge \left(x_{1} \vee x_{2} \vee \neg x_{3}\right) \wedge \left(x_{2} \vee x_{3} \vee \neg x_{1}\right) \wedge \left(\neg x_{1} \vee \neg x_{2} \vee \neg x_{3}\right) \wedge \left(x_{1} \vee x_{3} \vee x_{4} \vee \neg x_{2}\right)
\end{aligned}
$$

I checked all 63 subsets of the prime implicants. Minimum: 5 terms, 15 literals.

## 2.4 Comparison of MDNK and MKNK

MDNK and MKNK are not logically equal as functions. They differ only on volatile rows, which the homework allows.

$$
\begin{aligned}
D &= \lbrace 13, 15 \rbrace \\
V^{-} &= \lbrace 3, 9, 13, 15 \rbrace \\
D \subseteq V^{-} &= \text{true}
\end{aligned}
$$

MDNK and MKNK are not logically equal as functions. They differ only on the volatile rows listed above. The homework allows this, because each form may assign the volatile-domain differently. On the defined rows, the one-domain and the zero-domain, the two forms agree.

## 2.5 Conclusion

I found the minimal forms of the partially defined function for my student code. The MDNK comes from a Karnaugh map and the MKNK from the McCluskey method, and both were checked by brute force for minimality. The two forms differ only on volatile rows, so they are not equal as functions, and this difference is explained above.
