"""Integration tests: check that tetris2_run.py and GameState work together.

These use the real game functions (break_lines, freeze, initialize, play_sound)
with the real GameState object. No game window is opened.
"""
import os
import unittest
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Run pygame without opening a window or using the speakers.
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import tetris2_run as game


class FakeSound:
    # Stands in for a pygame sound so we can count how many times it played.
    def __init__(self):
        self.times_played = 0

    def play(self):
        self.times_played += 1


class TestGameAndGameStateTogether(unittest.TestCase):
    def setUp(self):
        game.initialize(20, 10)
        game.make_figure(3, 0)
        if not game.Game.sound_on:
            game.Game.toggle_sound()

    def fill_row(self, row):
        game.Field[row] = [1] * game.Width

    def test_clearing_a_row_updates_score_and_lines(self):
        self.fill_row(19)
        game.break_lines()
        self.assertEqual(game.Game.lines, 1)
        self.assertEqual(game.Game.score, 1)
        # The full row is removed and the board keeps its size.
        self.assertEqual(len(game.Field), 20)
        self.assertNotIn([1] * game.Width, game.Field)

    def test_clearing_two_rows_at_once_gives_four_points(self):
        self.fill_row(18)
        self.fill_row(19)
        game.break_lines()
        self.assertEqual(game.Game.score, 4)

    def test_fifteen_lines_wins_the_game(self):
        for _ in range(15):
            self.fill_row(19)
            game.break_lines()
        self.assertEqual(game.Game.state, "won")
        self.assertEqual(game.Game.level, 3)

    def test_full_board_ends_the_game(self):
        # Fill every row except one column, so no line clears
        # and the next piece has no room to spawn.
        game.Field = [[1] * (game.Width - 1) + [0] for _ in range(game.Height)]
        game.ShiftY = 0
        game.freeze(game.Figures[game.Type][game.Rotation])
        self.assertEqual(game.Game.state, "gameover")

    def test_restart_resets_board_and_progress(self):
        self.fill_row(19)
        game.break_lines()
        game.Game.set_state("gameover")
        game.initialize(20, 10)
        self.assertEqual(game.Game.state, "start")
        self.assertEqual(game.Game.score, 0)
        self.assertTrue(all(cell == 0 for row in game.Field for cell in row))

    def test_sound_plays_when_on(self):
        sound = FakeSound()
        game.play_sound(sound)
        self.assertEqual(sound.times_played, 1)

    def test_no_sound_when_muted(self):
        sound = FakeSound()
        game.Game.toggle_sound()
        game.play_sound(sound)
        self.assertEqual(sound.times_played, 0)

    def test_missing_sound_does_not_crash(self):
        # This is the bug we fixed: a sound that failed to load is None.
        game.play_sound(None)

    def test_power_up_is_locked_until_ready(self):
        game.Field[19][5] = 1
        game.PowerUpReadyAt = 4
        game.Game.reset()
        game.use_power_up(game.pygame.K_1)
        self.assertEqual(game.Field[19][5], 1)
        self.assertEqual(game.PowerUpReadyAt, 4)

    def test_explosion_power_up_clears_the_landing_area(self):
        game.Game.add_cleared_lines(4)
        game.PowerUpReadyAt = 4
        game.ShiftX = 3
        game.ShiftY = 16
        game.Field[19][5] = 1
        game.use_power_up(game.pygame.K_1)
        self.assertEqual(game.Field[19][5], 0)
        self.assertEqual(game.PowerUpReadyAt, 20)

    def test_laser_power_up_clears_one_column(self):
        game.Game.add_cleared_lines(4)
        game.PowerUpReadyAt = 4
        game.ShiftX = 5
        game.ShiftY = 0
        image = game.Figures[game.Type][game.Rotation]
        _, target_column = divmod(max(image), 4)
        target_column += game.ShiftX
        game.Field[3][target_column] = 1
        game.Field[4][target_column] = 1
        game.Field[4][target_column - 1] = 1
        game.use_power_up(game.pygame.K_2)
        self.assertFalse(any(game.Field[row][target_column] for row in range(game.Height)))
        self.assertEqual(game.Field[4][target_column - 1], 1)


if __name__ == "__main__":
    unittest.main()
    