from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import numpy as np
import cv2
import sys
import os

# Add the current directory to sys.path to allow importing game and solver
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from game import Game, Piece
from solver import solve_brute_force
from screenshot2grid import extract_board_and_blocks

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SolveRequest(BaseModel):
    grid: List[List[int]]
    pieces: List[List[List[int]]]

class DetectResponse(BaseModel):
    grid: List[List[int]]
    pieces: List[List[List[int]]]

class Step(BaseModel):
    piece: List[List[int]]
    row: int
    col: int
    cleared_lines: bool = False
    step_score: int = 0
    grid_after_placement: List[List[int]]
    grid_after_clearing: Optional[List[List[int]]] = None

class SolveResponse(BaseModel):
    success: bool
    score: int = 0
    steps: List[Step] = []

@app.post("/detect", response_model=DetectResponse)
async def detect(file: UploadFile = File(...)):
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        raise HTTPException(status_code=400, detail="Invalid image")
    
    try:
        board_state, pieces_matrices = extract_board_and_blocks(img, debug=False)
        return DetectResponse(
            grid=board_state.tolist(),
            pieces=[p.tolist() for p in pieces_matrices]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/solve", response_model=SolveResponse)
async def solve(request: SolveRequest):
    game = Game(rows=len(request.grid), cols=len(request.grid[0]))
    game.grid = np.array(request.grid)
    
    pieces = [Piece(np.array(p)) for p in request.pieces]
    
    solution = solve_brute_force(game, pieces)
    
    if solution:
        steps = []
        step_game = game.copy()
        placements = solution["placements"]
        step_scores = solution["step_scores"]

        for idx, (piece, r, c) in enumerate(placements):
            # We need to find the piece shape in the original list because solver might return a copy/new object
            # but here it's fine as we have the piece object from the solution
            step_game.place_piece(piece, r, c)
            grid_after_placement = step_game.grid.copy().tolist()
            
            cleared = step_game.clear_lines()
            grid_after_clearing = step_game.grid.copy().tolist() if cleared else None
            
            steps.append(Step(
                piece=piece.shape.tolist(),
                row=r,
                col=c,
                cleared_lines=cleared,
                step_score=step_scores[idx],
                grid_after_placement=grid_after_placement,
                grid_after_clearing=grid_after_clearing
            ))
        return SolveResponse(success=True, score=solution["score"], steps=steps)
    else:
        return SolveResponse(success=False, score=0, steps=[])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
