# 2. Minimization

## 2.1 Objective

My student code ends with the digit $7$, which is odd. For the odd case the homework asks for two minimal forms of the partially defined function:

- **MDNK** (minimal disjunctive normal form, MDNF) found with a Karnaugh map;
- **MKNK** (minimal conjunctive normal form, MCNF) found with the McCluskey method.

Each form assigns the volatile-domain $V^{-}$ on its own. Finally I check whether the two forms are logically equal.

## 2.2 Karnaugh map for MDNK

The rows are $x_1x_2$ and the columns are $x_3x_4$, both in Gray order. Each cell shows its value and its index in brackets. A volatile cell is marked with an em dash (—).

<!-- GENERATED: proof-kmap-table -->

A **group** is a rectangle of $1$, $2$, $4$, $8$ or $16$ cells. A group may wrap around the edges of the map. It may contain only ones and volatile cells, never zeros. Each group gives one term: a variable that has the same value in all cells of the group stays in the term, and a variable that changes disappears.

<!-- GENERATED: proof-kmap-groups -->

I choose the smallest set of groups that covers all ones. Smallest means the fewest terms first, and then the fewest literals.

<!-- GENERATED: proof-kmap-mdnk -->

To check the minimality I tested every set of groups that covers the ones:

<!-- GENERATED: proof-minimality-mdnk -->

The minimal form is not unique. Several covers have the same number of terms and literals, and the homework allows any of them:

<!-- GENERATED: proof-kmap-alternatives -->

## 2.3 McCluskey method for MKNK

For the zero side the region is the zero-domain together with the volatile-domain. I merge neighbouring terms that differ in exactly one variable, as in the McCluskey method. The terms that cannot be merged further are the prime implicants of the negation of $f$. Their minimal cover is a DNF of $\neg f$. By De Morgan's law its negation is a CNF of $f$, which is the MKNK.

The merging goes level by level. Level $0$ holds the minterms. Two terms merge when they differ in exactly one variable, and that variable is replaced by a dash in the result:

<!-- GENERATED: proof-mccluskey-levels -->

The terms that never merge are the prime implicants. The prime implicant table shows which zeros each prime implicant covers:

<!-- GENERATED: proof-mccluskey-table -->

Their minimal cover gives MKNK. The cover is checked by brute force, as above:

<!-- GENERATED: proof-mccluskey-mknk -->

## 2.4 Comparison of MDNK and MKNK

<!-- GENERATED: proof-equality -->

MDNK and MKNK are not logically equal as functions. They differ only on the volatile rows listed above. The homework allows this, because each form may assign the volatile-domain differently. On the defined rows, the one-domain and the zero-domain, the two forms agree.

## 2.5 Conclusion

I found the minimal forms of the partially defined function for my student code. The MDNK comes from a Karnaugh map and the MKNK from the McCluskey method, and both were checked by brute force for minimality. The two forms differ only on volatile rows, so they are not equal as functions, and this difference is explained above.
