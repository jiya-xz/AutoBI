import pandas as pd                                             # importing the pandas library as pd to work with dataframes and perform data manipulation tasks
import plotly.express as px                                     # importing the plotly.express library as px to create interactive visualizations


def apply_theme(fig):                                           # apply_theme function will apply a common styling to the plotly figures and return the updated figure
    """
    Apply common styling to Plotly figures.
    """

    fig.update_layout(                                          # updating the layout of the figure with the following parameters
        template="plotly_white",

        margin=dict(                                            # setting the margins of the figure with the following parameters
            l=40,
            r=20,
            t=60,
            b=40
        ),

        font=dict(                                              # setting the font of the figure with the following parameters
            family="Inter, Arial"
        ),

        paper_bgcolor="white",

        plot_bgcolor="white",

        hoverlabel=dict(
            font_size=13
        )
    )

    return fig                                                  # returning the updated figure with the applied theme


def create_charts(df, column_types):
    """
    Automatically generate charts based on
    detected column types.
    """

    charts = []                                                     # creating an empty list to store the generated charts

    numeric_columns = column_types.get(                             # getting the list of numeric columns from the column_types dictionary, if it exists, otherwise returning an empty list
        "numeric",                                                  
        []
    )

    categorical_columns = column_types.get(                         # getting the list of categorical columns from the column_types dictionary, if it exists, otherwise returning an empty list
        "categorical",
        []
    )

    date_columns = column_types.get(                                # getting the list of date columns from the column_types dictionary, if it exists, otherwise returning an empty list
        "date",
        []
    )

# for Category + Number = Barchart

    if (                                                            # checking if there are any categorical columns and numeric columns to create a bar chart
        categorical_columns
        and numeric_columns
    ):

        category = categorical_columns[0]                           # getting the first categorical column from the list of categorical columns to use as the category for the bar chart

        numeric = numeric_columns[0]                                # getting the first numeric column from the list of numeric columns to use as the numeric value for the bar chart


        try:

            grouped = (                                             # grouping the dataframe by the category column and summing the numeric values, then resetting the index and sorting the values in descending order to get the top 15 categories with the highest numeric values
                df.groupby(                                         # groupby() method is used to group the dataframe by the category column
                    category,
                    dropna=False                                    # dropna parameter is set to False to include the missing values in the category column in the grouping
                )[numeric]
                .sum()
                .reset_index()
                .sort_values(
                    numeric,                                        # sorting the values of the numeric column in descending order to get the top 15 categories with the highest numeric values
                    ascending=False
                )
                .head(15)                                           # getting the top 15 categories with the highest numeric values
            )
# dropna means that if there are any missing values in the category column, they will be included in the grouping and treated as a separate category. This is important because if we drop the missing values, we may lose important information about the data and the resulting chart may not accurately represent the distribution of the numeric values across all categories. By including the missing values as a separate category, we can see how they compare to the other categories and get a more complete picture of the data.

            grouped[category] = (                                   # filling the missing values in the category column with "Unknown" and converting the values to string type to avoid any issues with the plotly bar chart
                grouped[category]
                .fillna("Unknown")
                .astype(str)
            )


            fig = px.bar(                                           # creating a bar chart using the plotly express library with the grouped dataframe, category column as x-axis, numeric column as y-axis, and a title for the chart
                grouped,
                x=category,
                y=numeric,
                title=f"{numeric} by {category}"                    # 
            )


            apply_theme(fig)


            charts.append({

                "title":
                    f"{numeric} by {category}",

                "figure":
                    fig.to_json(),

                "type":
                    "bar"

            })

        except Exception as error:

            print(
                "Bar chart error:",
                error
            )



# For CATEGORY -- DONUT CHART
    

    if categorical_columns:

        category = categorical_columns[0]


        try:

            category_data = (
                df[category]
                .fillna("Unknown")
                .astype(str)
                .value_counts()
                .head(10)
                .reset_index()
            )


            category_data.columns = [
                category,
                "Count"
            ]


            fig = px.pie(
                category_data,
                names=category,
                values="Count",
                hole=0.55,
                title=f"{category} Distribution"
            )


            apply_theme(fig)


            charts.append({

                "title":
                    f"{category} Distribution",

                "figure":
                    fig.to_json(),

                "type":
                    "donut"

            })

        except Exception as error:

            print(
                "Donut chart error:",
                error
            )


# For DATE + NUMERIC --- LINE CHART


    if (
        date_columns
        and numeric_columns
    ):

        date_column = date_columns[0]

        numeric = numeric_columns[0]


        try:

            temp_df = df[
                [date_column, numeric]
            ].dropna()


            if not temp_df.empty:

                temp_df = temp_df.copy()


                temp_df[date_column] = (
                    pd.to_datetime(
                        temp_df[date_column],
                        errors="coerce"
                    )
                )


                temp_df = temp_df.dropna(
                    subset=[date_column]
                )


                trend = (
                    temp_df
                    .set_index(date_column)
                    .resample("ME")[numeric]
                    .sum()
                    .reset_index()
                )


                if not trend.empty:

                    fig = px.line(
                        trend,
                        x=date_column,
                        y=numeric,
                        markers=True,
                        title=f"{numeric} Trend"
                    )


                    apply_theme(fig)


                    charts.append({

                        "title":
                            f"{numeric} Trend",

                        "figure":
                            fig.to_json(),

                        "type":
                            "line"

                    })

        except Exception as error:

            print(
                "Line chart error:",
                error
            )



# for NUMERIC --- HISTOGRAM


    if numeric_columns:

        numeric = numeric_columns[0]


        try:

            fig = px.histogram(
                df,
                x=numeric,
                nbins=30,
                title=f"{numeric} Distribution"
            )


            apply_theme(fig)


            charts.append({

                "title":
                    f"{numeric} Distribution",

                "figure":
                    fig.to_json(),

                "type":
                    "histogram"

            })

        except Exception as error:

            print(
                "Histogram error:",
                error
            )


# TWO NUMERIC COLUMNS ---- SCATTER


    if len(numeric_columns) >= 2:

        x_column = numeric_columns[0]

        y_column = numeric_columns[1]


        try:

            fig = px.scatter(
                df,
                x=x_column,
                y=y_column,
                title=f"{x_column} vs {y_column}"
            )


            apply_theme(fig)


            charts.append({

                "title":
                    f"{x_column} vs {y_column}",

                "figure":
                    fig.to_json(),

                "type":
                    "scatter"

            })

        except Exception as error:

            print(
                "Scatter chart error:",
                error
            )



# SECOND CATEGORY + NUMERIC ---> AVERAGE BAR
    

    if (
        len(categorical_columns) >= 2
        and numeric_columns
    ):

        category = categorical_columns[1]

        numeric = numeric_columns[0]


        try:

            grouped = (
                df.groupby(
                    category,
                    dropna=False
                )[numeric]
                .mean()
                .reset_index()
                .sort_values(
                    numeric,
                    ascending=False
                )
                .head(15)
            )


            grouped[category] = (
                grouped[category]
                .fillna("Unknown")
                .astype(str)
            )


            fig = px.bar(
                grouped,
                x=category,
                y=numeric,
                title=f"Average {numeric} by {category}"
            )


            apply_theme(fig)


            charts.append({

                "title":
                    f"Average {numeric} by {category}",

                "figure":
                    fig.to_json(),

                "type":
                    "bar"

            })

        except Exception as error:

            print(
                "Average bar chart error:",
                error
            )


  
# CORRELATION HEATMAP


    if len(numeric_columns) >= 2:

        try:

            correlation = (
                df[numeric_columns]
                .corr()
                .round(2)
            )


            fig = px.imshow(
                correlation,
                text_auto=True,
                aspect="auto",
                title="Correlation Matrix"
            )


            apply_theme(fig)


            charts.append({

                "title":
                    "Correlation Matrix",

                "figure":
                    fig.to_json(),

                "type":
                    "heatmap"

            })

        except Exception as error:

            print(
                "Correlation chart error:",
                error
            )


# RETURN ALL GENERATED CHARTS

    return charts