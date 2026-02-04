import cProfile
import pstats

from main import Game


def profile_frames(frames: int = 500):
    game = Game()
    pr = cProfile.Profile()
    pr.enable()
    game.run_with_intents(frames=frames)
    pr.disable()
    ps = pstats.Stats(pr).sort_stats('cumtime')
    ps.print_stats(30)


if __name__ == '__main__':
    profile_frames(500)
