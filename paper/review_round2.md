# Referee report, round 2: "A proof of Andrews' conjecture on basis partitions and partitions with no part divisible by 3"

- **Reviewer:** a new AI instance (Claude), independent of earlier reviews. The round-1 report was not read until this
  report was drafted; the comparison with it is in the last section.
- **Date:** 2026-12-29.
- **Version reviewed:** `paper/paper.tex` as of 2026-12-29 (13 pages), with the Lean files of cslib-frontier at commit
  `4a1e770f76`.
- **Scratch scripts:** `paper/review_round2_scratch/`, written from scratch for this review. They do not use
  `check_numbers.py` or `scripts/exact_check.py`.
  - `r2_exact.py` computes p3(n) and B(n) exactly for n ≤ 10^5 by other algorithms. p3 comes from Euler's pentagonal
    recurrence for p(n) times (q^3;q^3)∞. B comes from the Nolan–Savage–Wilf recurrence in the Durfee side d, not from
    the product formula. The script also checks the definition of basis partitions by brute force. Output:
    `r2_exact_100000.txt`.
  - `r2_constants.py` recomputes every analytic constant at 50 digits (mpmath) and checks the exact identities
    (sympy, fractions). Output: `r2_constants_out.txt`.
  - `r2_sanity.py` tests the inequalities themselves against exact values: the induction step at n = 10^4,
    2·10^4 and 10^5, Theorems 1.3 and 1.4, Corollary 1.5, Lemma 3.6 and Lemma 5.2. Output: `r2_sanity_out.txt`.
  - `r2_lemmas_grid.py` runs grid checks of Lemmas 3.2–3.5 and checks Landen's identity (finding 5). Output:
    `r2_lemmas_grid_out.txt`.

Line numbers below refer to `paper.tex`. Section numbers follow the PDF: §6 is the proof of Theorem 1.2, §7 the
computations, §8 the formalization and §9 the remarks.

## Bottom line

**I found no mathematical error and no gap in the proof.** I re-derived every proof line by line and recomputed every
quoted number independently, and all of them agree with the paper. The formalization at `4a1e770f76` matches what
§1.3, §1.5 and §8 say about it, with one small wording exception (finding 4).

The findings worth acting on before posting concern the status claims, not the mathematics:

- **The companion repository [16] does not exist yet, and its DOI is a placeholder** (finding 1). Section 1.5, the
  AI-use paragraph and the data-availability statement all point to it.
- **The AI-use paragraph** (finding 2). [sentence on the author's own checking removed by the author] It should also describe the AI reviews precisely.
- **The abstract derives the result from Corollary 1.5, but the paper never makes that comparison** (finding 3). §6
  uses Theorem 1.4 directly, and the corollary is not formalized. The deduction is true, with margin 0.069 at
  n = 10^4.
- **Remark 5.4 says the two closed forms were not compared.** They are identical, by Landen's identity, which has a
  two-line proof (finding 5).

## Findings

Findings are listed most serious first. None of them affects the correctness of the theorem.

### 1. The companion repository [16] does not exist yet (Inaccuracy, must be fixed before posting)

**Location:** l. 179 ("The companion script check_numbers.py [16]"), l. 184 ("their reports are in [16]"), Data
availability (ll. 687–690) and `\bibitem{code}` (ll. 739–742).

**Problem:** On 2026-12-29, `gh repo view jiahaozhang2025/andrews-basis-partitions` returns "Could not resolve to a
Repository". The Zenodo DOI reads "doi:[to be added]". As posted today, the paper would cite programs, data and review
records that a reader cannot reach. Section 1.5 rests part of its case on them: "recomputes every number", "their
reports are in [16]".

**Fix:**
1. Create the public repository with the allowlisted files: the paper, `check_numbers.py`, `scripts/`, `data/` and
   both review reports with their scratch folders.
2. Tag version 1.0 and archive it on Zenodo.
3. Replace `doi:[to be added]` with the DOI, and delete the TODO comment on l. 742.
4. Post the paper only after these steps.

**Side note, outside the paper:** the repository's `README.md` says "Section 6 of the paper describes the
formalization". The formalization is §8; §6 is the proof of Theorem 1.2.

### 2. The AI-use paragraph overstates the AI reviews (Overclaim)

**Location:** ll. 182–190.

**Problem:** There are three issues.

- **"The proofs were checked by separate reviews … their reports are in [16]."** The reviews were referee-style
  readings by AI instances. The reports that will be in [16] are those of round 1 and round 2 only. Earlier AI checks
  of the pre-paper proof notes (3 December) have no written report and are not among the files planned for [16].
  "Checked" also suggests more than "reviewed".
- [sentence on the author's own checking removed by the author]
- **The sentence on correctness is honest and should stay.** It reads "Correctness rests on the Lean kernel's check
  … together with the agreement of the formal statement with Andrews' conjecture".

**Fix:** Replace ll. 183–190, from "The proofs were checked" through "is responsible for the content of the paper.",
with the text below. Adjust the number of reviews to the facts at posting time.

> Drafts of this paper were read in two referee-style reviews, each by a new instance of the same AI system that
> recomputed the constants with its own programs; their reports are in [16]. The formalization was reviewed before
> it was merged into the repository [15], through three pull requests, by AI agents run by the repository's
> reviewers; one of them compared the formal statement with [4], a check that covered the statement and not the
> proof. None of these reviews is a verification by a human. [sentence on the author's own checking removed by the author] Correctness rests on the Lean kernel's
> check of the
> formal proof, together with the agreement of the formal statement with Andrews' conjecture, which Section 8 spells
> out. The author directed the project and is responsible for the content of the paper.

[sentence on the author's own checking removed by the author] In the first sentence, "two" counts round 1 and this report. The reviews of the earlier
proof notes (`andrews/review_scratch/`, 3 December) are not among the files planned for [16], so they are not
counted.

### 3. The abstract's form of the upper bound is never compared with the lower bound (Gap, minor)

**Location:** abstract (ll. 44–49); Corollary 1.5 (ll. 126–134); §6 (ll. 573–604); §1.5 (l. 175).

**Problem:** The abstract says that for n ≥ 10^4 the result "follows from two explicit bounds, p3(n) ≥ e^{2.06√n}/403
and B(n) ≤ (2.42 + 1.96 n^{1/4}) e^{1.9684√n}". It then says "the whole proof … has been formalized". The second
bound is Corollary 1.5, which is not formalized (as §1.5 says). The paper never shows that it suffices: §6 compares
Theorem 1.3 with Theorem 1.4 directly, using √(6π/(5t)) ≤ 1.958(5 + Y/20).

The deduction is true. It needs e^{0.0916 Y} > 403(2.42 + 1.96 √Y) for Y = √n ≥ 100:

- At Y = 100: e^{9.16} = 9509.06… > 8874.06 = 403 · 22.02.
- The log-derivative of the left side, 0.0916, exceeds that of the right side, which is at most
  0.98/(√Y(2.42 + 1.96√Y)) ≤ 0.0045.
- My recomputation gives a gap of 0.0691 in log p3 − log B at n = 10^4, increasing in n (`r2_constants_out.txt`).

Still, a reader of the abstract is told that the conjecture follows from a bound whose comparison appears nowhere in
the paper or the formalization.

**Fix, either of these:**

- **(a)** Add after "Hence p3(n) > B(n) for every n ≥ 10^4." (l. 604):

  > The weaker bound of Corollary 1.5, quoted in the abstract, also suffices: with Y = √n ≥ 100 it needs
  > e^{(a−1.9684)Y} > 403(2.42 + 1.96√Y). At Y = 100 the two sides are 9509.0… and 8874.0…, and for Y ≥ 100 the
  > logarithmic derivative of the left side, 0.0916, exceeds that of the right side, which is at most
  > 0.98/(√Y(2.42 + 1.96√Y)) < 0.005.

- **(b)** Change the abstract to "… from two explicit bounds, p3(n) ≥ e^{2.06√n}/403 and an upper bound for B(n) from
  its generating function, which gives B(n) ≤ (2.42 + 1.96 n^{1/4}) e^{1.9684√n}."

### 4. The descriptions of the independent check and of the (C1) declaration are slightly off (Inaccuracy, minor)

**Location:** l. 613, ll. 629–634 (§7, "Independently"), and l. 655 (§8).

**Problem, §7:** The text says "A Python program [16] … It also confirms (C1) and (C2), with the margin …, and that
both still hold with p3^{≤1000}." The program it describes, `scripts/exact_check.py`, does none of the following:

- it does not check (C2);
- it does not compute the margin 0.042 at m = 1896;
- it does not consider p3^{≤1000}.

These checks are in `paper/check_numbers.py`, which imports `exact_check.py`. Line 613 likewise says "an independent
program". (The facts themselves are right: my own scripts confirm (C1) and (C2) for p3 and for p3^{≤1000}, with the
smallest margin 0.0420560773 at m = 1896.)

**Fix, §7:**

- Line 613: write "… by the Lean kernel and by independent Python programs."
- Ll. 629–634: write "Independently. A Python program (`scripts/exact_check.py` in [16]) … for all 4 ≤ n ≤ 10^5. The
  script `check_numbers.py` [16] uses its output to confirm (C1) and (C2), with the margin stated after the proof of
  Theorem 1.3, and that both still hold with p3^{≤1000}."

**Problem, §8:** The bullet says "`Nat.Partition.andrews_of_lt_ten_thousand` (the computation (C1))". That theorem
states only B(n) ≤ p3(n) for n < 10^4 and B(n) < p3(n) for 3 < n < 10^4. The equalities for n ≤ 3 in (C1) are not
part of it.

- The kernel computation in `AndrewsFinite.lean` does test `b == a` for m < 4. But it tests the truncated count
  p3^{≤1000}, and the equality p3^{≤1000}(m) = p3(m) for m ≤ 1000 is not formalized (only `≤` is:
  `card_restricted_le`).
- The formal equality is the `example` in the test file, as §1.5 correctly says.

§7's sentence "The kernel verifies (C1) and (C2) with p3^{≤1000} in place of p3, which implies them as stated" is
true mathematically. For the equality part, though, the implication uses that unformalized fact.

**Fix, §8:** write "`Nat.Partition.andrews_of_lt_ten_thousand` (the inequalities of (C1); the equalities for n ≤ 3 are
checked by the kernel in the repository's test file)".

### 5. Remark 5.4: the two closed forms are provably identical (Exposition; resolves an open aside)

**Location:** ll. 567–569.

**Problem:** The text says "we have not checked whether the two closed forms are identical". They are identical.

- Let χ(x) = (Li₂(x) − Li₂(−x))/2. Landen's identity reads
  χ(x) + χ((1−x)/(1+x)) = π²/8 + ½ log x · log((1+x)/(1−x)) for 0 < x ≤ 1.
- Its proof takes two lines. Both sides have derivative log((1+x)/(1−x))/(2x) + log x/(1−x²), and they agree at
  x = 1.
- At x = r one has (1−r)/(1+r) = r², by r²(1+r) = 1−r. The identity becomes
  χ(r) + χ(r²) = π²/8 − log²r.
- This rearranges to π²/4 − log²r + Li₂(−r) − Li₂(r) = log²r + Li₂(r²) − Li₂(−r²).
- The right side is (log d)²/4 in Kotesovec's closed form in A066447. So 2√φ* = log K exactly.

The two forms agree numerically to 50 digits (`r2_constants_out.txt`), and Landen's identity was checked numerically
to 40 digits (`r2_lemmas_grid_out.txt`). The asymptotic formula itself remains unproved, as the paper says.

**Fix:** Replace "Numerically e^{2√φ*} = 7.1578741786143524880…, which agrees with Kotesovec's constant K (A376841 [14])
to all the digits listed there; we have not checked whether the two closed forms are identical." with:

> This is Kotesovec's constant: with χ(x) = (Li₂(x) − Li₂(−x))/2, Landen's identity χ(x) + χ((1−x)/(1+x)) = π²/8 +
> ½ log x log((1+x)/(1−x)) (both sides have the same derivative on (0,1) and agree at x = 1) at x = r, where
> (1−r)/(1+r) = r², gives φ* = log²r + Li₂(r²) − Li₂(−r²), which is (log K)²/4 in the closed form recorded in
> A066447 [12]. Numerically K = e^{2√φ*} = 7.1578741786143524880….

Keep the sentence "Nothing in this remark is used in the proof."

### 6. "Corollary 1.5" and "Section 1.5" share a number (Exposition)

**Location:** theorem counter (ll. 11, 21) versus `\subsection{Status …}` (l. 171). Cross-references on l. 175 and in
the Acknowledgments (l. 679).

**Problem:** The PDF has both "Corollary 1.5" and "Section 1.5". Section 1.5 itself mentions "Corollary 1.5", and the
Acknowledgments say "Section 1.5 describes …". This is easy to misread.

**Fix:** Write the subsection references as "§\ref{sec:status}". Alternatively, unnumber the subsections of the
introduction, or give the introduction's results letters (Theorem A, …).

### 7. Overloaded symbols σ and M in Section 4 (Exposition)

**Location:** ll. 143, 353–356, 386–399, 446.

**Problem:** σ₃(k) is the divisor sum, and σ > 0 is also the argument of W_n(σ), M_{n,j}(σ) and M₂⁺(σ). M is the
integer cutoff of Lemma 4.3 and Proposition 4.7, and also the name of the sums M_{n,j} and of M₂⁺. In the proof of
Proposition 4.7 both appear in the same lines.

**Fix:** Rename the free variable, for example to τ in W_n(τ), M_{n,j}(τ), Lemma 4.4 and M₂⁺(τ). Rename the cutoff,
for example to K₀, or the sums to S_{n,j}.

### 8. Minor exposition and typography

- **Line 64 overstates what NSW proved.** "Nolan, Savage and Wilf [10] proved that (1.1)": they give the summand for
  each Durfee side d (Corollary 2, eq. (3) of the authors' manuscript). §2 already says this precisely. Suggested:
  "Nolan, Savage and Wilf [10] found the generating function of the basis partitions with Durfee side d; summed over
  d, it is".
- **Proof of Proposition 2.2, first paragraph.** "Conversely, every such pair arises exactly once" also needs that the
  partition built from (λ, μ) has Durfee side exactly d. It does: π_d ≥ d, and row d+1 lies within the first d
  columns. One clause would close this for a careful reader.
- **Lemma 3.6.** The hypothesis θ ≥ 0 is not needed. It is harmless, and the Lean statement has it too, so leave it if
  you prefer.
- **Double full stops in the PDF.** "2.4144 . . .." (Theorem 1.4, l. 118) and "861.5 . . .." (l. 598): end these
  sentences without `\ldots` or rephrase.
- **Reference [5] lacks the issue number.** For consistency with [6], add "no. 3" (MathSciNet MR4552665 lists
  Ramanujan J. 60 (2023), no. 3, 847–860).
- **Comments in the source.** Lines 35, 55, 169, 191–193, 681, 685 and 742 contain TODOs and private notes. The source
  will be public in [16], and HAL may keep it too. Remove them before posting.
- **§1.5 overstates what `check_numbers.py` covers.** It says the script "recomputes every number quoted in the
  paper". It recomputes every constant. The line counts, the kernel timings and the OEIS b-file ranges are not
  computed by it. "every constant quoted in the paper", as in Data availability, is accurate.

## What I verified, and how

**Mathematics (by hand, line by line, every inequality direction and hypothesis)**

- **Proposition 2.2.** The (d, λ, μ) decomposition; the admissibility conditions
  μ_k − μ_{k+1} ≥ (ρ_{k+1} − ρ_k)⁺ and μ_d ≥ (−ρ_d)⁺; the least μ; the size formula |π| = d² + 2|μ| + Σρ_k; then
  b_k = (−δ_k)⁺, a_k + b_k = |δ_k|, the size d² + Σk|δ_k|, and Σ_δ q^{k|δ|} = (1+q^k)/(1−q^k).
  - Brute force on the definition agrees with (1.1) for n ≤ 22.
  - With ranks up to the number of parts, the count for n = 3 is 3, as §2 says.
- **Section 3.**
  - (3.1).
  - Lemma 3.2, including (2j)! ≥ 2·12^{j−1}.
  - Lemma 3.3: η_j, ℓ_k, equality for k = 2, 3, 4, 16/105 > 4/45 at k = 5, and 4^{k−2} ≥ 124 for k ≥ 6, exactly up to
    k = 11 (sympy); the u ≥ 16 part.
  - Lemma 3.4: the coefficient identity 2j(2j−2)/(3(2j+1)!), exactly.
  - Lemma 3.5: the identity 1 − x − P² = x³(1−x)(9x² + 15x + 40)/64, exactly.
  - Lemma 3.6: the interval bookkeeping.
  - Grid checks of Lemmas 3.2–3.5 at 40 digits.
- **Section 4.**
  - Lemma 4.1.
  - (4.2).
  - Lemma 4.3: the finite Lambert sum identity, the 3 | d terms ≤ 1/(3u²), the tail ≤ Θ, and
    Σ_{m≤M} m^{−2} ≥ π²/6 − 1/M.
  - Lemma 4.4: the constant 720, L = ⌊U/σ⌋, and max x e^{−σx/5} = 5/(eσ).
  - Lemma 4.5.
  - Every bullet of Proposition 4.7, re-derived to the exact form of the six terms of Φ, including
    n + 1 = (a²/4 + s²)/s², 4n² = a⁴/(4s⁴) and M₂⁺(4s/5) · s⁶.
  - M ≤ n, and the strong induction in Theorem 1.3.
- **Section 5.**
  - Lemma 5.1.
  - Lemma 5.2: the MVT on [(k−1)t, kt], g decreasing, and the telescoping.
  - Lemma 5.3: the tangent line at v₀ = 381/625; log(1250/381) = 1.18809946 ≤ 11881/10000; the identity
    P = (2−v)(v−v₁)²/36 + Q, exactly; disc Q = −1.6186·10⁻⁵.
  - The proof of Theorem 1.4: R = ⌈1/t⌉; Lemma 3.6 with b = 5t/6, θ = 61/(100t); the ratio bound
    e⁻² coth(1/2) = 0.2928592; T_R ≤ E; β = 1 + 1000/707.
  - Remark 5.4: h(v*) = 2v*, r²(1+r) = 1−r, and ∫_v^∞ h = Li₂(r) − Li₂(−r).
- **Section 6.**
  - κ = 242107/123000; √(6π/(5t)) = √(50πY/41); √Y ≤ 5 + Y/20.
  - γ = 11273/123000; e^{100γ} = 9557.11.
  - The values 8863.75 and 9400, the slopes 39.4537 and 861.514, and the chain of inequalities.
- **Corollary 1.5:** κ < 1.9684, β < 2.42, √(50π/41) = 1.957348 < 1.96.

**Numbers (independent scripts)**

Every decimal in the paper was recomputed, and all agree:

- Φ(s₀) and its four groups: 0.0048643081, 8.9597·10⁻⁶, 0.0242400697, 0.0031630878. Total 0.0322764253.
- C − a²/4 = 0.0357227112; margin 0.0034463.
- The Lean rational bounds: their sum is 0.0322786, and C − a²/4 > 0.0357222 with π > 3.141592.
- max ψ = 0.9685459029 at 0.6095625; ψ̄ − max = 5.41·10⁻⁵; minimum slack of Lemma 5.3 on [0,2] is 5.38·10⁻⁵.
- r = 0.5436890127; φ* = 0.9684656373 (quadrature and closed form agree to 25 digits); 2√φ* = 1.9682130345.
- e^{2√φ*} = 7.157874178614352488020…; 2√ψ̄ = 1.9683495625; 2√ψ̄ − log K = 1.37·10⁻⁴; 2π/3 − log K = 0.126182.
- n ≥ 10^5: the §6 form gives log(p3/B) > 19.218, and the Corollary form 19.349.
- Remark (§9): with the best t the bounds first give p3 > B at n = 9826; the gap at 10^4 is 0.07620.
- Exact data up to 10^5 (`r2_exact.py`, about 30 s):
  - p3 = B exactly for n ≤ 3, and p3 > B for 4 ≤ n ≤ 10^5;
  - p3 − B = 1 exactly for n = 4…7;
  - the minimal ratio is 9/8 at n = 7;
  - the ratio decreases only at n = 5, 6, 7, 9, 11, 13, 15;
  - log(p3/B) = 12.4699 at n = 9999;
  - base-case margin 0.0420560773 at m = 1896, both for p3 and for p3^{≤1000};
  - 0 mismatches with the OEIS b-files (A000726 to 5000; A066447 and A350636 to 10^4);
  - p3(9999) has 290 bits, which fits the 296-bit slots of the kernel check.
- 2147483629 is prime (python-flint).

**Inequalities against exact values (`r2_sanity.py`)**

- At n = 10^4: s²X = 1.0788 ≥ C − Φ(s₀) = 1.0644 > a²/4 = 1.0609. Lemmas 4.3 and 4.4 hold there and at 2·10^4 and
  10^5.
- Theorem 1.3 holds for all n ≤ 10^5.
- Corollary 1.5 holds for all n ≤ 10^5.
- Theorem 1.4 holds on a grid of (n, t).
- No violations of Lemma 3.6 in 20,000 random cases, and none of Lemma 5.2 on a grid.

**Formalization (files read at `4a1e770f76`; nothing built)**

- **Line count and files.** 3,393 lines in the 11 files, plus the 57-line `SwarOnes.lean`. Toolchain
  `leanprover/lean4:v4.37.0-rc2`. The merge dates of #11355, #12778 and #11356 (7–8 Dec 2026) match §8.
- **The statement.** `AndrewsConjecture` says exactly what §8 says.
  - `restricted` is Mathlib's filter "all parts satisfy p".
  - `IsBasis` compares with partitions of every size having the same `rankVector`.
  - `rankVector` is the list of `rowLen k − colLen k` for k < `durfeeSide`.
  - This matches Definition 2.1 and NSW §1.
- **Declarations and constants.** Every declaration named in §8 exists with the stated meaning. Each lemma of the
  paper has a formal counterpart with the same constants (most of them private):
  - Lemmas 3.2–3.6;
  - `sum_sigma3_mul` for (4.2);
  - `W_ge` and `sum_inv_sq_ge` for Lemma 4.3;
  - `M2_le` and `M3_le` (U = 16) for Lemma 4.4;
  - `exp_sqrt_sub_ge` for Lemma 4.5;
  - `phi_le`, `step_numeric`, `bracket_ge` and `step` for Proposition 4.7;
  - `basisCount_mul_pow_le` for Lemma 5.1;
  - `prod_gfun_le` for Lemma 5.2;
  - `Fb_le` for Lemma 5.3, with the hints (v − 6062/10000)²(2 − v) and (v − 6062/10000)²;
  - `sum_T_le` and `card_basisPartitions_le` for Theorem 1.4;
  - `le_exp_gap` for §6, with 9400 and the same γ.
- **The stated differences of route are accurate.** These are the four-term cosh bound in Lemma 3.3, the logarithmic
  derivative in Lemma 4.1, the δ-diagram construction in Proposition 2.2, induction on partial sums in Lemma 5.1, the
  degree-12 Taylor bound (13 terms) and nlinarith in Lemma 5.3, and the bounds 3.141592 < π < 3.141593 and
  e > 2.7182818283.
- **The kernel-computation description in §7 is accurate.**
  - The packed evaluators are proved, and they return `none` on overflow.
  - `r` is checked by squaring against 10609·m·2²⁰.
  - `Real.exp_bound'` is used at r/13107200 with 13107200 = 50·2¹⁸.
  - There are eight squarings with 64 fractional bits, rounded up.
  - Parts are at most 1000; `decide +kernel` is used.
- **The equality for n ≤ 3** is an `example` in `CslibFrontierTests/…/Andrews.lean`, as §1.5 says.
- **No escape hatches.** None of the 12 files contains `sorry`, `native_decide`, `axiom`, `implemented_by`, `extern`
  or `opaque`.
- **The registry entry** records that the agent review covered the statement, not the proof, as §1.5 says.

**Citations (local sources)**

- **Andrews (2021).** The journal PDF shows:
  - Theorems 1.3–1.5 (p. 75): L₁ = p₄, L₂ = B, L₃ = p₂ (odd parts).
  - The remark that Theorem 1.4 was proved in [And15, §4] in terms of overpartitions.
  - §6 (pp. 79–80): L₁ ≥ L₂ ≥ L₃ "by their very definition"; the question about B and p₃; the series
    q⁴ + q⁵ + q⁶ + q⁷ + 3q⁸ + 3q⁹ + 6q¹⁰ + ⋯; the Conjecture on p. 80; and the call for bijective proofs.
  - The inclusions L₁ ⊇ L₂ ⊇ L₃ (§9) follow from his definition of L_d.
- **Nolan–Savage–Wilf, authors' manuscript.**
  - §1 defines the rank vector up to the Durfee side and basis ("basic") partitions as in Definition 2.1.
  - §2 has Theorem 1 (Gupta), the unique minimum, and Corollary 2, eq. (3), the generating function for fixed d.
- **OEIS, local copies in `data/oeis/` (A066447 rev. #40, Jan 2025).**
  - Kotesovec's formula B(n) ~ c·d^{√n}/n^{3/4}, with d = A376841 = 7.1578741786143524880205…, is stated without
    proof.
  - A350636 records "Andrews conjectures that a(n)>0 for n>3".

## Limitations

- **The Lean build was not run** (by instruction). I did not run `#print axioms` and did not time the kernel
  computation, so the axiom list and the timings in §7 are taken from the paper. The file-level check above (no
  `sorry`, `native_decide` or new axioms in these files) is weaker than `#print axioms`.
- **Sources not available locally, so not checked:**
  - Gupta (1978);
  - Andrews' book (the reference to Meinardus' theorem as Thm. 6.2);
  - Andrews (2015);
  - Fu, Gu–Yu and Alladi (including the description of Alladi's paper);
  - the published Discrete Math. version of NSW (only the manuscript was read);
  - the OEIS page A376841 itself;
  - the DOIs of [4] and [5].
  The bibliographic data of [4], [5], [6] and [1] agree with the earlier literature-check record
  (`literature-check-2026-12-09.md`), which I did not repeat.
- **The literature searches** of 9 and 29 December were not repeated. I compared the paper's description of them
  with the local record only.
- **The MSC codes** were not checked against a journal's requirements.
- **The review is by an AI system.** Like the earlier reviews, it is not a human expert's verification.

## Comparison with round 1

*(Written after the findings above were drafted.)*

Round 1 (`review_round1.md`, 2026-12-09) also found no mathematical error. Its 19 findings were checked against the
current text:

**Fixed (14 of 19)**

| Round-1 finding | Subject |
|---|---|
| 2 | `check_numbers.py` coverage: it now checks 9826, 0.076, 0.126 and the primality of the modulus |
| 3 | Taylor degree 12 |
| 4 | Line count 3,393. I confirmed with `git diff` that the local checkout's Lean files equal `4a1e770f76`; round 1 could not |
| 5 | Wording of the repository review |
| 7 | Gupta citation and attributions |
| 9 | Ratio remarks |
| 10 | Decimals |
| 12 | Equation and theorem numbers |
| 13 | The B(3) = 3 example |
| 14 | Partial-sums wording |
| 15 | "The two bounds give ≥ 0.076" |
| 16 | π > 3.141592 |
| 17 | Namespace |
| 18 | The unused clause |

The bibliographic TODOs of round-1 finding 19 are also done: Gu–Yu volume, A376841.

**Reappearing in part (4)**

| Round-1 finding | What remains | This report |
|---|---|---|
| 1, equality case n ≤ 3 | §1.5 is now right. The §8 bullet still labels `andrews_of_lt_ten_thousand` as "(C1)", which includes the equality. | Finding 4 |
| 6, Remark 5.4 | The closed form and A376841 are now there, but the paper still says the identity was not checked. Round 1 suggested proving it "optionally". | Finding 5 gives the proof (Landen's identity) |
| 8, abstract bound | Corollary 1.5 was added, but the paper still never shows that the Corollary's form suffices for n ≥ 10^4, as the abstract claims. Round 1 had computed this (9509 > 8874). | Finding 3 |
| 11, symbols | Most clashes are resolved. σ (parameter versus σ₃) and M (cutoff versus M_{n,j}, M₂⁺) remain. | Finding 7 |

**New in this round**

- Findings 1, 2, 6 and the minor items of 8.
- Finding 6 arose from the round-1 fix: equations now share the theorem counter, and Corollary 1.5 now collides with
  Section 1.5.
