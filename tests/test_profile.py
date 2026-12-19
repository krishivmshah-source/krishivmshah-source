from __future__ import annotations

import unittest

from scripts.render_profile import build_projects_svg, build_readme


class TestProfileStatus(unittest.TestCase):
    def test_renders_svg_and_readme(self) -> None:
        svg = build_projects_svg({"aegis-ops": "2026-12-19"}, "2026-12-19")
        md = build_readme()
        self.assertIn("<svg", svg)
        self.assertIn("aegis-ops", svg)
        self.assertIn("baremetal-int4", md)


if __name__ == "__main__":
    unittest.main()
