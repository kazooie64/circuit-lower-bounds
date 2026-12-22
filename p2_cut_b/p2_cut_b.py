"""Reconstruct the P2 cut-B cases using Python 3.9+ and the standard library."""
import argparse
import hashlib
import json
from itertools import combinations, permutations, product
from pathlib import Path

DATA = Path(__file__).with_name("data") / "p2_cut_b.json"
RECEIPT_SHA = "c452e00c015951a91b75f99e62b79964173ba3c2b23a20737773d426827edd0e"
ORDERED_11 = "bb35b90bb2fe427468358784454404c4b8fb573ca23efd415fb58ac0aafa8704"
ROWS = tuple(product(range(2), repeat=7))
OUTPUTS = tuple(product(range(2), repeat=4))
PERMS = tuple((0,) + a + b + c for a, b, c in permutations(((1, 2), (3, 4), (5, 6))))[1:]


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def legal(x, out):
    t, a, p, b, q, d, r = x
    s, c, y, u = out
    population = t + a + (a ^ p) + b + (b ^ q) + d + (d ^ r)
    return population == s + 2 * (c + y + (y ^ u))


# Each binary gate costs one. Negative source numbers mean free complementation
# of the wire with that positive index. Inputs 0..6 in the order above.
GATES = (
    ("xor", 0, 2),    # 7   g60
    ("xor", 4, 7),    # 8   g61
    ("xor", 1, 0),    # 9   g108
    ("and", -2, -9),  # 10  g109
    ("xor", 3, 7),    # 11  g106
    ("and", -4, 11),  # 12  g107
    ("xor", 12, 10),  # 13  g110
    ("xor", 7, 10),   # 14  g159
    ("xor", 6, 8),    # 15  g62
    ("and", 6, 8),    # 16  g103
    ("and", 5, -6),   # 17  g104
    ("xor", 16, 17),  # 18  g105
)


def witness(x):
    wires = list(x)

    def read(i):
        return wires[abs(i)] ^ int(i < 0)

    for op, j, k in GATES:
        a, b = read(j), read(k)
        wires.append({"xor": a ^ b, "and": a & b}[op])
    return tuple(map(read, (15, 18, -14, -13)))


def check_relation():
    require(len(GATES) == 12, "gate count")
    for x in ROWS:
        require(legal(x, witness(x)), ("bad witness", x))
    require(sum(legal(x, y) for x in ROWS for y in OUTPUTS) == 352, "relation")
    return "12 gates, 128 witness rows, 352 legal input/output combinations"


def permute(pair, mapping):
    return tuple(sorted(mapping[v] if v < 7 else v for v in pair))


def pairs(node):
    return combinations(range(node), 2)


def prefixes(depth):
    options = [list(pairs(i)) for i in range(7, 7 + depth)]
    for seq in product(*options):
        if any(7 + i not in b and a > b for i, (a, b) in enumerate(zip(seq, seq[1:]))):
            continue
        if all(seq <= tuple(permute(p, m) for p in seq) for m in PERMS):
            yield seq


def clause(row):
    return (" ".join(map(str, row)) + " 0\n").encode("ascii")


class Formula:
    def __init__(self):
        self.n = self.count = 0
        self.body = bytearray()

    def new(self):
        self.n += 1
        return self.n

    def add(self, *row):
        self.body.extend(clause(row))
        self.count += 1

    def choose(self, choices):
        self.add(*choices)
        last = None
        for x in choices:
            flag = self.new()
            self.add(-x, flag)
            if last is not None:
                self.add(-last, flag)
                self.add(-last, -x)
            last = flag

    def header(self, extra=0):
        return f"p cnf {self.n} {self.count + extra}\n".encode("ascii")


def base(size):
    require(0 <= size <= 11, "size")
    f = Formula()
    end = 7 + size
    gates = range(7, end)
    values = {i: [f.new() for _ in ROWS] for i in gates}
    tables = {}
    for i in gates:
        table = [f.new() for _ in range(3)]
        tables[i] = table
        for excluded in ((0, 0, 0), (0, 1, 1), (1, 0, 1)):
            f.add(*(v if not bit else -v for v, bit in zip(table, excluded)))
    select = {}
    for i in gates:
        select[i] = {p: f.new() for p in pairs(i)}
        f.choose(list(select[i].values()))

    def conditions(i, t):
        # Value, and a literal falsified by that value (absent on fixed wires).
        if i == end:
            return [(0, ())]
        if i < 7:
            return [(ROWS[t][i], ())]
        v = values[i][t]
        return [(0, (v,)), (1, (-v,))]

    for i in gates:
        for (j, k), selector in select[i].items():
            for t, z in enumerate(values[i]):
                for a, left in conditions(j, t):
                    for b, right in conditions(k, t):
                        pre = (-selector,) + left + right
                        if a or b:
                            bit = tables[i][2*a + b - 1]
                            f.add(*pre, z, -bit)
                            f.add(*pre, -z, bit)
                        else:
                            f.add(*pre, -z)

    output, bits = [], []
    for _ in range(4):
        invert = f.new()
        src = [f.new() for _ in range(end + 1)]
        output.append(src)
        f.choose(src)
        line = []
        for t in range(len(ROWS)):
            z = f.new()
            line.append(z)
            for i, selected in enumerate(src):
                for v, guard in conditions(i, t):
                    lit = z if v else -z
                    f.add(-selected, *guard, invert, lit)
                    f.add(-selected, *guard, -invert, -lit)
        bits.append(line)
    for t, x in enumerate(ROWS):
        for out in OUTPUTS:
            if not legal(x, out):
                f.add(*(-line[t] if b else line[t] for line, b in zip(bits, out)))

    for i in gates:
        uses = [src[i] for src in output]
        uses.extend(v for j in range(i + 1, end) for p, v in select[j].items() if i in p)
        f.add(*uses)
    for i, j in combinations(gates, 2):
        diff = []
        for a, b in zip(tables[i], tables[j]):
            d = f.new()
            diff.append(d)
            f.add(-d, a, b)
            f.add(-d, -a, -b)
        for p in select[i]:
            f.add(-select[i][p], -select[j][p], *diff)
    for i in range(8, end):
        for p in select[i]:
            if i-1 not in p:
                for q in select[i-1]:
                    if q > p:
                        f.add(-select[i][p], -select[i-1][q])
    for m in PERMS:
        earlier = ()
        for i in gates:
            moved = []
            for p, v in select[i].items():
                image = permute(p, m)
                if image < p:
                    f.add(-v, *earlier)
                if image != p:
                    moved.append(v)
            if moved and i + 1 < end:
                flag = f.new()
                f.add(-flag, *earlier, *moved)
                earlier = (flag,)
    return f, select


def cases(size):
    stem = f"P2-r{size}-sym1-const1"
    if size < 8:
        yield stem, None
        return
    d = 3 if size == 11 else 2
    group = list(prefixes(d))
    tag = hashlib.sha256(json.dumps(group).encode()).hexdigest()[:6]
    count = len(group)
    require((count, tag) == ((1698, "2f002f") if d == 3 else (91, "820517")), "prefix list")
    for i, seq in enumerate(group):
        yield f"{stem}-c{d}.{i:04d}of{count}-{tag}", seq
    yield f"{stem}-c{d}.restof{count}-{tag}", ()


def suffixes(size, select):
    blockers = bytearray()
    for case, seq in cases(size):
        if seq is None:
            yield case, 0, b""
        elif seq:
            choices = [select[7+i][pair] for i, pair in enumerate(seq)]
            blockers.extend(clause([-v for v in choices]))
            yield case, len(seq), b"".join(clause([v]) for v in choices)
        else:
            yield case, blockers.count(b"\n"), bytes(blockers)


def rebuild(size, wanted=None, path=None, expected=None):
    f, select = base(size)
    cache = {}
    for case, extra, suffix in suffixes(size, select):
        if wanted is not None and case != wanted:
            continue
        if extra not in cache:
            start = hashlib.sha256(f.header(extra))
            start.update(f.body)
            cache[extra] = start
        h = cache[extra].copy()
        h.update(suffix)
        digest = h.hexdigest()
        if expected is not None:
            require(expected[case] == digest, ("formula changed", case))
        if path is not None:
            with path.open("xb") as stream:
                stream.write(f.header(extra))
                stream.write(f.body)
                stream.write(suffix)
            require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, "write mismatch")
        yield case, digest


def receipts():
    raw = DATA.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == RECEIPT_SHA, "receipt file changed")
    rows = json.loads(raw)
    ids = [case for size in range(12) for case, _ in cases(size)]
    require(len(ids) == len(set(ids)) == 1983 and ids == [r["id"] for r in rows], "case coverage")
    return {r["id"]: r["cnf_sha256"] for r in rows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("witness", "list", "verify", "emit"))
    cli.add_argument("case", nargs="?")
    cli.add_argument("path", type=Path, nargs="?")
    args = cli.parse_args()
    if (args.action == "emit") != bool(args.case and args.path) or (args.case and not args.path):
        cli.error("only emit takes arguments, CASE and new file PATH")
    report = check_relation()
    if args.action == "witness":
        print(report)
        return
    expected = receipts()
    if args.action == "list":
        print(*expected, sep="\n")
    elif args.action == "emit":
        if args.case not in expected:
            cli.error("unknown case, see list")
        size = int(args.case.split("-")[1][1:])
        [(case, digest)] = rebuild(size, args.case, args.path, expected)
        print(digest, case)
    else:
        print(report)
        for size in range(12):
            rows = list(rebuild(size, expected=expected))
            require([key for key, _ in rows] == [k for k, _ in cases(size)], "missing case")
            ordered = hashlib.sha256("".join(h + "\n" for _, h in rows).encode()).hexdigest()
            if size == 11:
                require(ordered == ORDERED_11, "size 11 ordered digest")
            print(size, len(rows), ordered)
        print("Matched 1983 historical CNF hashes. No SAT solving or proof checking performed.")


if __name__ == "__main__":
    main()
