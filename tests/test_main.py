import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("project_main", ROOT / "main.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class CoreTests(unittest.TestCase):
    def test_self_test_suite(self):
        module.self_test()

if __name__ == "__main__":
    unittest.main()
