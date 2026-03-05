from llama_index.core.tools import FunctionTool
import os

def code_reader_func(file_name, preview_length=500):
    """
    Reads the content of a code file and returns its content or an error message.
    Optionally returns a preview of the content (default 500 characters).
    """

    # Construct the full file path
    path = os.path.join("data", file_name)

    # Check if the file exists
    if not os.path.exists(path):
        return {"error": f"File '{file_name}' does not exist."}

    try:
        # Open the file and read its content
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

            # Provide a preview of the content (first 500 characters)
            preview = content[:preview_length]

            return {
                "file_content": content,
                "file_preview": preview,
                "file_length": len(content),
                "message": f"File '{file_name}' read successfully."
            }

    except UnicodeDecodeError:
        # Handle case where the file is not a text file
        return {"error": f"Error reading '{file_name}'. It may not be a text file or is encoded incorrectly."}

    except Exception as e:
        # General error handling
        return {"error": f"An error occurred while reading the file: {str(e)}"}

# Create the FunctionTool with detailed description
code_reader = FunctionTool.from_defaults(
    fn=code_reader_func,
    name="code_reader",
    description="""This tool reads the contents of code files and returns 
    their results. You can also specify a preview length and the tool will 
    return the first part of the file content for large files."""
)

