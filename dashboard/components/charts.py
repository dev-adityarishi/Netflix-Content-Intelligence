"""Reusable chart builders. Every function returns a themed Plotly figure."""

import plotly.express as px
import plotly.graph_objects as go
from utils.helpers import apply_plotly_theme, NETFLIX_RED, CHART_COLORWAY


def bar_chart(df, x, y, title="", orientation="v", color=None, height=420):
    fig = px.bar(
        df, x=x, y=y, orientation=orientation, title=title,
        color=color if color else x, text_auto=True,
    )
    fig.update_traces(marker_line_width=0)
    fig.update_layout(showlegend=False)
    return apply_plotly_theme(fig, height)


def donut_chart(df, names, values, title="", height=420):
    fig = px.pie(df, names=names, values=values, hole=0.55, title=title)
    fig.update_traces(textinfo="percent+label", marker=dict(line=dict(color="#141414", width=2)))
    return apply_plotly_theme(fig, height)


def line_chart(df, x, y, color=None, title="", height=420, markers=True):
    fig = px.line(df, x=x, y=y, color=color, title=title, markers=markers)
    return apply_plotly_theme(fig, height)


def area_chart(df, x, y, color=None, title="", height=420):
    fig = px.area(df, x=x, y=y, color=color, title=title)
    return apply_plotly_theme(fig, height)


def histogram(df, x, title="", nbins=30, color=None, height=420):
    fig = px.histogram(df, x=x, nbins=nbins, title=title, color=color)
    fig.update_traces(marker_line_width=0)
    return apply_plotly_theme(fig, height)


def choropleth_map(df, locations, values, title="", height=520):
    fig = px.choropleth(
        df, locations=locations, locationmode="country names",
        color=values, color_continuous_scale=["#2A2A2A", "#831010", "#E50914"],
        title=title,
    )
    fig.update_geos(
        bgcolor="rgba(0,0,0,0)",
        showframe=False,
        showcoastlines=False,
        landcolor="#1F1F1F",
        oceancolor="#141414",
        showocean=True,
    )
    return apply_plotly_theme(fig, height)


def heatmap(corr_df, title="", height=460):
    fig = px.imshow(
        corr_df, text_auto=".2f", color_continuous_scale=["#141414", "#831010", "#E50914"],
        title=title, aspect="auto",
    )
    return apply_plotly_theme(fig, height)


def scatter_chart(df, x, y, color=None, size=None, title="", height=460):
    fig = px.scatter(df, x=x, y=y, color=color, size=size, title=title, opacity=0.75)
    return apply_plotly_theme(fig, height)


def grouped_bar(df, x, y, color, title="", height=440, barmode="group"):
    fig = px.bar(df, x=x, y=y, color=color, barmode=barmode, title=title)
    return apply_plotly_theme(fig, height)
