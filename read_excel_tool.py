import os
import pandas as pd
from openpyxl import load_workbook
from llama_index.core.tools import FunctionTool

def is_valid_excel_file(file_path):
    """
    Check if the provided file exists, is valid, and is an Excel file.
    """
    if not os.path.exists(file_path):
        print(f"[Error] File does not exist: {file_path}")
        return False

    if not os.path.isfile(file_path):
        print(f"[Error] Path is not a file: {file_path}")
        return False

    if not file_path.endswith((".xls", ".xlsx")):
        print(f"[Error] Invalid file extension for Excel file: {file_path}")
        return False

    try:
        load_workbook(filename=file_path)
        return True
    except Exception as e:
        print(f"[Error] Invalid Excel file ({file_path}): {e}")
        return False

def read_excel_to_dataframe(file_path, sheet_name=None):
    """
    Read an Excel file into a Pandas DataFrame.
    """
    if not is_valid_excel_file(file_path):
        return None

    try:
        df = pd.read_excel(file_path, sheet_name=sheet_name)
        print(f"[Info] Excel file loaded successfully: {file_path}")
        return df
    except Exception as e:
        print(f"[Error] Failed to read Excel file ({file_path}): {e}")
        return None

def validate_dataframe_general(df):
    """
    Perform general validation on a DataFrame.
    """
    if df.empty:
        print("[Error] The Excel file is empty.")
        return False

    # Basic check: Ensure DataFrame has at least one column and one row
    if df.shape[1] == 0:
        print("[Error] The Excel file does not contain any columns.")
        return False

    print(f"[Info] DataFrame validation passed. Columns found: {list(df.columns)}")
    return True

def read_excel_tool_func(file_name: str, sheet_name: str = None):
    """
    Read and validate an Excel file dynamically without predefining expected columns.
    """
    try:
        # Resolve the file path in the `data` folder
        data_folder = os.path.join(os.getcwd(), "data")
        file_path = os.path.join(data_folder, file_name)

        # Read the Excel file
        df = read_excel_to_dataframe(file_path, sheet_name)
        if df is None:
            return {"error": f"Failed to load Excel data. File '{file_name}' may be invalid or unreadable."}

        # Perform general validation
        if not validate_dataframe_general(df):
            return {"error": f"Validation failed for the Excel data in file '{file_name}'. Check the content and format."}

        # Convert DataFrame to a dictionary (list of records)
        data_dict = df.to_dict(orient="records")
        return {"message": f"Excel file '{file_name}' read and validated successfully", "data": data_dict}

    except Exception as e:
        return {"error": f"An unexpected error occurred: {e}"}

# Wrap the function in FunctionTool for agent use
read_excel_tool = FunctionTool.from_defaults(
    fn=read_excel_tool_func,
    name="read_excel_tool",
    description=(
        "This tool dynamically reads and validates any Excel file, without requiring predefined columns. "
        "It returns the data as a dictionary of records."
    )
)









