"""Distribuições da forma de ingresso entre os servidores filtrados."""

from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


CORES = ["#002b49", "#008566", "#f3a61e", "#0369a1", "#6366f1",
         "#a16207", "#f43f5e", "#94a3b8", "#7c3aed"]

ESTILO = """
<style>
.ing-card-head { border-bottom: 1px solid #edf1f5; padding-bottom: 12px; }
.ing-card-title { color: #002b49; font-size: 14px; font-weight: 700; }
.ing-card-subtitle { color: #8094ad; font-size: 11px; margin-top: 4px; line-height: 1.5; }
[data-testid="stVerticalBlockBorderWrapper"]:has(.ing-card-head) {
  background: #fff; border: 1px solid #dce4ed; border-radius: 11px;
  box-shadow: 0 1px 3px rgba(15, 42, 65, .06);
}
</style>
"""


def _heading(title, subtitle):
    st.markdown(f'<div class="ing-card-head"><div class="ing-card-title">{escape(title)}</div>'
                f'<div class="ing-card-subtitle">{escape(subtitle)}</div></div>',
                unsafe_allow_html=True)


def _clean(series):
    values = series.astype("object").fillna("Não informado").astype(str).str.strip()
    return values.mask(values.eq(""), "Não informado")


def _layout(fig, height, legend=False):
    fig.update_layout(
        height=height, paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Inter, sans-serif", color="#183650", size=11),
        margin=dict(l=12, r=12, t=18, b=115 if legend else 45),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="top", y=-0.2, x=0),
        xaxis=dict(showgrid=True, gridcolor="#edf1f5", rangemode="tozero", automargin=True),
        yaxis=dict(showgrid=False, automargin=True),
    )
    return fig


def _show(fig, key):
    # O botão de imagem é do Plotly; a expansão em tela cheia é do Streamlit.
    st.plotly_chart(fig, key=key, use_container_width=True,
                    config={"displaylogo": False, "responsive": True, "displayModeBar": True,
                            "toImageButtonOptions": {"format": "png", "filename": key}})


def _category_figure(group, color):
    counts = _clean(group["INGRESSO_GRUPO"]).value_counts().sort_values()
    total = len(group)
    percentages = [100 * int(n) / total for n in counts]
    text = [f"{int(n)} ({percentage:.1f}%)".replace(".", ",")
            for n, percentage in zip(counts, percentages)]
    fig = go.Figure(go.Bar(
        x=counts.tolist(), y=counts.index.tolist(), orientation="h", marker_color=color,
        text=text, textposition="auto", customdata=percentages,
        hovertemplate="Forma de ingresso: %{y}<br>Servidores: %{x}"
                      "<br>Participação na categoria: %{customdata:.1f}%<extra></extra>",
    ))
    _layout(fig, max(300, 135 + 45 * len(counts)))
    fig.update_xaxes(title_text="Servidores")
    return fig


def _comparison_figure(df, rows_col, series_col, row_label):
    """Barras empilhadas, normalizadas separadamente em cada linha."""
    frame = pd.DataFrame({"linha": _clean(df[rows_col]), "serie": _clean(df[series_col])})
    counts = pd.crosstab(frame["linha"], frame["serie"])
    row_totals = counts.sum(axis=1).sort_values(ascending=True, kind="stable")
    counts = counts.reindex(row_totals.index)
    series = counts.sum().sort_values(ascending=False, kind="stable").index.tolist()
    fig = go.Figure()
    for index, name in enumerate(series):
        amounts = counts[name].astype(int)
        percentages = 100 * amounts / row_totals
        fig.add_trace(go.Bar(
            name=name, x=percentages.tolist(), y=counts.index.tolist(), orientation="h",
            marker_color=CORES[index % len(CORES)], customdata=amounts.tolist(),
            text=[f"{value:.1f}%".replace(".", ",") if value >= 8 else "" for value in percentages],
            textposition="inside",
            hovertemplate=f"{row_label}: %{{y}}<br>Servidores: %{{customdata}}"
                          "<br>Participação no grupo: %{x:.1f}%<extra>%{fullData.name}</extra>",
        ))
    _layout(fig, max(360, 240 + 48 * len(counts)), legend=True)
    fig.update_layout(barmode="stack")
    fig.update_xaxes(title_text="Participação no grupo (%)", range=[0, 100], ticksuffix="%")
    return fig


def _category_card(df, category, title, color, key):
    group = df[df["CATEGORIA"] == category]
    with st.container(border=True):
        _heading(title, "Percentuais sobre todos os servidores filtrados desta categoria.")
        if group.empty:
            st.info("Nenhum servidor desta categoria nos filtros selecionados.")
        else:
            _show(_category_figure(group, color), key)


def _comparison_card(df, title, subtitle, rows_col, series_col, row_label, key):
    with st.container(border=True):
        _heading(title, subtitle)
        if df.empty:
            st.info("Nenhum servidor nos filtros selecionados.")
        else:
            _show(_comparison_figure(df, rows_col, series_col, row_label), key)


def render_ingresso_perfil(df):
    """Mostra os indicadores de ingresso, regime jurídico e carga horária."""
    st.markdown(ESTILO, unsafe_allow_html=True)
    docentes, tecnicos = st.columns(2)
    with docentes:
        _category_card(df, "DOCENTE", "Forma de ingresso · Docentes", "#002b49", "ingresso_docentes")
    with tecnicos:
        _category_card(df, "TÉCNICO", "Forma de ingresso · Técnicos", "#008566", "ingresso_tecnicos")

    _comparison_card(df, "Forma de ingresso por regime jurídico",
                     "Participação de cada modalidade no total filtrado de cada regime jurídico registrado.",
                     "REGIME_JURIDICO", "INGRESSO_GRUPO", "Regime jurídico", "ingresso_regime")
    _comparison_card(df, "Carga horária por forma de ingresso",
                     "Participação de cada grupo de carga horária no total filtrado de cada modalidade de ingresso.",
                     "INGRESSO_GRUPO", "CARGA_GRUPO", "Forma de ingresso", "ingresso_carga")
