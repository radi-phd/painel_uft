"""Rodapé institucional compartilhado pelas abas do painel."""

from pathlib import Path

_CSS = (Path(__file__).parent / "css" / "footer.css").read_text(encoding="utf-8")
FOOTER_HTML = "<style>" + _CSS + "</style>" + """
<footer class="uft-footer">
  <div class="uft-footer-left">
    <strong>Universidade Federal do Tocantins</strong>
    <span>Avenida NS 15, Quadra 109 Norte – Plano Diretor Norte, Palmas – TO, 77001-090</span>
  </div>
  <div class="uft-footer-right">Base de dados institucional</div>
</footer>
"""
