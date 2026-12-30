# GW with k-points in CP2K: analytic continuation when each MPI process has at most one band

In GW calculations with k-points, CP2K shares out the bands among the MPI processes and continues the self-energy of each band from imaginary to real
frequencies. When a process had at most one band, the OpenMP loop over the bands was switched off with an `IF` clause, and the small diagonalizations
inside the loop became very slow. `change.diff` removes the clause.

![Times](times.png)

The bars are averages over the runs in the table below. Machine: two AMD EPYC 7763 per node (128 cores), 16 MPI processes with 8 OpenMP threads on each node, GCC 14.3, OpenBLAS 0.3.30.
Both versions are built from the same CP2K commit, `62e18c26` of 30 December 2026, and differ only by `change.diff` (the comment in the code was reworded after the runs). The outputs of both versions therefore print the same revision number.

## All runs

| System | Nodes | Version | Run | Total time (s) | Analytic continuation (s) | G₀W₀ band gaps (eV) | Highest memory of a process (MiB) |
|---|---|---|---|---|---|---|---|
| GW_MoS2_aug-SZV_k16 | 1 | Current CP2K master | 1 | 48.9 | 3.8 | 2.443, 2.443 | 1069 |
| GW_MoS2_aug-SZV_k16 | 1 | Current CP2K master | 2 | 48.7 | 3.8 | 2.443, 2.443 | 1073 |
| GW_MoS2_aug-SZV_k16 | 1 | Current CP2K master | 3 | 48.3 | 3.8 | 2.443, 2.443 | 1072 |
| GW_MoS2_aug-SZV_k16 | 1 | This pull request | 1 | 48.8 | 3.8 | 2.443, 2.443 | 1125 |
| GW_MoS2_aug-SZV_k16 | 1 | This pull request | 2 | 48.7 | 3.8 | 2.443, 2.443 | 1068 |
| GW_MoS2_aug-SZV_k16 | 1 | This pull request | 3 | 48.5 | 3.8 | 2.443, 2.443 | 1071 |
| GW_MoS2_aug-SZV_k16 | 4 | Current CP2K master | 1 | 37.4 | 11.2 | 2.443, 2.443 | 831 |
| GW_MoS2_aug-SZV_k16 | 4 | Current CP2K master | 2 | 36.9 | 11.0 | 2.443, 2.443 | 831 |
| GW_MoS2_aug-SZV_k16 | 4 | Current CP2K master | 3 | 36.8 | 11.0 | 2.443, 2.443 | 832 |
| GW_MoS2_aug-SZV_k16 | 4 | This pull request | 1 | 29.3 | 3.8 | 2.443, 2.443 | 827 |
| GW_MoS2_aug-SZV_k16 | 4 | This pull request | 2 | 29.6 | 3.8 | 2.443, 2.443 | 808 |
| GW_MoS2_aug-SZV_k16 | 4 | This pull request | 3 | 29.5 | 3.8 | 2.443, 2.443 | 817 |
| GW_Si_aug-TZVP_k8 | 1 | Current CP2K master | 1 | 568.3 | 8.2 | 1.164, 3.212 | 2278 |
| GW_Si_aug-TZVP_k8 | 1 | Current CP2K master | 2 | 570.0 | 8.2 | 1.164, 3.212 | 2428 |
| GW_Si_aug-TZVP_k8 | 1 | Current CP2K master | 3 | 569.9 | 8.2 | 1.164, 3.212 | 2261 |
| GW_Si_aug-TZVP_k8 | 1 | This pull request | 1 | 566.8 | 8.2 | 1.164, 3.212 | 2455 |
| GW_Si_aug-TZVP_k8 | 1 | This pull request | 2 | 570.9 | 8.2 | 1.164, 3.212 | 2419 |
| GW_Si_aug-TZVP_k8 | 1 | This pull request | 3 | 571.5 | 8.2 | 1.164, 3.212 | 2374 |
| GW_Si_aug-TZVP_k8 | 4 | Current CP2K master | 1 | 230.5 | 20.8 | 1.164, 3.212 | 1427 |
| GW_Si_aug-TZVP_k8 | 4 | Current CP2K master | 2 | 230.8 | 20.7 | 1.164, 3.212 | 1415 |
| GW_Si_aug-TZVP_k8 | 4 | Current CP2K master | 3 | 229.7 | 20.4 | 1.164, 3.212 | 1422 |
| GW_Si_aug-TZVP_k8 | 4 | This pull request | 1 | 218.0 | 8.3 | 1.164, 3.212 | 1376 |
| GW_Si_aug-TZVP_k8 | 4 | This pull request | 2 | 218.0 | 8.2 | 1.164, 3.212 | 1405 |
| GW_Si_aug-TZVP_k8 | 4 | This pull request | 3 | 217.6 | 8.2 | 1.164, 3.212 | 1377 |

The two band gaps are the indirect and the direct one. The basis sets are chosen for a short run time, not for converged band gaps.
Single GW levels that CP2K marks as unreliable (`*`) differ by up to 14 meV between two runs on 4 nodes, also between two runs of the current CP2K master.

## Why the loop was slow

`!$OMP PARALLEL DO IF(.FALSE.)` still opens an OpenMP region, with one thread. Inside it, the OpenMP runtime of GCC creates new threads for every call of threaded LAPACK.
This OpenBLAS is built with OpenMP: the number of its threads follows `OMP_NUM_THREADS`, also with `OPENBLAS_NUM_THREADS=1`, which was set in all runs. `region_of_one_thread.F90` measures the time of ZHEEVD for a 30×30 matrix
with 8 threads (three runs):

| | Time per ZHEEVD (ms) |
|---|---|
| outside of OpenMP | 0.13 |
| in a region with `IF(.FALSE.)` | 15 to 18 |
| in a region with all threads | 0.10 |

## Files

* `tests/`: inputs of the two calculations
* `results/`: outputs, band structures and highest memory of each run; user names and folders are replaced by placeholders
* `run_benchmark.sh`: runs the calculations
* `evaluate.py`: makes the table and the figure from `results/`
* `region_of_one_thread.F90`: test program for ZHEEVD
* `change.diff`: the change
