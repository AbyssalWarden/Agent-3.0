import os
import logging
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from llama_index.llms.ollama import Ollama
from llama_index.core.agent import ReActAgent
from llama_index.core.tools import QueryEngineTool, ToolMetadata
from llama_index.core import VectorStoreIndex, Document
from llama_index.core.embeddings import resolve_embed_model
from code_reader import code_reader
from data_viz_tool import data_viz_tool
from code_debugger_tool import code_debugger_tool
from image_generation_tool import image_generation_tool
from chat_bot import chatbot_tool
from read_excel_tool import read_excel_tool

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Initialize Flask app
app = Flask(__name__)

# Initialize the LLMs
llm = Ollama(model="mistral", request_timeout=990000.0)
code_llm = Ollama(model="mistral", request_timeout=990000.0)

# Data directories
data_folder = "./data"
os.makedirs(data_folder, exist_ok=True)

# Helper Functions for File Reading
def excel_extractor(file_path):
    result = read_excel_tool(file_path)
    if "data" in result:
        content = "\n".join([str(row) for row in result["data"]])
        return Document(text=content, metadata={"name": os.path.basename(file_path)})
    return None

# Manually Load Files into Documents
documents = []
for file_name in os.listdir(data_folder):
    file_path = os.path.join(data_folder, file_name)
    try:
        if file_name.endswith((".xls", ".xlsx")):
            doc = excel_extractor(file_path)
        else:
            continue
        
        if doc:
            documents.append(doc)
            logging.info(f"Loaded document: {file_name}")
        else:
            logging.error(f"Failed to process file: {file_name}")
    except Exception as e:
        logging.error(f"Error processing {file_name}: {e}")

# Create VectorStoreIndex
embed_model = resolve_embed_model("local:BAAI/bge-m3")
if documents:
    vector_index = VectorStoreIndex.from_documents(documents, embed_model=embed_model)
    query_engine = vector_index.as_query_engine(llm=llm)
else:
    query_engine = None
    logging.warning("No documents loaded into the vector index.")

# Tools list for ReActAgent
tools = [
    QueryEngineTool(
        query_engine=query_engine,
        metadata=ToolMetadata(
            name="api_documentation",
            description="This tool retrieves documentation about code for an API. Use this for reading API docs.",
        ),
    ),
    code_reader,
    data_viz_tool,
    code_debugger_tool,
    image_generation_tool,
    read_excel_tool,
    chatbot_tool,
]

# Initialize the agent
agent = ReActAgent.from_tools(tools, llm=code_llm, verbose=True)

# Helper Functions
def handle_prompt(prompt, tool_name):
    try:
        if tool_name == "general_prompt":
            result = agent.query(prompt)
            return {"result": result}
        elif tool_name == "data_viz_tool":
            result = data_viz_tool.invoke(prompt)
            return {"result": result}
        # Add other tool handling here similarly...
        else:
            return {"error": "Unknown tool selected."}
    except Exception as e:
        logging.error(f"Error processing prompt: {e}")
        return {"error": str(e)}

# API Endpoint for submitting a prompt
@app.route("/submit_prompt", methods=["POST"])
def submit_prompt():
    try:
        prompt = request.json.get('prompt')
        tool_name = request.json.get('tool_name')  # Specify which tool to use
        
        if not prompt or not tool_name:
            return jsonify({"error": "Prompt and tool name are required."}), 400
        
        result = handle_prompt(prompt, tool_name)
        return jsonify(result), 200
    except Exception as e:
        logging.error(f"Error processing prompt: {e}")
        return jsonify({"error": str(e)}), 500

# Run the Flask app
if __name__ == "__main__":
    app.run(debug=True, port=5000)
