import os
import socket

import kagglehub
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html


def get_available_port(start_port=7860, max_tries=20):
    configured_port = os.environ.get("PORT") or os.environ.get("DASH_SERVER_PORT")
    if configured_port:
        return int(configured_port)

    for port in range(start_port, start_port + max_tries):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind(("0.0.0.0", port))
                return port
            except OSError:
                continue

    return start_port


def load_and_prepare_data():
    path = kagglehub.dataset_download("tunguz/online-retail")
    csv_path = os.path.join(path, "Online_Retail.csv")

    df = pd.read_csv(csv_path, encoding="latin1")
    df = df.dropna(subset=["Description"]).copy()
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    df = df.dropna(subset=["CustomerID"])
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df = df.dropna(subset=["InvoiceDate"]).drop_duplicates()
    df["MonthName"] = df["InvoiceDate"].dt.month_name()
    df["Date"] = df["InvoiceDate"].dt.date
    return df


# Load data once so the dashboard is fast and consistent.
df = load_and_prepare_data()
available_months = sorted(df["MonthName"].dropna().unique())
top_product_options = sorted(df["Description"].dropna().unique())

app = Dash(__name__)
app.title = "Online Retail Sales Dashboard"

app.layout = html.Div(
    [
        html.Div(
            [
                html.H1(
                    "Online Retail Sales Dashboard",
                    style={
                        "textAlign": "center",
                        "color": "#0f4c81",
                        "marginBottom": "8px",
                        "fontSize": "34px",
                        "fontWeight": "700",
                    },
                ),
                html.P(
                    "Interactive retail insights with filters for month, country, and product.",
                    style={
                        "textAlign": "center",
                        "color": "#5b6b7a",
                        "marginBottom": "24px",
                        "fontSize": "16px",
                    },
                ),
            ],
            style={"marginBottom": "20px"},
        ),
        html.Div(
            [
                html.Div(
                    [
                        html.Label("Select Month:"),
                        dcc.Dropdown(
                            id="month_dropdown",
                            options=[{"label": month, "value": month} for month in available_months],
                            value=None,
                            placeholder="All Months",
                            clearable=True,
                        ),
                    ],
                    style={"width": "30%", "display": "inline-block", "padding": "10px"},
                ),
                html.Div(
                    [
                        html.Label("Select Country:"),
                        dcc.Dropdown(
                            id="country_dropdown",
                            options=[{"label": country, "value": country} for country in sorted(df["Country"].dropna().unique())],
                            value=None,
                            placeholder="All Countries",
                            clearable=True,
                        ),
                    ],
                    style={"width": "30%", "display": "inline-block", "padding": "10px"},
                ),
                html.Div(
                    [
                        html.Label("Select Product:"),
                        dcc.Dropdown(
                            id="product_dropdown",
                            options=[{"label": product, "value": product} for product in top_product_options],
                            value=None,
                            placeholder="All Products",
                            clearable=True,
                        ),
                    ],
                    style={"width": "35%", "display": "inline-block", "padding": "10px"},
                ),
            ],
            style={"marginBottom": "20px"},
        ),
        html.Div(
            [
                html.Div(
                    [html.H4("Total Revenue", style={"marginBottom": "6px", "color": "#5b6b7a"}), html.H2(id="total_revenue_card", style={"color": "#0f4c81"})],
                    style={
                        "width": "30%",
                        "display": "inline-block",
                        "textAlign": "center",
                        "padding": "22px",
                        "background": "linear-gradient(135deg, #f8fbff 0%, #eef4fb 100%)",
                        "borderRadius": "14px",
                        "margin": "10px",
                        "boxShadow": "0 4px 12px rgba(15, 76, 129, 0.12)",
                        "border": "1px solid #dce8f4",
                    },
                ),
                html.Div(
                    [html.H4("Total Orders", style={"marginBottom": "6px", "color": "#5b6b7a"}), html.H2(id="total_orders_card", style={"color": "#0f4c81"})],
                    style={
                        "width": "30%",
                        "display": "inline-block",
                        "textAlign": "center",
                        "padding": "22px",
                        "background": "linear-gradient(135deg, #f8fbff 0%, #eef4fb 100%)",
                        "borderRadius": "14px",
                        "margin": "10px",
                        "boxShadow": "0 4px 12px rgba(15, 76, 129, 0.12)",
                        "border": "1px solid #dce8f4",
                    },
                ),
                html.Div(
                    [html.H4("Average Transaction", style={"marginBottom": "6px", "color": "#5b6b7a"}), html.H2(id="avg_transaction_card", style={"color": "#0f4c81"})],
                    style={
                        "width": "30%",
                        "display": "inline-block",
                        "textAlign": "center",
                        "padding": "22px",
                        "background": "linear-gradient(135deg, #f8fbff 0%, #eef4fb 100%)",
                        "borderRadius": "14px",
                        "margin": "10px",
                        "boxShadow": "0 4px 12px rgba(15, 76, 129, 0.12)",
                        "border": "1px solid #dce8f4",
                    },
                ),
            ],
            style={"textAlign": "center", "marginBottom": "18px"},
        ),
        html.Div(
            [
                html.Div(
                    [dcc.Graph(id="bar_chart")],
                    style={
                        "width": "49%",
                        "display": "inline-block",
                        "verticalAlign": "top",
                        "padding": "8px",
                        "backgroundColor": "#ffffff",
                        "borderRadius": "14px",
                        "boxShadow": "0 4px 16px rgba(0,0,0,0.06)",
                    },
                ),
                html.Div(
                    [dcc.Graph(id="pie_chart")],
                    style={
                        "width": "49%",
                        "display": "inline-block",
                        "verticalAlign": "top",
                        "padding": "8px",
                        "backgroundColor": "#ffffff",
                        "borderRadius": "14px",
                        "boxShadow": "0 4px 16px rgba(0,0,0,0.06)",
                    },
                ),
            ],
            style={"marginBottom": "14px"},
        ),
        html.Div(
            [
                html.Div(
                    [dcc.Graph(id="line_chart")],
                    style={
                        "width": "49%",
                        "display": "inline-block",
                        "verticalAlign": "top",
                        "padding": "8px",
                        "backgroundColor": "#ffffff",
                        "borderRadius": "14px",
                        "boxShadow": "0 4px 16px rgba(0,0,0,0.06)",
                    },
                ),
                html.Div(
                    [dcc.Graph(id="box_plot")],
                    style={
                        "width": "49%",
                        "display": "inline-block",
                        "verticalAlign": "top",
                        "padding": "8px",
                        "backgroundColor": "#ffffff",
                        "borderRadius": "14px",
                        "boxShadow": "0 4px 16px rgba(0,0,0,0.06)",
                    },
                ),
            ]
        ),
    ],
    style={"padding": "25px", "fontFamily": "Arial", "backgroundColor": "#f7f9fc"},
)


@app.callback(
    [
        Output("total_revenue_card", "children"),
        Output("total_orders_card", "children"),
        Output("avg_transaction_card", "children"),
        Output("bar_chart", "figure"),
        Output("line_chart", "figure"),
        Output("pie_chart", "figure"),
        Output("box_plot", "figure"),
    ],
    [
        Input("month_dropdown", "value"),
        Input("country_dropdown", "value"),
        Input("product_dropdown", "value"),
    ],
)
def update_dashboard(selected_month, selected_country, selected_product):
    filtered_df = df.copy()

    if selected_month:
        filtered_df = filtered_df[filtered_df["MonthName"] == selected_month]
    if selected_country:
        filtered_df = filtered_df[filtered_df["Country"] == selected_country]
    if selected_product:
        filtered_df = filtered_df[filtered_df["Description"] == selected_product]

    total_revenue = filtered_df["Revenue"].sum() if not filtered_df.empty else 0.0
    total_orders = filtered_df["InvoiceNo"].nunique() if not filtered_df.empty else 0
    avg_transaction = filtered_df["Revenue"].mean() if not filtered_df.empty else 0.0

    total_revenue_text = f"${total_revenue:,.2f}"
    total_orders_text = f"{total_orders:,}"
    avg_transaction_text = f"${avg_transaction:,.2f}"

    top_products_dash = (
        filtered_df.groupby("Description")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    fig_bar = px.bar(
        top_products_dash,
        x="Revenue",
        y="Description",
        orientation="h",
        title="Top 10 Products by Revenue",
    )
    fig_bar.update_layout(
        yaxis={"categoryorder": "total ascending"},
        xaxis_title="Revenue",
        yaxis_title="Product",
        height=450,
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        margin=dict(l=20, r=20, t=50, b=20),
        title_x=0.5,
    )

    daily_revenue_dash = filtered_df.groupby("Date")["Revenue"].sum().reset_index()
    fig_line = px.line(daily_revenue_dash, x="Date", y="Revenue", title="Daily Revenue Trend")
    fig_line.update_layout(
        xaxis_title="Date",
        yaxis_title="Revenue",
        height=450,
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        margin=dict(l=20, r=20, t=50, b=20),
        title_x=0.5,
    )

    country_share_dash = (
        filtered_df.groupby("Country")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(8)
        .reset_index()
    )
    fig_pie = px.pie(country_share_dash, names="Country", values="Revenue", title="Revenue Share by Country")
    fig_pie.update_layout(
        height=450,
        paper_bgcolor="#ffffff",
        margin=dict(l=20, r=20, t=50, b=20),
        title_x=0.5,
    )

    top_countries = (
        filtered_df.groupby("Country")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .index
    )
    box_df = filtered_df[filtered_df["Country"].isin(top_countries)]
    fig_box = px.box(box_df, x="Country", y="Revenue", title="Revenue Distribution by Country", points=False)
    fig_box.update_layout(
        xaxis_title="Country",
        yaxis_title="Revenue",
        height=450,
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        margin=dict(l=20, r=20, t=50, b=20),
        title_x=0.5,
    )

    return (
        total_revenue_text,
        total_orders_text,
        avg_transaction_text,
        fig_bar,
        fig_line,
        fig_pie,
        fig_box,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=get_available_port(), debug=False)
