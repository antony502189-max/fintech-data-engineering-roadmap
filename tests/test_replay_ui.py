"""Optional offline UI smoke test for machines with Google Chrome on PATH."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from scripts.sync_replay import HTML

CHROME = shutil.which("google-chrome") or shutil.which("google-chrome-stable")
# This runs inside a temporary copy. The distributed page has no test controls.
CHECK = """
<script>
const find = id => document.getElementById(id);
function check(ok, label) { if (!ok) throw new Error(label); }
for (const [step, correct] of [1, 2, 0, 1].entries()) {
    check(document.querySelectorAll('tbody tr').length === 4, 'payment rows');
    check(find('cash').textContent === (step ? '$122.00' : '$97.00'), 'daily total');
    check(document.body.scrollWidth <= innerWidth, 'page width');
    const panel = document.querySelector('.panel');
    check(panel.scrollWidth <= panel.clientWidth + 1, 'panel width');
    find('cents').click();
    check(find('cash').textContent === (step ? '12200' : '9700'), 'cents');
    find('cents').click();
    const answers = find('choices').children;
    answers[(correct + 1) % 3].click();
    check(find('feedback').textContent.includes('Try again'), 'hint');
    answers[correct].click();
    check(find('progress').textContent.startsWith(String(step + 1)), 'answered');
    if (step < 3) find('advance').click();
}
check(!find('finish').hidden, 'completion');
find('reset').click();
check(find('finish').hidden && find('progress').textContent.startsWith('0'), 'reset');
document.body.dataset.test = 'passed';
</script>
"""


@unittest.skipUnless(CHROME, "Optional UI check requires google-chrome on PATH")
class ReplayUITests(unittest.TestCase):
    def test_mobile_and_desktop(self):
        for width in (360, 1280):
            with self.subTest(width=width), tempfile.TemporaryDirectory() as tmp:
                page = Path(tmp) / "check.html"
                page.write_text(HTML.read_text(encoding="utf-8").replace("</body>", CHECK + "</body>"),
                                encoding="utf-8")
                result = subprocess.run(
                    [CHROME, "--headless", "--disable-background-networking", "--disable-extensions",
                     "--no-first-run", f"--user-data-dir={tmp}/profile", f"--window-size={width},850",
                     "--dump-dom", page.as_uri()],
                    capture_output=True, encoding="utf-8", errors="replace", timeout=30,
                )
                self.assertEqual(result.returncode, 0, result.stderr[-1200:])
                self.assertIn('data-test="passed"', result.stdout.split("<main>")[0],
                              result.stderr[-1200:])
