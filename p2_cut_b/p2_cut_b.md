# SUM cut B · A reproducible search for a small population counter

A 12-gate circuit realizes the relation. Historical checker records cover
284 cases at 0–10 gates and 1,699 at 11, every one recorded unsatisfiable.
On that evidence the minimum is 12. The argument and the evidence are not
peer reviewed. The package reconstructs formula bytes. It does not prove
UNSAT by hashing.

## What is being minimized?

One single bit t and three pairs (b,p) enter the block. Each pair stands for
two bits b and b XOR p. Its population V(b,p) is 1 for p=1 and 2b otherwise.
The four outputs (s,c,y,q) are legal precisely when

    t + V(b1,p1) + V(b2,p2) + V(b3,p3) = s + 2(c + V(y,q)).

Every input is in scope. A circuit can choose any legal output on each input.
This is a relation with 352 legal input/output combinations. It does not fix
the individual carry assignments or establish a minimum for SUM_63.

The reference is sum_b2_n63_size259.bench from
[boolean-circuits](https://github.com/alexanderskulikov/boolean-circuits),
SHA-256 269f2c8c0946873c26cdea3bac042c9b9185c97c606f8f5f1c629433bd4d234a.
In the order used by the encoding, the interface is
(g58, x59, g59, x61, g2, x63, g1) and (g62, g105, NOT g159, NOT g110).
The input pairs already include their parities. For example g1 encodes
x62 XOR x63 and is outside the cut. The late gate g159 belongs inside.

For a stage adding a pair to a bit z, the low bit is z XOR p and
the carry is z if p=1, b otherwise. Trace the three stages on the XOR
spine. With u=g60 the first two carries are NOT (u XOR g109) and
u XOR g107. Their XOR is NOT g110. The final stage selects g61 or
x63 as g105. This gives the output polarities above. The generator
counts the binary operations and checks the construction on all inputs.
Any 7-bit boundary is reachable since the first 57 inputs can give either
parity and each of the last three input pairs maps bijectively to (b,p).

## Why a minimum has an encoded representative

We count arbitrary two-input Boolean gates (B2), with fanout and inversions
free. An output may select an input, gate or constant with either polarity.
Take a smallest realizing acyclic circuit. A constant, unary operation, gate
on one repeated operand, or gate with a constant source reduces to a wire,
inverted wire or constant. Propagate such reductions through consumers.
Unused gates can be removed. Traverse topologically and absorb input
inversions into each truth table. If its 00 bit is one, complement the table
and propagate the inversion to every use. Swapping operands requires
swapping 01 and 10. Thus sorted distinct sources suffice and the possible
01,10,11 triples are 001, 010, 100, 110, 111. A second gate on the same
sources **and** table can be shared, contradicting minimality. Different
tables on the same pair remain allowed.

Consider the entire finite set of topological orders and permutations of
the three input pairs, carrying along input references including outputs,
and adjusting truth tables for reordered operands. The equation is invariant
under this group. Choose a lexicographically least sequence of sorted source
pairs over this joint set. This one choice satisfies both restrictions.

* If a gate does not read its immediate predecessor and has a smaller pair,
  swapping these adjacent gates is topological. Renumber later uses. The
  first changed pair is smaller, a contradiction.
* Relabeling just the three input pairs leaves the order topological. At
  the first pair moved by any such permutation the image cannot be smaller.
  For each permutation set the auxiliary prefix flag to true exactly when
  some earlier selected pair moved. A true next flag implies the previous
  flag or a moved choice at the current gate. A shrinking pair requires a
  prior flag. These clauses admit the stated assignment. Conversely a flag
  cannot become true before a move. No uniqueness assumption is needed.

For each gate and input row, conditional clauses implement its chosen
two-source table, with bit 00 fixed to zero. The exactly-one choices use
an at-least-one clause and a ladder whose flags can be set to prefix ORs.
A second choice contradicts the propagated first flag. For each repeated
pair choose a differing table bit as the difference witness. Unused
difference flags can be false. The four output selectors and inversion
bits determine output values per row. Each illegal tuple is excluded by
a clause. There are no fixed gates, forced outputs, forbidden reapplications,
missing rows or seeded prefixes in the base formula. Therefore a smaller
minimum would satisfy its own size's base. No padding to 11 is assumed.

## Why the split covers each base

Sizes 0–7 have one unsplit case each. Sizes 8–10 each have 91 prefixes
of length two and one remainder. Size 11 has 1,698 prefixes of length
three and one remainder. For each prefix P, append its selected operand
variables to the base as positive units. For the remainder append one
clause per P containing the negations of those same variables. An assignment
either satisfies one of the conjunctions or every one of the blocking
clauses. This argument also covers assignments missed by prefix enumeration.
The selectors belong to the base formula of that size. The generator uses
the same list for both case types and compares every reconstructed hash.

## Reproduction

Run in this directory with Python 3.9 or newer. No packages, model, network
or local search kit are required. Keep LF endings on the JSON file.

```sh
python3 -IB p2_cut_b.py witness
python3 -IB p2_cut_b.py verify
python3 -IB p2_cut_b.py list
python3 -IB p2_cut_b.py emit P2-r11-sym1-const1-c3.0079of1698-2f002f case79.cnf
python3 -IB p2_cut_b.py emit P2-r11-sym1-const1-c3.restof1698-2f002f rest.cnf
```

Each emit needs a new output path. The generator shares the base within a
size when verifying, so it need not write thousands of multi-megabyte files.
The ordered size-11 digest is SHA-256 of the 1,699 lowercase hexadecimal
digests in task order, each with a trailing LF, including the last one.

    bb35b90bb2fe427468358784454404c4b8fb573ca23efd415fb58ac0aafa8704

### Replay the included small proof

The one bundled certificate is the original 2,470-byte binary DRAT proof
from the size-zero recheck. It is a reproducibility example. It says
nothing by itself about the hard size-11 cases. To check it, supply a
trusted binary DRAT-capable [drat-trim](https://github.com/marijnheule/drat-trim)
executable and a new directory for the inputs and full checker output.

```sh
python3 -IB replay_sample.py /path/to/drat-trim new-evidence
```

This runs two positive and five negative controls before the sample.
The positives require a derived unit to reveal a conflict. The expected
checker output includes exactly one `s VERIFIED`, exit 0, with no errors
or contradictory verdict. This wrapper is intentionally specific to the
tested binary's output and negative exit convention. It prints its executable
hash for comparison. The included sample has fixed proof and formula hashes.

| SHA-256 | Artifact |
|---|---|
| `fcc6f026604615b98830dc70e62dcea2518a0437c6df3673ffa0d41e473cd9d7` | tested Linux checker, external |
| `b6949e29611037293341b20408ed4f7ae39eeb1454573546363102dc95591010` | size-zero DIMACS |
| `ed21c4a0b2d8edcb4a24a362816e5b0cd26b0c23a13a86d23a59a77b2ab9c7a4` | data/r0.drat |

### Scope of the records

The JSON file contains one receipt per case, sizes ascending, then
lexicographic prefix order and remainder last. Each ID includes size,
symmetry and constant flags. Split IDs add depth, zero-based prefix index
or rest, count and a short prefix-list tag. The generator recovers the
operand lists deterministically. SHA-256 identifies the complete DIMACS
bytes including the header and final LF.

| Cases | Historical proof route | Evidence here |
|---|---|---|
| 284 at 0–10, 826 at 11 | PySAT CaDiCaL 1.9.5, binary DRAT, drat-trim | recorded UNSAT_PROVED and checker exit 0; released proofs for 770 of these cases through `p2-proofs-11-part4`, see below; 13 more re-checked; one sample above |
| 873 at 11 | CaDiCaL 3.1.0, streamed binary LRAT, lrat_isa | accepted stream result and stream digest, no stored stream |

These are records of the original runs. The folder does not include a
proof archive. The public proof archives are linked below. Each DRAT record holds the
checker's exit status and the proof size. A run accepted a proof only on
exit 0 with exactly one `s VERIFIED` line, but that line is not stored in
the record. Each LRAT record holds the digest of the streamed proof.

### Released proof files

Through `p2-proofs-11-part4`, the
[releases](https://github.com/kazooie64/circuit-lower-bounds/releases)
hold binary DRAT proofs for 770 of the 1,983 cases: all 284 at sizes 0 to
10, and 486 of the 1,699 at size 11. Sizes 0 to 10 are complete. Size 11
is not, so the released files alone do not establish the bound.

| Release | Cases |
|---|---|
| `p2-proofs-0-10` | 284, sizes 0 to 10, the proofs kept from the original runs |
| `p2-proofs-11-part1` to `p2-proofs-11-part4` | 327, 87, 55 and 17 at size 11, solved again with the proof kept |

Every released proof was checked again with drat-trim against the formula
rebuilt by this package before it was published. Each release has a
manifest with the formula and proof digests, and a script that checks
the downloaded files against it.

The other 1,213 size-11 cases have no released proof:

| Cases | Which |
|---|---|
| 873 | first checked through an LRAT stream that was not stored |
| 208 | other numbered DRAT cases with a recorded proof over 1 GB, excluding the 13 retained |
| 118 | other numbered DRAT cases with a recorded proof of at most 1 GB |
| 13 | DRAT proof retained, see below |
| 1 | the rest case, DRAT |

### Thirteen kept size-11 proofs

Thirteen size-11 DRAT proofs are kept outside the releases: cases 0000, 0001, 0009, 0073,
0079, 1363, 1364, 1423, 1424, 1503, 1504, 1549 and 1551. Ten were kept in
the folders of the original runs. The proofs for 0009, 0073 and 0079 come
from separate later replays of those cases. Each of the 13 has the proof
size recorded for its case. A matching size does not by itself show that
the bytes are the ones first checked.

On December 22, 2026 each of the 13 was checked again with drat-trim
against the formula rebuilt by this package. A first filter, stricter than
the rule of the original runs, refuses any output that contains a warning.
It refused all 13, since drat-trim prints 30
`WARNING: backward mode ignores deletion of (pseudo) unit clause` lines on
each. The outputs were then reviewed under the rule of the original runs
(exit 0, exactly one `s VERIFIED` line, no other verdict line), with an
empty error stream, unchanged inputs and every other line required to be
a drat-trim status line or that exact notice. All 13 pass.
`data/rechecks_size11.json` lists the formula, proof and checker digests.

A case without a released or kept proof has to be solved again to be
checked again. Regeneration can produce different proof bytes.

To reproduce a case independently, use `emit`, check its digest against
the row, run a proof-producing SAT solver on that exact DIMACS and check
the proof against a fresh byte-identical copy. For example, for a new
binary DRAT proof with a compatible CaDiCaL build in an empty directory
containing the emitted formula, the solver invocation is
`cadical -q --binary=true case79.cnf case79.drat` (expected exit 20).
Use a qualified checker such as `drat-trim case79.cnf case79.drat -t 86400`.
Require an intact nonempty proof, unchanged formula, one verified verdict,
exit zero and no contradictory messages, timeout, signal or error.
Retain artifact hashes, tool revisions and complete output. To reproduce
the full search, apply that procedure to every ID from `list`, checking
the disjoint union against the complete manifest and recording any failure.
The short sample wrapper is unsuitable for long runs. Reproducing the
logical result does not require using the historical solver.

## Attribution and license

Zachary Wilson (Prompt Solutions LLC), with Claude and a local open-weights
model. The reference circuit is from Alexander Kulikov's
[boolean-circuits](https://github.com/alexanderskulikov/boolean-circuits)
repository, which lists [GPL-3.0](https://github.com/alexanderskulikov/boolean-circuits/blob/main/LICENSE).
The 12-gate witness in `p2_cut_b.py` is taken from that circuit. This
package is released under GPL-3.0. See the LICENSE file of this repository.
The bench and third-party executables are external.
