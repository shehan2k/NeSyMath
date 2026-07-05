from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import logging
import uvicorn

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

try:
    from math_solver import solve_math_problem
except ImportError:
    logging.error("Failed to import 'solve_math_problem' from 'math_solver'. The server will use a dummy function.")
    # This is a fallback dummy function if math_solver.py or the function doesn't exist.
    def solve_math_problem(problem: str) -> str:
        print(f"Warning: 'solve_math_problem' not found. Using dummy solver for problem: '{problem}'")
        return f"The solution to '{problem}' is 42. (Dummy Response)"

# Initialize the FastAPI app
app = FastAPI()

# --- Pydantic Model for Request Body ---
# This defines the expected shape of the JSON request and provides automatic validation.
class ProblemRequest(BaseModel):
    problem: str

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this to your frontend's domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/solve")
async def solve(request: ProblemRequest):
    """API endpoint to solve a math problem."""
    logging.info(f"Received problem to solve: '{request.problem}'")
    try:
        answer = solve_math_problem(request.problem)
        logging.info("Successfully solved problem. Returning answer.")
        return {"answer": answer}
    except Exception as e:
        logging.error(f"An error occurred during problem solving: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="An internal error occurred on the server.")

if __name__ == "__main__":
    # Runs the app on http://127.0.0.1:5000
    logging.info("Starting FastAPI server with Uvicorn on http://127.0.0.1:5000")
    uvicorn.run(app, host="127.0.0.1", port=5000)