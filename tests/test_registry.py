import unittest
from validate_registry import validate_registry

class RegistryControls(unittest.TestCase):
    def setUp(self):
        self.nodes = [
            {"id": "synthetic:a", "kind": "action", "label": "Example"},
            {"id": "synthetic:b", "kind": "guard", "label": "Example"},
            {"id": "scope:unclassified", "kind": "scope", "label": "Unknown"}
        ]
        self.edge = {"from": "synthetic:a", "relation": "has-scope-candidate",
                     "to": "scope:unclassified", "witness": "synthetic:control"}

    def test_homonym_does_not_merge(self):
        validate_registry(self.nodes, [self.edge])
        self.assertNotEqual(self.nodes[0]["id"], self.nodes[1]["id"])

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            validate_registry(self.nodes + [self.nodes[0]], [])

    def test_missing_and_mistyped_endpoints(self):
        for edge in (dict(self.edge, to="synthetic:ghost"), dict(self.edge, to="synthetic:b")):
            with self.assertRaises(ValueError):
                validate_registry(self.nodes, [edge])

    def test_blank_witness(self):
        with self.assertRaises(ValueError):
            validate_registry(self.nodes, [dict(self.edge, witness=" ")])

    def test_unapproved_equivalence(self):
        with self.assertRaises(ValueError):
            validate_registry(self.nodes, [dict(self.edge, relation="is-identical-to")])
