
from game import Game, Piece, calculate_reverse_clear_bonus
import itertools

def solve_brute_force(game, pieces):
    """
    Solves the puzzle by brute-forcing all possible placements.

    Args:
        game: The current game state.
        pieces: A list of pieces to place.

    Returns:
        A dict with placement steps and score metadata, or None if no
        full-placement solution is found.
    """
    best_solution = None
    best_score = -1
    best_step_scores = []

    for p_indices in itertools.permutations(range(len(pieces))):
        ordered_pieces = [pieces[i] for i in p_indices]
        solution, score, step_scores = _solve_recursive(game.copy(), ordered_pieces, [], [])
        if solution is not None and score > best_score:
            best_solution = solution
            best_score = score
            best_step_scores = step_scores

    if best_solution is None:
        return None

    return {
        "placements": best_solution,
        "score": best_score,
        "step_scores": best_step_scores
    }

def _solve_recursive(game, pieces, placements, cleared_steps):
    """
    Recursively tries to place the pieces on the grid.
    """
    if not pieces:
        total_score, step_scores = calculate_reverse_clear_bonus(cleared_steps)
        return placements, total_score, step_scores

    piece_to_place = pieces[0]
    remaining_pieces = pieces[1:]
    best_solution = None
    best_score = -1
    best_step_scores = []

    for r in range(game.rows - piece_to_place.height + 1):
        for c in range(game.cols - piece_to_place.width + 1):
            if game.can_place(piece_to_place, r, c):
                new_game = game.copy()
                new_game.place_piece(piece_to_place, r, c)
                cleared_any_line = new_game.clear_lines()
                
                new_placements = placements + [(piece_to_place, r, c)]
                new_cleared_steps = cleared_steps + [cleared_any_line]
                
                solution, score, step_scores = _solve_recursive(
                    new_game,
                    remaining_pieces,
                    new_placements,
                    new_cleared_steps
                )
                if solution is not None and score > best_score:
                    best_solution = solution
                    best_score = score
                    best_step_scores = step_scores
    
    if best_solution is None:
        return None, -1, []

    return best_solution, best_score, best_step_scores

if __name__ == "__main__":
    import numpy as np
    game = Game()
    # game.grid = np.array([
    #     [1, 1, 0, 0, 0, 0, 0, 1],
    #     [1, 1, 1, 0, 0, 0, 0, 0],
    #     [1, 0, 1, 1, 0, 0, 0, 0],
    #     [0, 0, 1, 1, 0, 0, 0, 0],
    #     [0, 1, 1, 1, 1, 1, 0, 1],
    #     [0, 1, 1, 0, 1, 1, 0, 0],
    #     [1, 1, 1, 0, 1, 1, 1, 0],
    #     [1, 1, 1, 0, 1, 1, 1, 0],
    # ])

    # pieces = [
    #     Piece(np.array([
    #         [1, 1, 1], 
    #         [1, 1, 1], 
    #         [1, 1, 1]
    #     ])),
    #     Piece(np.array([
    #         [1, 0, 0], 
    #         [1, 1, 0], 
    #         [0, 0, 0]
    #     ])),
    #     Piece(np.array([
    #         [1, 0, 0], 
    #         [1, 0, 0], 
    #         [1, 1, 1]
    #     ])),
    # ]

    game.grid = np.array([
        [0, 0, 0, 0, 0, 0, 0, 0],
        [1, 0, 0, 1, 0, 1, 1, 1],
        [1, 1, 0, 1, 0, 1, 0, 1],
        [0, 0, 0, 1, 0, 0, 0, 0],
        [1, 1, 1, 1, 1, 1, 0, 0],
        [1, 1, 1, 1, 1, 1, 0, 0],
        [1, 1, 1, 1, 1, 1, 0, 1],
        [1, 0, 0, 1, 0, 1, 1, 0],
    ])

    pieces = [
        Piece(np.array([
            [0, 1], 
            [0, 1], 
            [1, 1]
        ])),
        Piece(np.array([
            [1, 0, 0], 
            [1, 0, 0], 
            [1, 1, 1]
        ])),
        Piece(np.array([
            [0, 1], 
            [1, 1], 
            [1, 0]
        ])),
    ]

    # print("Initial grid:")
    # game.print_grid()
    # print("\nPieces to place:")
    # for i, piece in enumerate(pieces):
    #     print(f"Piece {i}:")
    #     print(piece)
    #     print()

    result = solve_brute_force(game, pieces)

    if result:
        print("Solution found!")
        print(f"Best score: {result['score']}")
        # Create a copy of the initial game to show the steps
        step_game = game.copy()
        for i, (piece, r, c) in enumerate(result["placements"]):
            print(f"Step {i+1}: Place piece at ({r}, {c})")
            print(piece)
            step_game.place_piece(piece, r, c)
            step_game.print_grid(recent_placement=(piece, r, c))
            if step_game.clear_lines():
                print('Line Removed' + '=' * 40)
                step_game.print_grid()
                print('=' * 40)
            print()
    else:
        print("No solution found.")
