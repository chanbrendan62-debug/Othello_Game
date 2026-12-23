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
