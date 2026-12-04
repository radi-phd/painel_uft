"""Visualizações do perfil etário para os registros filtrados do painel."""

from html import escape

import plotly.graph_objects as go
import streamlit as st


FAIXAS = ["Até 30", "31–40", "41–50", "51–60", "61+"]
TITULACOES = ["Pós-Doutorado", "Doutorado", "Mestrado", "Especialização",
              "Graduação", "Médio/Técnico", "Fundamental", "Não informado"]
CORES = ["#002b49", "#008566", "#f3a61e", "#0369a1", "#6366f1",
         "#a16207", "#f43f5e", "#94a3b8"]

ESTILO = """
<style>
.age-card-head { border-bottom: 1px solid #edf1f5; padding-bottom: 12px; }
.age-card-title { color: #002b49; font-size: 14px; font-weight: 700; }
.age-card-subtitle { color: #8094ad; font-size: 11px; margin-top: 4px; line-height: 1.5; }
[data-testid="stVerticalBlockBorderWrapper"]:has(.age-card-head) {
  background: #fff; border: 1px solid #dce4ed; border-radius: 11px;
  box-shadow: 0 1px 3px rgba(15,42,65,.06);
}
.age-note { color: #64748b; font-size: 11px; line-height: 1.5; }
.age-table { width: 100%; border-collapse: collapse; color: #183650; font-size: 12px; }
.age-table th, .age-table td { padding: 12px 8px; border-bottom: 1px solid #edf1f5; text-align: center; }
.age-table th:first-child { text-align: left; }
.age-table thead th { color: #647b96; font-size: 10px; text-transform: uppercase; }
.age-table tbody th { color: #002b49; }
.age-table tbody tr:last-child th, .age-table tbody tr:last-child td { border-bottom: 0; }
.age-table-wrap { overflow-x: auto; }
</style>
"""


def _heading(title, subtitle):
    st.markdown(f'<div class="age-card-head"><div class="age-card-title">{escape(title)}</div>'
                f'<div class="age-card-subtitle">{escape(subtitle)}</div></div>',
                unsafe_allow_html=True)


def _layout(fig, height=330, legend=False):
    fig.update_layout(
        height=height, paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Inter, sans-serif", color="#183650", size=11),
        margin=dict(l=12, r=12, t=18, b=120 if legend else 45),
        legend=dict(orientation="h", yanchor="top", y=-0.24, x=0),
        showlegend=legend,
        xaxis=dict(showgrid=False, automargin=True),
        yaxis=dict(showgrid=True, gridcolor="#edf1f5", rangemode="tozero", automargin=True),
    )
    return fig


def _show(fig, key):
    st.plotly_chart(fig, use_container_width=True,
                    config={"displaylogo": False, "responsive": True}, key=key)


def _scatter(group, color):
    counts = group.groupby("IDADE", observed=True).size().sort_index()
    fig = go.Figure(go.Scatter(
        x=counts.index.tolist(), y=counts.tolist(), mode="markers",
        marker=dict(size=10, color=color, opacity=0.8, line=dict(width=1, color="white")),
        hovertemplate="Idade: %{x} anos<br>Servidores: %{y}<extra></extra>",
    ))
    _layout(fig)
    fig.update_xaxes(title_text="Idade em anos completos", dtick=5)
    fig.update_yaxes(title_text="Servidores", dtick=1 if counts.max() <= 5 else None)
    return fig


def _age_bars(group, color):
    counts = group["FAIXA"].value_counts().reindex(FAIXAS, fill_value=0)
    total = len(group)
    labels = [f"{int(n)} ({100 * n / total:.1f}%)".replace(".", ",") for n in counts]
    fig = go.Figure(go.Bar(
        x=FAIXAS, y=counts.tolist(), text=labels, textposition="auto",
        marker_color=color, customdata=[100 * n / total for n in counts],
        hovertemplate="Faixa: %{x} anos<br>Servidores: %{y}<br>Participação: %{customdata:.1f}%<extra></extra>",
    ))
    _layout(fig)
    fig.update_xaxes(title_text="Faixa etária")
    fig.update_yaxes(title_text="Servidores")
    return fig


def _breakdown(group, column, order=None):
    frame = group[["FAIXA", column]].copy()
    # Categorical columns must be converted before inserting the missing-value label.
    frame[column] = frame[column].astype("object").fillna("Não informado").astype(str).str.strip()
    frame.loc[frame[column].eq(""), column] = "Não informado"
    counts = frame.groupby(["FAIXA", column], observed=True).size().unstack(fill_value=0)
    counts = counts.reindex(FAIXAS, fill_value=0)
    values = list(counts.columns)
    if order:
        values = [v for v in order if v in counts.columns] + sorted(set(values) - set(order))
    else:
        values = counts.sum().sort_values(ascending=False).index.tolist()
    fig = go.Figure()
    for i, value in enumerate(values):
        fig.add_trace(go.Bar(
            name=value, x=FAIXAS, y=counts[value].tolist(), marker_color=CORES[i % len(CORES)],
            hovertemplate="Faixa: %{x} anos<br>Servidores: %{y}<extra>%{fullData.name}</extra>",
        ))
    _layout(fig, height=420, legend=True)
    fig.update_layout(barmode="stack")
    fig.update_xaxes(title_text="Faixa etária")
    fig.update_yaxes(title_text="Servidores")
    return fig


def _category_card(group, title, color, chart):
    subtitle = ("Cada ponto mostra a quantidade de servidores com a mesma idade."
                if chart == "scatter" else
                "Percentuais sobre a categoria com idade válida nos filtros.")
    with st.container(border=True):
        _heading(title, subtitle)
        if group.empty:
            st.info("Nenhum servidor desta categoria com idade válida nos filtros selecionados.")
        else:
            _show(_scatter(group, color) if chart == "scatter" else _age_bars(group, color), title)


def _breakdown_card(group, title, subtitle, column, order=None):
    with st.container(border=True):
        _heading(title, subtitle)
        if group.empty:
            st.info("Nenhum servidor com idade válida neste recorte.")
        else:
            _show(_breakdown(group, column, order), title)


def _summary(groups):
    rows = []
    for label, group in groups:
        if group.empty:
            avg = minimum = maximum = "—"
        else:
            avg = f"{group['IDADE'].mean():.1f}".replace(".", ",")
            minimum, maximum = str(int(group["IDADE"].min())), str(int(group["IDADE"].max()))
        count = f"{len(group):,}".replace(",", ".")
        rows.append(f'<tr><th scope="row">{label}</th><td>{count}</td>'
                    f'<td>{avg}</td><td>{minimum}</td><td>{maximum}</td></tr>')
    return ('<div class="age-table-wrap"><table class="age-table"><thead><tr>'
            '<th scope="col">Categoria</th><th scope="col">Com idade válida</th>'
            '<th scope="col">Média</th><th scope="col">Mínima</th><th scope="col">Máxima</th>'
            f'</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')


def render_age_dashboard(df):
    """Exibe gráficos e resumo em anos completos usando apenas os filtros ativos."""
    st.markdown(ESTILO, unsafe_allow_html=True)
    valid = df.dropna(subset=["IDADE"]).copy()
    docs = valid[valid["CATEGORIA"] == "DOCENTE"]
    techs = valid[valid["CATEGORIA"] == "TÉCNICO"]
    missing = len(df) - len(valid)
    valid_count = f"{len(valid):,}".replace(",", ".")
    missing_count = f"{missing:,}".replace(",", ".")
    st.markdown(
        '<div class="age-note">Idades em anos completos; análise restrita aos registros com idade válida. '
        f'{valid_count} registro(s) com idade válida e {missing_count} sem idade válida nos filtros selecionados.</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        _heading("Resumo etário por categoria", "Idades em anos completos, considerando os filtros selecionados")
        st.markdown(_summary([("Docentes", docs), ("Técnicos", techs)]), unsafe_allow_html=True)

    col_docs, col_techs = st.columns(2)
    with col_docs:
        _category_card(docs, "Dispersão de idade · Docentes", "#002b49", "scatter")
    with col_techs:
        _category_card(techs, "Dispersão de idade · Técnicos", "#008566", "scatter")

    col_docs, col_techs = st.columns(2)
    with col_docs:
        _category_card(docs, "Faixas etárias · Docentes", "#002b49", "bars")
    with col_techs:
        _category_card(techs, "Faixas etárias · Técnicos", "#008566", "bars")

    col_regime, col_workload = st.columns(2)
    with col_regime:
        _breakdown_card(docs, "Faixa etária por regime jurídico · Docentes",
                        "Quantidade de docentes por faixa e vínculo jurídico", "REGIME_JURIDICO")
    with col_workload:
        _breakdown_card(docs, "Faixa etária por carga horária · Docentes",
                        "Quantidade de docentes por faixa e grupo de carga horária", "CARGA_GRUPO",
                        ["D.E.", "40 h", "20 h", "Parcial", "Conv./Bol./Vol."])

    _breakdown_card(valid, "Titulação por faixa etária",
                    "Quantidade de docentes e técnicos em cada faixa e nível de titulação",
                    "TIT_GRUPO", TITULACOES)
