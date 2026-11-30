# Files

- [Definition-of-Done verify gate and Stop hook](definition-of-done-gate.md) - How .psd/verify.json, verify-gate.sh, the .psd/finalizing sentinel, the .psd/last-gate-result cache and the Stop hook enforce a machine-checkable Definition of Done; covers gate execution order, exit codes, strictness semantics, state-file lifecycle, known gaps and a test matrix for changing the gate.
- [/plan → /lfg → /evolve development loop, issue contract and learnings](plan-lfg-evolve.md) - End-to-end coding workflow of psd-coding-system: /plan emits a contract-compliant issue with a Definition of Done, /lfg builds and watches the PR until clean, /evolve compounds and prunes learnings. Includes the issue contract, /lfg phases, worktree isolation and learning storage.
