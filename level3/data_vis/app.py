import dash
from dash import dcc, html, Input, Output, State, ctx
import dash_bootstrap_components as dbc
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import base64
import io
import json

from data import SAMPLE_DATASETS, compute_stats

app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    title = "Data Visualization Tool"
)

CHART_TYPES = [
    {"label": "📊Bar",    "value": "bar"},
    {"label": "📈 Line",      "value": "line"},
    {"label": "🔵 Scatter",   "value": "scatter"},
    {"label": "🥧 Pie",       "value": "pie"},
    {"label": "📉 Histogram", "value": "histogram"},
    {"label": "📦 Box Plot",  "value": "box"},
]
app.layout = dbc.Container([

    dbc.Row(dbc.Col(html.Div([
        html.H1("Data Visualization Tool", className="app-title"),
        html.P("Upload a CSV or explore sample datasets with interactive charts",className ="app-subtitle"),
        ], className="header-block")), class_name="mb-4"),

    dbc.Row([
        dbc.Col([
            html.Label("Chart Type", className="control-label"),
            dbc.RadioItems(
                id="chart-type",
                options=CHART_TYPES,
                value="bar",
                inline=True,
                class_name="chart-type-radio",
            ),
        ], md=7),

        dbc.Col([
            html.Label("Sample Dataset", className="control-label"),
            dbc.Select(
                id="dataset-select",
                options=[{"label": k, "value": k} for k in SAMPLE_DATASETS],
                value=list(SAMPLE_DATASETS.keys())[0],
                class_name="dataset-select",
            ),
        ], md=3),

        # Upload
        dbc.Col([
            html.Label("Upload CSV", className="control-label"),
            dcc.Upload(
                id="upload-data",
                children=html.Div([html.I(className="upload-icon"), " Upload"]),
                className="upload-btn",
                accept=".csv",
            ),
        ], md=2),
    ], class_name="controls-row mb-3 align-items-end"),

# Upload status
html.Div(id="upload-status", className="upload-status"),

# Stats cards
html.Div(id="stats-row", className="stats-row mb-3"),
    
# Chart
dbc.Card(
    dbc.CardBody(
        dcc.Graph(id="main-chart", config={"displayModeBar": True,
                                           "modeBarButtonsToRemove": ["lasso2d"],
                                           "displaylogo": False},
                style={"height": "450px"})

    ),
    class_name="chart-card mb-4",
),

# Data preview
dbc.Card([
    dbc.CardHeader(html.Span("DataPreview", className="preview-title")),
    dbc.CardBody(html.Div(id="data-preview", className="data-preview")),
    ], class_name="preview-card mb-4"),

# Hidden store for active data
dcc.Store(id="active-data"),

], fluid=True, class_name="main-container")



# ── Callbacks ──
 
@app.callback(
    Output("active-data", "data"),
    Output("upload-status", "children"),
    Input("dataset-select", "value"),
    Input("upload-data", "contents"),
    State("upload-data", "filename"),
)
def update_active_data(dataset_name, upload_contents, filename):
    triggered = ctx.triggered_id
 
    if triggered == "upload-data" and upload_contents:
        try:
            content_type, content_string = upload_contents.split(",")
            decoded = base64.b64decode(content_string)
            df = pd.read_csv(io.StringIO(decoded.decode("utf-8")))
            df.columns = df.columns.str.strip()
            status = dbc.Alert(f"✅  Loaded '{filename}' — {len(df)} rows, {len(df.columns)} columns",
                               color="success", dismissable=True, class_name="mt-1 py-2")
            return df.to_json(date_format="iso", orient="split"), status
        except Exception as e:
            status = dbc.Alert(f"❌  Could not parse file: {e}", color="danger",
                               dismissable=True, class_name="mt-1 py-2")
            return dash.no_update, status
 
    # Default: sample dataset
    df = SAMPLE_DATASETS[dataset_name]["df"]
    return df.to_json(date_format="iso", orient="split"), ""
 
 
@app.callback(
    Output("stats-row", "children"),
    Output("main-chart", "figure"),
    Output("data-preview", "children"),
    Input("active-data", "data"),
    Input("chart-type", "value"),
    State("dataset-select", "value"),
)
def render_all(json_data, chart_type, dataset_name):
    if not json_data:
        return [], go.Figure(), ""
 
    df = pd.read_json(io.StringIO(json_data), orient="split")
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    cat_cols = df.select_dtypes(exclude="number").columns.tolist()
 
    # Pick x / y intelligently
    x_col = cat_cols[0] if cat_cols else df.columns[0]
    y_col = numeric_cols[0] if numeric_cols else df.columns[min(1, len(df.columns)-1)]
 
    # ── Stats ──
    stats = compute_stats(df[y_col]) if y_col in numeric_cols else {}
    stat_cards = [
        _stat_card("Rows", f"{len(df):,}"),
        *([
            _stat_card("Sum",    _fmt(stats["sum"])),
            _stat_card("Mean",   _fmt(stats["mean"])),
            _stat_card("Median", _fmt(stats["median"])),
            _stat_card("Min",    _fmt(stats["min"])),
            _stat_card("Max",    _fmt(stats["max"])),
            _stat_card("Std Dev",_fmt(stats["std"])),
        ] if stats else []),
    ]
 
    # ── Chart ──
    template = "plotly_white"
    colors = px.colors.qualitative.Set2
 
    fig = go.Figure()
 
    if chart_type == "bar":
        fig = px.bar(df, x=x_col, y=y_col, color_discrete_sequence=colors,
                     template=template)
        fig.update_traces(marker_line_width=0, opacity=0.85)
 
    elif chart_type == "line":
        fig = px.line(df, x=x_col, y=y_col, markers=True,
                      color_discrete_sequence=colors, template=template)
        fig.update_traces(line_width=2.5)
 
    elif chart_type == "scatter":
        color_col = cat_cols[0] if len(cat_cols) > 0 else None
        size_col  = numeric_cols[1] if len(numeric_cols) > 1 else None
        fig = px.scatter(df, x=numeric_cols[0] if len(numeric_cols) > 1 else x_col,
                         y=y_col, color=color_col, size=size_col,
                         color_discrete_sequence=colors, template=template,
                         hover_data=df.columns[:4])
 
    elif chart_type == "pie":
        fig = px.pie(df, names=x_col, values=y_col,
                     color_discrete_sequence=colors, template=template,
                     hole=0.35)
        fig.update_traces(textposition="inside", textinfo="percent+label")
 
    elif chart_type == "histogram":
        fig = px.histogram(df, x=y_col, nbins=20,
                           color_discrete_sequence=colors, template=template)
        fig.update_traces(marker_line_width=0.5, marker_line_color="white")
 
    elif chart_type == "box":
        if cat_cols:
            fig = px.box(df, x=x_col, y=y_col,
                         color=x_col, color_discrete_sequence=colors,
                         template=template, points="outliers")
        else:
            fig = px.box(df, y=y_col, color_discrete_sequence=colors,
                         template=template, points="outliers")
 
    fig.update_layout(
        margin=dict(l=40, r=20, t=40, b=40),
        font=dict(family="Inter, system-ui, sans-serif", size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(showgrid=True, gridcolor="rgba(0,0,0,0.06)"),
        yaxis=dict(showgrid=True, gridcolor="rgba(0,0,0,0.06)"),
        title=dict(
            text=f"{dataset_name} — {chart_type.title()} Chart",
            font=dict(size=15, color="#374151"),
        ) if dataset_name else {},
    )
 
    # ── Preview table ──
    preview_df = df.head(8)
    table = dbc.Table.from_dataframe(
        preview_df, striped=True, bordered=False, hover=True,
        responsive=True, class_name="preview-table", size="sm",
    )
 
    return stat_cards, fig, table
 
 
def _stat_card(label, value):
    return dbc.Col(html.Div([
        html.Div(label, className="stat-label"),
        html.Div(value, className="stat-value"),
    ], className="stat-card"), xs=6, sm=4, md=2)
 
 
def _fmt(v):
    if abs(v) >= 1_000_000:
        return f"{v/1_000_000:.2f}M"
    if abs(v) >= 1_000:
        return f"{v/1_000:.1f}K"
    return f"{v:.2f}"
 
 
if __name__ == "__main__":
    app.run(debug=True, port=8050)
