"""Prove that check_live_copy.py passes a clean copy and fails each kind of bad copy."""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_live_copy.py")

PAGE = """<!DOCTYPE html>
<head>
{head}
</head>
<script>
localStorage.setItem("{prefix}" + KEY, "1");
const XAPI = {{
  endpoint: "{endpoint}", // address
  key: "{key}",
  secret: "{secret}",
}};
</script>
"""
NOINDEX = '<meta name="robots" content="noindex,nofollow">'
TEST_LRS = dict(endpoint="https://ai-basics-test.lrs.io/xapi/", key="test-key-1", secret="test-secret-1")
LIVE_LRS = dict(endpoint="https://ai-basics.lrs.io/xapi/", key="live-key-1", secret="live-secret-1")
PREVIEW = PAGE.format(head=NOINDEX, prefix="ai-basics-preview:", **TEST_LRS)


def live(head="", prefix="", **lrs):
    return PAGE.format(head=head, prefix=prefix, **{**LIVE_LRS, **lrs})


class CheckLiveCopy(unittest.TestCase):
    def run_check(self, page, preview=PREVIEW):
        with tempfile.TemporaryDirectory() as d:
            paths = [os.path.join(d, "index.html"), os.path.join(d, "preview.html")]
            for path, text in zip(paths, (page, preview)):
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
            r = subprocess.run([sys.executable, SCRIPT, *paths], capture_output=True, text=True)
        return r.returncode, r.stdout

    def assert_fails(self, page, words):
        code, out = self.run_check(page)
        self.assertEqual(code, 1, out)
        self.assertIn(words, out)
        self.assertIn("FAILED: 1 problem", out)

    def test_clean_copy_passes(self):
        self.assertEqual(self.run_check(live())[0], 0)

    def test_empty_lrs_values_pass(self):
        self.assertEqual(self.run_check(live(endpoint="", key="", secret=""))[0], 0)

    def test_noindex_tag_fails(self):
        self.assert_fails(live(head=NOINDEX), "noindex tag")

    def test_noindex_tag_written_another_way_fails(self):
        self.assert_fails(live(head="<META content='NOINDEX' name='robots' />"), "noindex tag")

    def test_preview_prefix_fails(self):
        self.assert_fails(live(prefix="ai-basics-preview:"), "storage prefix")

    def test_test_endpoint_fails(self):
        self.assert_fails(live(endpoint=TEST_LRS["endpoint"]), "test LRS address")

    def test_test_key_fails(self):
        self.assert_fails(live(key=TEST_LRS["key"]), "test LRS key")

    def test_test_secret_fails(self):
        self.assert_fails(live(secret=TEST_LRS["secret"]), "test LRS secret")

    def test_unreadable_working_copy_does_not_pass(self):
        self.assertEqual(self.run_check(live(), preview="<html></html>")[0], 2)


if __name__ == "__main__":
    unittest.main()
