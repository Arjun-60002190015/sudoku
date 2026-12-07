"""HTTP endpoints for solving, verifying, and creating Sudoku puzzles."""

from typing import Annotated

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, StrictInt

from app.core.generator import create_puzzle
from app.core.solver import solve
from app.core.verifier import verify_solution

router = APIRouter(prefix="/api")
Cell = Annotated[StrictInt, Field(ge=0, le=9)]
Row = Annotated[list[Cell], Field(min_length=9, max_length=9)]
Grid = Annotated[list[Row], Field(min_length=9, max_length=9)]


class SolveRequest(BaseModel):
    puzzle: Grid


class VerifyRequest(BaseModel):
    puzzle: Grid
    solution: Grid


@router.post("/solve")
def solve_puzzle(request: SolveRequest):
    try:
        return solve(request.puzzle)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.post("/verify")
def verify(request: VerifyRequest):
    return verify_solution(request.puzzle, request.solution)


@router.post("/generate")
def generate():
    puzzle = create_puzzle()
    return {"puzzle": puzzle, "clues": sum(value != 0 for row in puzzle for value in row)}
