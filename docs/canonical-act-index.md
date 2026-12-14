# Canonical ACT-01 candidate-kind crosswalk

This is the first automated increment of [HB-F03](https://github.com/larsbx/hanbali-juristic-ontology/issues/1), reusing the actual upstream
[ACT-01 act registry](https://github.com/larsbx/usul-al-fiqh-deontic-circuits/blob/6df5be0b5d12bd36a0696a9052fc90b9b08e28e9/docs/research/ida-act-registry.md).
No new legal-answer carrier, canonical act catalogue or source admission
system is defined.

## Exact input and output

The adapter checks five exact upstream Git blob identities, then executes
the pinned upstream `formal/ida-act-registry-wire.py`'s actual
`candidate_catalogue` and `definition` functions on the existing
`corpus/proposals/fiqh-acts/reference.json`. The full input hashes, counts and
deterministic index digest are recorded in the
[summary](../evidence/canonical-act-summary.json).

| Structural finding | Count |
|---|---:|
| Candidate action nodes | 34 |
| Structurally representable candidate signatures | 1 |
| Kinds with unresolved roles | 33 |
| Explicit unresolved role slots | 64 |
| Legacy IDs with multiple candidate kinds | 1 |
| Normalization cases | 12 |
| Normalization cases without an act target | 4 |

Only the restricted `transfer.pay_zakat` candidate has a resolved role
signature; this does not establish any actual transfer, obligation, validity,
ruling or source admission. The legacy `wakala.wakala` ID retains both
`agency.appoint` and `agency.revoke`; no first-match rule chooses one.
Normalization cases retain the original qualifications and unresolved target
sorts, including reported invalidity and the succession/entitlement/distribution
distinction. The generated ontology has action nodes but no invented scope or
authority edges.

A local node identifier is a deterministic digest of the exact versioned
upstream key; the full key is retained and finite-index collisions are rejected.
An explicit local mapping must supply the local action ID, complete versioned
kind key, exact definition digest, ordered named role/sort list, and a
provisional witness reference. The adapter rejects stale keys, digest
mismatches, same-sort role swaps, invented unresolved sorts, duplicate mapping
rows and non-action endpoints. Identical labels never imply equality. Multiple
distinct claims for one local action remain alternative candidates. No question,
answer, occurrence or authority field is accepted by this mapping contract.

## Native Lean proof and actual finite replay

`HanbaliOntology.lean` imports canonical `Usul.Typing.IDAActRegistry` and
uses its actual `Registry`, `KindKey`, `RoleSpec`, `Parameter` and
`resolveRoles` types/functions. The four local theorems establish:

- `project_iff`: exact structural projection iff the supplied registry is
  globally unique and shaped, the matching definitions are exactly one row,
  the digest and complete ordered roles match, and the upstream role
  resolver returns the parameters.
- `project_preserves_roles`: every returned parameter list has precisely the
  claimed named roles and sorts in the original order.
- `project_unknown_role_rejected`: an unresolved role cannot yield a resolved signature.
- `project_conflict_rejected`: a nonunique registry cannot yield a projection.

These are mathematical structural claims, not actual source admission. The
Lean digest is a supplied exact pin; actual SHA-256 recomputation is performed
by the host wire adapter, not proved by this theorem.

The generator uses the real candidate catalogue to instantiate all 34
definitions in Lean. Executable `#guard` controls compare all 34 projections
with the upstream catalogue's expected outcomes, check two registry conditions,
and reject six additional mutations (same-sort role swap, wrong digest, stale
version, invented unresolved sort, duplicate and missing registry). These are
finite executable checks, distinct from the four kernel-checked theorems.
The receipt audit requires the exact four named endpoints and allows only
`propext` and `Quot.sound`. Missing, duplicate, forged and forbidden receipts
and missing replay markers fail.

## Reproduction

After checkout of the exact upstream revision into a read-only source
directory, from this repository:

```sh
UPSTREAM_CHECKOUT=/path/to/upstream python3 -m unittest discover -s tests -v
python3 canonical_act_index.py --upstream /path/to/upstream --out build/ontology-index \
  --check-summary evidence/canonical-act-summary.json
python3 generate_catalogue_checks.py --upstream /path/to/upstream \
  --out build/ontology-index/HanbaliOntologyReplay.lean
```

From that pinned upstream's `formal/lean`, run
`lake build Usul.Typing.IDAActRegistry` then
`lake env lean -DwarningAsError=true /absolute/path/to/HanbaliOntologyReplay.lean`.
Run `python3 audit_replay.py` on the captured output.

Local evidence: 23 Python tests, four Lean endpoints and all 42 executable
guards passed using the retained local copy of the pinned Lean imports and
Lean 4.34.1. Five inputs were independently matched to their exact remote Git
blobs. The local path replay is not a fresh hosted Git checkout. CI repeats
the pinned-source, cold selected-import build, strict replay and receipt audit.
No actual local juristic concept has been source-authenticated by the crosswalk;
the local mapping examples are synthetic. No legal judgment or authority is
produced, and qualified interpretation, actual subject/occurrence identity
and final source authentication remain open until the Alpha review gate.

## Coordinator handoff

The [ontology worker reports](../evidence/ontology-worker-reports.json) bind
acquire, extract, model, prove and replay artifacts to the exact coordinator
plan. Every report is explicitly partial: structural results are checked but
source and full semantic correspondence remain open; hosted acceptance is
not asserted. The [combined handoff evidence](../evidence/ontology-worker-handoff.json)
also replays the previous corpus PR's exact two partial reports without
altering their artifact paths or predecessor digests. Seven candidate jobs
are reported, and the corpus-model and provisional ontology-integration
jobs are ready in that snapshot. If predecessor evidence changes, replay
the downstream packet instead of silently rewriting receipt identities.
No release is authorized.
