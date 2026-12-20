"""Run without passwords, SSH or a DB. Never display generated credentials."""
import copy
from pathlib import Path
import sys
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from seed import new_values
from rotate import rotate

class VaultTest(unittest.TestCase):
    def test_unique_values_and_lengths(self):
        data = new_values()
        values = list(data["vault_linux"].values())
        self.assertEqual(len(values), 3)
        self.assertTrue(all(len(v["salt"]) == 16 and len(v["password"]) == 32 for v in values))
        self.assertEqual(len({v["salt"] for v in values}), 3)
        self.assertEqual(len({v["password"] for v in values}), 3)
        self.assertTrue(len(data["vault_db_app_password"]) == len(data["vault_db_read_password"]) == 48)
        self.assertTrue(data["vault_db_app_password"] != data["vault_db_read_password"])

    def test_linux_rotation_scope(self):
        data = new_values()
        before = copy.deepcopy(data)
        rotate(data, "vlstudent03")
        target = data["vault_linux"].pop("vlstudent03")
        old = before["vault_linux"].pop("vlstudent03")
        self.assertTrue(all(target[k] != old[k] for k in ("salt", "password")))
        self.assertTrue(data == before)

    def test_db_rotation_scope(self):
        for who, k in [("vlapp", "vault_db_app_password"), ("vlreader", "vault_db_read_password")]:
            data = new_values()
            before = copy.deepcopy(data)
            rotate(data, who)
            self.assertTrue(data.pop(k) != before.pop(k))
            self.assertTrue(data == before)

    def test_reject_admin_rotation(self):
        with self.assertRaises(KeyError):
            rotate(new_values(), "root")

    def test_yaml_and_sensitive_tasks(self):
        count = 0
        for path in (ROOT / "playbooks").rglob("*.yml"):
            body = yaml.safe_load(path.read_text())
            self.assertTrue(isinstance(body, list))
            for play in body:
                for task in [play] + play.get("tasks", []):
                    for module, args in task.items():
                        if not isinstance(args, dict):
                            continue
                        if "password" in args or "login_password" in args:
                            count += 1
                            self.assertIs(task.get("no_log"), True)
                            self.assertIs(task.get("diff"), False)
        self.assertGreaterEqual(count, 6)

if __name__ == "__main__":
    unittest.main(verbosity=2)
