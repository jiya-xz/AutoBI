import pandas as pd
import numpy as np

def detect_date_columns(df):                                            # creating a function to detect the columns containing dates
    """
    Detect columns containing dates
    """
    date_columns = []                                                   # creating an empty list to store the columns containing dates

    for column in df.columns:                                           # iterating through the columns of the dataframe

        #already datetime
        if pd.api.types.is_datetime64_any_dtype(df[column]):            # if the column is already in datetime format, append it to the date_columns list
            date_columns.append(column)                                 # appending the column name to the date_columns list
            continue                                                    # continue to the next iteration of the loop

        # Try converting object/string columns
        if pd.api.types.is_object_dtype(df[column]):                    # if the column is of object type, try to convert it to datetime format

            non_null = df[column].dropna()                              # dropping the null values from the column to avoid errors during conversion

            if len(non_null) == 0:                                      # if the column has no non-null values, continue to the next iteration of the loop
                continue

            try:                                                        # trying to convert the non-null values of the column to datetime format
                converted = pd.to_datetime(                             # converting the non-null values of the column to datetime format
                    non_null,                                           # using the non-null values of the column
                    errors = "coerce")                                  # if the conversion fails, set the value to NaT (Not a Time)

                success_rate = converted.notna().mean()                 # calculating the success rate of the conversion by checking the proportion of non-null values in the converted series

# if atleast 80% values behave like like dates, consider it a date column
                if success_rate >= 0.8:                                 # if the success rate is greater than or equal to 80%, consider the column as a date column
                    df[column] = pd.to_datetime(                        # converting the entire column to datetime format
                        df[column],                                     # using the original column values
                        errors = "coerce"                               # if the conversion fails, set the value to NaT (Not a Time)
                    )
                    date_columns.append(column)             # appending the column name to the date_columns list    

            except Exception:                                           # if any exception occurs during the conversion, continue to the next iteration of the loop
                pass                                                    # 
            
    return date_columns

def detect_column_types(df):                                            # this function detects the types of columns in the dataframe and returns a dictionary containing the lists of numeric, categorical, and date columns           
    """
    Classify dataset columns.
    """

    date_columns = detect_date_columns(df)                              # calling the detect_date_columns function to get the list of columns containing dates, recursion: function calling itself

    numeric_columns = []                                                # creating an empty list to store the columns containing numeric values

    categorical_columns = []                                            # creating an empty list to store the columns containing categorical values

    for column in df.columns:                                           # iterating through the columns of the dataframe

        if column in date_columns:                                      # if the column is already in the date_columns list, continue to the next iteration of the loop
            continue

        if pd.api.types.is_numeric_dtype(df[column]):                   # if the column is of numeric type, append it to the numeric_columns list
            numeric_columns.append(column)                              # appending the column name to the numeric_columns list

        else:
            categorical_columns.append(column)                          # appending the column name to the categorical_columns list

    return {                                                            # returning in dictionsary datatype to give particular values in key pair
        "numeric": numeric_columns,                                     # returning a dictionary containing the lists of numeric, categorical, and date columns
        "categorical": categorical_columns,                             
        "date": date_columns
    }


def format_number(value):                                               # format_number will show 
    """
    Human readable large numbers.
    """

    try:                                                                # 

        value = float(value)                                            # refers to the value of the number to be formatted, converting it to a float data type

        if abs(value) >= 1_000_000_000:                                 # abs = absolute value, if the absolute value of the number is greater than or equal to 1 billion, divide it by 1 billion and format it with 2 decimal places and add "B" at the end
            return f"{value / 1_000_000_000:.2f}B"                      # f-strings are a way to format strings in Python, the expression inside the curly braces is evaluated and inserted into the string, :.2f means to format the number as a float with 2 decimal places

        elif abs(value) >= 1_000_000:                                   # if the absolute value of the number is greater than or equal to 1 million, divide it by 1 million and format it with 2 decimal places and add "M" at the end
            return f"{value / 1_000_000:.2f}M"                          # returning the formatted string with "M" at the end

        elif abs(value) >= 1_000:                                           
            return f"{value / 1_000:.2f}K"

        elif value.is_integer():
            return f"{int(value):,}"

        else:
            return f"{value:,.2f}"

    except Exception:                                                   # except block is used to handle any exceptions that may occur during the execution of the try block, if any exception occurs, return the value as a string without formatting

        return str(value)                                              # returning the value as a string without formatting

def generate_kpis(df, column_types):                                   # generate_kpis function will generate the kpis of the data and return a list of dictionaries containing the kpis
    """
    Automatically create KPI cards.
    """

    kpis = []                                                           # creating an empty list to store the kpis

    # KPI 1
    kpis.append({                                                       # appending a dictionary containing the title, value, and icon of the kpi to the kpis list
        "title": "Total Records",
        "value": f"{len(df):,}",
        "icon": "bi-table"
    })


    # KPI 2
    kpis.append({
        "title": "Columns",
        "value": str(len(df.columns)),
        "icon": "bi-layout-three-columns"
    })

    # KPI 3
    missing_values = int(df.isnull().sum().sum())               # calculating the total number of missing values in the dataframe by summing the number of null values in each column and then summing the result across all columns

    kpis.append({
        "title": "Missing Values",
        "value": f"{missing_values:,}",                         # formatting the number of missing values with commas as thousands separators and appending it to the kpis list
        "icon": "bi-exclamation-triangle"
    })

    # KPI 4
    duplicates = int(df.duplicated().sum())                     # calculating the total number of duplicate rows in the dataframe by checking for duplicated rows and then summing the result

    kpis.append({
        "title": "Duplicate Rows",
        "value": f"{duplicates:,}",
        "icon": "bi-copy"
    })

    # Automatically create numeric KPI cards
    numeric_columns = column_types["numeric"]                   # getting the list of numeric columns from the column_types dictionary

    for column in numeric_columns[:4]:                              # iterating through the first 4 numeric columns in the list

        total = df[column].sum()                                    # calculating the sum of the values in the column

        kpis.append({
            "title": f"Total {column}",
            "value": format_number(total),
            "icon": "bi-graph-up-arrow"
        })

    return kpis                                                     # returning the list of dictionaries containing the kpis


def generate_summary(df, column_types):                                     # generate_summary function will generate a high-level summary of the data and return a dictionary containing the summary information
    """
    High level dataset summary.
    """

    total_cells = df.shape[0] * df.shape[1]                                 # calculating the total number of cells in the dataframe by multiplying the number of rows (df.shape[0]) by the number of columns (df.shape[1])

    missing_cells = df.isnull().sum().sum()                                 # calculating the total number of missing cells in the dataframe by checking for null values in each cell and then summing the result across all columns

    if total_cells > 0:                                                     # checking if the total number of cells is greater than 0
        completeness = (                                                    # calculating the completeness of the dataframe by subtracting the number of missing cells from the total number of cells, dividing the result by the total number of cells, and multiplying by 100 to get a percentage
            (total_cells - missing_cells)                                   
            / total_cells
        ) * 100
    else:
        completeness = 0                                                    # if the total number of cells is 0, set the completeness to 0 to avoid division by zero error

    return {

        "rows": len(df),                                                    # returning the number of rows in the dataframe

        "columns": len(df.columns),                                         # returning the number of columns in the dataframe

        "numeric_columns":                                                  # returning the number of numeric columns in the dataframe by getting the length of the list of numeric columns from the column_types dictionary
            len(column_types["numeric"]),                                   # len() function is used to get the length of the list of numeric columns

        "categorical_columns":                                              # returning the number of categorical columns in the dataframe by getting the length of the list of categorical columns from the column_types dictionary
            len(column_types["categorical"]),                               # len() function is used to get the length of the list of categorical columns

        "date_columns":                                                     # returning the number of date columns in the dataframe by getting the length of the list of date columns from the column_types dictionary
            len(column_types["date"]),                                      # len() function is used to get the length of the list of date columns

        "missing_values":                                                   # returning the total number of missing cells in the dataframe by converting the missing_cells variable to an integer
            int(missing_cells),                                             # int() function is used to convert the missing_cells variable to an integer

        "duplicates":
            int(df.duplicated().sum()),                                     # returning the total number of duplicate rows in the dataframe by checking for duplicated rows and then summing the result

        "completeness":
            round(completeness, 2)                                          # rounding the completeness value to 2 decimal places and returning it
    }


def get_column_information(df):                                             # get_column_information function will return the information of the columns in the dataframe and return a list of dictionaries containing the column information
    """
    Information shown in Data Overview.
    """

    information = []                                                        # creating an empty list to store the column information

    for column in df.columns:                                               # iterating through the columns of the dataframe

        information.append({                                                # appending a dictionary containing the column name, data type, number of missing values, number of unique values, and percentage of missing values to the information list

            "column": column,   

            "dtype": str(df[column].dtype),

            "missing":
                int(df[column].isnull().sum()),                             # calculating the number of missing values in the column by checking for null values and then summing the result

            "unique":
                int(df[column].nunique()),                                  # calculating the number of unique values in the column by using the nunique() method

            "missing_percentage":                                           # calculating the percentage of missing values in the column
                round(
                    df[column].isnull().mean() * 100,                       # calculating the mean of the null values in the column and multiplying by 100 to get a percentage
                    2
                )
        })

    return information                                                      # returning the list of dictionaries containing the column information