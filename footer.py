"""Rodapé institucional compartilhado pelas abas do painel."""

FOOTER_HTML = """
<style>
.uft-footer {
  box-sizing: border-box;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px 20px;
  width: 100%;
  margin-top: 18px;
  padding: 16px 20px;
  border-top: 1px solid #dce4ed;
  background: #fff;
  color: #647b96;
  font-family: 'Inter', sans-serif;
  font-size: 11px;
  line-height: 1.5;
}
.uft-footer-left, .uft-footer-right {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px 10px;
}
.uft-footer strong { color: #002b49; }
@media (max-width: 700px) { .uft-footer { padding: 14px 16px; } }
</style>
<footer class="uft-footer">
  <div class="uft-footer-left">
    <strong>Universidade Federal do Tocantins</strong>
    <span>Avenida NS 15, Quadra 109 Norte – Plano Diretor Norte, Palmas – TO, 77001-090</span>
  </div>
  <div class="uft-footer-right">Base de dados institucional</div>
</footer>
"""
