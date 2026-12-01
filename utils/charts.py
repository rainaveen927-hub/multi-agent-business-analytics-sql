import pandas as pd
import plotly.express as px


def create_chart(rows: list[dict], spec: dict):
    if not rows or spec.get("chart_type", "none") == "none":
        return None
    df = pd.DataFrame(rows)
    chart_type = spec.get("chart_type")
    title = spec.get("title", "Business Analytics")
    x = spec.get("x_column")
    y = spec.get("y_column")
    color = spec.get("color_column")
    if x not in df.columns or (y and y not in df.columns):
        return None
    color_arg = color if color in df.columns else None
    if chart_type == "line":
        return px.line(df, x=x, y=y, color=color_arg, title=title, markers=True)
    if chart_type == "bar":
        return px.bar(df, x=x, y=y, color=color_arg, title=title)
    if chart_type == "horizontal_bar":
        return px.bar(df, x=y, y=x, color=color_arg, orientation="h", title=title)
    if chart_type == "scatter":
        return px.scatter(df, x=x, y=y, color=color_arg, title=title)
    if chart_type == "pie" and y:
        return px.pie(df, names=x, values=y, title=title)
    return None
