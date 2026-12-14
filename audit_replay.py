"""Fail closed on missing, unexpected or forbidden local proof receipts."""
import re
import sys
from pathlib import Path

EXPECTED = {"Hanbali.Ontology." + t for t in
            ("project_iff", "project_preserves_roles", "project_unknown_role_rejected",
             "project_conflict_rejected")}
ALLOWED = {"propext", "Quot.sound"}
RECEIPT = re.compile(r"^'([^']+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])$", re.MULTILINE)
MARKER = '"ontology-catalogue-replay: 34 canonical candidates, 2 registry guards, 6 negative controls"'


def audit(text):
    seen = set()
    for name, axioms in RECEIPT.findall(text):
        if name not in EXPECTED or name in seen:
            raise ValueError(f"Unexpected or repeated proof receipt: {name}")
        if {a.strip() for a in axioms.split(",") if a.strip()} - ALLOWED:
            raise ValueError(f"Forbidden axioms: {name}")
        seen.add(name)
    if seen != EXPECTED or text.splitlines().count(MARKER) != 1:
        raise ValueError("Missing proof endpoints or catalogue replay marker")


if __name__ == "__main__":
    audit(Path(sys.argv[1]).read_text())
    print("Audited 4 theorem endpoints and actual 34-case catalogue replay marker")
