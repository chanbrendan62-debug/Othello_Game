import asyncio
import sys
import random
import time
import pygame


N = 8 
EMPTY, BLACK, WHITE = 0, 1, 2
STATUS_HEIGHT = 40


DIRECTIONS = [(-1, -1), (-1, 0), (-1, 1),
              (0, -1),           (0, 1),
              (1, -1),  (1, 0),  (1, 1)]

WEIGHTS = [
    [100, -20,  10,   5,   5,  10, -20, 100],
    [-20, -50,  -2,  -2,  -2,  -2, -50, -20],
    [ 10,  -2,   1,   1,   1,   1,  -2,  10],
    [  5,  -2,   1,   0,   0,   1,  -2,   5],
    [  5,  -2,   1,   0,   0,   1,  -2,   5],
    [ 10,  -2,   1,   1,   1,   1,  -2,  10],
    [-20, -50,  -2,  -2,  -2,  -2, -50, -20],
    [100, -20,  10,   5,   5,  10, -20, 100],
]

class Othello:
    def __init__(self):
        self.board = [[EMPTY for _ in range(N)] for _ in range(N)]
        self.board[3][3] = WHITE
        self.board[4][4] = WHITE
        self.board[3][4] = BLACK
        self.board[4][3] = BLACK
        self.turn = BLACK

    def copy(self):
        """Make a separate copy so the AI can try moves without
        changing the real game."""
        new_game = Othello()
        new_game.board = [row[:] for row in self.board]
        new_game.turn = self.turn
        return new_game

    def other(self, player):
        if player == BLACK:
            return WHITE
        return BLACK

    def in_bounds(self, r, c):
        return 0 <= r < N and 0 <= c < N

    def flips_direction(self, r, c, dr, dc, player):
        flips = []
        cur_r = r + dr
        cur_c = c + dc

        while self.in_bounds(cur_r, cur_c):
            piece = self.board[cur_r][cur_c]
            if piece == EMPTY:
                return []
            elif piece == self.other(player):
                flips.append((cur_r, cur_c))
            else:
                return flips
            cur_r += dr
            cur_c += dc

        return []

    def get_flips(self, r, c, player):
        if self.board[r][c] != EMPTY:
            return []
        all_flips = []
        for dr, dc in DIRECTIONS:
            all_flips += self.flips_direction(r, c, dr, dc, player)
        return all_flips

    def get_valid_moves(self, player):
        moves = []
        for r in range(N):
            for c in range(N):
                if len(self.get_flips(r, c, player)) > 0:
                    moves.append((r, c))
        return moves

    def make_move(self, r, c):
        player = self.turn
        flips = self.get_flips(r, c, player)
        

        self.board[r][c] = player
        for fr, fc in flips:
            self.board[fr][fc] = player
        opponent = self.other(player)
        if len(self.get_valid_moves(opponent)) > 0:
            self.turn = opponent
        elif len(self.get_valid_moves(player)) > 0:
            self.turn = player
        else:
            self.turn = opponent

    def is_game_over(self):
        return (len(self.get_valid_moves(BLACK)) == 0 and
                len(self.get_valid_moves(WHITE)) == 0)

    def count(self):
        black = 0
        white = 0
        for row in self.board:
            for piece in row:
                if piece == BLACK:
                    black += 1
                elif piece == WHITE:
                    white += 1
        return black, white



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

    def scoreboard(self, game, me):
        score = 0
        for r in range(N):
            for c in range(N):
                if game.board[r][c] == me:
                    score += WEIGHTS[r][c]
                elif game.board[r][c] != EMPTY:
                    score -= WEIGHTS[r][c]
        return score


#Drawing 
GREEN = (34, 120, 60)
DARK_GREEN = (20, 80, 40)
BLACK_COLOR = (20, 20, 20)
WHITE_COLOR = (240, 240, 240)
HINT_COLOR = (150, 200, 150)


def get_cell_size(screen):
    width, height = screen.get_size()
    return min(width, height - STATUS_HEIGHT) // N


def clicking(screen, x, y):
    """Turn a mouse position into (row, col), or None if off the board."""
    cell = get_cell_size(screen)
    row = y // cell
    col = x // cell
    if 0 <= row < N and 0 <= col < N:
        return (row, col)
    return None


def draw(screen, font, game, status):
    cell = get_cell_size(screen)
    screen.fill(GREEN)

    for i in range(N + 1):
        pygame.draw.line(screen, DARK_GREEN, (0, i * cell), (N * cell, i * cell), 2)
        pygame.draw.line(screen, DARK_GREEN, (i * cell, 0), (i * cell, N * cell), 2)

    for r in range(N):
        for c in range(N):
            piece = game.board[r][c]
            if piece != EMPTY:
                color = BLACK_COLOR if piece == BLACK else WHITE_COLOR
                center = (c * cell + cell // 2, r * cell + cell // 2)
                pygame.draw.circle(screen, color, center, int(cell * 0.4))

    if not game.is_game_over():
        for r, c in game.get_valid_moves(game.turn):
            center = (c * cell + cell // 2, r * cell + cell // 2)
            pygame.draw.circle(screen, HINT_COLOR, center, int(cell * 0.1))

    text = font.render(status, True, (255, 255, 255))
    screen.blit(text, (10, screen.get_height() - STATUS_HEIGHT + 10))

async def run(black_player, white_player):
    # none for human or pass any agent for computer player
    pygame.init()
    screen = pygame.display.set_mode((640, 640 + STATUS_HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Othello")
    font = pygame.font.Font(None, 28)
    clock = pygame.time.Clock()

    game = Othello()
    players = {BLACK: black_player, WHITE: white_player}
    message = "Press R to restart"

    while True:
        player = players[game.turn]
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                game = Othello()
                message = "Press R to restart"

            if (event.type == pygame.MOUSEBUTTONDOWN and player is None
                    and not game.is_game_over()):
                cell = clicking(screen, event.pos[0], event.pos[1])
                if cell is not None and cell in game.get_valid_moves(game.turn):
                    game.make_move(cell[0], cell[1])

        player = players[game.turn]
        if player is not None and not game.is_game_over():
            black, white = game.count()
            move = player.get_move(game)
            game.make_move(move[0], move[1])

        black, white = game.count()
        if game.is_game_over():
            if black > white:
                result = "Black wins!"
            elif white > black:
                result = "White wins!"
            else:
                result = "Tie!"
            status = f"{result}  B:{black} W:{white}  (R = restart)"
        else:
            turn_name = "Black" if game.turn == BLACK else "White"
            status = f"{turn_name}'s turn  B:{black} W:{white}  | {message}"

        draw(screen, font, game, status)
        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


async def main():
    await run(None, MinimaxAgent(depth=3))  # human first
    # await run(MinimaxAgent(depth=3), None)  ai first
    # await run(MinimaxAgent(depth=3), RandomAgent()) ai vs ai

if __name__ == "__main__":
    asyncio.run(main())