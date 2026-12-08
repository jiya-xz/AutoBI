from flask import (
    Flask,                             # Flask is used to create the web application, frontend 
    render_template,                    # render_template is used to render the html file
    request,                            # request is used to get the data from the html file
    redirect,                           # redirect is used to redirect the user to another page
    url_for,                            # url_for is used to get the url of the page
    jsonify                                # jsonify is used to convert the data into json format
)

import os                           # os is used to get the path of the file
import uuid                         # tells unique id for each file
import pandas as pd                 # pandas is used to read the excel file and convert it into a dataframe

from werkzeug.utils import secure_filename      # used to secure the filename

from services.excel_service import (            # importing the functions from excel_service.py file
    allowed_file,                               # allowed_file_extension,             # allowed_file_extension is used to check the file extension
    get_sheet_names,                            # get sheet_names is used to get the sheet names of the excel file
    load_excel                                  # load_excel 
)

from services.analyzer import (                 # importing the functions from analyzer.py file
    detect_column_types,                        # detect_column_types is used to detect the types of columns
    generate_kpis,                              # generate_kpis is used to generate the kpis of the data
    generate_summary,                           # generate_summary is used to generate the summary of the data
    get_column_information                      # get_column_information is used to get the information of the columns
)

from services.chart_service import (            # importing the functions from chart_service.py file
    create_charts                                # create_charts is used to create the charts of the data
)
app = Flask(__name__)                               # creating the flask application

# CONFIGURATION

UPLOAD_FOLDER = "uploads"                           # setting the upload folder to "uploads" where the uploaded files will be stored

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER         # setting the upload folder in the flask application configuration

app.config["MAX_CONTENT_LENGTH"] = (                # setting the maximum content length for the uploaded files
    25 * 1024 * 1024
)


os.makedirs(                                        # creating the upload folder if it does not exist
    UPLOAD_FOLDER,
    exist_ok=True
)


# In-memory uploaded file registry
uploaded_files = {}                                 # creating an empty dictionary to store the uploaded files information


# HOME PAGE


@app.route("/")                                     # defining the route for the home page
def index():                                        # defining the function for the home page

    return render_template(                         # rendering the index.html file
        "index.html"
    )



# FILE UPLOAD


@app.route(
    "/upload",
    methods=["POST"]                                # defining the route for the file upload and allowing only POST method
)
def upload():

    if "file" not in request.files:                 # checking if the file is present in the request.files

        return jsonify({                            # returning the error message in json format with status code 400
            "error": "No file uploaded."
        }), 400


    file = request.files["file"]                    # getting the file from the request.files


    if file.filename == "":                         # checking if the file name is empty

        return jsonify({                            # returning the error message in json format with status code 400
            "error": "Please select a file."
        }), 400


    if not allowed_file(file.filename):

        return jsonify({
            "error":
                "Only .xlsx and .xls files are supported."
        }), 400


    file_id = str(uuid.uuid4())

    filename = secure_filename(
        file.filename
    )

    stored_filename = (
        f"{file_id}_{filename}"
    )

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        stored_filename
    )


    file.save(file_path)


    try:

        sheet_names = get_sheet_names(
            file_path
        )

    except Exception as error:

        os.remove(file_path)

        return jsonify({
            "error":
                f"Unable to read Excel file: {str(error)}"
        }), 400


    uploaded_files[file_id] = {

        "path": file_path,

        "original_name": filename,

        "sheets": sheet_names
    }


    first_sheet = sheet_names[0]


    return redirect(
        url_for(
            "dashboard",
            file_id=file_id,
            sheet=first_sheet
        )
    )


# DASHBOARD


@app.route(
    "/dashboard/<file_id>"
)
def dashboard(file_id):

    if file_id not in uploaded_files:

        return redirect(
            url_for("index")
        )


    file_info = uploaded_files[file_id]


    selected_sheet = request.args.get(
        "sheet",
        file_info["sheets"][0]
    )


    if selected_sheet not in file_info["sheets"]:

        selected_sheet = (
            file_info["sheets"][0]
        )


    try:

        df = load_excel(
            file_info["path"],
            selected_sheet
        )

    except Exception as error:

        return f"""
        Error reading worksheet:
        {str(error)}
        """


    column_types = (
        detect_column_types(df)
    )


    kpis = generate_kpis(
        df,
        column_types
    )


    summary = generate_summary(
        df,
        column_types
    )


    charts = create_charts(
        df,
        column_types
    )


    column_info = (
        get_column_information(df)
    )


# FILTER VALUES


    filters = {}

    for column in (
        column_types["categorical"][:6]
    ):

        unique_values = (
            df[column]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        # Prevent huge filters
        if len(unique_values) <= 100:

            filters[column] = sorted(
                unique_values
            )



    # DATA PREVIEW


    preview_df = df.head(100).copy()


    for column in preview_df.columns:

        if pd.api.types.is_datetime64_any_dtype(
            preview_df[column]
        ):

            preview_df[column] = (
                preview_df[column]
                .dt.strftime(
                    "%Y-%m-%d"
                )
            )


    preview_data = (
        preview_df
        .fillna("")
        .to_dict(
            orient="records"
        )
    )


    return render_template(

        "dashboard.html",

        file_id=file_id,

        filename=(
            file_info["original_name"]
        ),

        sheets=file_info["sheets"],

        selected_sheet=selected_sheet,

        kpis=kpis,

        charts=charts,

        summary=summary,

        filters=filters,

        columns=list(df.columns),

        column_info=column_info,

        preview_data=preview_data
    )



# DYNAMIC FILTER API


@app.route(
    "/api/filter/<file_id>",
    methods=["POST"]
)
def filter_dashboard(file_id):

    if file_id not in uploaded_files:

        return jsonify({
            "error": "File not found."
        }), 404


    payload = (
        request.get_json()
        or {}
    )


    sheet = payload.get(
        "sheet",
        uploaded_files[file_id]["sheets"][0]
    )


    selected_filters = (
        payload.get(
            "filters",
            {}
        )
    )


    df = load_excel(
        uploaded_files[file_id]["path"],
        sheet
    )


    # APPLY FILTERS
  

    for column, selected_values in (
        selected_filters.items()
    ):

        if (
            column in df.columns
            and selected_values
        ):

            df = df[
                df[column]
                .astype(str)
                .isin(selected_values)
            ]


    column_types = (
        detect_column_types(df)
    )


    kpis = generate_kpis(                                       # generating the kpis of the data after applying the filters
        df,
        column_types
    )


    charts = create_charts(                                     # generating the charts of the data after applying the filters  
        df,
        column_types
    )


    summary = generate_summary(                                 # generating the summary of the data after applying the filters
        df,
        column_types
    )


    return jsonify({                                            # returning the kpis, charts and summary in json format to the frontend

        "kpis": kpis,

        "charts": charts,

        "summary": summary
    })



# RUN APPLICATION


if __name__ == "__main__":                                      # running the application only if the script is run directly and not imported as a module

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5001
    )