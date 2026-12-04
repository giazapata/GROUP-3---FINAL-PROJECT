# Efficiency benchmark: NumPy vs pure-Python loops

- **Input size:** 728 points (529,984 point pairs); real fac_step2.csv coordinates
- **Timing method:** `time.perf_counter`, 5 repeats, median reported
- **Correctness check:** `np.allclose` (distance matrix) and exact equality (pair count)

| Operation | NumPy (ms) | Python loop (ms) | Speedup | Equivalent |
|---|---|---|---|---|
| Pairwise distance matrix | 5.49 | 101.39 | 18x | True |
| Close-pair count (<=0.0003 deg) | 4.25 | 9.56 | 2x | True |

## Is optimization warranted?
The vectorized version is faster for both operations and finishes in about 5.5 ms at n = 728. It is kept because it is shorter, verified equivalent, and uses the NumPy broadcasting the project requires. Further optimization (KD-tree, chunking) is not warranted at this size: even the loop version completes in well under a few seconds.

## Limitations
- The n x n matrix uses O(n^2) memory (about 4.2 MB at n = 728); much larger data would need chunking or a spatial index such as a KD-tree.
- Distances are in degrees (planar), not metres; adequate for a ~30 m screening tolerance at NCR latitudes but not a geodesic calculation.
- Timings depend on the machine, Python/NumPy versions, and background load; compare ratios rather than absolute times.
- Only these two operations were benchmarked, not the whole pipeline.