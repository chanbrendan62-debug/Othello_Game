class RandomAgent:
    def __init__(self):
        self.name = "RandomBot"
        self.nodes = 0

    def get_move(self, game):
        return random.choice(game.get_valid_moves(game.turn))

