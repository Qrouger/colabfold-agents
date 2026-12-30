"""Syntax-check the hand-written JavaScript the published site serves.

docs/ ships about 49,000 lines of hand-written JavaScript: five files the replay page
loads with <script src=...> and three inline blocks across the two pages. Nothing in
the suite parses any of it, so a typo in a 654-line page or a 29,000-line module is
only found by opening the site in a browser. The replay page is edited often and has
no other test.

Scope. The 864 generated payloads under docs/replay/text/ are left out on purpose.
They are 55 MB of `FULL("...",[ ... ])` message data emitted from one template, so
they carry the same shape as each other rather than hand-written logic, and checking
them spawns a node process each and takes the suite from 13 s to about 60 s. The
trade is deliberate: this guards the code people edit, not the data a script writes.

This is a parse check, not a behaviour check: it catches a page that cannot run at
all, and says nothing about whether it draws the right thing. The Python suite stays
the place for behaviour.

Skipped when node is not on PATH, so the suite still runs on a machine without it.
"""

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
NODE = shutil.which("node")
GENERATED = DOCS / "replay" / "text"  # emitted payloads, see the module docstring

# <script ...> ... </script>, keeping the attributes so src= blocks can be skipped.
SCRIPT = re.compile(r"<script([^>]*)>(.*?)</script\s*>", re.DOTALL | re.IGNORECASE)


def check(source, name):
    """node --check on source; return None when it parses, else the parser's message."""
    # A module and a script differ in what parses, so let the extension say which.
    module = "import " in source or "export " in source
    with tempfile.NamedTemporaryFile(
        "w", suffix=".mjs" if module else ".js", delete=False, encoding="utf-8"
    ) as f:
        f.write(source)
        path = f.name
    try:
        done = subprocess.run(
            [NODE, "--check", path], capture_output=True, text=True, timeout=60
        )
    finally:
        Path(path).unlink(missing_ok=True)
    if done.returncode == 0:
        return None
    # node prints the temporary path; the caller's name is the useful one.
    return (done.stderr or done.stdout).replace(path, name).strip()


@unittest.skipIf(NODE is None, "node is not on PATH")
class DocsScriptsParse(unittest.TestCase):
    def test_every_javascript_file_under_docs_parses(self):
        files = [p for p in sorted(DOCS.rglob("*.js")) if GENERATED not in p.parents]
        self.assertTrue(files, "expected docs/ to ship hand-written JavaScript files")
        for path in files:
            with self.subTest(file=str(path.relative_to(ROOT))):
                name = str(path.relative_to(ROOT))
                self.assertIsNone(check(path.read_text(encoding="utf-8"), name))

    def test_every_inline_script_in_the_docs_pages_parses(self):
        pages = sorted(DOCS.rglob("*.html"))
        self.assertTrue(pages, "expected docs/ to ship HTML pages")
        seen = 0
        for page in pages:
            name = str(page.relative_to(ROOT))
            html = page.read_text(encoding="utf-8")
            for i, (attrs, body) in enumerate(SCRIPT.findall(html)):
                if "src=" in attrs.lower() or not body.strip():
                    continue  # a referenced file is covered by the test above
                seen += 1
                with self.subTest(page=name, block=i):
                    self.assertIsNone(check(body, f"{name} inline script {i}"))
        self.assertTrue(seen, "expected at least one inline script in docs/")


if __name__ == "__main__":
    unittest.main()
