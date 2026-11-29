"""Regression checks for packaging and publishing the Academy workbook."""

from html.parser import HTMLParser
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import urljoin
from zipfile import ZipFile

from validate_static_site import ROOT, public_files


WORKBOOK = Path("phase-3-what-you-are-evaluating/rag-evaluation/rag_test_cases.xlsx")
ROUTE = "/" + WORKBOOK.as_posix()
HOST = "https://llmacademy.testneural.in"
DEPLOYMENT_GUIDE = ROOT / "docs/DEPLOYMENT.md"
SERVING_COPY = Path("docs") / WORKBOOK


class Downloads(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "a" and "download" in attributes:
            self.links.append(attributes["href"])


class WorkbookRouteTests(unittest.TestCase):
    def test_homepage_download_resolves_to_the_exact_public_route(self):
        homepage = Downloads()
        homepage.feed((ROOT / "docs/index.html").read_text(encoding="utf-8"))
        for entry in ("/", "/index.html"):
            with self.subTest(entry=entry):
                links = [urljoin(HOST + entry, target) for target in homepage.links]
                self.assertEqual(links.count(HOST + ROUTE), 1)

    def test_release_stage_preserves_the_allowlisted_workbook_bytes(self):
        self.assertEqual([path for path in public_files() if path.suffix == ".xlsx"], [WORKBOOK])
        with TemporaryDirectory() as temporary:
            stage = Path(temporary)
            run = subprocess.run(
                [sys.executable, str(ROOT / "scripts/validate_static_site.py"), "--stage", str(stage)],
                cwd=ROOT, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(run.returncode, 0, run.stderr)
            copy = stage / WORKBOOK
            self.assertEqual(copy.read_bytes(), (ROOT / WORKBOOK).read_bytes())
            self.assertFalse((stage / "docs" / WORKBOOK).exists())
            with ZipFile(copy) as archive:
                self.assertIsNone(archive.testzip())
                self.assertIn("xl/workbook.xml", archive.namelist())

    def test_publish_step_creates_and_refreshes_the_exact_serving_copy(self):
        guide = DEPLOYMENT_GUIDE.read_text(encoding="utf-8")
        section = guide.split("## Publish the RAG workbook\n", 1)[1]
        commands = section.split("```bash\n", 1)[1].split("```", 1)[0]
        approved = (ROOT / WORKBOOK).read_bytes()
        with TemporaryDirectory() as temporary:
            checkout = Path(temporary)
            source = checkout / WORKBOOK
            source.parent.mkdir(parents=True)
            source.write_bytes(approved)
            public = checkout / SERVING_COPY
            for attempt in ("first publish", "refresh"):
                with self.subTest(attempt=attempt):
                    run = subprocess.run(
                        ["bash", "-s"], input=commands,
                        env={**os.environ, "app": str(checkout)},
                        capture_output=True, text=True, timeout=30,
                    )
                    self.assertEqual(run.returncode, 0, run.stderr)
                    self.assertEqual(public.read_bytes(), approved)
                    self.assertEqual(public.stat().st_mode & 0o777, 0o644)
                    self.assertEqual(list(public.parent.iterdir()), [public])
                    if attempt == "first publish":
                        public.write_bytes(b"stale deployed copy")

    def test_git_ignores_only_the_generated_workbook_location(self):
        for candidate, expected in ((SERVING_COPY, 0), (WORKBOOK, 1),
                                    (SERVING_COPY.with_name("another.xlsx"), 1)):
            with self.subTest(candidate=candidate):
                run = subprocess.run(
                    ["git", "check-ignore", "--no-index", "--quiet", "--", str(candidate)],
                    cwd=ROOT, capture_output=True, text=True, timeout=10,
                )
                self.assertEqual(run.returncode, expected, run.stderr)


if __name__ == "__main__":
    unittest.main()
