# layer5_ui/components/charts.py
import plotly.express as px
import pandas as pd

def render_chart(df: pd.DataFrame, viz: dict):
    chart_type = viz.get("chart_type", "table")
    x = viz.get("x_axis")
    y = viz.get("y_axis")
    title = viz.get("title", "Results")
    color = viz.get("color_by")

    # Validate columns exist in df before plotting
    for col in [x, y, color]:
        if col and col not in df.columns:
            col = None  # Silently ignore bad column refs

    if chart_type == "bar":
        return px.bar(df, x=x, y=y, color=color, title=title)
    elif chart_type == "line":
        return px.line(df, x=x, y=y, color=color, title=title, markers=True)
    elif chart_type == "scatter":
        return px.scatter(df, x=x, y=y, color=color, title=title)
    elif chart_type == "pie" and x and y:
        return px.pie(df, names=x, values=y, title=title)
    else:
        return None  # Fall back to st.dataframe in app.py