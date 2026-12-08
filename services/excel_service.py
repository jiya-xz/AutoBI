import pandas as pd
import os

ALLOWED_EXTENSIONS = {"xlsx", "xls", "csv"}                 

def allowed_file(filename):                             # shows whether the file is allowed
    """
    Check whether the uploaded file is excel
    """
    return (
        "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS             # rsplit splits the filename from the right side and checks whether the extension is in the allowed extensions
    )                                                                   # returns True if the file is allowed, False otherwise

def get_sheet_names(file_path):                          # shows the sheet names of the excel file
    """
    Return all worksheet names
    """
    excel_file = pd.ExcelFile(file_path)                     # pd.ExcelFile is used to read the excel file
    return excel_file.sheet_names                              # returns the sheet names of the excel file

def load_excel(file_path, sheet_name=0):                     # loads the excel file and returns the dataframe # parameter type: default value of sheet_name is 0, which means the first sheet will be loaded if no sheet name is provided
    """
    Load particular excel worksheet
    """
    df = pd.read_excel (
        file_path, sheet_name=sheet_name                # pd.read_excel is used to read the excel file and convert it into a dataframe
        )

    # remove fully empty rows 
    df = df.dropna(how = "all")                         # dropna is used to remove the empty rows from the dataframe

    # remove fully empty columns
    df = df.dropna(axis=1, how = "all")                  # dropna is used to remove the empty columns from the dataframe

    # remove leading/trailing spaces from column names
    df.columns = [
        str(column).strip()                             # strip() is used to remove the leading and trailing spaces from the column names
        for column in df.columns                           # returns the dataframe with the cleaned column names
    ]

    return df                                           # returns the dataframe