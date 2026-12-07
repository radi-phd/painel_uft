"""Comparação cadastral entre câmpus oficial e vinculado, por categoria."""

from pathlib import Path

from qualification import _bar, _heading, _number, _percent


def _comparison_card(df, category, title, icon):
    group = df[df["CATEGORIA"] == category]
    total = len(group)
    evaluable = group["DESVIO_AVAL"].fillna(False).astype(bool)
    different = evaluable & group["DESVIO"].fillna(False).astype(bool)
    n_evaluable = int(evaluable.sum())
    n_different = int(different.sum())
    counts = [("Câmpus diferentes", n_different, "#d97706"),
              ("Mesmo câmpus", n_evaluable - n_different, "#008566"),
              ("Não avaliável", total - n_evaluable, "#94a3b8")]
    content = (''.join(_bar(label, count, total, color) for label, count, color in counts)
               if total else '<p class="q-small">Nenhum registro desta categoria nos filtros selecionados.</p>')
    detail = (f'{_number(n_different)} de {_number(n_evaluable)} avaliáveis '
              f'({_percent(n_different, n_evaluable)}) têm câmpus diferentes.'
              if n_evaluable else 'Nenhum registro com ambos os câmpus identificados.')
    return (f'<section class="q-card lc-check-card">'
            f'{_heading(icon, title, "Comparação das lotações oficial e vinculada")}'
            f'<div class="q-bars">{content}</div><div class="q-foot">{detail}</div></section>')


def lotacao_comparacao_dashboard(df, icons):
    """Exibe contagens sem tratar ausência de informação como concordância."""
    css = Path(__file__).with_name("qualification.css").read_text(encoding="utf-8")
    style = """
    .lc-check-card { grid-column: span 6; }
    .lc-check-note { grid-column: 1 / -1; color: #64748b; font-size: 11px; line-height: 1.5; }
    @media (max-width: 800px) { .lc-check-card { grid-column: 1 / -1; } }
    """
    note = ('<div class="lc-check-note">Comparação cadastral entre câmpus identificados nos campos '
            'de lotação oficial e vinculada. As barras usam o total filtrado de cada categoria; '
            'registros sem câmpus identificável em pelo menos um dos campos são não avaliáveis. '
            'A comparação não identifica a lotação de ingresso nem comprova mudança ou desvio de função, '
            'e não detecta diferenças entre unidades do mesmo câmpus.</div>')
    docs = _comparison_card(df, "DOCENTE", "Comparação de lotação · Docentes", icons["teacher"])
    techs = _comparison_card(df, "TÉCNICO", "Comparação de lotação · Técnicos", icons["tools"])
    return f'<style>{css}{style}</style><div class="q-grid">{note}{docs}{techs}</div>'
