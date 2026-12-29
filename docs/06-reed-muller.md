# 6. Reed-Muller Polynomial

## 6.1 Objective

This part covers item 10 of the homework. I find a Reed-Muller polynomial [6], [7] that is logically equal to MDNK from Section 2. The Reed-Muller polynomial (also called the Zhegalkin polynomial) uses only exclusive OR, written $\oplus$ (modulo 2 sum), and AND. It has only straight, not negated, literals, and it may contain the constant $1$.

## 6.2 Method

A disjunction of terms that never overlap has the same value as their exclusive OR. Two overlapping terms would both be $1$ on some vector, and then $1 \vee 1 = 1$ but $1 \oplus 1 = 0$. So I do the following.

1. Cover the ONE-domain of MDNK by disjoint groups, so that every one-vector is covered exactly once.
2. Each group is a term of the disjoint DNF.
3. Replace every negated literal by $\bar{x} = x \oplus 1$ and expand the products. In XOR arithmetic $x \cdot x = x$ and $y \oplus y = 0$.
4. Add the expanded terms with $\oplus$.

Among the possible covers I choose the one with the fewest negated literals, and then the fewest terms. Fewer negations give fewer expansion steps.

## 6.3 Disjoint cover

The ONE-domain of MDNK has nine vectors. Seven of them are the one-domain $V^{1}$. The other two are the volatile rows $13$ and $15$, which MDNK sets to $1$. The cover uses five terms, and every one-vector is in exactly one of them:

Disjoint cover of the ONE-domain of MDNK. Every one-vector is in exactly one term.

$$
\begin{aligned}
T_{1} &= \neg x_{1} \wedge \neg x_{2} \wedge \neg x_{3} \quad \text{cells} \lbrace 0, 1 \rbrace \\
T_{2} &= x_{2} \wedge x_{4} \quad \text{cells} \lbrace 5, 7, 13, 15 \rbrace \\
T_{3} &= x_{2} \wedge x_{3} \wedge \neg x_{1} \wedge \neg x_{4} \quad \text{cells} \lbrace 6 \rbrace \\
T_{4} &= x_{1} \wedge x_{3} \wedge \neg x_{2} \wedge \neg x_{4} \quad \text{cells} \lbrace 10 \rbrace \\
T_{5} &= x_{1} \wedge x_{2} \wedge \neg x_{3} \wedge \neg x_{4} \quad \text{cells} \lbrace 12 \rbrace
\end{aligned}
$$

## 6.4 Expansion and XOR of the terms

Each term is expanded as described above. The term $T_1$ has three negated literals, so it has eight monomials. The other terms have fewer negated literals, so they have fewer monomials. The constant $1$ appears because MDNK is $1$ at the vector $0000$, and the sum of all terms is the polynomial:

The expanded term polynomials and their XOR sum, which is the polynomial f.

$$
\begin{aligned}
T_{1} &= 1 \oplus x_{1} \oplus x_{2} \oplus x_{3} \oplus x_{1}x_{2} \oplus x_{1}x_{3} \oplus x_{2}x_{3} \oplus x_{1}x_{2}x_{3} \\
T_{2} &= x_{2}x_{4} \\
T_{3} &= x_{2}x_{3} \oplus x_{1}x_{2}x_{3} \oplus x_{2}x_{3}x_{4} \oplus x_{1}x_{2}x_{3}x_{4} \\
T_{4} &= x_{1}x_{3} \oplus x_{1}x_{2}x_{3} \oplus x_{1}x_{3}x_{4} \oplus x_{1}x_{2}x_{3}x_{4} \\
T_{5} &= x_{1}x_{2} \oplus x_{1}x_{2}x_{3} \oplus x_{1}x_{2}x_{4} \oplus x_{1}x_{2}x_{3}x_{4} \\
f &= 1 \oplus x_{1} \oplus x_{2} \oplus x_{3} \oplus x_{2}x_{4} \oplus x_{1}x_{2}x_{4} \oplus x_{1}x_{3}x_{4} \oplus x_{2}x_{3}x_{4} \oplus x_{1}x_{2}x_{3}x_{4}
\end{aligned}
$$

## 6.5 Check

I checked the polynomial on all sixteen rows, against MDNK. I also checked it in two independent ways. A Reed-Muller polynomial is unique for a Boolean function, so the brute-force search over all $2^{16}$ polynomials must find exactly one solution. The Moebius transform gives the same monomials:

Checks of the polynomial: agreeing rows, number of monomials, and solutions among all 2^16 polynomials.

$$
\begin{aligned}
\text{rows agreeing} &= 16 / 16 \\
\text{monomials} &= 9 \\
\text{solutions among } 2^{16} &= 1
\end{aligned}
$$

## 6.6 Conclusion

The Reed-Muller polynomial of MDNK is given in Section 6.4. It has nine monomials. It agrees with MDNK on all sixteen rows, including the two volatile rows where MDNK is $1$.
