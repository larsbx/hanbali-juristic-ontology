import copy
import os
import tempfile
import unittest
from pathlib import Path

from canonical_act_index import (adapt_catalogue, build_index, load_inputs, project_pinned_mappings,
                                 resolve_mappings, strict_json, summary)


class ActIndexControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.upstream = Path(os.environ["UPSTREAM_CHECKOUT"])
        cls.index = build_index(cls.upstream)
        cls.reference, cls.wire, _ = load_inputs(cls.upstream)
        cls.catalogue = cls.wire.candidate_catalogue(cls.reference)

    def row(self, name):
        return next(r for r in self.index["actions"] if r["kindKey"]["symbol"]["name"] == name)

    def claim(self, name, node="local:action"):
        row = self.row(name)
        return {"nodeId": node, "kindKey": copy.deepcopy(row["kindKey"]),
                "definitionDigest": copy.deepcopy(row["definitionDigest"]),
                "orderedRoles": copy.deepcopy(row["orderedRoles"]), "witness": "synthetic:crosswalk-fixture"}

    def setUp(self):
        self.nodes = [{"id": "local:action", "kind": "action", "label": "Identical label"},
                      {"id": "local:homonym", "kind": "action", "label": "Identical label"},
                      {"id": "local:consequence", "kind": "consequence", "label": "Legal validity"}]

    def test_actual_catalogue_and_unresolved_counts(self):
        counts = summary(self.index)["counts"]
        self.assertEqual(counts["candidateActions"], 34)
        self.assertEqual(counts["representableCandidates"], 1)
        self.assertEqual(counts["unresolvedRoleSlots"], 64)
        self.assertEqual(counts["unresolvedKinds"], 33)
        self.assertFalse(self.index["authorityGranted"])
        self.assertEqual(len(self.index["edges"]), 0)

    def test_legacy_ambiguity_and_normalization_retained(self):
        alternatives = self.index["legacyCandidates"]["wakala.wakala"]
        self.assertEqual({k["symbol"]["name"] for k in alternatives}, {"agency.appoint", "agency.revoke"})
        invalid = next(r for r in self.index["normalizationWorklist"] if
                       r["original"]["legacy_concept_id"] == "buyu.bay_fasid")
        self.assertIn("reported_invalidity", invalid["original"]["required_qualifications"])
        inheritance = next(r for r in self.index["normalizationWorklist"] if
                           r["original"]["legacy_concept_id"] == "faraid.mirath")
        self.assertEqual(inheritance["candidateKeys"], [])
        self.assertIn("event", inheritance["original"]["unresolved_target_sorts"])

    def test_exact_mapping_only_not_homonymous_label(self):
        result = project_pinned_mappings(self.upstream, self.nodes, [], [self.claim("transfer.pay_zakat")])
        by_node = {r["nodeId"]: r for r in result}
        self.assertEqual(by_node["local:action"]["outcome"], "representable_candidate")
        self.assertEqual(by_node["local:homonym"]["outcome"], "unmapped")
        self.assertFalse(by_node["local:action"]["authorityGranted"])

    def test_unresolved_remains_unresolved(self):
        result = resolve_mappings(self.index, self.nodes, [], [self.claim("transaction.sale")])
        self.assertEqual(result[0]["outcome"], "unresolved_roles")
        self.assertFalse(result[0]["candidates"][0]["candidate"]["profileAdmitted"])

    def test_multiple_local_alternatives(self):
        result = resolve_mappings(self.index, self.nodes, [], [self.claim("agency.appoint"),
                                                                self.claim("agency.revoke")])
        self.assertEqual(result[0]["outcome"], "alternatives_unresolved")
        self.assertEqual(len(result[0]["candidates"]), 2)

    def test_stale_definition_version(self):
        claim = self.claim("transfer.pay_zakat")
        claim["kindKey"]["version"] += 1
        with self.assertRaises(ValueError):
            resolve_mappings(self.index, self.nodes, [], [claim])

    def test_invalid_boolean_version(self):
        claim = self.claim("transfer.pay_zakat")
        claim["kindKey"]["version"] = True
        with self.assertRaises(ValueError):
            resolve_mappings(self.index, self.nodes, [], [claim])

    def test_wrong_definition_digest(self):
        claim = self.claim("transfer.pay_zakat")
        claim["definitionDigest"][0] = (claim["definitionDigest"][0] + 1) % 256
        with self.assertRaises(ValueError):
            resolve_mappings(self.index, self.nodes, [], [claim])

    def test_same_sort_role_swap_rejected(self):
        claim = self.claim("transfer.pay_zakat")
        a, b, c = claim["orderedRoles"]
        self.assertEqual(a["kind"], b["kind"])
        claim["orderedRoles"] = [b, a, c]
        with self.assertRaises(ValueError):
            resolve_mappings(self.index, self.nodes, [], [claim])

    def test_unresolved_sort_cannot_be_invented(self):
        claim = self.claim("transaction.sale")
        next(r for r in claim["orderedRoles"] if r["kind"] is None)["kind"] = "asset"
        with self.assertRaises(ValueError):
            resolve_mappings(self.index, self.nodes, [], [claim])

    def test_question_and_consequence_not_action(self):
        claim = self.claim("transfer.pay_zakat")
        for altered in (dict(claim, nodeId="local:consequence"), dict(claim, question="validity"),
                        dict(claim, validity="sahih"), dict(claim, hukm="wajib")):
            with self.assertRaises(ValueError):
                resolve_mappings(self.index, self.nodes, [], [altered])

    def test_duplicate_and_missing_witness(self):
        claim = self.claim("transfer.pay_zakat")
        for mappings in ([claim, claim], [dict(claim, witness="")]):
            with self.assertRaises(ValueError):
                resolve_mappings(self.index, self.nodes, [], mappings)

    def test_forged_profile_status(self):
        reference = copy.deepcopy(self.reference)
        reference["proposals"][0]["ida_bridge"]["profile_admitted"] = True
        with self.assertRaises(ValueError):
            adapt_catalogue(reference, self.catalogue, self.wire)

    def test_rehashed_role_mutation_still_rejected(self):
        catalogue = copy.deepcopy(self.catalogue)
        d = catalogue["definitions"][12]
        roles = d["roles"]
        roles[0], roles[1] = roles[1], roles[0]
        d["digest"] = self.wire.definition_digest(d)
        catalogue["candidates"][12]["definition_digest"] = d["digest"]
        with self.assertRaises(ValueError):
            adapt_catalogue(self.reference, catalogue, self.wire)

    def test_lost_worklist_rejected(self):
        catalogue = copy.deepcopy(self.catalogue)
        catalogue["unresolved_role_worklist"].pop()
        with self.assertRaises(ValueError):
            adapt_catalogue(self.reference, catalogue, self.wire)

    def test_unpinned_loader_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            from canonical_act_index import PINS, WIRE
            root = Path(tmp)
            for path in PINS:
                (root/path).parent.mkdir(parents=True, exist_ok=True)
                (root/path).write_bytes((self.upstream/path).read_bytes())
            with (root/WIRE).open("ab") as handle:
                handle.write(b"\n# changed")
            with self.assertRaises(ValueError):
                build_index(root)

    def test_duplicate_json_keys(self):
        with self.assertRaises(ValueError):
            strict_json(b'{"kind":1,"kind":2}')


if __name__ == "__main__":
    unittest.main()
