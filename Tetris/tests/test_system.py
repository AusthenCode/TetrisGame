"""System tests exercise the complete Pygame application lifecycle."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import tetris2_run as game
from high_score import HighScore


def key(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k)


class TestCompleteGameLifecycle(unittest.TestCase):
    def setUp(self):
        pygame.init()

    def tearDown(self):
        pygame.quit()

    def test_full_menu_play_pause_restart_quit_flow(self):
        real_get = pygame.event.get
        frame = [0]
        states = []
        score_file = tempfile.TemporaryDirectory()

        def scripted_get():
            frame[0] += 1
            states.append(game.Game.state)
            events = real_get()
            steps = {
                2: key(pygame.K_RETURN),
                40: key(pygame.K_p),
                42: key(pygame.K_r),
                44: key(pygame.K_q),
            }
            if frame[0] in steps:
                events.append(steps[frame[0]])
            return events

        pygame.event.get = scripted_get
        try:
            high_score = HighScore(os.path.join(score_file.name, "high_score.txt"))
            game.main(high_score)
        finally:
            pygame.event.get = real_get
            score_file.cleanup()

        self.assertEqual(states[0], "menu")
        self.assertIn("start", states)
        self.assertIn("paused", states)
        self.assertEqual(game.Game.state, "start")


if __name__ == "__main__":
    unittest.main()
