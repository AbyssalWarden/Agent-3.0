import ast
import traceback
from llama_index.core.tools import FunctionTool

# Function to debug Python code
def debug_code_tool(code):
    print("Debugging code...")  # Log the debugging action

    try:
        # Step 1: Check for syntax errors using the `ast` module
        ast.parse(code)
        print("Syntax check passed.")

        # Step 2: Attempt to execute the code in a controlled environment
        local_vars = {}
        exec(code, {}, local_vars)
        print("Code executed successfully.")

        return {"status": "success", "message": "Code executed without errors."}

    except SyntaxError as e:
        # Handle syntax errors
        error_message = f"Syntax Error: {str(e)}"
        print(error_message)
        return {"status": "error", "message": error_message}

    except Exception as e:
        # Handle runtime errors
        tb = traceback.format_exc()
        print("Runtime Error:", tb)
        return {"status": "error", "message": f"Runtime Error: {str(e)}", "traceback": tb}
    
# Wrap the function in a FunctionTool
code_debugger_tool = FunctionTool.from_defaults(
    fn=debug_code_tool,
    name="code_debugger_tool",
    description="This tool helps debug Python code by checking for syntax and runtime errors."
)
