"""Acceptance tests: check the game against our user stories.

Each test runs the real game loop (main) and plays it like a player would,
by sending key presses and mouse clicks. No game window is opened.
"""
import os
import tempfile
import unittest
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Run pygame without opening a window or using the speakers.
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import tetris2_run as game
from high_score import HighScore

# Centers of the menu buttons (same sizes and places as in main()).
SETTINGS_BUTTON = (380, 439)
SOUND_BUTTON = (380, 329)
BACK_BUTTON = (380, 419)


class FakeSound:
    def __init__(self):
        self.times_played = 0

    def play(self):
        self.times_played += 1


def key(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k)


def click(position):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position)


def play(script, high_score=None):
    """Run the game loop. script maps a frame number to an event to send,
    or to a function to call at that frame.

    Returns a list with what the game looked like at the start of each frame:
    (state, sound_on, score, piece_row).
    The game must end with Q in the script.
    """
    real_get = pygame.event.get
    frame = [0]
    snapshots = []

    def scripted_get():
        frame[0] += 1
        snapshots.append((game.Game.state, game.Game.sound_on,
                          game.Game.score, game.ShiftY))
        events = real_get()
        step = script.get(frame[0])
        if callable(step):
            step()
        elif step is not None:
            events.append(step)
        return events

    # Use a temporary high score file, so the real one is never touched.
    folder = tempfile.TemporaryDirectory()
    if high_score is None:
        high_score = HighScore(os.path.join(folder.name, "high_score.txt"))
    pygame.event.get = scripted_get
    try:
        game.main(high_score)
    finally:
        pygame.event.get = real_get
        folder.cleanup()
    return snapshots


class TestUserStories(unittest.TestCase):
    def setUp(self):
        # Use fake sounds so we can check them, and start with sound on.
        game.ClearSound = FakeSound()
        game.PauseSound = FakeSound()
        if not game.Game.sound_on:
            game.Game.toggle_sound()

    def test_game_opens_on_the_menu_and_enter_starts_playing(self):
        # Story: As a player, I see a start menu first and can start the game.
        frames = play({3: key(pygame.K_RETURN), 6: key(pygame.K_q)})
        self.assertEqual(frames[0][0], "menu")
        self.assertEqual(frames[4][0], "start")

    def test_player_can_turn_sound_off_in_settings(self):
        # Story: As a player, I can turn the sound off from the Settings screen.
        game.SoundReady = True
        frames = play({
            2: click(SETTINGS_BUTTON),
            4: click(SOUND_BUTTON),
            6: click(BACK_BUTTON),
            8: key(pygame.K_q),
        })
        self.assertEqual(frames[2][0], "settings")
        self.assertFalse(frames[4][1])
        self.assertEqual(frames[6][0], "menu")

    def test_pause_stops_the_piece_and_resume_continues(self):
        # Story: As a player, I can pause, and nothing moves while paused.
        frames = play({
            2: key(pygame.K_RETURN),
            4: key(pygame.K_p),
            80: key(pygame.K_p),
            82: key(pygame.K_q),
        })
        paused = frames[5:79]
        self.assertTrue(all(state == "paused" for state, _, _, _ in paused))
        # The piece row stays the same for the whole pause (over 1 second).
        self.assertEqual(len({row for _, _, _, row in paused}), 1)
        self.assertEqual(frames[81][0], "start")
        self.assertEqual(game.PauseSound.times_played, 2)

    def test_restart_from_pause_starts_a_new_game(self):
        # Story: As a player, I can restart from the pause screen.
        frames = play({
            2: key(pygame.K_RETURN),
            4: key(pygame.K_p),
            6: key(pygame.K_r),
            8: key(pygame.K_q),
        })
        self.assertEqual(frames[6][0], "start")
        self.assertEqual(frames[6][2], 0)

    def test_mute_with_m_stays_muted_after_restart(self):
        # Story: As a player, if I mute with M, it stays muted after a restart.
        game.SoundReady = True
        frames = play({
            2: key(pygame.K_RETURN),
            4: key(pygame.K_m),
            6: key(pygame.K_p),
            8: key(pygame.K_r),
            10: key(pygame.K_q),
        })
        self.assertFalse(frames[9][1])
        # The pause sound did not play because the game was muted.
        self.assertEqual(game.PauseSound.times_played, 0)

    def test_best_score_is_saved_when_the_game_ends(self):
        # Story: As a player, my best score is remembered after the game ends.
        folder = tempfile.TemporaryDirectory()
        path = os.path.join(folder.name, "high_score.txt")

        def lose_with_nine_points():
            game.Game.add_cleared_lines(3)
            game.Game.set_state("gameover")

        play({2: key(pygame.K_RETURN), 4: lose_with_nine_points,
              8: key(pygame.K_q)}, HighScore(path))
        # A new HighScore reads the file again, like opening the game later.
        self.assertEqual(HighScore(path).best, 9)
        folder.cleanup()

    def test_q_quits_the_game(self):
        # Story: As a player, I can quit at any time with Q.
        frames = play({2: key(pygame.K_q)})
        self.assertEqual(len(frames), 2)

    def test_settings_escape_returns_to_menu(self):
        # Story: As a player, Escape closes Settings and returns to the menu.
        frames = play({
            2: click(SETTINGS_BUTTON),
            4: key(pygame.K_ESCAPE),
            6: key(pygame.K_q),
        })
        self.assertEqual(frames[2][0], "settings")
        self.assertEqual(frames[4][0], "menu")


if __name__ == "__main__":
    unittest.main()