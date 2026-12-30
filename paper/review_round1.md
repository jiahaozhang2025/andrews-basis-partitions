# Referee report, round 1: `paper.tex` (Andrews' conjecture p3(n) >= B(n))

Reviewer: a new AI instance, not the author's earlier reviewers. Date: 2026-12-09.
Scratch scripts and outputs: `paper/review_round1_scratch/`
(`analytic.py`, `combinatorial.py`, `bfile_cmp.py`, `remark_sharp.py`, `ratio_bound.py`, with `*_out.txt`).
These scripts were written from scratch and do not reuse `check_numbers.py`.

## Bottom line

**I found no mathematical error and no gap.** I re-derived every proof line by line, and I recomputed
every constant independently. Each inequality direction, hypothesis and identity holds. The Lean
statements match the paper's lemmas and constants.

The findings below are inaccuracies and exposition problems. The most important ones:

- Several statements about what is checked overclaim: findings 1, 2 and 5.
- One detail of the formalization is wrong: finding 3.
- The line count is wrong: finding 4.
- Remark 5.4 undersells a fact. The agreement it reports is an exact identity, not a 12-digit
  coincidence: finding 6.
- The citation of Gupta is missing: finding 7.

Limitations of this review:

- I did not build the Lean code or run `#print axioms`.
- I read the Lean files in the local checkout. That checkout is on branch
  `feat/andrews-stage-b-replay2` at `a3348ac505`, not at the cited commit `4a1e770f76`, which I could
  not inspect without git.
- I did not run `check_numbers.py`. I recomputed its numbers independently instead.

## Findings

**1. Section 1.5, l.155–158: the claim that all claims are checked in Lean is too strong.** *Inaccuracy.*

The text says "all of them are also checked by the Lean formalization". That is not quite true:

- The equality half of Theorem 1.1 is not in the exported Lean theorem. The half in question is
  p3(n) = B(n) exactly for n <= 3. `AndrewsConjecture` and `andrews_of_lt_ten_thousand` export only
  `<=`, and `<` for 3 < n.
  - The kernel check `slotOK` does test `b == a` for m < 4, but on the truncated count p3^{<=1000}.
  - The fact that p3^{<=1000}(m) = p3(m) for m <= 1000 is not formalized: only `<=` is
    (`card_restricted_le`).
  - The equality p3(n) = B(n) for n < 4 is checked only by an `example` in
    `CslibFrontierTests/.../Partition/Andrews.lean`.
- Several numerical statements are not formal:
  - the minimum of p3/B at n = 7;
  - the growth e^{0.126 sqrt n};
  - the threshold 9826;
  - Remark 5.4;
  - the maximum of psi;
  - the abstract's bound (2.42 + 1.96 n^{1/4}) e^{1.9684 sqrt n}.

*Fix.* Write instead: "Every theorem, proposition and lemma is proved here and checked by the Lean
formalization. The equality case n <= 3 is checked by a kernel computation in the test file. The
numerical remarks are computations and are marked as such." Alternatively, export the equality case
as a theorem.

**2. Section 1.5 (l.157–158) and Data availability (l.646): `check_numbers.py` does not recompute every constant.** *Inaccuracy.*

I read the script in full. It does not compute these quoted numbers:

- the threshold n = 9826 and the margin 0.076 (Section 9);
- the rate 0.126;
- the primality of 2147483629.

I recomputed all of them independently and they are correct:

| Quantity | My value |
|---|---|
| first n where the bounds imply p3 > B | 9826 (gap −4.2e-4 at 9825, +2.0e-5 at 9826, positive on every sampled n up to 3·10^4) |
| bound margin at n = 10^4 | 0.07620 |
| 2π/3 − log d | 0.12618 |
| 2147483629 | prime |

*Fix.* Add these to the script, or weaken the sentence.

**3. Section 5, l.505: the Taylor polynomial has degree 12, not 13.** *Inaccuracy.*

`log_div_le` uses `Real.sum_le_exp_of_nonneg _ 13`. In Mathlib this lemma states
`∑ i ∈ range n, x^i/i! ≤ exp x`, so n = 13 gives terms of degree 0 to 12. (Degree 10 would already
suffice: the slack is 1.6e-6.)

*Fix.* Write "of degree 12".

**4. Section 8, l.602–604: the line count is about 3,400, not about 3,200.** *Inaccuracy, and should be a TODO.*

In the local checkout the two directories hold 3,393 lines (`wc -l`):

- `Partition/*.lean`: 2,888 lines;
- `Young/SuccessiveRanks.lean` and `Young/Durfee.lean`: 505 lines. Durfee.lean was written for
  stage A; it is listed in `lean-stage-a-pr-draft.md`.

The formalization also uses code outside these directories:

- `Foundations/Data/Nat/Bitwise/SwarOnes.lean` (57 lines, co-authored), through `PackedCount.lean`;
- a test file (70 lines);
- two results-registry entries (91 lines).

The local checkout is a branch head, not commit `4a1e770f76`.

*Fix.* At the cited commit, re-measure the line count, re-run `#print axioms`, and re-check the
declaration names. Then state what is counted. Add a TODO until this is done.

**5. Section 1.5, l.163–164: the description of the repository review does not match the repository's own record.** *Inaccuracy.*

The paper says "the formalization was reviewed by the maintainers of the repository before it was
merged". The repository's entry `CslibFrontierResults/Entries/AndrewsConjecture.lean` says something
narrower:

- it records `review := .externalAgentReviewed`;
- the reviewer was the "outside-fleet agent reviewer-codex-edemaine";
- the note says "That check covered the statement, not the proof".

This matters for the AI-use paragraph.

*Fix.* Say who reviewed what: the PRs were approved by X; the statement was checked against Andrews
(2021) by an agent reviewer; the proof is guaranteed by the kernel. The author should decide the
exact wording, so this should be a TODO.

**6. Remark 5.4, l.528–534: the agreement with Kotesovec's constant is an identity, not a 12-digit coincidence.** *Inaccuracy (understated).*

- The maximiser v\* satisfies h(v\*) = 2v\*, that is, coth(v\*/2) = e^{2v\*}.
- With r = e^{−v\*}, this says r^2(1+r) = 1 − r. That is exactly the r in Kotesovec's closed form
  (OEIS **A376841**).
- I computed φ\* by quadrature. It equals log^2 r − Li2(−r^2) + Li2(r^2) to **30 digits**, and
  exp(2 sqrt φ\*) = 7.15787417861435248802050165, which matches all the digits A376841 lists.
- So "agrees to 12 digits" understates the agreement. Both numbers are the saddle-point constant of
  the generating function.
- The paper also quotes d = 7.1578741… without citing A376841. The digits come from A376841, not from
  A066447.

*Fix.* Write: "φ\* is the constant of Kotesovec's formula: e^{−v\*} is the real root r of
r^2(1+r) = 1 − r, and numerically φ\* = log^2 r − Li2(−r^2) + Li2(r^2) to 30 digits." Cite A376841.
Optionally, prove the dilogarithm identity or say that it is not needed.

**7. Sections 1.1 and 2 (l.57, l.182–189, Prop. 2.2): the citation of Gupta and the attribution of Prop. 2.2 are missing.** *Exposition.*

"Basis partitions were introduced by Gupta" has no reference. The reference (as cited by Alladi
[arXiv:2507.14734, ref. 10]) is H. Gupta, *The rank-vector of a partition*, Fibonacci Quart. 16 (1978)
548–552.

Proposition 2.2 contains two known results:

- "each rank vector has exactly one basis partition" is Gupta's theorem (NSW, Theorem 1, as the Lean
  docstring says);
- the summand for fixed d is NSW Corollary 2, eq. (3).

At present the proposition reads as if it were new.

*Fix.* Add the Gupta reference. Attribute both results, and keep the short proof as "for completeness".

**8. Abstract, l.43: the bound for B(n) in the abstract is not stated in the body.** *Exposition.*

The abstract gives B(n) <= (2.42 + 1.96 n^{1/4}) e^{1.9684 sqrt n}. Section 6 uses a different form,
β + 1.958(5 + y/20).

The abstract's bound is true for all n >= 0, and it alone suffices for n >= 10^4. I checked this:

- take t = 0.984/sqrt n with n >= 1;
- then β <= 2.42, sqrt(50π/41) = 1.95735 <= 1.96, and c = 1.968349… <= 1.9684;
- at y = 100: e^{9.16} = 9509 > 403·22.02 = 8874.

*Fix.* State it as a corollary of Theorem 1.3, or quote the Section 6 form in the abstract.

**9. Section 1.1, l.92–94: the remarks on the ratio p3(n)/B(n) need qualifying.** *Inaccuracy (minor).*

- "smallest at n = 7" must be restricted to n >= 4, because the ratio is 1 for n <= 3.
- The proved bounds do not establish this. They give only p3/B >= e^{0.0762} ≈ 1.079 at n = 10^4,
  and they reach 9/8 only from n = 10096 (my computation). The claim for 10^4 <= n < 10096 therefore
  rests on the Python computation up to 10^5.
- "It then grows" is not monotone: the ratio decreases at n = 9, 11, 13 and 15. For example,
  13/10 > 16/13 and 11/8 > 27/20.
- The values 9/8, the n with difference 1 (exactly 4 to 7) and log(p3/B)(9999) = 12.4699 are correct.

*Fix.* Write: "among n >= 4 (by exact computation for n <= 10^5 and the bounds beyond), the ratio is
smallest at n = 7 … it then grows, with small oscillations for n <= 15".

**10. Several decimals with "…" do not match the truncation convention used elsewhere.** *Exposition (numbers).*

| Line | Paper | True value | Write instead |
|---|---|---|---|
| 120 | 2 sqrt(ψ̄) = 1.96835… | 1.9683495… (l.532 has it right) | 1.96834… |
| 156 | Φ(s0) = 0.03228… | 0.0322764… (eq. 4.2) | 0.03227… |
| 501 | discriminant −1.62…·10^{-5} | −1.61859…·10^{-5} | −1.61…·10^{-5}, or ≈ −1.62·10^{-5} |
| 504 | argmax ψ at v = 0.6096… | 0.6095624… | 0.60956… |

All other quoted decimals check (see the verified list).

**11. Symbols are reused across the paper.** *Exposition.*

- c denotes cosh u − 1 (Section 3), the coefficients c_j (Lemma 3.2), the centre in Lemma 3.5,
  c_r(m) (Lemma 5.1), c_1 (Lemma 5.3) and 242107/123000 (Section 6).
- σ denotes a partition (Definition 2.1), the real parameter of W_n and M_{n,j}, and appears in σ_3.
- δ denotes the rank differences (Section 2) and the error in Lemma 4.4.
- μ denotes a partition and the constant 283/100.
- y denotes e^{−u} and sqrt n; x denotes e^{−t} and the variable of Lemma 3.4.
- M is the cut-off, M_{n,j} and M_2^+; T is the tail and T_r.
- d is the Durfee side, a divisor and Kotesovec's d.

*Fix.* Rename at least: the partition σ to τ, the constant c in Section 6 to κ, and the error δ in
Lemma 4.4 to ε.

**12. Equation numbers collide with theorem numbers.** *Exposition.*

Equations (1.1), (3.1), (4.1) and (4.2) carry the same numbers as Theorem 1.1, Lemma 3.1, Lemma 4.1
and Lemma 4.2.

*Fix.* Put equations on the theorem counter, or number them separately in another style.

**13. Section 2, l.183: give an example for "other readings give different counts".** *Exposition.*

If ranks run up to the number of parts, B(3) would be 3 instead of 2. The Lean test file notes this.

*Fix.* Add the example; the existing TODO on the NSW definition stays.

**14. After Lemma 5.1, l.465: "only finite partial sums … which is also how the formal proof proceeds" is imprecise.** *Exposition.*

The paper's proof uses convergence of the product's power series at q = x. The Lean proof
(`sum_gapCount_mul_pow_le`) instead bounds the finite partial sums Σ_{m<=L} c_r(m) x^m by the product,
by induction on r.

*Fix.* Write: "only the terms r <= n of (1.1) are used; the formal proof bounds the finite partial
sums of each product by induction."

**15. Section 9, l.634: "the margin in log p3(n) − log B(n) is 0.076" is ambiguous.** *Exposition.*

The actual difference at n = 10^4 is 12.47. The number 0.076 is the margin between the two bounds.

*Fix.* Write "the two bounds give log p3(n) − log B(n) >= 0.076".

**16. Section 4, l.403: the Lean proof also uses a lower bound for π.** *Exposition (minor).*

The paper mentions only π < 3.141593 and e > 2.7182818283. `step_numeric` also uses π > 3.141592
(through π^2 > 9.8696, for C).

**17. Section 8, l.612: one Lean name lacks its namespace.** *Exposition (minor).*

Write `Nat.Partition.existsUnique_isBasis`, for consistency with the other names in the list.

**18. Lemma 3.2 proof, l.265–267: one clause is not used.** *Exposition (minor).*

The clause "The function c ↦ (c+3)/(2c^2) is decreasing" plays no role, because the chain that
follows bounds the expression directly. Either drop it, or use it with c >= u^8/8!.

**19. Items that should be TODO but are not marked.** *Exposition.*

- The Section 8 facts (commit, line count, `#print axioms` output, the PR list and the merge date)
  should be re-verified at the cited commit; see finding 4.
- The Gu–Yu reference has no volume or pages ("Ramanujan J. (2025)").
- A376841 should be added to the bibliography; see finding 6.
- The wording of the review history; see finding 5.

## What I verified and found correct

**Section 2.** Proposition 2.2 holds by hand, step by step:

- the decomposition π ↔ (d, λ, μ): the Durfee side is exactly d, |π| = d^2 + |λ| + |μ|, and
  r_k = λ_k − μ_k;
- the admissibility conditions;
- the least μ and its uniqueness;
- a_k − b_k = δ_k, min(a_k, b_k) = 0, and the size d^2 + Σ k|δ_k|;
- the bijection ρ ↔ δ.

A brute-force check of Definition 2.1 for n <= 32 gives the counts of (1.1), with a unique minimiser
for each rank vector. Definition 2.1 matches `IsBasis` and `rankVector`, with ranks for k < durfeeSide.

**Section 3.**

- Lemma 3.1: (2j)! >= 2·12^{j−1}, and the geometric bound.
- The identities in (3.1).
- Lemma 3.2:
  - the v-form;
  - the coefficients c_j and ℓ_k, checked against the series of sinh^4 and of v^4(cosh 2v + 2);
  - the values 3, 2, 2/3, and 16/105 > 4/45;
  - the inequality for k >= 6, which needs 4^{k−2} >= 124 (checked exactly for k < 200);
  - the part for u >= 16, using 16^4 > 8!.
- Lemma 3.3: the coefficient identity 2j(2j−2)/(3(2j+1)!), checked symbolically and against the series.
- Lemma 3.4: the identity holds.
- Lemma 3.5: the proof is correct; I also ran a random numeric test.

**Section 4.**

- Lemma 4.1 and the rearrangement (4.1).
- Lemma 4.2: the finite Lambert identity, the 3 | d terms, all three parts of the tail bound, and
  Σ_{m<=M} 1/m^2 >= π^2/6 − 1/M.
- Lemma 4.3, including max x e^{−σx/5} = 5/(eσ).
- Lemma 4.4.
- Proposition 4.5:
  - M <= n;
  - the bound on T;
  - each of the four bullets: the residuals of my symbolic check are exactly 0, and
    (5/4)U = 20, (5/2)U = 40;
  - the monotonicity of Φ.
- The values of Φ at s0:

  | Group | Value |
  |---|---|
  | first two terms | 0.0048643081 |
  | third term | 8.9597e-6 |
  | fourth and fifth terms | 0.0242400697 |
  | last term | 0.0031630878 |
  | Φ(s0) | 0.0322764253 |
  | C − a^2/4 | 0.0357227112 |
  | margin | 0.0034463 |

- Lean's group bounds (0.0048644, 1e-5, 0.024241, 0.0031632) hold, and their sum is 0.0322786.
- The induction in Theorem 1.2.
- A direct numerical check of the step: at n = 10^4, 2·10^4 and 4·10^4, X/n = 1.0169, 1.0221 and
  1.0257, and the actual sums obey Lemmas 4.2 and 4.3.
- 403 < e^6 = 403.43.
- C2 margin: 0.042056 at m = 1896.

**Section 5.**

- Lemma 5.1.
- F' and continuity at 0.
- Lemma 5.2: the mean value theorem argument, the use of the open interval, the telescoping, and ψ.
- Lemma 5.3:
  - the tangent line at v0 = 381/625;
  - log(1250/381) = 1.18809946 <= 1.1881;
  - the polynomial identity P = (2−v)(v−c1)^2/36 + Q, with residual exactly 0;
  - c1 = 6062/10000, as in Lean;
  - disc Q = −4370208201493/2.7·10^17;
  - a grid check gives slack >= 5.38e-5 on (0, 2].
- max ψ = 0.96854590 at v = 0.60956, and ψ̄ − max = 5.41e-5.
- Theorem 1.3:
  - R and Rt ∈ [1, 2];
  - the Gaussian part, with b = 5t/6 and c >= 0;
  - the ratio e^{−2} coth(1/2) = 0.2928592 <= 0.293;
  - β = 1707/707;
  - B(n) <= bound at every sampled n <= 10^4.

**Section 6.**

- c = 242107/123000 and γ = 11273/123000.
- e^{100γ} = 9557.11.
- sqrt(50π/41) = 1.9573478, and 6·125/(5·123) = 50/41.
- sqrt y <= 5 + y/20.
- The linear functions take the values 8863.75 and 9400 at y = 100, with slopes 39.454 and 861.51.
- The final chain of inequalities.

**Section 7, computations.** I computed p3 by direct DP and B by the δ-product, both with exact
integers:

- (C1) and (C2) hold, also with p3^{<=1000};
- p3^{<=1000} = p3 for m <= 1000;
- p3 agrees with b000726 for n <= 5000, B with b066447 for n <= 10^4, and A350636 = p3 − B for
  n <= 5000;
- Andrews' series: q^4 + q^5 + q^6 + q^7 + 3q^8 + 3q^9 + 6q^10, and the coefficient 1247 at q^35 that
  Andrews also quotes;
- the kernel constants: 103^2 = 10609, 1024^2 = 2^20, 51200·256 = 13107200, and r <= 13107200
  for m < 10^4.

**Andrews (2021), checked against the text extract.**

- L1 = p4, L2 = B and L3 = p2 are his Theorems 1.3–1.5.
- His Theorem 1.4 was proved in [And15] in terms of overpartitions.
- L1 >= L2 >= L3 holds "by their very definition", and the sets are nested.
- He asks "is there an inequality relating B(n) and p3(n)?" and gives the series on p. 79.
- The conjecture is on p. 80, §6.
- He proposes bijective proofs.
- HRJ 44 (2021) 74–80.

**OEIS (fetched 2026-12-09).**

- A066447 has Kotesovec's formula a(n) ~ c d^{sqrt n}/n^{3/4} (Mar 2020, updated Oct 2024), stated
  without proof.
- A350636 says "Andrews conjectures that a(n)>0 for n>3".
- A376841 gives d = 7.15787417861435248802…

**Lean.**

- Statements and constants match: Theorem 1.2 ↔ `exp_le_card_restricted`; Theorem 1.3 ↔
  `card_basisPartitions_le` (0 < t <= 1); Lemmas 3.1–3.5, 4.1–4.4 and 5.1–5.3; Proposition 4.5 ↔
  `step`; `AndrewsConjecture` as described.
- `restricted` is Mathlib's.
- The kernel method is as described: `decide +kernel`, packed slots with an overflow check,
  r = isqrt + 1 checked by squaring, `exp_bound'` with n = 6, eight squarings rounded up with 64 bits.
- There is no `sorry`, `axiom`, `native_decide` or `implemented_by` in the files.
- Lean `v4.37.0-rc2` is in `lean-toolchain`.
- Where the formal route differs, the paper notes it accurately: Prop. 2.2, Lemma 3.2, Lemma 4.1 and
  Lemma 5.3. The exception is the degree in finding 3.
