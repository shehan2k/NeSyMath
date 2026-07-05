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

def solve_math_with_llm(user_prompt, max_retries=5):
    client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
    
    # Initial system instruction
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
        print(f"\n--- Attempt {attempt + 1} ---")
        
        response = client.chat.completions.create(
            model="llama3.2:1b",
            messages=messages,
            temperature=0
        )

        raw_content = response.choices[0].message.content
        code = clean_llm_code(raw_content)
        
        if "result =" not in code and "result=" not in code:
            error_msg = (
                f"Validation Error: Your output '{code}' is not valid Python code. "
                "You must assign the final answer to the 'result' variable using 'result = ...'"
            )
            print(f"⚠️ {error_msg}")
            
            # Feed this specific failure back to the LLM
            messages.append({"role": "assistant", "content": raw_content})
            messages.append({"role": "user", "content": error_msg})
            continue # Jump to the next attempt in the loop

        # Scope for execution
        exec_scope = {
                "sp": sp, 
                "sympy": sp, 
                "sin": sp.sin, 
                "cos": sp.cos, 
                "exp": sp.exp, 
                "log": sp.log,
                "symbols": sp.symbols,
                "solve": sp.solve,
                "Eq": sp.Eq,
                "Matrix": sp.Matrix
} 
        
        try:
            # Attempt to execute the symbolic logic
            exec(code, exec_scope)
            
            if "result" in exec_scope:
                return exec_scope["result"]
            else:
                raise NameError("The variable 'result' was not defined.")

        except Exception as e:
            error_msg = f"Execution Error: {str(e)}"
            print(f"❌ Logic Error: {error_msg}")
            
            # Update messages to tell the LLM what went wrong (The Feedback Loop)
            messages.append({"role": "assistant", "content": raw_content})
            messages.append({
                "role": "user", 
                "content": f"That code failed with the following error: {error_msg}. "
                           f"Please fix the code and output the full corrected version."
            })

    return "Max retries reached. Could not solve the problem."

def explain_result(problem, sympy_result):
    client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
    
    explanation_prompt = (
        f"The user asked: '{problem}'. "
        f"The mathematical solution found by SymPy is: '{sympy_result}'. "
        "Briefly explain what this result means in one sentence."
    )
    
    response = client.chat.completions.create(
        model="llama3.2:1b",
        messages=[{"role": "user", "content": explanation_prompt}]
    )
    return response.choices[0].message.content

# Integration:
problem = input("Enter Math Question: ")
final_answer = solve_math_with_llm(problem)
print(f"--- Symbolic Output: {final_answer} ---")
print(f"--- Human Explanation: {explain_result(problem, final_answer)} ---")
# Test it


