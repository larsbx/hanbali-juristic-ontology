# Hanbali juristic ontology

A small, typed vocabulary and stable identifier registry for the formalization programme. This is a shared **data contract**, not a lexicon that resolves juristic disagreement or a claim of an exhaustive school ontology.

The [canonical ACT-01 adapter](docs/canonical-act-index.md) now constructs the 34 existing candidate-action definitions through the pinned upstream wire, with all unresolved role slots, normalization cases and ambiguous legacy mappings intact. Four Lean structural endpoints and independent finite catalogue controls check the role projection without admission.

## Design

- Separate *action*, *fact*, *guard*, *scope*, *authority role*, *legal consequence* and *interpretation profile* identities.
- A term's localized labels are descriptive, not an identity proof.
- Keep normative status and legal validity distinct. The actual normative ruling carrier is provided by [existing IDA](https://github.com/larsbx/usul-al-fiqh-deontic-circuits/tree/6df5be0b5d12bd36a0696a9052fc90b9b08e28e9), not recreated here.
- Reserve explicit unknown/contested states. Classification of a mixed or unfamiliar action may be unresolved; the action is not arbitrarily assigned to worship or transactions.
- Use provenance and review records for relationships, especially equivalences, priorities and school attribution. Registry membership alone proves none of these.

The executable registry and canonical candidate index cover structural roles rather than substantive legal judgments. Its validator checks identity uniqueness and relation endpoints/sorts; it does not check textual adequacy.

```sh
UPSTREAM_CHECKOUT=/path/to/pinned/upstream python3 -m unittest discover -s tests -v
```

See the [contract](docs/ontology-contract.md) and [obligations](docs/obligations.md). Consumers use the [shared kernel](https://github.com/larsbx/hanbali-formal-kernel/tree/e3ab076964f3ce3f98ce5a7fe93c9cf5b276e09e) for evidence-sensitive semantics.

## Canonical upstream

The [existing IDA implementation](https://github.com/larsbx/usul-al-fiqh-deontic-circuits/tree/6df5be0b5d12bd36a0696a9052fc90b9b08e28e9) is pinned in [upstream-lock.json](upstream-lock.json) at `6df5be0b5d12bd36a0696a9052fc90b9b08e28e9` (Lean 4.34.1). It already includes question-indexed judgments, source/derivation records, registry admission and Hadith modules. This repository adds a distinct research contract; it does not duplicate those definitions or claim independent Lean verification.
