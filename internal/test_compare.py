import sys
import unittest

# Import the function from run_tests.py.
# Adjust the path so we can import it.
sys.path.append('internal')
from run_tests import compare_outputs

class TestCompareOutputs(unittest.TestCase):
    def test_exact_match(self):
        expected = "foo: bar\n"
        actual = "foo: bar\n"
        diff = compare_outputs(expected, actual, "exp", "act")
        self.assertEqual(diff, [])

    def test_guid_match(self):
        expected = "app: my-app-{Guid}\n"
        actual = "app: my-app-abc123XYZ\n"
        diff = compare_outputs(expected, actual, "exp", "act")
        self.assertEqual(diff, [])

    def test_guid_mismatch_prefix(self):
        expected = "app: my-app-{Guid}\n"
        actual = "app: other-app-abc123XYZ\n"
        diff = compare_outputs(expected, actual, "exp", "act")
        self.assertNotEqual(diff, [])

    def test_guid_complex(self):
        expected = "  annotations:\n    k8s.score.dev/resource-guid: {Guid}\n"
        actual = "  annotations:\n    k8s.score.dev/resource-guid: 8f7d3a21\n"
        diff = compare_outputs(expected, actual, "exp", "act")
        self.assertEqual(diff, [])

    def test_guid_escaped_chars_in_regex(self):
        # Brackets in line that are NOT {Guid}
        expected = "data: {key: val, id: {Guid}}\n"
        actual = "data: {key: val, id: 12345}\n"
        diff = compare_outputs(expected, actual, "exp", "act")
        self.assertEqual(diff, [])

if __name__ == '__main__':
    unittest.main()
