import unittest

from audit_replay import audit, EXPECTED, MARKER


class AuditControls(unittest.TestCase):
    def test_exact_scope_and_mutations(self):
        lines = [f"'{name}' depends on axioms: [propext, Quot.sound]" for name in sorted(EXPECTED)]
        good = "\n".join(lines + [MARKER])
        audit(good)
        for bad in ("\n".join(lines[1:] + [MARKER]), good.replace("propext", "sorryAx"),
                    good + "\n" + lines[0], good.replace(MARKER, ""),
                    good + "\n'Forged' does not depend on any axioms"):
            with self.assertRaises(ValueError):
                audit(bad)


if __name__ == "__main__":
    unittest.main()
