# Circuit lower bounds

Reproduction packages for lower bounds on small Boolean circuits and circuit
blocks, found by exhaustive SAT search. Each folder holds one result: a
write-up, a script that rebuilds every formula, and the records of the proof
checks.

| Folder | Result | Status |
|---|---|---|
| [p2_cut_b](p2_cut_b/p2_cut_b.md) | The last weight-one block of the 259-gate SUM_63 circuit over B2, taken as a relation, needs 12 gates. It gives no bound for SUM itself. | Every proof was checked when it was produced. Through `p2-proofs-11-part4`, the [releases](https://github.com/kazooie64/circuit-lower-bounds/releases) hold proofs for sizes 0 to 10 (all 284 cases) and for 486 of the 1,699 size-11 cases. The other size-11 cases have a run record and no released proof. Not peer reviewed. |

These are computer-assisted results and none is peer reviewed. Each write-up
says what was checked and what was not. Corrections are welcome: please open
an issue.

## Credit

Zachary Wilson (Prompt Solutions LLC), with Claude and a local open-weights
model.

The reference circuits are from Alexander Kulikov's
[boolean-circuits](https://github.com/alexanderskulikov/boolean-circuits)
repository (GPL-3.0).

## License

GPL-3.0. See [LICENSE](LICENSE).
