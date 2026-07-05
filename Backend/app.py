from flask import Flask, request, jsonify
from flask_cors import CORS
import logging

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

try:
    from math_solver import solve_math_problem
except ImportError:
    logging.error("Failed to import 'solve_math_problem' from 'math_solver'. The server will use a dummy function.")
    # This is a fallback dummy function if math_solver.py or the function doesn't exist.
    def solve_math_problem(problem: str) -> str:
        print(f"Warning: 'solve_math_problem' not found. Using dummy solver for problem: '{problem}'")
        # Example: Just echo the problem back.
        # In reality, you would call your complex math solver here.
        return f"The solution to '{problem}' is 42. (Dummy Response)"

# Initialize the Flask app
app = Flask(__name__)

# Enable CORS to allow your React frontend (running on a different port)
# to communicate with this backend. This is suitable for development.
CORS(app)

@app.route("/api/solve", methods=["POST"])
def solve():
    """API endpoint to solve a math problem."""
    data = request.get_json()
    if not data or "problem" not in data:
        return jsonify({"error": "Invalid request. 'problem' key is missing."}), 400

    problem_str = data["problem"]
    logging.info(f"Received problem to solve: '{problem_str}'")

    try:
        # Call your neuro-symbolic solver function
        answer = solve_math_problem(problem_str)
        logging.info(f"Successfully solved problem. Returning answer.")
        return jsonify({"answer": answer})
    except Exception as e:
        # This will catch any unexpected errors from the solver itself
        logging.error(f"An error occurred during problem solving: {e}", exc_info=True)
        return jsonify({"error": "An internal error occurred on the server."}), 500

if __name__ == "__main__":
    # Runs the app on http://127.0.0.1:5000
    logging.info("Starting Flask server on http://127.0.0.1:5000")
    app.run(debug=True, port=5000)