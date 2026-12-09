"""Unidades de exercício mais frequentes por regime jurídico docente."""

from html import escape
from pathlib import Path

from qualification import _heading, _number, _percent


def _clean(series):
    values = series.fillna("").astype(str).str.strip()
    return values.mask(values.eq(""), "Não informado")


def exercicio_regime_dashboard(df, icon):
    """Retorna os principais locais de exercício em cada regime docente filtrado."""
    docs = df.loc[df["CATEGORIA"].eq("DOCENTE"), ["REGIME_JURIDICO", "LOTAÇÃO_EXERCÍCIO"]].copy()
    docs["REGIME_JURIDICO"] = _clean(docs["REGIME_JURIDICO"])
    docs["LOTAÇÃO_EXERCÍCIO"] = _clean(docs["LOTAÇÃO_EXERCÍCIO"])
    groups = []
    regime_counts = docs["REGIME_JURIDICO"].value_counts().sort_index().sort_values(ascending=False, kind="stable")
    for regime, regime_total in regime_counts.items():
        units = docs.loc[docs["REGIME_JURIDICO"].eq(regime), "LOTAÇÃO_EXERCÍCIO"]
        counts = units.value_counts().sort_index().sort_values(ascending=False, kind="stable")
        rows = []
        for unit, count in counts.head(5).items():
            count = int(count)
            width = 100 * count / regime_total
            rows.append(
                f'<div class="re-row"><div class="re-label"><span>{escape(str(unit))}</span>'
                f'<strong>{_number(count)} <small>({_percent(count, regime_total)})</small></strong></div>'
                f'<div class="re-track"><span style="width:{width:.4f}%"></span></div></div>'
            )
        groups.append(
            f'<div class="re-group"><div class="re-group-head"><strong>{escape(str(regime))}</strong>'
            f'<span>{_number(int(regime_total))} docentes</span></div>{"".join(rows)}</div>'
        )
    body = ('<div class="re-groups">' + ''.join(groups) + '</div>' if groups else
            '<p class="q-small re-empty">Nenhum docente nos filtros selecionados.</p>')
    note = ('Até cinco unidades de exercício por regime. Percentuais sobre todos os docentes '
            'filtrados de cada regime, inclusive os que exercem funções em outras unidades. '
            'São utilizados o regime jurídico e a unidade de exercício registrados na base; '
            'eles não identificam o regime no ingresso.')
    css = (Path(__file__).parent / "css" / "qualification.css").read_text(encoding="utf-8")
    css += (Path(__file__).parent / "css" / "exercicio_regime.css").read_text(encoding="utf-8")
    return (f'<style>{css}</style><div class="q-grid"><section class="q-card re-card">'
            + _heading(icon, "Unidades de exercício por regime jurídico · Docentes",
                       "Onde os docentes de cada regime mais exercem funções")
            + body + f'<div class="q-foot">{note}</div></section></div>')
