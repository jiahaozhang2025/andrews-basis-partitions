# Andrews' conjecture on basis partitions: programs, data and review records

This repository holds the paper, programs, data and review records for

> Jiahao Zhang, *A proof of Andrews' conjecture on basis partitions and partitions with no part divisible by 3*,
> 2026. Preprint on HAL: [to be added]. The source and PDF are in `paper/`.

## What the paper proves

Let p₃(n) be the number of partitions of n with no part divisible by 3 (OEIS A000726), and B(n) the number of basis
partitions of n (OEIS A066447). G. E. Andrews (*Partition identities for two-color partitions*, Hardy–Ramanujan J.
44 (2021), 74–80) conjectured that p₃(n) ≥ B(n) for all n, with strict inequality for n > 3. The difference is OEIS
A350636.

The paper proves the conjecture:

- for n < 10⁴ by exact computation;
- for n ≥ 10⁴ from two explicit bounds, e^{2.06√n} ≤ 403·p₃(n) and
  B(n) ≤ (2.42 + 1.96 n^{1/4}) e^{1.9684√n}. Both are proved by elementary real analysis.

## The formal proof

The whole proof, including the computation for n < 10⁴, is formalized in Lean 4. The formalization is in the
repository [cslib-frontier](https://github.com/cslib-community/cslib-frontier), at commit
[`4a1e770f76`](https://github.com/cslib-community/cslib-frontier/commit/4a1e770f767dc208162684ccb9375c5e28bd4cd7).
The theorem is `Nat.Partition.andrewsConjecture` in the module
`CslibFrontier.Foundations.Combinatorics.Partition.Andrews`. To check it, build that module at that commit; `#print
axioms` reports only Lean's three standard axioms. Section 8 of the paper describes the formalization.

## Contents

| Path | What it is |
|---|---|
| `paper/paper.tex`, `paper/paper.pdf` | the paper |
| `paper/check_numbers.py` | recomputes every constant quoted in the paper; its output is `paper/check_numbers_out.txt` |
| `scripts/exact_check.py` | computes p₃(n) and B(n) exactly for n ≤ N in two independent ways and compares them with the OEIS b-files |
| `scripts/brute_basis.py` | counts basis partitions straight from the definition, for small n, and compares with the generating function |
| `data/exact_100000*` | output of `exact_check.py 100000`: logarithms of p₃(n), B(n) and their ratio, a summary and a timing log |
| `data/brute_basis_45.txt` | output of `brute_basis.py 45` |
| `data/oeis/` | the OEIS b-files used for the comparison (see the licence section) |
| `paper/review_round*.md`, `paper/review_round*_scratch/` | the referee-style reviews of the paper and the scripts the reviewers wrote |

## Rerunning the computations

You need Python 3 with python-flint, mpmath and numpy. The versions used for the recorded outputs are pinned:

```
python -m pip install -r requirements.txt
```

From the repository root:

```
python scripts/exact_check.py 100000
python paper/check_numbers.py
python scripts/brute_basis.py 45
```

`exact_check.py 100000` takes about four minutes and rewrites `data/exact_100000*`; the summary should be unchanged
apart from the timings. `check_numbers.py` takes a few seconds and should end with `ALL PASS`. `brute_basis.py 45`
takes about half a minute and prints the table in `data/brute_basis_45.txt`.

## Use of AI

The proofs, the Lean formalization, the programs and the text were developed with substantial assistance from the
AI system Claude (Anthropic). The reviews recorded here were done by separate instances of the same AI system. They
are not a verification by a human expert; the paper's Section 1.5 describes what each check covers.

## Licence

The code (the `.py` files) is under the MIT licence (`LICENSE`). Everything else is under CC BY 4.0
(`LICENSE-CC-BY-4.0.md`), except the OEIS tables in `data/oeis/`, which are under CC BY-SA 4.0 from The OEIS
Foundation.

## Citation

See `CITATION.cff`. Version 1.0 is archived on Zenodo with DOI
[10.5281/zenodo.25770282](https://doi.org/10.5281/zenodo.25770282); the DOI
[10.5281/zenodo.25770281](https://doi.org/10.5281/zenodo.25770281) always resolves to the latest version.
