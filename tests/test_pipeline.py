import tempfile
import unittest
from pathlib import Path

from engine.pipeline import run_pipeline


class PipelineTests(unittest.TestCase):
    def test_pipeline_generates_blog_artifact_and_static_site(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "content" / "templates").mkdir(parents=True)
            (repo / "content" / "topics.yaml").write_text(
                """
topics:
  - title: How to build an AI search content engine
    slug: ai-search-content-engine
    primary_keyword: AI search content engine
    audience: B2B marketing leaders
    intent: educational
    status: pending
""".strip(),
                encoding="utf-8",
            )
            (repo / "brand.yaml").write_text(
                """
brand:
  name: ExampleCo
  category: B2B software
  audience: B2B marketing leaders
  voice:
    - direct
    - useful
    - specific
  forbidden_terms:
    - revolutionary
    - cutting-edge
""".strip(),
                encoding="utf-8",
            )

            result = run_pipeline(repo)

            article = repo / "site" / "published" / "ai-search-content-engine.html"
            index = repo / "site" / "dist" / "index.html"
            self.assertEqual(result["slug"], "ai-search-content-engine")
            self.assertTrue(article.exists())
            self.assertTrue(index.exists())
            html = article.read_text(encoding="utf-8")
            self.assertIn("What is an AI search content engine?", html)
            self.assertIn("TL;DR", html)
            self.assertIn("FAQ", html)
            self.assertIn("application/ld+json", html)
            self.assertNotIn("revolutionary", html.lower())

    def test_pipeline_fails_quality_gate_when_forbidden_terms_are_generated(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "content" / "templates").mkdir(parents=True)
            (repo / "content" / "topics.yaml").write_text(
                """
topics:
  - title: Revolutionary content engine
    slug: revolutionary-content-engine
    primary_keyword: content engine
    audience: marketers
    intent: educational
    status: pending
""".strip(),
                encoding="utf-8",
            )
            (repo / "brand.yaml").write_text(
                """
brand:
  name: ExampleCo
  category: B2B software
  audience: marketers
  forbidden_terms:
    - revolutionary
""".strip(),
                encoding="utf-8",
            )

            result = run_pipeline(repo)

            self.assertFalse(result["quality"]["passed"])
            self.assertTrue(any("forbidden term" in item.lower() for item in result["quality"]["issues"]))

    def test_json_ld_escapes_script_terminators_from_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "content").mkdir()
            (repo / "content" / "topics.yaml").write_text(
                """
topics:
  - title: </script><script>alert(1)</script>
    primary_keyword: </script><script>alert(2)</script>
    audience: buyers
    status: pending
""".strip(),
                encoding="utf-8",
            )
            (repo / "brand.yaml").write_text(
                "brand:\n  name: </script><script>alert(3)</script>\n",
                encoding="utf-8",
            )

            result = run_pipeline(repo)
            article = repo / "site" / "published" / "script-script-alert-1-script.html"
            self.assertTrue(result["quality"]["passed"])
            rendered = article.read_text(encoding="utf-8")
            self.assertNotIn("</script><script>", rendered)
            self.assertIn("\\u003c/script\\u003e", rendered)

    def test_topic_slug_cannot_escape_published_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "content").mkdir()
            (repo / "content" / "topics.yaml").write_text(
                "topics:\n  - title: Example\n    slug: ../dist/attacker\n    status: pending\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "Topic slug"):
                run_pipeline(repo)
            self.assertFalse((repo / "site" / "dist" / "attacker.html").exists())


if __name__ == "__main__":
    unittest.main()
