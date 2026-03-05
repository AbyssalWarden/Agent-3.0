from llama_index.core.tools import FunctionTool
from llama_index.llms.ollama import Ollama

# Initialize the Ollama LLM
llm = Ollama(model="dolphin3", request_timeout=990000.0)

def chatbot_func(user_message):
    """
    Chatbot function that directly queries the Ollama LLM.
    """

    if not user_message:
        return {"error": "Message cannot be empty."}

    try:
        # Send user input to Ollama and get the response
        response = llm.complete(user_message)

        # Extract the response text
        bot_response = response.text.strip() if hasattr(response, 'text') else "Error: Invalid response format."

    except Exception as e:
        bot_response = f"Error processing request: {str(e)}"

    return {"response": bot_response}

# Wrap in FunctionTool
chatbot_tool = FunctionTool.from_defaults(
    fn=chatbot_func,
    name="chatbot",
    description="A chatbot tool that responds to user messages using Ollama."
)
