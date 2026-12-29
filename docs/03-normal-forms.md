# 3. Normal Forms

## 3.1 Objective

This part covers items 4 to 6 of the homework. I start from the two minimal forms of Section 2: MDNK (minimal disjunctive normal form) and MKNK (minimal conjunctive normal form). I convert MKNK into a DNF, I build the complete DNF and the reduced DNF, and I build the complete CNF.

## 3.2 Item 4: from MKNK to DNF

MKNK is a conjunction of clauses, where each clause is a disjunction of literals. The distributive law turns a product of clauses into a sum of terms. Choosing one literal from every clause gives one term:

$$
(a \vee b)(c \vee d) = ac \vee ad \vee bc \vee bd
$$

After the expansion I simplify the result with three laws: a term that contains $x$ and $\bar{x}$ is $0$, so it is removed; $x \vee x = x$, so repeated terms are removed; and $x \vee xy = x$ (absorption), so a term that contains a shorter term is removed. I record every step:

Number of terms after each step of the expansion and simplification of MKNK.

$$
\begin{aligned}
\text{expanded} &= 216 \\
\text{contradictions removed} &= 28 \\
\text{duplicates removed} &= 11 \\
\text{absorbed} &= 6 \\
\text{result} &= \left(x_{2} \wedge x_{3} \wedge \neg x_{1}\right) \vee \left(x_{2} \wedge x_{4} \wedge \neg x_{1}\right) \vee \left(x_{4} \wedge \neg x_{1} \wedge \neg x_{3}\right) \vee \left(\neg x_{1} \wedge \neg x_{2} \wedge \neg x_{3}\right) \vee \left(x_{1} \wedge x_{2} \wedge \neg x_{3} \wedge \neg x_{4}\right) \vee \left(x_{1} \wedge x_{3} \wedge \neg x_{2} \wedge \neg x_{4}\right)
\end{aligned}
$$

The result is the same function as MKNK on all sixteen rows. Its terms are not the same as the terms of MDNK. The two functions differ only on the rows listed below, and both rows are volatile. The homework asks for a transformation only when the two functions are equal, so here I only explain the difference:

The DNF obtained from MKNK is the same function as MKNK. Its terms are not the same as the terms of MDNK, and the two functions differ only on the volatile rows listed below.

$$
\begin{aligned}
\text{DNF from MKNK} &= \left(x_{2} \wedge x_{3} \wedge \neg x_{1}\right) \vee \left(x_{2} \wedge x_{4} \wedge \neg x_{1}\right) \vee \left(x_{4} \wedge \neg x_{1} \wedge \neg x_{3}\right) \vee \left(\neg x_{1} \wedge \neg x_{2} \wedge \neg x_{3}\right) \vee \left(x_{1} \wedge x_{2} \wedge \neg x_{3} \wedge \neg x_{4}\right) \vee \left(x_{1} \wedge x_{3} \wedge \neg x_{2} \wedge \neg x_{4}\right) \\
\text{terms} &= 6 \\
\text{MDNK terms} &= 5 \\
D &= \{13, 15\}
\end{aligned}
$$

The two forms may differ because each one assigns the volatile-domain $V^{-}$ on its own.

## 3.3 Item 5: complete DNF and reduced DNF

The **complete DNF** is the disjunction of all prime implicants of the fully defined function that MDNK gives. A prime implicant cannot be shortened without covering a zero. The complete DNF can contain terms that are not needed for a minimal cover.

The **reduced DNF** starts from the complete DNF. I delete a term or a literal only if the function stays the same. I search all forms that can be reached this way, and I keep the one with the fewest terms, and then the fewest literals.

Complete DNF: the disjunction of all prime implicants of MDNK's function.

$$
\begin{aligned}
\text{Complete DNF} &= \left(x_{2} \wedge x_{4}\right) \vee \left(x_{1} \wedge x_{2} \wedge \neg x_{3}\right) \vee \left(x_{2} \wedge x_{3} \wedge \neg x_{1}\right) \vee \left(x_{4} \wedge \neg x_{1} \wedge \neg x_{3}\right) \vee \left(\neg x_{1} \wedge \neg x_{2} \wedge \neg x_{3}\right) \vee \left(x_{1} \wedge x_{3} \wedge \neg x_{2} \wedge \neg x_{4}\right) \\
\text{prime implicants} &= 6
\end{aligned}
$$

Reduced DNF: delete terms and literals while the function stays the same.

$$
\begin{aligned}
\text{Reduced DNF} &= \left(x_{2} \wedge x_{4}\right) \vee \left(x_{1} \wedge x_{2} \wedge \neg x_{3}\right) \vee \left(x_{2} \wedge x_{3} \wedge \neg x_{1}\right) \vee \left(\neg x_{1} \wedge \neg x_{2} \wedge \neg x_{3}\right) \vee \left(x_{1} \wedge x_{3} \wedge \neg x_{2} \wedge \neg x_{4}\right) \\
\text{terms} &= 5
\end{aligned}
$$

The reduced DNF has the same terms as MDNK. This is a check, not an assumption: the terms were produced by the search above.

## 3.4 Item 6: complete CNF

The **complete CNF** is the conjunction of all prime implicates of the fully defined function that MKNK gives. It is the dual of the complete DNF of the negation: the zeros of the function become the ones of its negation, and De Morgan's law turns the DNF of the negation into a CNF of the function.

Complete CNF: the conjunction of all prime implicates of MKNK's function.

$$
\begin{aligned}
\text{Complete CNF} &= \left(\neg x_{1} \vee \neg x_{4}\right) \wedge \left(x_{1} \vee x_{2} \vee \neg x_{3}\right) \wedge \left(x_{2} \vee x_{3} \vee \neg x_{1}\right) \wedge \left(x_{2} \vee \neg x_{3} \vee \neg x_{4}\right) \wedge \left(\neg x_{1} \vee \neg x_{2} \vee \neg x_{3}\right) \wedge \left(x_{1} \vee x_{3} \vee x_{4} \vee \neg x_{2}\right) \\
\text{clauses} &= 6
\end{aligned}
$$

## 3.5 Conclusion

I expanded MKNK and simplified the result in three steps; the DNF has six terms. It is the same function as MKNK but not the same expression as MDNK, and the difference lies only on volatile rows. The complete DNF has six prime implicants; the reduced DNF removes one of them and matches MDNK. The complete CNF has six clauses and gives the same function as MKNK.
