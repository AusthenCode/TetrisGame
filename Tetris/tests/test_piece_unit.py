"""Unit tests for piece movement and placement calculations."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import tetris2_run as game


class TestPieceUnit(unittest.TestCase):
    def setUp(self):
        game.initialize(20, 10)
        game.make_figure(3, 0)

    def test_landing_y_places_piece_on_the_board_bottom(self):
        landing = game.landing_y(game.Figures[game.Type][game.Rotation])
        self.assertGreater(landing, 0)
        self.assertLessEqual(landing, game.Height - 1)

    def test_landing_y_stops_above_occupied_cells(self):
        game.Field[10] = [1] * game.Width
        landing = game.landing_y(game.Figures[game.Type][game.Rotation])
        self.assertLess(landing, 10)

    def test_move_left_respects_the_board_boundary(self):
        game.Type = 3
        game.Rotation = 1
        game.ShiftX = 0
        game.go_side(-1)
        self.assertEqual(game.ShiftX, 0)

    def test_move_right_respects_the_board_boundary(self):
        game.ShiftX = game.Width - 1
        game.go_side(1)
        self.assertEqual(game.ShiftX, game.Width - 1)

    def test_rotation_changes_rotation_once(self):
        original = game.Rotation
        game.rotate()
        if len(game.Figures[game.Type]) > 1:
            self.assertEqual(game.Rotation, (original + 1) % len(game.Figures[game.Type]))
        else:
            self.assertEqual(game.Rotation, original)

    def test_hard_drop_freezes_piece_on_the_board(self):
        game.go_space()
        self.assertTrue(any(cell > 0 for row in game.Field for cell in row))


if __name__ == "__main__":
    unittest.main()
