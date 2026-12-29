"""Tests for the Python tree logic. Run: python3 -m unittest discover tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import christmas_tree as tree


def all_cells(grid):
    return [cell for row in grid for cell in row if cell is not None]


class TestTreeShape(unittest.TestCase):
    def setUp(self):
        self.grid = tree.make_tree(42)

    def test_grid_size(self):
        # star + foliage + 3 trunk rows + ground
        self.assertEqual(len(self.grid), 1 + tree.ROWS + 3 + 1)
        for row in self.grid:
            self.assertEqual(len(row), tree.WIDTH)

    def test_star_on_top_center(self):
        star = self.grid[0][tree.CENTER]
        self.assertIsNotNone(star)
        self.assertEqual(star["kind"], "star")
        self.assertEqual(star["ch"], "★")

    def test_trunk_at_bottom_center(self):
        trunk_row = self.grid[1 + tree.ROWS]
        kinds = [c["kind"] for c in trunk_row if c is not None]
        self.assertEqual(kinds, ["trunk", "trunk", "trunk"])

    def test_rows_get_wider_downwards_in_tier(self):
        widths = [tree.row_half_width(r) for r in range(6)]
        self.assertEqual(widths, sorted(widths))
        self.assertGreater(widths[-1], widths[0])

    def test_bottom_row_fits_width(self):
        half = tree.row_half_width(tree.ROWS - 1)
        self.assertLessEqual(tree.CENTER + half, tree.WIDTH - 1)
        self.assertGreaterEqual(tree.CENTER - half, 0)

    def test_deterministic_seed(self):
        again = tree.make_tree(42)
        self.assertEqual(
            [(c["ch"], c["kind"]) for c in all_cells(self.grid)],
            [(c["ch"], c["kind"]) for c in all_cells(again)],
        )

    def test_different_seed_different_decorations(self):
        other = tree.make_tree(7)
        self.assertNotEqual(
            [(c["ch"], c["kind"]) for c in all_cells(self.grid)],
            [(c["ch"], c["kind"]) for c in all_cells(other)],
        )

    def test_has_all_decoration_kinds(self):
        kinds = {c["kind"] for c in all_cells(self.grid)}
        for expected in ("leaf", "snow", "light", "star", "trunk"):
            self.assertIn(expected, kinds)
        self.assertTrue(
            kinds & {"ornament_red", "ornament_gold"},
            "tree should have at least one ornament",
        )


class TestGrowthStages(unittest.TestCase):
    def test_stage_order(self):
        self.assertEqual(tree.visible_kinds(0.0), set())
        self.assertIn("trunk", tree.visible_kinds(0.05))
        self.assertNotIn("star", tree.visible_kinds(0.5))
        self.assertIn("snow", tree.visible_kinds(0.6))
        self.assertIn("light", tree.visible_kinds(0.7))
        self.assertIn("ornament_red", tree.visible_kinds(0.85))
        self.assertIn("star", tree.visible_kinds(1.0))

    def test_foliage_rows_monotonic(self):
        shown = [tree.foliage_rows_shown(p / 20) for p in range(21)]
        self.assertEqual(shown, sorted(shown))
        self.assertEqual(shown[0], 0)
        self.assertEqual(shown[-1], tree.ROWS)

    def test_render_final_contains_star_and_trunk(self):
        text = tree.render(tree.make_tree(42), 1.0, 0, colour=False)
        self.assertIn("★", text)
        self.assertIn("█", text)

    def test_render_early_has_no_star(self):
        text = tree.render(tree.make_tree(42), 0.3, 0, colour=False)
        self.assertNotIn("★", text)

    def test_progress_outside_range_is_clamped(self):
        self.assertEqual(tree.visible_kinds(-1.0), set())
        self.assertIn("star", tree.visible_kinds(2.0))
        self.assertEqual(tree.foliage_rows_shown(-1.0), 0)
        self.assertEqual(tree.foliage_rows_shown(2.0), tree.ROWS)
        self.assertEqual(tree.visible_kinds(float("nan")), set())
        self.assertEqual(tree.foliage_rows_shown(float("inf")), tree.ROWS)

    def test_progress_must_be_a_number(self):
        self.assertEqual(tree.clean_progress("half"), 0.0)
        self.assertEqual(tree.clean_progress(True), 0.0)
        self.assertEqual(tree.clean_progress(None), 0.0)

    def test_animate_rejects_bad_seconds(self):
        for bad in (0, -1, float("nan"), "6"):
            with self.assertRaises(ValueError):
                tree.animate(tree.make_tree(42), bad)

    def test_light_colour_changes_with_tick(self):
        cell = {"ch": "•", "kind": "light", "phase": 0}
        self.assertNotEqual(tree.cell_colour(cell, 0),
                            tree.cell_colour(cell, 1))


if __name__ == "__main__":
    unittest.main()
