"""Comparações de regime jurídico e situação sobre o quadro filtrado."""

from html import escape
from pathlib import Path

from qualification import _heading, _number, _percent


def _comparison(df, column, title, subtitle, icon):
    values = df[column].fillna("Não informado").astype(str).str.strip()
    values = values.mask(values.eq(""), "Não informado")
    totals = values.value_counts()
    categories = [("DOCENTE", "Docentes"), ("TÉCNICO", "Técnicos")]
    group_sizes = {category: int(df["CATEGORIA"].eq(category).sum())
                   for category, _ in categories}
    rows = []
    for label in totals.index:
        cells = []
        for category, _ in categories:
            count = int((values.eq(label) & df["CATEGORIA"].eq(category)).sum())
            share = _percent(count, group_sizes[category]) if group_sizes[category] else "—"
            cells.append(f'<td><strong>{_number(count)}</strong><span>{share}</span></td>')
        rows.append(f'<tr><th scope="row">{escape(label)}</th>{"".join(cells)}</tr>')
    return (f'<section class="q-card rs-card">{_heading(icon, title, subtitle)}'
            '<div class="rs-table-wrap"><table class="rs-table"><thead><tr>'
            '<th scope="col">Classificação</th><th scope="col">Docentes</th>'
            '<th scope="col">Técnicos</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>'
            '<div class="q-foot">Percentuais calculados dentro de cada categoria funcional.</div>'
            '</section>')


def regime_situacao_dashboard(df, icons):
    """Retorna comparações sem repetir totais gerais já exibidos no painel."""
    css = (Path(__file__).parent / "css" / "qualification.css").read_text(encoding="utf-8")
    extra_css = (Path(__file__).parent / "css" / "regime_situacao.css").read_text(encoding="utf-8")
    regime = _comparison(df, "REGIME_JURIDICO", "Regime Jurídico por Categoria",
                         "Vínculos de docentes e técnicos", icons["scale"])
    situacao = _comparison(df, "SITUAÇÃO", "Situação Funcional por Categoria",
                           "Situações presentes nos filtros selecionados", icons["check"])
    note = ('<div class="rs-note">A análise considera os filtros selecionados. '
            'Quando disponível, a situação ativo é selecionada por padrão; '
            'ajuste-o para comparar outras situações.</div>')
    return f'<style>{css}{extra_css}</style><div class="q-grid">{note}{regime}{situacao}</div>'
