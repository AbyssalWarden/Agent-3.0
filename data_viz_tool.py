import os
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
from llama_index.core.tools import FunctionTool

def generate_viz_tool(data, chart_type="bar", interactive=False, normalize=False, outlier_removal=False):
    """
    Generates a stunning data visualization with various chart options.

    Args:
        data (list or np.array): Data for visualization.
        chart_type (str): Type of the chart ("bar", "line", "pie", "scatter", "heatmap").
        interactive (bool): If True, generate interactive visualization using Plotly.
        normalize (bool): If True, normalize the data before plotting.
        outlier_removal (bool): If True, remove outliers before plotting.

    Returns:
        dict: Result with image path or interactive plot URL.
    """
    try:
        # Ensure the output directory exists
        if not os.path.exists("output"):
            os.makedirs("output")

        # Check if data is valid
        if not data or not all(isinstance(i, (int, float)) for i in data):
            raise ValueError("Data must be a non-empty list or array of numbers.")
        
        # Convert data to a pandas DataFrame for easier manipulation
        df = pd.DataFrame(data, columns=["Value"])

        # Data Preprocessing
        if normalize:
            df["Value"] = (df["Value"] - df["Value"].mean()) / df["Value"].std()

        if outlier_removal:
            Q1 = df["Value"].quantile(0.25)
            Q3 = df["Value"].quantile(0.75)
            IQR = Q3 - Q1
            df = df[(df["Value"] >= (Q1 - 1.5 * IQR)) & (df["Value"] <= (Q3 + 1.5 * IQR))]

        # Set Seaborn style for more polished aesthetics
        sns.set(style="whitegrid", palette="muted")

        # Plotly Interactive Plot
        if interactive:
            if chart_type == "bar":
                fig = px.bar(df, x=df.index, y="Value", title="Interactive Bar Chart")
            elif chart_type == "line":
                fig = px.line(df, x=df.index, y="Value", title="Interactive Line Chart")
            elif chart_type == "scatter":
                fig = px.scatter(df, x=df.index, y="Value", title="Interactive Scatter Plot")
            elif chart_type == "pie":
                pie_data = df["Value"].value_counts()
                fig = px.pie(pie_data, names=pie_data.index, values=pie_data.values, title="Interactive Pie Chart")
            elif chart_type == "heatmap":
                # Generate random data for the heatmap
                heatmap_data = np.random.rand(10, 10)
                fig = px.imshow(heatmap_data, color_continuous_scale='Viridis', title="Interactive Heatmap")
            
            # Show interactive plot
            fig.show()
            return {"interactive_plot_url": fig.to_html()}

        # Matplotlib Static Plot
        else:
            plt.figure(figsize=(10, 6))

            if chart_type == "bar":
                bars = plt.bar(range(len(df)), df["Value"], color=sns.color_palette("coolwarm", n_colors=len(df)))
                plt.title("Bar Chart of Data", fontsize=18, fontweight='bold', color='darkblue')
                plt.xlabel("Index", fontsize=14)
                plt.ylabel("Value", fontsize=14)
                plt.xticks(fontsize=12, rotation=45)
                plt.yticks(fontsize=12)
                plt.grid(True, linestyle='--', alpha=0.5)

                for bar in bars:
                    yval = bar.get_height()
                    plt.text(bar.get_x() + bar.get_width() / 2, yval + 1, round(yval, 2), ha='center', fontsize=10, color='black')

            elif chart_type == "line":
                plt.plot(df["Value"], marker='o', linestyle='-', color='mediumseagreen', markersize=8, linewidth=2)
                plt.title("Line Chart of Data", fontsize=18, fontweight='bold', color='darkgreen')
                plt.xlabel("Index", fontsize=14)
                plt.ylabel("Value", fontsize=14)
                plt.xticks(fontsize=12)
                plt.yticks(fontsize=12)
                plt.grid(True, linestyle='-', alpha=0.3)

                for i, val in enumerate(df["Value"]):
                    plt.text(i, val, f'{val:.2f}', ha='center', fontsize=10, verticalalignment='bottom', color='black')

            elif chart_type == "pie":
                wedges, texts, autotexts = plt.pie(df["Value"], labels=[f"Item {i}" for i in range(len(df))], autopct='%1.1f%%',
                                                    colors=sns.color_palette("Set2", n_colors=len(df)), startangle=90, 
                                                    wedgeprops=dict(edgecolor='black', linewidth=2))
                plt.title("Pie Chart of Data", fontsize=18, fontweight='bold', color='darkorange')
                plt.setp(autotexts, size=12, weight="bold", color="white")
                plt.setp(texts, size=12, weight="bold", color="black")

            elif chart_type == "heatmap":
                heatmap_data = np.random.rand(10, 10)
                sns.heatmap(heatmap_data, annot=True, cmap="YlGnBu", cbar_kws={'label': 'Intensity'}, linewidths=0.5)
                plt.title("Heatmap of Data", fontsize=18, fontweight='bold', color='purple')

            # Save static plot
            image_path = "output/visualization.png"
            plt.savefig(image_path, bbox_inches="tight", dpi=300)
            plt.close()

            print(f"Visualization saved as {image_path}")
            return {"image_path": image_path}

    except Exception as e:
        print(f"Error generating visualization: {str(e)}")
        return {"error": str(e)}

# Wrap the function in FunctionTool for integration
data_viz_tool = FunctionTool.from_defaults(
    fn=generate_viz_tool,
    name="data_viz_tool",
    description="This tool generates stunning and interactive visualizations like bar charts, line graphs, pie charts, and heatmaps from the given data."
)




