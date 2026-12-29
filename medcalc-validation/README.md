# MedCalc-Bench Verified validation records

- native.csv records the 330 formal trials from run 46616363474 (pilot excluded). The last digit of side_run identifies the repeat. All rewards matched offline replay with the hardened scorer. no_answer means the controller returned N/A. The [submitted archive](https://huggingface.co/datasets/harbor-index/parity-experiments-1/discussions/2) contains the raw parity traces.
- verification.csv compares archived Docker controls from run 49166067909 with local verifier calls on regenerated cases using the gold file and a missing file. All archived Oracle and Nop pairs had matching task checksums and no exceptions. Local replay did not use Docker.
- standard.json preserves the six fixed CLI smoke outcomes from run 46754470646, artifact 15546440362. These cases do not estimate benchmark accuracy.

These are per-case records. They exclude patient notes, prompts and container logs.
