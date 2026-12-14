"""Render executable Lean comparisons from the exact upstream candidate index.

The native resolver rechecks actual RoleSpec/Parameter/Registry objects. The
expected outcome comes from canonical ACT-01 candidate statuses, not from
running the new Lean projection to produce its own expected outputs.
"""
import argparse
import json
from pathlib import Path

from canonical_act_index import build_index


def q(value):
    return json.dumps(value, ensure_ascii=True)


def arr(items):
    return "[" + ", ".join(items) + "]"


def key(v):
    return "⟨⟨" + q(v["symbol"]["space"]) + ", " + q(v["symbol"]["name"]) + "⟩, " + str(v["version"]) + "⟩"


def digest(v):
    return arr(str(x) for x in v)


def roles(v):
    return arr("⟨" + q(r["role"]) + ", " + ("none" if r["kind"] is None else "some ." + r["kind"]) + "⟩"
               for r in v)


def params(v):
    return arr("⟨" + q(r["role"]) + ", ." + r["kind"] + "⟩" for r in v)


def generate(index, formal_source):
    rows = index["actions"]
    lines = [formal_source, "", "namespace Hanbali.Ontology.CatalogueReplay",
             "open Usul.IDA Usul.IDA.ActRegistry Hanbali.Ontology", ""]
    for i, row in enumerate(rows):
        lines += [f"def d{i} : Definition := ⟨{key(row['kindKey'])}, "
                  f"{digest(row['definitionDigest'])}, {roles(row['orderedRoles'])}⟩"]
    lines += ["", "def canonicalCandidateRegistry : Registry := ⟨1, " +
              arr(f"d{i}" for i in range(len(rows))) + "⟩", "",
              "#guard decide canonicalCandidateRegistry.Unique",
              "#guard decide canonicalCandidateRegistry.Shaped"]
    for i, row in enumerate(rows):
        lines += [f"def c{i} : MappingClaim := ⟨d{i}.key, d{i}.digest, d{i}.roles⟩"]
        expected = "none" if row["status"] == "unresolved_roles" else "some " + params(row["orderedRoles"])
        lines += [f"#guard decide (project canonicalCandidateRegistry c{i} = {expected})"]
    i = next(i for i,r in enumerate(rows) if r["kindKey"]["symbol"]["name"] == "transfer.pay_zakat")
    j = next(i for i,r in enumerate(rows) if r["kindKey"]["symbol"]["name"] == "transaction.sale")
    actual = rows[i]["orderedRoles"]
    swapped = [actual[1], actual[0], *actual[2:]]
    invented = [dict(r, kind=r["kind"] or "asset") for r in rows[j]["orderedRoles"]]
    lines += ["", f"#guard decide (project canonicalCandidateRegistry {{ c{i} with roles := {roles(swapped)} }} = none)",
              f"#guard decide (project canonicalCandidateRegistry {{ c{i} with digest := [] }} = none)",
              f"#guard decide (project canonicalCandidateRegistry {{ c{i} with key := {{ c{i}.key with version := 2 }} }} = none)",
              f"#guard decide (project canonicalCandidateRegistry {{ c{j} with roles := {roles(invented)} }} = none)",
              f"#guard decide (project {{ canonicalCandidateRegistry with definitions := d{i} :: canonicalCandidateRegistry.definitions }} c{i} = none)",
              f"#guard decide (project {{ canonicalCandidateRegistry with definitions := [] }} c{i} = none)",
              f'#eval "ontology-catalogue-replay: {len(rows)} canonical candidates, 2 registry guards, 6 negative controls"',
              "end Hanbali.Ontology.CatalogueReplay", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    source = (Path(__file__).resolve().parent / "HanbaliOntology.lean").read_text()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(generate(build_index(args.upstream), source))


if __name__ == "__main__":
    main()
