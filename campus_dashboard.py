"""Indicadores de composição por campus e unidades de exercício."""

from html import escape
from pathlib import Path

from qualification import _heading, _number, _percent


def _clean(series):
    values = series.fillna("").astype(str).str.strip()
    return values.mask(values == "", "Não informado")


def campus_dashboard(df, icons):
    """Retorna os indicadores de lotação para o quadro já filtrado."""
    total = len(df)
    campuses = _clean(df["CAMPUS"])
    categories = _clean(df["CATEGORIA"])
    campus_counts = campuses.value_counts()
    rows = []
    for campus, count in campus_counts.items():
        mask = campuses == campus
        docs = int((mask & (categories == "DOCENTE")).sum())
        techs = int((mask & (categories == "TÉCNICO")).sum())
        other = int(count) - docs - techs
        parts = [("Docentes", docs, "#002b49"), ("Técnicos", techs, "#008566")]
        if other:
            parts.append(("Outras categorias", other, "#94a3b8"))
        segments = "".join(
            f'<span style="width:{100 * n / count:.4f}%;background:{color}"></span>'
            for _, n, color in parts
        )
        details = " · ".join(
            f'{escape(label)}: {_number(n)} ({_percent(n, count)})'
            for label, n, _ in parts
        )
        rows.append(
            f'<div class="lc-campus-row"><div class="lc-row-top"><strong>{escape(str(campus))}</strong>'
            f'<span>{_number(int(count))} servidores</span></div>'
            f'<div class="lc-stack" aria-hidden="true">{segments}</div>'
            f'<div class="lc-detail">{details}</div></div>'
        )
    composition = (
        '<section class="q-card lc-composition">'
        + _heading(icons["people"], "Composição por campus e categoria",
                   "Participação de docentes e técnicos em cada campus de lotação oficial")
        + '<div class="lc-legend"><span><i style="background:#002b49"></i>Docentes</span>'
          '<span><i style="background:#008566"></i>Técnicos</span></div>'
        + (''.join(rows) if rows else '<p class="q-small">Nenhum registro nos filtros selecionados.</p>')
        + '<div class="q-foot">Percentuais calculados sobre os servidores de cada campus ou unidade.</div></section>'
    )

    units = _clean(df["LOTAÇÃO_EXERCÍCIO"]).value_counts().head(10)
    unit_rows = []
    for index, (unit, count) in enumerate(units.items(), 1):
        count = int(count)
        width = 100 * count / total if total else 0
        unit_rows.append(
            f'<div class="lc-unit"><div class="lc-unit-label"><span class="lc-rank">{index:02d}</span>'
            f'<strong>{escape(str(unit))}</strong><span class="lc-unit-value">{_number(count)} '
            f'<small>({_percent(count, total)})</small></span></div>'
            f'<div class="lc-unit-track"><span style="width:{width:.4f}%"></span></div></div>'
        )
    exercises = (
        '<section class="q-card lc-exercises">'
        + _heading(icons["building"], "Principais unidades de exercício",
                   "Até 10 unidades com mais servidores no quadro filtrado")
        + ('<div class="lc-unit-list">' + ''.join(unit_rows) + '</div>' if unit_rows
           else '<p class="q-small">Nenhum registro nos filtros selecionados.</p>')
        + '<div class="q-foot">Percentuais calculados sobre todos os servidores filtrados, inclusive os fora das 10 primeiras unidades.</div></section>'
    )
    root = Path(__file__).parent
    css = (root / "css" / "qualification.css").read_text(encoding="utf-8")
    css += (root / "css" / "campus_dashboard.css").read_text(encoding="utf-8")
    return f'<style>{css}</style><div class="q-grid lc-grid">{composition}{exercises}</div>'
