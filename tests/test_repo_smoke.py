"""Repository smoke tests: wiring, docs hygiene, no machine paths or secrets patterns."""
import re, subprocess, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
TEXT = {".md", ".py", ".mjs", ".ps1", ".json", ".yaml", ".yml", ".mmd", ".sv", ".txt", ".example", ".gitignore"}

def text_files():
    for p in ROOT.rglob("*"):
        if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts and (p.suffix in TEXT or p.name.startswith(".")):
            yield p

class Smoke(unittest.TestCase):
    def test_no_machine_paths_or_ids(self):
        bad = re.compile(r"C:[\\/]+Users[\\/]+[A-Za-z0-9_.-]+|vhhoa|HERMES_CUSTOM_|@gmail\.com")
        self_name = Path(__file__).name
        hits = [f"{p.relative_to(ROOT)}: {m.group(0)}" for p in text_files() if p.name != self_name and p.name != "LICENSE"
                for m in [bad.search(p.read_text(encoding="utf-8", errors="ignore"))] if m]
        # the owner's public GitHub handle is intentionally public; allow it only in docs that name the repo URL
        # the public GitHub handle is allowed only inside github.com URLs
        hits = [h for h in hits if not (h.endswith("vhhoa") and "github.com/vhhoang2003" in
                (ROOT / h.split(":")[0]).read_text(encoding="utf-8")
                and not re.search(r"vhhoa(?!ng2003)", (ROOT / h.split(":")[0]).read_text(encoding="utf-8")))]
        self.assertEqual(hits, [])

    def test_relative_markdown_links_resolve(self):
        link = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)")
        broken = []
        for p in ROOT.rglob("*.md"):
            if ".git" in p.parts: continue
            for m in link.finditer(p.read_text(encoding="utf-8")):
                t = m.group(1)
                if t.startswith(("http", "mailto:")): continue
                if not (p.parent / t).resolve().exists(): broken.append(f"{p.relative_to(ROOT)} -> {t}")
        self.assertEqual(broken, [])

    def test_mermaid_files_start_with_known_keyword(self):
        ok = ("flowchart", "sequenceDiagram", "graph", "classDiagram", "stateDiagram")
        for p in (ROOT / "architecture").glob("*.mmd"):
            self.assertTrue(p.read_text(encoding="utf-8").lstrip().startswith(ok), p.name)

    def test_mermaid_fences_balanced_in_docs(self):
        for p in ROOT.rglob("*.md"):
            if ".git" in p.parts: continue
            self.assertEqual(p.read_text(encoding="utf-8").count("```") % 2, 0, str(p))

    def test_env_example_has_only_placeholders(self):
        for line in (ROOT / ".env.example").read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                v = line.split("=", 1)[1]
                self.assertTrue(v in ("replace-me",) or v.startswith(("http://127.0.0.1", "./")), line)

    def test_router_suite_passes(self):
        r = subprocess.run([sys.executable, str(ROOT / "src/browser-router/tests/test_router.py")], capture_output=True, text=True)
        self.assertIn("PASS 31/31", r.stdout)

    def test_gateway_suite_passes(self):
        r = subprocess.run([sys.executable, str(ROOT / "src/desktop-gateway/tests/test_gateway.py")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-500:])

    def test_demo_outputs_match_expected(self):
        for name in ("demo_router", "demo_gateway"):
            out = subprocess.run([sys.executable, str(ROOT / f"examples/{name}.py")], capture_output=True, text=True).stdout
            self.assertEqual(out.replace("\r\n", "\n"), (ROOT / f"examples/expected-output/{name}.txt").read_text().replace("\r\n", "\n"))

if __name__ == "__main__":
    unittest.main()
