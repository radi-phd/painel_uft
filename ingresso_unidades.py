"""Unidades por ingresso e disponibilidade dos câmpus de lotação."""

from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


_CONFIG = {"displaylogo": False, "displayModeBar": True, "responsive": True,
           "toImageButtonOptions": {"format": "png", "scale": 2}}


def _clean(series):
    values = series.astype("object").fillna("").astype(str).str.strip()
    return values.mask(values.eq(""), "Não informado")


def _units_for_entry(df, entry, limit=10):
    """Retorna os locais conhecidos e o denominador completo da modalidade."""
    entries = _clean(df["INGRESSO_GRUPO"])
    units = _clean(df.loc[entries.eq(entry), "LOTAÇÃO_EXERCÍCIO"])
    total = len(units)
    missing = int(units.eq("Não informado").sum())
    counts = units[units.ne("Não informado")].value_counts()
    # A ordenação alfabética dá estabilidade aos empates.
    counts = counts.sort_index().sort_values(ascending=False, kind="stable").head(limit)
    return counts, total, missing


def _quality_counts(df, extrai_campus, campus_indef):
    """Grupos mutuamente exclusivos de cobertura dos dois campos cadastrais."""
    official = _clean(df["CAMPUS"])
    linked = df["LOTAÇÃO_VINCULADA"].apply(extrai_campus)
    linked = _clean(linked)
    official_missing = official.isin(campus_indef)
    linked_missing = linked.isin(campus_indef)
    return [
        ("Ambos identificados", int((~official_missing & ~linked_missing).sum())),
        ("Só oficial não identificado", int((official_missing & ~linked_missing).sum())),
        ("Só vinculado não identificado", int((~official_missing & linked_missing).sum())),
        ("Ambos não identificados", int((official_missing & linked_missing).sum())),
    ]


def _heading(title, subtitle):
    st.markdown(f'<div class="iu-card-head"><div class="iu-card-title">{escape(title)}</div>'
                f'<div class="iu-card-subtitle">{escape(subtitle)}</div></div>',
                unsafe_allow_html=True)


def _base_layout(fig, height):
    fig.update_layout(
        height=height, paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Inter, sans-serif", color="#183650", size=11),
        margin=dict(l=10, r=30, t=12, b=48), showlegend=False,
        xaxis=dict(showgrid=True, gridcolor="#edf1f5", rangemode="tozero", automargin=True),
        yaxis=dict(showgrid=False, automargin=True),
    )
    return fig


def _units_chart(counts, total):
    rows = list(reversed(list(counts.items())))
    labels = [f'{rank:02d} · ' + (str(name) if len(str(name)) <= 42 else str(name)[:39] + "…")
              for rank, (name, _) in zip(range(len(rows), 0, -1), rows)]
    numbers = [int(n) for _, n in rows]
    detail = [[str(name), 100 * int(n) / total] for name, n in rows]
    text = [f"{n:,}".replace(",", ".") + " (" + f"{pct:.1f}".replace(".", ",") + "%)"
            for n, (_, pct) in zip(numbers, detail)]
    fig = go.Figure(go.Bar(
        x=numbers, y=labels, orientation="h", marker_color="#0369a1",
        text=text, textposition="auto", customdata=detail,
        hovertemplate="Unidade: %{customdata[0]}<br>Servidores: %{x}"
                      "<br>Participação na modalidade: %{customdata[1]:.1f}%<extra></extra>",
    ))
    _base_layout(fig, max(290, 100 + len(rows) * 38))
    fig.update_xaxes(title_text="Servidores")
    return fig


def _quality_chart(counts):
    rows = list(reversed(counts))
    fig = go.Figure(go.Bar(
        x=[value for _, value in rows], y=[label for label, _ in rows], orientation="h",
        marker_color=["#94a3b8", "#f3a61e", "#0369a1", "#008566"],
        text=[f"{value:,}".replace(",", ".") for _, value in rows], textposition="auto",
        hovertemplate="%{y}<br>Registros: %{x}<extra></extra>",
    ))
    _base_layout(fig, 300)
    fig.update_xaxes(title_text="Registros filtrados")
    return fig


def render_ingresso_unidades(df, extrai_campus, campus_indef):
    """Desenha os indicadores usando a base após a aplicação dos filtros."""
    st.markdown("""<style>
.iu-card-head { border-bottom: 1px solid #edf1f5; padding-bottom: 12px; }
.iu-card-title { color: #002b49; font-size: 14px; font-weight: 700; }
.iu-card-subtitle { color: #8094ad; font-size: 11px; margin-top: 4px; line-height: 1.5; }
[data-testid="stVerticalBlockBorderWrapper"]:has(.iu-card-head) {
  background: #fff; border: 1px solid #dce4ed; border-radius: 11px;
  box-shadow: 0 1px 3px rgba(15,42,65,.06);
}
</style>""", unsafe_allow_html=True)

    with st.container(border=True):
        _heading("Principais unidades de exercício por forma de ingresso",
                 "Até dez unidades, com percentuais sobre todos os servidores filtrados da modalidade selecionada.")
        entries = _clean(df["INGRESSO_GRUPO"]).value_counts()
        if entries.empty:
            st.info("Nenhum servidor nos filtros selecionados.")
        else:
            options = entries.sort_index().sort_values(ascending=False, kind="stable").index.tolist()
            entry = st.selectbox("Forma de ingresso", options, key="iu_ingresso")
            counts, total, missing = _units_for_entry(df, entry)
            st.caption(f"{total:,} registro(s) na modalidade; {missing:,} sem unidade de exercício informada."
                       .replace(",", "."))
            if counts.empty:
                st.info("Nenhuma unidade de exercício informada nesta modalidade.")
            else:
                st.plotly_chart(_units_chart(counts, total), use_container_width=True,
                                config=_CONFIG, key="iu_unidades")

    with st.container(border=True):
        _heading("Qualidade da informação de lotação",
                 "Disponibilidade do câmpus nos campos de lotação oficial e vinculada, entre os registros filtrados.")
        counts = _quality_counts(df, extrai_campus, campus_indef)
        st.caption("Os grupos são exclusivos. Câmpus genérico, não informado ou não identificável é tratado como não identificado.")
        if df.empty:
            st.info("Nenhum servidor nos filtros selecionados.")
        else:
            st.plotly_chart(_quality_chart(counts), use_container_width=True,
                            config=_CONFIG, key="iu_qualidade")
