class RandomAgent:
    def __init__(self):
        self.name = "RandomBot"
        self.nodes = 0

    def get_move(self, game):
        return random.choice(game.get_valid_moves(game.turn))

class MinimaxAgent:
    def __init__(self, depth=3):
        self.name = "MinimaxBot"
        self.depth = depth
        self.nodes = 0

    def get_move(self, game):
        self.nodes = 0
        me = game.turn
        best_score = -999999
        best_move = None

        for move in game.get_valid_moves(me):
            child = game.copy()
            child.make_move(move[0], move[1])
            score = self.minimax(child, self.depth - 1, me)
            if score > best_score:
                best_score = score
                best_move = move
        return best_move

    def minimax(self, game, depth, me):
        self.nodes += 1

        if depth == 0 or game.is_game_over():
            return self.scoreboard(game, me)

        moves = game.get_valid_moves(game.turn)

        if game.turn == me:
            best = -999999
            for move in moves:
                child = game.copy()
                child.make_move(move[0], move[1])
                score = self.minimax(child, depth - 1, me)
                if score > best:
                    best = score
            return best
        else:
            best = 999999
            for move in moves:
                child = game.copy()
                child.make_move(move[0], move[1])
                score = self.minimax(child, depth - 1, me)
                if score < best:
                    best = score
            return best
