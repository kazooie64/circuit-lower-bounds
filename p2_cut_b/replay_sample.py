"""Binary DRAT controls and one archived P2 sample. Supply a trusted drat-trim path."""
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p2_cut_b as p

SAMPLE_SHA = "ed21c4a0b2d8edcb4a24a362816e5b0cd26b0c23a13a86d23a59a77b2ab9c7a4"
XOR = b"p cnf 2 4\n1 2 0\n1 -2 0\n-1 2 0\n-1 -2 0\n"
SAT = b"p cnf 2 2\n1 2 0\n-1 2 0\n"
# The four clauses force a conflict after adding either RUP unit.
A = b"a\x02\x00a\x00"
B = b"a\x04\x00a\x00"
CONTROLS = (
    ("valid-x", XOR, A, True), ("valid-y", XOR, B, True),
    ("wrong-formula", b"p cnf 2 1\n-1 -2 0\n", A, False),
    ("empty", XOR, b"", False), ("cut", XOR, A[:2], False),
    ("no-conflict", SAT, b"a\x04\x00", False), ("valid-on-sat", SAT, B, False),
)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verdict(rc, stdout, stderr):
    lines = [l for l in stdout.decode("ascii").splitlines() if l.strip()]
    return (rc == 0 and not stderr and lines.count("s VERIFIED") == 1
            and all(l == "s VERIFIED" or l.startswith("c ") for l in lines)
            and not re.search(r"error|warn|failed|timeout|timed out|trivial UNSAT|invalid|not verified",
                              stdout.decode("ascii"), re.I))


def run(checker, folder, name, cnf, proof):
    formula, cert = folder / (name + ".cnf"), folder / (name + ".drat")
    formula.write_bytes(cnf)
    cert.write_bytes(proof)
    result = subprocess.run([str(checker), formula.name, cert.name, "-t", "10"],
                            cwd=folder, capture_output=True, timeout=15)
    (folder / (name + ".out")).write_bytes(result.stdout)
    (folder / (name + ".err")).write_bytes(result.stderr)
    p.require(result.returncode in (0, 1), (name, "checker error", result.returncode))
    p.require(formula.read_bytes() == cnf and cert.read_bytes() == proof, "input changed")
    accepted = verdict(result.returncode, result.stdout, result.stderr)
    print(name, "exit", result.returncode, "accept" if accepted else "reject", flush=True)
    if not accepted:
        p.require(result.returncode == 1 and b"s NOT VERIFIED" in result.stdout.splitlines()
                  and b"s VERIFIED" not in result.stdout.splitlines(), ("unexpected rejection", name))
    return accepted


def main(checker, folder):
    checker = checker.resolve(strict=True)
    folder.mkdir()
    original = digest(checker)
    print("drat-trim", original, flush=True)
    for name, formula, proof, expected in CONTROLS:
        p.require(run(checker, folder, name, formula, proof) == expected, ("control", name))
    expected = p.receipts()
    sample = p.DATA.with_name("r0.drat")
    proof = sample.read_bytes()
    p.require(sha256(proof).hexdigest() == SAMPLE_SHA, "sample changed")
    f, _ = p.base(0)
    formula = f.header() + f.body
    key = "P2-r0-sym1-const1"
    p.require(sha256(formula).hexdigest() == expected[key], "case changed")
    p.require(digest(checker) == original, "checker changed")
    p.require(run(checker, folder, "r0", formula, proof), "proof rejected")
    p.require(digest(checker) == original, "checker changed")
    print(key, expected[key], SAMPLE_SHA)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: replay_sample.py TRUSTED_DRAT_TRIM NEW_EVIDENCE_FOLDER")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
