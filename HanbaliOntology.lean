import Usul.Typing.IDAActRegistry

/-!
Provisional structural projection of an explicitly proposed local ontology
mapping. The canonical IDA definition and ordered role types are reused.
This interface neither creates an Envelope nor admits a judgment.
-/
namespace Hanbali.Ontology

open Usul.IDA
open Usul.IDA.ActRegistry

structure MappingClaim where
  key : KindKey
  digest : List Nat
  roles : List RoleSpec
  deriving DecidableEq

/-- No inferred sorts: return parameters only for an exact resolved signature
    in a globally unique, well-shaped supplied registry. -/
def project (r : Registry) (c : MappingClaim) : Option (List Parameter) :=
  if r.Unique ∧ r.Shaped then
    match matchingDefinitions r c.key with
    | [d] =>
      if c.digest = d.digest ∧ c.roles = d.roles then resolveRoles d.roles else none
    | _ => none
  else none

theorem project_iff (r : Registry) (c : MappingClaim) (ps : List Parameter) :
    project r c = some ps ↔
      r.Unique ∧ r.Shaped ∧
      ∃ d, matchingDefinitions r c.key = [d] ∧ c.digest = d.digest ∧
        c.roles = d.roles ∧ resolveRoles d.roles = some ps := by
  by_cases hv : r.Unique ∧ r.Shaped
  · cases hm : matchingDefinitions r c.key with
    | nil => simp [project, hv, hm]
    | cons d ds =>
      cases ds with
      | nil =>
        by_cases he : c.digest = d.digest ∧ c.roles = d.roles
        · simp [project, hv, hm, he]
        · simp [project, hv, hm, he]
          intro hd hr
          exact False.elim (he ⟨hd, hr⟩)
      | cons d' rest => simp [project, hv, hm]
  · simp [project, hv]
    intro hu hs
    exact False.elim (hv ⟨hu, hs⟩)

theorem project_preserves_roles {r : Registry} {c : MappingClaim} {ps : List Parameter}
    (h : project r c = some ps) :
    c.roles = ps.map (fun p => (⟨p.role, some p.kind⟩ : RoleSpec)) := by
  rcases (project_iff r c ps).mp h with ⟨_, _, d, _, _, hr, hp⟩
  exact hr.trans (resolved_roles_exact hp)

theorem project_unknown_role_rejected {r : Registry} {c : MappingClaim}
    {role : RoleSpec} (hm : role ∈ c.roles) (hu : role.kind = none)
    (ps : List Parameter) : project r c ≠ some ps := by
  intro h
  rw [project_preserves_roles h] at hm
  rcases List.mem_map.mp hm with ⟨p, _, he⟩
  have hk := congrArg RoleSpec.kind he
  simp [hu] at hk

theorem project_conflict_rejected (r : Registry) (c : MappingClaim)
    (h : ¬ r.Unique) : project r c = none := by
  simp [project, h]

#print axioms project_iff
#print axioms project_preserves_roles
#print axioms project_unknown_role_rejected
#print axioms project_conflict_rejected

end Hanbali.Ontology
