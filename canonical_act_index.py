"""Provisional ontology crosswalk to the real, pinned ACT-01 candidate catalogue.

The upstream wire module is executed only after exact Git blob identity checks.
It owns definition construction/digests. This adapter adds local identity,
ordered-role crosswalk checks and explicit unresolved alternatives, not new
IDA semantics, rulings, qualification truth or admission.
"""
import argparse
import hashlib
import json
import re
import types
from copy import deepcopy
from pathlib import Path

from validate_registry import validate_registry

ROOT = Path(__file__).resolve().parent
REVISION = "6df5be0b5d12bd36a0696a9052fc90b9b08e28e9"
REFERENCE = "corpus/proposals/fiqh-acts/reference.json"
WIRE = "formal/ida-act-registry-wire.py"
PINS = {
    REFERENCE: "995c4905e25d4ad8d8e223c11b21187ad4da737e",
    WIRE: "2d01a0581e25a869ed801fdb1e67ea4ace2f47fa",
    "formal/lean/Usul/Typing/IDAJudgment.lean": "b81ae7bda96e82d1cc6ecc165a421062ed9ac9ab",
    "formal/lean/Usul/Signature.lean": "20282128d10d6deef0f778f93dcfe9902ca5c00d",
    "formal/lean/Usul/Typing/IDAActRegistry.lean": "977100fa04c84b56922424f88353b1251ae5b827",
}
SPACE = "fiqh.act.candidate.v1"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=True, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def strict_json(raw):
    def unique(pairs):
        out = {}
        for k, v in pairs:
            require(k not in out, "Duplicate JSON key")
            out[k] = v
        return out
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError("Non-JSON constant")))


def exact_key(key):
    require(type(key) is dict and set(key) == {"symbol", "version"}, "Invalid versioned act key")
    symbol = key["symbol"]
    require(type(symbol) is dict and set(symbol) == {"space", "name"}, "Invalid act symbol")
    require(symbol["space"] == SPACE and isinstance(symbol["name"], str) and
            re.fullmatch(r"[a-z][a-z0-9._-]*", symbol["name"]), "Not a canonical candidate namespace/name")
    version = key["version"]
    require(type(version) is int and 0 < version <= 2**53-1, "Invalid definition version")
    return (symbol["space"], symbol["name"], version)


def identity(key):
    # Exact key is always retained. The hash is a stable local node identifier,
    # not an injectivity axiom; collisions in the finite index are rejected.
    exact_key(key)
    return "ida-act:" + sha(canonical(key))


def checked_roles(roles):
    require(type(roles) is list, "Roles must be an ordered list")
    names = []
    for role in roles:
        require(type(role) is dict and set(role) == {"role", "kind"}, "Invalid role shape")
        require(isinstance(role["role"], str) and role["role"].strip(), "Empty role name")
        require(role["kind"] is None or role["kind"] in
                ("person", "asset", "obligation", "occurrence", "proposition"), "Unknown reference sort")
        names.append(role["role"])
    require(len(names) == len(set(names)), "Duplicate named role")
    return [r["role"] for r in roles if r["kind"] is None]


def load_inputs(upstream):
    blobs = {}
    evidence = {}
    for path, expected in PINS.items():
        data = (upstream / path).read_bytes()
        require(git_blob(data) == expected, f"Upstream Git blob mismatch: {path}")
        blobs[path] = data
        evidence[path] = {"gitBlob": expected, "sha256": sha(data), "bytes": len(data)}
    # Do not execute an unpinned or subsequently substituted loader.
    wire = types.ModuleType("pinned_ida_act_registry_wire")
    wire.__file__ = str(upstream / WIRE)
    exec(compile(blobs[WIRE], wire.__file__, "exec"), wire.__dict__)
    return strict_json(blobs[REFERENCE]), wire, evidence


def adapt_catalogue(reference, catalogue, wire):
    """Use canonical definitions; cross-check their exact relationship to proposals."""
    require(reference["schema_version"] == "fiqh-act-reference-1" and
            reference["status"] == "candidate" and reference["admitted"] is False and
            reference["mappings_admitted"] is False and reference["compiled"] is False,
            "Unexpected catalogue authority status")
    proposals = reference["proposals"]
    definitions, candidates = catalogue["definitions"], catalogue["candidates"]
    require(type(reference["count"]) is int and reference["count"] == len(proposals) ==
            len(definitions) == len(candidates), "Incomplete catalogue")
    nodes, rows, legacy, keyset, node_ids, missing = [], [], {}, set(), set(), []
    name_to_key = {}
    for item, definition, candidate in zip(proposals, definitions, candidates):
        key = definition["key"]
        wire.definition(definition)
        k = exact_key(key)
        node_id = identity(key)
        require(k not in keyset and node_id not in node_ids, "Duplicate act or colliding node identity")
        keyset.add(k)
        node_ids.add(node_id)
        require(item["target_sort"] == "act_description" and item["status"] == "candidate" and
                item["admitted"] is False and item["ida_bridge"]["status"] == "candidate" and
                item["ida_bridge"]["profile_admitted"] is False, "Candidate source status changed")
        require(k[1] == item["proposed_kind_id"] and k[2] == item["proposed_definition_version"] and
                key == candidate["kind"] and candidate["admitted"] is False and
                candidate["status"] == "candidate", "Definition/candidate identity mismatch")
        bridge = item["ida_bridge"]
        require(key["symbol"] == bridge["operation_symbol"], "Operation symbol mismatch")
        roles = definition["roles"]
        expected_roles = [{"role": p["role"], "kind": p["ref_kind"]} for p in bridge["parameters"]]
        require(roles == expected_roles and [p["role"] for p in roles] == item["parameter_roles_proposed"],
                "Changed role order or sort")
        unresolved = checked_roles(roles)
        representable = not unresolved
        require(type(bridge["representable"]) is bool and bridge["representable"] == representable and
                candidate["unresolved_roles"] == unresolved and candidate["definition_digest"] == definition["digest"]
                and candidate["outcome"] == ("representable_candidate" if representable else "unresolved_roles"),
                "Misclassified unresolved signature")
        require(candidate["legacy_concept_ids"] == item["legacy_concept_ids"] and
                candidate["source_loci"] == item["source_loci"] and
                candidate["subject_binding"] == bridge["subject_binding"], "Lost source or legacy metadata")
        nodes.append({"id": node_id, "kind": "action", "label": item["label_en"]})
        name_to_key.setdefault(k[1], []).append(deepcopy(key))
        for old in item["legacy_concept_ids"]:
            require(isinstance(old, str) and old.strip(), "Invalid legacy identifier")
            legacy.setdefault(old, []).append(deepcopy(key))
        for param in bridge["parameters"]:
            if param["ref_kind"] is None:
                require(bool(param.get("unresolved_reason")), "Missing unresolved reason")
                missing.append({"kind": deepcopy(key), "role": param["role"],
                                "reason": param["unresolved_reason"], "source_loci": deepcopy(item["source_loci"])})
        rows.append({
            "nodeId": node_id,
            "kindKey": deepcopy(key),
            "definitionDigest": deepcopy(definition["digest"]),
            "orderedRoles": deepcopy(roles),
            "status": "representable_candidate" if representable else "unresolved_roles",
            "sourceLoci": deepcopy(candidate["source_loci"]),
            "legacyConceptIds": deepcopy(item["legacy_concept_ids"]),
            "subjectBinding": candidate["subject_binding"],
            "labelAr": item["label_ar"],
            "profileAdmitted": False, "authorityGranted": False, "judgmentIssued": False,
        })
    require(missing == catalogue["unresolved_role_worklist"], "Lost explicit unresolved role worklist")
    require(catalogue["normalization_cases"] == reference["normalization_cases"],
            "Lost normalization cases")
    require(catalogue["identity_layers"] == reference["identity_layers"], "Lost identity layers")
    normalization = []
    for case in reference["normalization_cases"]:
        k = case["proposed_kind_ids"]
        require(all(x in name_to_key and len(name_to_key[x]) == 1 for x in k),
                "Unknown/ambiguous normalization target")
        normalization.append({"original": deepcopy(case), "candidateKeys": [name_to_key[x][0] for x in k],
                              "meaning": "candidate-normalization-only; qualifications and target sorts retained"})
    validate_registry(nodes, [])
    return {
        "schemaVersion": 1,
        "nodes": nodes,
        "edges": [],
        "actions": rows,
        "legacyCandidates": legacy,
        "normalizationWorklist": normalization,
        "unresolvedRoleWorklist": missing,
        "identityLayers": deepcopy(reference["identity_layers"]),
        "authorityGranted": False,
        "sourceCorrespondence": "unreviewed",
        "scope": "structural candidate-kind index; no target occurrence, subject binding, question answer or admission",
    }


def build_index(upstream):
    reference, wire, evidence = load_inputs(upstream)
    catalogue = wire.candidate_catalogue(reference)
    result = adapt_catalogue(reference, catalogue, wire)
    return {**result, "upstreamRevision": REVISION, "inputIdentity": evidence}


def resolve_mappings(index, nodes, edges, mappings):
    """Match explicit local action claims to exact structural definitions.

    Match keys, full version/digest and ordered roles, never labels. Multiple
    distinct mappings for one node remain alternatives. No question, answer,
    authority or target-occurrence fields are accepted in this contract.
    The index argument must come from build_index (or a synthetic test fixture).
    """
    validate_registry(nodes, edges)
    node_kinds = {node["id"]: node["kind"] for node in nodes}
    entries = {exact_key(row["kindKey"]): row for row in index["actions"]}
    require(len(entries) == len(index["actions"]), "Nonunique index keys")
    outputs = {node["id"]: [] for node in nodes if node["kind"] == "action"}
    seen = set()
    for mapping in mappings:
        require(type(mapping) is dict and set(mapping) ==
                {"nodeId", "kindKey", "definitionDigest", "orderedRoles", "witness"}, "Invalid mapping fields")
        node_id = mapping["nodeId"]
        require(node_kinds.get(node_id) == "action", "Mapping endpoint must be a local action")
        key = exact_key(mapping["kindKey"])
        require((node_id, key) not in seen, "Duplicate local mapping")
        seen.add((node_id, key))
        require(key in entries, "Unknown or stale act definition")
        candidate = entries[key]
        expected = candidate["definitionDigest"]
        require(type(mapping["definitionDigest"]) is list and len(mapping["definitionDigest"]) == 32 and
                all(type(x) is int and 0 <= x <= 255 for x in mapping["definitionDigest"]) and
                mapping["definitionDigest"] == expected, "Definition digest mismatch")
        checked_roles(mapping["orderedRoles"])
        require(mapping["orderedRoles"] == candidate["orderedRoles"], "Exact ordered role signature required")
        require(isinstance(mapping["witness"], str) and mapping["witness"].strip(), "Missing mapping witness")
        outputs[node_id].append({"candidate": deepcopy(candidate), "mappingWitness": mapping["witness"],
                                 "witnessAuthenticated": False})
    results = []
    for node_id, values in outputs.items():
        values.sort(key=lambda v: exact_key(v["candidate"]["kindKey"]))
        outcome = ("unmapped" if not values else "alternatives_unresolved" if len(values) > 1 else
                   values[0]["candidate"]["status"])
        results.append({"nodeId": node_id, "outcome": outcome, "candidates": values,
                        "sourceCorrespondence": "unreviewed", "authorityGranted": False})
    return sorted(results, key=lambda row: row["nodeId"])


def project_pinned_mappings(upstream, nodes, edges, mappings):
    return resolve_mappings(build_index(upstream), nodes, edges, mappings)


def summary(index):
    rows = index["actions"]
    return {
        "schemaVersion": 1, "upstreamRevision": index["upstreamRevision"], "inputIdentity": index["inputIdentity"],
        "counts": {"candidateActions": len(rows), "representableCandidates": sum(r["status"] == "representable_candidate" for r in rows),
                   "unresolvedKinds": sum(r["status"] == "unresolved_roles" for r in rows),
                   "unresolvedRoleSlots": len(index["unresolvedRoleWorklist"]),
                   "legacyIdentityCount": len(index["legacyCandidates"]),
                   "legacyMultiCandidateIds": sum(len(v) > 1 for v in index["legacyCandidates"].values()),
                   "normalizationCases": len(index["normalizationWorklist"]),
                   "normalizationWithoutActTarget": sum(not r["candidateKeys"] for r in index["normalizationWorklist"])},
        "legacyAlternatives": {key: values for key, values in index["legacyCandidates"].items() if len(values) > 1},
        "representableKindKeys": [r["kindKey"] for r in rows if r["status"] == "representable_candidate"],
        "indexSha256": sha(canonical(index)), "sourceCorrespondence": "unreviewed", "authorityGranted": False,
        "scope": index["scope"],
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--upstream", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--check-summary", type=Path)
    args = p.parse_args()
    pin = strict_json((ROOT / "upstream-lock.json").read_bytes())["canonicalIDA"]
    require(pin["revision"] == REVISION, "Upstream lock revision mismatch")
    index = build_index(args.upstream)
    result = summary(index)
    if args.check_summary:
        require(strict_json(args.check_summary.read_bytes()) == result, "Exact summary mismatch")
    args.out.mkdir(parents=True, exist_ok=True)
    for name, data in (("canonical-act-index.json", index), ("canonical-act-summary.json", result)):
        (args.out / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(result["counts"], sort_keys=True))
    print("Structural candidate correspondence only; no actual subject, occurrence, ruling or admission")


if __name__ == "__main__":
    main()
