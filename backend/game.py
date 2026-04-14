
import numpy as np
import random

def calculate_reverse_clear_bonus(cleared_steps):
    step_scores = [0] * len(cleared_steps)
    bonus = 10

    for i, idx in enumerate(range(len(cleared_steps) - 1, -1, -1), start=1):
        if cleared_steps[idx]:
            step_scores[idx] = bonus * i
            # bonus += 10

    return sum(step_scores), step_scores

class Piece:
    def __init__(self, shape):
        self.shape = shape
        self.height, self.width = shape.shape

    def __repr__(self):
        return str(self.shape)

class Game:
    def __init__(self, rows=8, cols=8):
        self.rows = rows
        self.cols = cols
        self.grid = np.zeros((rows, cols), dtype=int)
        self.score = 0

    def generate_piece(self):
        shape = np.random.randint(0, 2, size=(3, 3))
        while np.sum(shape) == 0:
            shape = np.random.randint(0, 2, size=(3, 3))
        return Piece(shape)

    def place_piece(self, piece, row, col):
        if self.can_place(piece, row, col):
            self.grid[row:row+piece.height, col:col+piece.width] += piece.shape
            return True
        return False

    def can_place(self, piece, row, col):
        if row + piece.height > self.rows or col + piece.width > self.cols:
            return False
        return np.all(self.grid[row:row+piece.height, col:col+piece.width] + piece.shape <= 1)

    def clear_lines(self):
        prev_score = self.score

        rows_to_clear = [r for r in range(self.rows) if np.all(self.grid[r, :] == 1)]
        cols_to_clear = [c for c in range(self.cols) if np.all(self.grid[:, c] == 1)]

        for r in rows_to_clear:
            self.grid[r, :] = 0
            self.score += 1

        for c in cols_to_clear:
            self.grid[:, c] = 0
            self.score += 1

        return prev_score != self.score

    def print_grid(self, recent_placement=None):
        print("Score:", self.score)
        print("  " + " ".join(map(str, range(self.cols))))
        for r in range(self.rows):
            row_str = str(r) + " "
            for c in range(self.cols):
                is_recent = False
                if recent_placement:
                    piece, pr, pc = recent_placement
                    if pr <= r < pr + piece.height and pc <= c < pc + piece.width and piece.shape[r-pr, c-pc]:
                        is_recent = True

                if is_recent:
                    row_str += '* '
                elif self.grid[r, c]:
                    row_str += '# '
                else:
                    row_str += '. '
            print(row_str)

    def copy(self):
        new_game = Game(self.rows, self.cols)
        new_game.grid = self.grid.copy()
        new_game.score = self.score
        return new_game

if __name__ == '__main__':
    game = Game()
    pieces = [game.generate_piece() for _ in range(3)]

    game_over = False
    while not game_over:
        game.print_grid()
        print("Available pieces:")
        for i, piece in enumerate(pieces):
            print(f"Piece {i}:")
            print(piece)

        try:
            choice = int(input(f"Choose a piece (0-{len(pieces)-1}): "))
            row = int(input("Enter row: "))
            col = int(input("Enter col: "))
        except (ValueError, IndexError):
            print("Invalid input. Try again.")
            continue

        if not game.place_piece(pieces[choice], row, col):
            print("Cannot place piece there.")
            # Simple game over condition: if any piece cannot be placed, game over.
            # A better check would be to see if ANY piece can be placed ANYWHERE.
            game_over = True
            for r in range(game.rows):
                for c in range(game.cols):
                    if game.can_place(pieces[choice],r,c):
                        game_over = False
                        break
                if not game_over:
                    break
            if game_over:
                print("Game Over!")
            continue

        pieces.pop(choice)
        game.clear_lines()

        if not pieces:
            pieces = [game.generate_piece() for _ in range(3)]
