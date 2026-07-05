from openai import OpenAI
import re
import sympy as sp

def clean_llm_code(raw_output):
    """Removes markdown code blocks and extra whitespace."""
    match = re.search(r"```(?:python)?(.*?)```", raw_output, re.DOTALL)
    if match:
        return match.group(1).strip()
    # Fallback if LLM doesn't use code blocks
    return raw_output.strip()

def solve_math_with_llm(client, user_prompt, max_retries=5):
    system_instruction = (
        "You are a SymPy code generator. Output ONLY valid Python code. "
        "Do not include explanations. Use sympy.symbols() for variables. "
        "Assign the final answer to a variable named 'result'."
    )
    messages = [
        {"role": "system", "content": system_instruction},
        {"role": "user", "content": f"Problem: {user_prompt}"}
    ]

    for attempt in range(max_retries):
        print(f"\n--- Solver Attempt {attempt + 1} ---")
        response = client.chat.completions.create(model="llama3.2:1b", messages=messages, temperature=0)
        raw_content = response.choices[0].message.content
        code = clean_llm_code(raw_content)
        
        if "result =" not in code and "result=" not in code:
            error_msg = f"Validation Error: Your output '{code}' is not valid Python code. You must assign the final answer to the 'result' variable using 'result = ...'"
            print(f"⚠️ {error_msg}")
            messages.append({"role": "assistant", "content": raw_content})
            messages.append({"role": "user", "content": error_msg})
            continue

        exec_scope = {"sp": sp, "sympy": sp, "sin": sp.sin, "cos": sp.cos, "exp": sp.exp, "log": sp.log, "symbols": sp.symbols, "solve": sp.solve, "Eq": sp.Eq, "Matrix": sp.Matrix} 
        
        try:
            exec(code, exec_scope)
            if "result" in exec_scope:
                return exec_scope["result"]
            else:
                raise NameError("The variable 'result' was not defined.")
        except Exception as e:
            error_msg = f"Execution Error: {str(e)}"
            print(f"❌ Logic Error: {error_msg}")
            messages.append({"role": "assistant", "content": raw_content})
            messages.append({"role": "user", "content": f"That code failed with the following error: {error_msg}. Please fix the code and output the full corrected version."})

    return "Max retries reached. Could not solve the problem."

def explain_result(client, problem, sympy_result):
    explanation_prompt = (
        f"The user asked: '{problem}'. "
        f"The mathematical solution found by SymPy is: '{sympy_result}'. "
        "Briefly explain what this result means in one or two sentences."
    )
    response = client.chat.completions.create(
        model="llama3.2:1b",
        messages=[{"role": "user", "content": explanation_prompt}]
    )
    return response.choices[0].message.content

def solve_math_problem(problem: str) -> str:
    """
    Integrates the neuro-symbolic solver and explanation generator.
    """
    print(f"Received problem: {problem}")
    try:
        # Initialize the OpenAI client to connect to your local LLM
        client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

        # 1. Get the symbolic answer
        symbolic_answer = solve_math_with_llm(client, problem)
        print(f"--- Symbolic Output: {symbolic_answer} ---")

        # 2. Get the human-readable explanation
        explanation = explain_result(client, problem, symbolic_answer)
        print(f"--- Human Explanation: {explanation} ---")

        # 3. Format the final response for the frontend
        # Using a clear separator for the frontend to potentially parse later
        final_response = (
            f"**Symbolic Answer:** `{symbolic_answer}`\n\n"
            f"**Explanation:** {explanation}"
        )
        return final_response

    except Exception as e:
        print(f"An unexpected error occurred in the solver: {e}")
        return "Sorry, an error occurred while trying to solve the problem. Please check the backend logs."