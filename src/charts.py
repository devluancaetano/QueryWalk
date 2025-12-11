import pandas as pd
import streamlit as st
import plotly.express as px


def detect_axes(df: pd.DataFrame):
    """Detecta automaticamente as colunas para gráfico."""
    if df.empty:
        return None, None

    cols = list(df.columns)

    # eixo X = primeira coluna não numérica
    x = None
    for c in cols:
        if not pd.api.types.is_numeric_dtype(df[c]):
            x = c
            break

    # eixo Y = primeira coluna numérica depois da X
    y = None
    for c in cols:
        if pd.api.types.is_numeric_dtype(df[c]):
            y = c
            break

    return x, y


def plot_bar(df: pd.DataFrame, title=""):
    x, y = detect_axes(df)
    if not x or not y:
        st.info("Não há colunas suficientes para gráfico.")
        return

    fig = px.bar(df, x=x, y=y, title=title, text_auto=True)
    st.plotly_chart(fig, use_container_width=True)


def plot_line(df: pd.DataFrame, title=""):
    x, y = detect_axes(df)
    if not x or not y:
        st.info("Não há colunas suficientes para gráfico.")
        return

    fig = px.line(df, x=x, y=y, title=title, markers=True)
    st.plotly_chart(fig, use_container_width=True)


def plot_area(df: pd.DataFrame, title=""):
    x, y = detect_axes(df)
    if not x or not y:
        st.info("Não há colunas suficientes para gráfico.")
        return

    fig = px.area(df, x=x, y=y, title=title)
    st.plotly_chart(fig, use_container_width=True)


def plot_pie(df: pd.DataFrame, title=""):
    x, y = detect_axes(df)
    if not x or not y:
        st.info("Não há colunas suficientes para gráfico.")
        return

    fig = px.pie(df, names=x, values=y, title=title)
    st.plotly_chart(fig, use_container_width=True)


def plot_auto(df: pd.DataFrame, kind="auto", title=""):
    """Escolhe automaticamente o tipo de gráfico."""
    if df.empty:
        st.info("Sem dados para visualizar.")
        return

    if kind == "auto":
        # se X for string e rows < 20 = bar
        if len(df) < 20:
            plot_bar(df, title)
        else:
            plot_line(df, title)
    elif kind == "bar":
        plot_bar(df, title)
    elif kind == "line":
        plot_line(df, title)
    elif kind == "area":
        plot_area(df, title)
    elif kind == "pie":
        plot_pie(df, title)
    else:
        st.info("Tipo de gráfico não reconhecido.")
