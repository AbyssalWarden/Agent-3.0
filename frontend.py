import os
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
import atexit
import subprocess
from pathlib import Path
from dotenv import load_dotenv
from read_excel_tool import read_excel_tool_func  # Import the Excel reader tool
from data_viz_tool import data_viz_tool  # Import the Data Visualization tool
from chat_bot import chatbot_tool
import random
import plotly.express as px

# Load environment variables
load_dotenv()

# Paths
main_script = "main2.py"  # Path to your backend script
data_folder = "./data"
output_folder = "./output"
os.makedirs(data_folder, exist_ok=True)  # Ensure the data folder exists
os.makedirs(output_folder, exist_ok=True)  # Ensure the output folder exists

# Initialize session state
if "displayed_files" not in st.session_state:
    st.session_state["displayed_files"] = set()  # Track displayed output files

if "selected_tools" not in st.session_state:
    st.session_state["selected_tools"] = set()  # Track user-selected tools

# Start backend process if not running
if "process" not in st.session_state:
    try:
        python_executable = os.path.join(os.getcwd(), "astra", "Scripts", "python.exe")
        process = subprocess.Popen(
            [python_executable, main_script],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
        st.session_state["process"] = process
        st.sidebar.success(f"Started backend: {main_script}")
    except Exception as e:
        st.sidebar.error(f"Failed to start backend: {e}")

# Cleanup the backend process on app exit
def cleanup():
    process = st.session_state.get("process")
    if process:
        process.terminate()
        process.wait()
        print("Backend process terminated.")

atexit.register(cleanup)

# Streamlit App UI
st.title("AI Agent Frontend")
st.sidebar.title("Options")

# Theme Changer Section
theme = st.sidebar.selectbox("Select Theme", ["Dark", "Light","The Element of Surprise","banishment"])

def random_saturated_color():
    """Generate a random saturated RGB color."""
    h = random.randint(0, 360)  # Hue: Full spectrum
    s = 90 + random.randint(0, 10)  # High saturation (90-100)
    v = 90 + random.randint(0, 10)  # High brightness (90-100)
    
    # Convert HSV to RGB
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h/360, s/100, v/100)
    return f"rgb({int(r*255)}, {int(g*255)}, {int(b*255)})"

# Apply theme based on user selection
if theme == "Light":
    st.markdown("""
        <style>
            .main { background-color: white; color: #6969; }
            .sidebar { background-color: #6969; color: #6969; }
            .css-ffhzg2 { background-color: white; color: black; }
            .block-container { background-color: white; color: black; }
        </style>
    """, unsafe_allow_html=True)
elif theme == "Dark":
    st.markdown("""
        <style>
           .main { background-color: #000000; color: white; }
            .sidebar { background-color: #000000; color: white; }
            .css-ffhzg2 { background-color: #000000; color: white; }
            .block-container { background-color: #000000; color: white; }
            }
        </style>
    """, unsafe_allow_html=True)
elif theme == "banishment":
    st.markdown("""
        <style>
           .main { background-color: #8708B1; color: pink; }
            .sidebar { background-color: #222E3FD; color: red; }
            .css-ffhzg2 { background-color: #33BC01; color: blue; }
            .block-container { background-color: #0F07FF; color: purple; }
            }
        </style>
    """, unsafe_allow_html=True)
elif theme == "The Element of Surprise":
    bg_color = random_saturated_color()
    text_color = random_saturated_color()
    
    st.markdown(f"""
        <style>
            .main {{ background-color: {bg_color}; color: {text_color}; }}
            .sidebar {{ background-color: {bg_color}; color: {text_color}; }}
            .css-ffhzg2 {{ background-color: {bg_color}; color: {text_color}; }}
            .block-container {{ background-color: {bg_color}; color: {text_color}; }}
        </style>
    """, unsafe_allow_html=True)

# Tool Selection Section with Dropdown
st.header("Select Tools to Use")

# Using selectbox for single tool selection
selected_tool = st.selectbox(
    "Choose a tool to use:",
    ["None", "File Processing Tool (Excel)", "Prompt Interaction Tool", "Data Visualization Tool","Assistent"]
)

# Update session state based on tool selection
st.session_state["selected_tools"] = selected_tool

# Function to generate random colors
def random_color():
    return f"rgb({random.randint(0, 255)}, {random.randint(0, 255)}, {random.randint(0, 255)})"

# Chatbot Functionality
if selected_tool == "Assistent":
    st.header("AI Assistent")
    
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    user_message = st.chat_input("Type your message...")
    if user_message:
        st.session_state.chat_history.append({"role": "user", "content": user_message})
        with st.chat_message("user"):
            st.markdown(user_message)
        #response
    response = chatbot_tool(user_message)  # Get response from chatbot tool

# Debugging: Print the response type
    print(response)

# Ensure we extract the response correctly
    try:
        bot_reply = response.get("response", "Error processing request.") if isinstance(response, dict) else str(response)
    except Exception as e:
        bot_reply = f"Error processing response: {e}"

    st.session_state.chat_history.append({"role": "assistant", "content": bot_reply})
    with st.chat_message("assistant"):
        st.markdown(bot_reply)

# Conditionally display tools based on user selection
if selected_tool == "Data Visualization Tool":
    st.header("Data Visualization Tool")
    
    # File upload option for CSV or Excel
    uploaded_data_file = st.file_uploader("Upload Data for Visualization", type=["xlsx", "csv"])

    # Choose chart type
    chart_type = st.selectbox("Select Chart Type", ["bar", "line", "pie", "scatter", "heatmap"])

    # Select other options
    interactive = st.checkbox("Interactive Plot (Plotly)", value=False)
    normalize = st.checkbox("Normalize Data", value=False)
    outlier_removal = st.checkbox("Remove Outliers", value=False)
    dim_reduction = st.checkbox("Apply Dimensionality Reduction (PCA)", value=False)
    remove_nan_rows = st.checkbox("Remove Rows with Missing Values", value=False)
    sample_data = st.checkbox("Use a Sample of the Data (Random Subset)", value=False)
    scaling_method = st.radio(
    "Scaling Method:",
    options=["None", "Standard Scaling", "Min-Max Scaling", "Robust Scaling"],
    index=0
    )

    distance_metric = st.radio(
    "Distance Metric:",
    options=["Euclidean", "Manhattan", "Cosine"],
    index=0
    )

    cluster_algorithm = st.radio(
    "Clustering Algorithm:",
    options=["KMeans", "DBSCAN", "Agglomerative Clustering"],
    index=0
)
    if uploaded_data_file:
        file_path = os.path.join(data_folder, uploaded_data_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_data_file.read())

        # Read the data from the uploaded file (either CSV or Excel)
        if uploaded_data_file.name.endswith(".csv"):
            data = pd.read_csv(file_path)
        elif uploaded_data_file.name.endswith(".xlsx"):
            data = pd.read_excel(file_path)
        else:
            st.error("Unsupported file type. Please upload a CSV or Excel file.")
            data = None

        # If data is valid, pass it to the data visualization tool
        if data is not None:
            # Convert data to list (for the visualization function)
            data_list = data.select_dtypes(include=[np.number]).values.flatten().tolist()

            # Ensure data has at least two columns for plotting
            if data_list:
                try:
                    # Call the visualization function (Using `call` here instead of `invoke`)
                    result = data_viz_tool.call(
                        data=data_list,
                        chart_type=chart_type,
                        interactive=interactive,
                        normalize=normalize,
                        outlier_removal=outlier_removal
                    )

                    if 'error' in result:
                        st.error(f"Error: {result['error']}")
                    else:
                        # Display the image or interactive plot if it's available
                        if interactive and 'interactive_plot_url' in result:
                            st.markdown(f"### Interactive Plot [Click to View]({result['interactive_plot_url']})")
                        elif 'image_path' in result:
                            st.success("Visualization generated successfully!")
                            st.image(result['image_path'], caption="Data Visualization")
                        else:
                            st.warning("No visualization output available.")
                except Exception as e:
                    st.error(f"Error calling data visualization tool: {e}")
            else:
                st.error("No valid numerical data found for visualization.")

# File Processing Tool (PDF/Excel)
if selected_tool == "File Processing Tool (PDF/Excel)":
    st.header("File Processing Tool")
    
    # Upload PDF or Excel file
    uploaded_file = st.file_uploader("Upload a PDF or Excel file", type=["pdf", "xlsx"])

    if uploaded_file:
        file_path = os.path.join(data_folder, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.read())

        # Process the file
        if uploaded_file.name.endswith(".xlsx"):
            result = read_excel_tool_func(file_path)
        else:
            st.error("Unsupported file type. Please upload a PDF or Excel file.")
            result = None

        # Display result from the file processing tool
        if result:
            st.subheader("Processed Output")
            st.write(result)

# Prompt Interaction Tool
elif selected_tool == "Prompt Interaction Tool":
    st.header("Prompt Interaction Tool")
    
    prompt = st.text_area("Enter your prompt", height=150)

    if st.button("Submit Prompt"):
        if prompt:
            # Send prompt to the backend or processing tool
            # Assuming the backend script (`main2.py`) is set up to handle the prompt
            try:
                process = st.session_state.get("process")
                if process:
                    process.stdin.write(prompt + "\n")
                    process.stdin.flush()

                    # Read output from the backend process
                    output = process.stdout.readline()
                    st.subheader("Response from Backend")
                    st.write(output)
                else:
                    st.error("Backend process is not running.")
            except Exception as e:
                st.error(f"Error submitting prompt: {e}")
        else:
            st.warning("Please enter a prompt.")
# Customer Clustering Tool
elif selected_tool == "Customer Clustering Tool":
    st.header("Customer Clustering Tool")
    
    # File upload for customer data (CSV or Excel)
    uploaded_customer_data = st.file_uploader("Upload Customer Data (CSV/Excel)", type=["csv", "xlsx"])

    if uploaded_customer_data:
        file_path = os.path.join(data_folder, uploaded_customer_data.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_customer_data.read())

        # Read customer data (either CSV or Excel)
        if uploaded_customer_data.name.endswith(".csv"):
            customer_data = pd.read_csv(file_path)
        elif uploaded_customer_data.name.endswith(".xlsx"):
            customer_data = pd.read_excel(file_path)
        else:
            st.error("Unsupported file type. Please upload a CSV or Excel file.")
            customer_data = None

        if customer_data is not None:
            # Perform clustering on the numerical data
            numerical_data = customer_data.select_dtypes(include=[np.number])

            if not numerical_data.empty:
                st.subheader("Clustering Results")
                
                # KMeans Clustering with user-defined number of clusters
                num_clusters = st.slider("Select the number of clusters", min_value=2, max_value=10, value=3)
                kmeans = KMeans(n_clusters=num_clusters, random_state=42)
                customer_data["Cluster"] = kmeans.fit_predict(numerical_data)

                # Display the clusters
                st.write(customer_data)

                # Plot the clusters (using Plotly for interactivity)
                st.subheader("Interactive Clustering Visualization")
                
                # Assign random colors to each cluster
                cluster_colors = [random_color() for _ in range(num_clusters)]
                
                # Create a Plotly scatter plot with random colors for clusters
                fig = px.scatter(
                    customer_data, 
                    x=numerical_data.columns[0], 
                    y=numerical_data.columns[1], 
                    color="Cluster", 
                    color_discrete_map={i: cluster_colors[i] for i in range(num_clusters)},
                    title=f"Customer Clustering (k={num_clusters})"
                )
                
                st.plotly_chart(fig)
                # Footer Section
st.sidebar.subheader("About This App")
st.sidebar.write("""
    This is an AI-powered tool for data visualization, file processing, and customer clustering.
    You can upload your files (Excel, CSV), generate beautiful visualizations, 
    or analyze customer data with clustering algorithms like KMeans.
""")

# Displaying Instructions
st.sidebar.subheader("Instructions")
st.sidebar.write("""
    - Choose a tool from the dropdown to get started.
    - Upload your data files (Excel, CSV) for processing and analysis.
    - Visualize your data with bar charts, line graphs, pie charts, or heatmaps.
    - Perform customer clustering on numerical data to gain insights.
""")
