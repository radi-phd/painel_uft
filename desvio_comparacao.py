"""Indicadores da comparação dos câmpus de lotação oficial e vinculada."""

from html import escape

import plotly.graph_objects as go
import streamlit as st


def _heading(title, subtitle):
    st.markdown(
        '<div class="age-card-head"><div class="age-card-title">'
        f'{escape(title)}</div><div class="age-card-subtitle">'
        f'{escape(subtitle)}</div></div>', unsafe_allow_html=True,
    )


def _number(value):
    return f"{value:,}".replace(",", ".")


def _percent(value, total):
    return f"{100 * value / total:.1f}".replace(".", ",") + "%" if total else "—"


def _show(fig, key):
    # A barra Plotly contém o download em PNG; o contêiner Streamlit oferece expansão.
    st.plotly_chart(fig, use_container_width=True, key=key,
                    config={"displaylogo": False, "displayModeBar": True,
                            "responsive": True})


def _status_figure(equal, different, unavailable):
    values = [equal, different, unavailable]
    total = sum(values)
    labels = [f"{_number(n)} ({_percent(n, total)})" for n in values]
    fig = go.Figure(go.Bar(
        x=["Mesmo câmpus", "Câmpus diferentes", "Não avaliável"], y=values,
        text=labels, textposition="auto", marker_color=["#008566", "#d97706", "#94a3b8"],
        hovertemplate="%{x}<br>Servidores: %{y}<extra></extra>",
    ))
    fig.update_layout(height=330, paper_bgcolor="white", plot_bgcolor="white",
                      font=dict(family="Inter, sans-serif", color="#183650", size=11),
                      margin=dict(l=12, r=12, t=15, b=40),
                      xaxis=dict(showgrid=False, automargin=True),
                      yaxis=dict(title="Servidores", showgrid=True, gridcolor="#edf1f5",
                                 rangemode="tozero", automargin=True))
    return fig


def _campus_counts(df):
    evaluable = df["DESVIO_AVAL"].fillna(False).astype(bool)
    base = df.loc[evaluable, ["CAMPUS", "DESVIO"]].copy()
    if base.empty:
        return base
    base["DESVIO"] = base["DESVIO"].fillna(False).astype(bool)
    summary = base.groupby("CAMPUS", dropna=False, observed=True)["DESVIO"].agg(
        diferentes="sum", avaliaveis="size").reset_index()
    summary["percentual"] = summary["diferentes"] * 100 / summary["avaliaveis"]
    return summary.sort_values(["diferentes", "CAMPUS"], ascending=[True, True])


def _campus_figure(summary):
    text = [f'{_number(int(row.diferentes))} ({_percent(int(row.diferentes), int(row.avaliaveis))})'
            for row in summary.itertuples()]
    customdata = [[int(row.avaliaveis), _percent(int(row.diferentes), int(row.avaliaveis))]
                  for row in summary.itertuples()]
    fig = go.Figure(go.Bar(
        x=summary["diferentes"].tolist(), y=summary["CAMPUS"].tolist(), orientation="h",
        marker_color="#0369a1", text=text, textposition="outside", cliponaxis=False,
        customdata=customdata,
        hovertemplate=('%{y}<br>Câmpus diferentes: %{x}<br>Avaliáveis: %{customdata[0]}'
                       '<br>Percentual entre avaliáveis: %{customdata[1]}<extra></extra>'),
    ))
    maximum = int(summary["diferentes"].max())
    fig.update_layout(height=max(330, 50 * len(summary)), paper_bgcolor="white",
                      plot_bgcolor="white", font=dict(family="Inter, sans-serif", color="#183650", size=11),
                      margin=dict(l=12, r=90, t=15, b=45),
                      xaxis=dict(title="Servidores com câmpus diferentes", showgrid=True,
                                 gridcolor="#edf1f5", range=[0, max(1, maximum * 1.25)],
                                 dtick=1 if maximum <= 5 else None, automargin=True),
                      yaxis=dict(showgrid=False, automargin=True))
    return fig


def render_comparacao(df):
    """Apresenta números e taxas a partir do quadro já filtrado."""
    st.markdown("""<style>
    .age-card-head { border-bottom: 1px solid #edf1f5; padding-bottom: 12px; }
    .age-card-title { color: #002b49; font-size: 14px; font-weight: 700; }
    .age-card-subtitle { color: #8094ad; font-size: 11px; margin-top: 4px; line-height: 1.5; }
    [data-testid="stVerticalBlockBorderWrapper"]:has(.age-card-head) {
      background: #fff; border: 1px solid #dce4ed; border-radius: 11px;
      box-shadow: 0 1px 3px rgba(15,42,65,.06);
    }
    </style>""", unsafe_allow_html=True)
    evaluable = df["DESVIO_AVAL"].fillna(False).astype(bool)
    different = evaluable & df["DESVIO"].fillna(False).astype(bool)
    n_evaluable, n_different = int(evaluable.sum()), int(different.sum())
    equal, unavailable = n_evaluable - n_different, len(df) - n_evaluable

    left, right = st.columns([1, 1.3])
    with left, st.container(border=True):
        _heading("Comparação das lotações oficial e vinculada",
                 "Os percentuais das barras usam todos os registros filtrados")
        if df.empty:
            st.info("Nenhum registro nos filtros selecionados.")
        else:
            _show(_status_figure(equal, n_different, unavailable), "divergencia_situacao")
        st.caption(
            f"Dos {_number(len(df))} registros filtrados, {_number(equal)} têm o mesmo câmpus, "
            f"{_number(n_different)} têm câmpus diferentes e {_number(unavailable)} não são avaliáveis. "
            f"Câmpus diferentes: {_number(n_different)} de {_number(n_evaluable)} avaliáveis "
            f"({_percent(n_different, n_evaluable)})."
        )
    with right, st.container(border=True):
        _heading("Câmpus oficiais com mais divergências",
                 "Quantidade e percentual de câmpus diferentes entre os avaliáveis em cada câmpus oficial")
        campus = _campus_counts(df)
        if campus.empty:
            st.info("Nenhum registro com ambos os câmpus identificados nos filtros selecionados.")
        else:
            _show(_campus_figure(campus), "divergencia_campus")
