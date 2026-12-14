# Ontology contract v0.1

An identity is a namespaced string. A node has `id`, `kind`, and a nonempty `label`. The kinds in this initial profile are:

- action, fact, guard, scope, consequence, authority-role, profile.

Nodes are intentionally not interchangeable even when labels coincide. The vocabulary represents proposed distinctions, not automatically attested textual doctrine. Suggested scope constants are `scope:worship`, `scope:transactions` and `scope:unclassified`; they correspond through an adapter still to be proved to `some Usul.Domain.ibada`, `some Usul.Domain.ada`, and `none`. The full `Usul.IDA.Judgment.Scope` includes subject, target, context, time, profile and profile version: domain classification alone is not a full scope.

An edge has `from`, `relation`, `to`, and `witness` (a nonempty external reference). The preflight relation signatures are:

| Relation | Source kind | Target kind |
|---|---|---|
| has-scope-candidate | action | scope |
| guard-for | guard | action |
| state-fact-for | fact | guard |
| consequence-candidate-for | consequence | action |
| asserted-in-profile | action | profile |
| reviewed-by | profile | authority-role |

Edges are **candidates**, not authorizations. Witness existence/authenticity and profile coverage remain obligations external to structural preflight. An authority *role* is not a grant or attestation. The initial protocol excludes automatic equality and precedence edges: these require reviewed source bindings and a semantics proving substitution or defeat sound.

The [canonical ACT-01 crosswalk](canonical-act-index.md) adds an independent exact versioned-kind/ordered-role projection for local action mappings. This structurally checked candidate mapping creates neither a full IDA scope nor an admitted judgment; its source meaning remains unreviewed.
