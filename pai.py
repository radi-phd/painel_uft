# ============================================================
# PAINEL ANALÍTICO INSTITUCIONAL — UFT
# Versão com identidade visual oficial da UFT
# ============================================================

import asyncio, sys, os
import base64
from datetime import datetime
from pathlib import Path
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from header_menu import align_sidebar_open_button
from qualification import qualification_dashboard
from campus_dashboard import campus_dashboard
from lotacao_comparacao import lotacao_comparacao_dashboard
from exercicio_regime import exercicio_regime_dashboard
from regime_situacao import regime_situacao_dashboard
from age_dashboard import render_age_dashboard
from desvio_comparacao import render_comparacao
from ingresso_perfil import render_ingresso_perfil
from ingresso_unidades import render_ingresso_unidades
from footer import FOOTER_HTML

st.set_page_config(
    page_title="PROGRAD · UFT",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# ▼▼▼ PALETA DE CORES — ALTERE AQUI PARA MUDAR AS CORES ▼▼▼
#
# Todas as cores do dashboard vêm deste único bloco.
# Para trocar qualquer cor, basta editar o valor hex aqui.
#
# Cores extraídas diretamente do brasão oficial da UFT:
# ============================================================

P   = "#002B49"   # NAVY UFT — identidade principal
S   = "#0A2540"   # NAVY ESCURO — sidebar e superfícies profundas
A   = "#0369A1"   # AZUL — destaques e gráficos
D   = "#F3A61E"   # DOURADO — acento institucional
VD  = "#008566"   # VERDE UFT — estados positivos
CZ  = "#64748B"   # SLATE — textos auxiliares
BN  = "#0F172A"   # SLATE ESCURO — texto de alto contraste

# Cores de apoio (interface)
FG  = "#F4F6F9"   # FUNDO — superfície clara do dashboard
BD  = "#E2E8F0"   # BORDA — linhas e separadores
TL  = "#64748B"   # TEXTO LEVE — subtítulos e labels
AL  = "#DC2626"   # ALERTA — vermelho para avisos
OK  = "#009E73"   # SUCESSO — verde de confirmação

# ▲▲▲ FIM DA SEÇÃO DE CORES ▲▲▲

# Escalas de cor para gráficos (gradientes)
ESC_AZUL = [[0,"#C5D9F0"],[0.3,"#5A9AD4"],[0.6,"#1A5FA8"],[0.85,"#003C78"],[1,"#002050"]]
ESC_OURO = [[0,"#FDF6E3"],[0.3,"#F8D87A"],[0.65,"#F0B41E"],[1,"#A07800"]]
ESC_TEAL = [[0,"#C8EDED"],[0.4,"#4AABAB"],[0.75,"#007878"],[1,"#004444"]]
CATS     = [P, D, VD, A, AL, CZ, "#8E44AD","#2980B9","#16A085","#D35400"]

BL = dict(
    paper_bgcolor="white", plot_bgcolor="white",
    font=dict(family="DM Sans, sans-serif", color=P),
    margin=dict(t=28, b=16, l=8, r=8),
)

# ============================================================
# Logo transparente da UFT, com o arquivo anterior como alternativa.
# Fonte: https://docs.uft.edu.br/share/s/CyCn0-KpTCyWT5x_P-qHvQ
# ============================================================
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = next(
    (os.path.join(BASE_DIR, "assets", n)
     for n in ["logo_uft.png", "logo_uft.jpg", "images.jpg"]
     if os.path.exists(os.path.join(BASE_DIR, "assets", n))),
    None   # None se nenhum arquivo encontrado → exibe emoji
)

# ============================================================
# CSS GLOBAL — tokens visuais derivados do protótipo Stitch
# ============================================================
st.markdown(
    "<style>" + (Path(__file__).parent / "css" / "global.css").read_text(encoding="utf-8") + "</style>",
    unsafe_allow_html=True,
)

# ============================================================
# HELPERS
# ============================================================
def card(fig):
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displaylogo": False, "responsive": True},
    )
    st.markdown("</div>", unsafe_allow_html=True)

def sec(t):
    st.markdown(f'<div class="sec">{t}</div>', unsafe_allow_html=True)

# Silhuetas locais para os indicadores e a navegação; não dependem de fontes externas.
BODY_ICONS = {
    "people": '<circle cx="12" cy="7" r="3"/><circle cx="5" cy="9" r="2.3"/><circle cx="19" cy="9" r="2.3"/><path d="M6 20v-2a6 6 0 0 1 12 0v2H6zm-5-1v-1a4 4 0 0 1 4-4c.7 0 1.3.2 1.9.5A8 8 0 0 0 4 19H1zm19 0a8 8 0 0 0-2.9-4.5c.6-.3 1.2-.5 1.9-.5a4 4 0 0 1 4 4v1h-3z"/>',
    "teacher": '<path d="M3 3h18v12h-9v-2h7V5H5v4H3V3z"/><circle cx="7" cy="11" r="2.5"/><path d="M2 21v-3a5 5 0 0 1 9-3l3-2 1 1.5-4.5 3L9 16v5H2z"/>',
    "tools": '<path d="M22 4a6 6 0 0 1-7.4 7.5L6 20.1A2.2 2.2 0 0 1 2.9 17l8.6-8.6A6 6 0 0 1 19 1l-3.2 3.2.5 3.5 3.5.5L22 4z"/><path d="m3 2 4 1 2 3-2 2-3-2-1-4zm7 9 3 3-1.5 1.5-3-3L10 11zm4 4 7 6-2 2-6-7 1-1z"/>',
    "check": '<path d="m1 12 2-2 4 4L17 4l2 2L7 18 1 12zm8 5 2 2L23 7l-2-2L9 17z"/>',
    "graduation": '<path d="M12 3 1 8l11 5 9-4.1V16h2V8L12 3zm-7 9v4.5C5 19 8.1 21 12 21s7-2 7-4.5V12l-7 3.2L5 12z"/>',
    "book": '<path d="M5 2h13a2 2 0 0 1 2 2v16H7a2 2 0 0 0-2 2H3V5a3 3 0 0 1 2-3zm2 2v12.5c.6-.3 1.3-.5 2-.5h9V4H7zm4 1h4v7l-2-1.5-2 1.5V5zM7 18h13v4H7a2 2 0 0 1 0-4z"/>',
    "star": '<path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.2-6.2 3.2L7 14.2 2 9.3l6.9-1L12 2z"/>',
    "cake": '<path d="M6 2h2v4H6V2zm5 0h2v4h-2V2zm5 0h2v4h-2V2zM4 8h16a2 2 0 0 1 2 2v3c-1 0-1.5 1-2.5 1s-1.5-1-2.5-1-1.5 1-2.5 1-1.5-1-2.5-1-1.5 1-2.5 1-1.5-1-2.5-1-1.5 1-2.5 1S3 13 2 13v-3a2 2 0 0 1 2-2zM2 15c1 0 1.5 1 2.5 1s1.5-1 2.5-1 1.5 1 2.5 1 1.5-1 2.5-1 1.5 1 2.5 1 1.5-1 2.5-1 1.5 1 2.5 1S21 15 22 15v5H2v-5zm-1 6h22v2H1v-2z"/>',
    "warning": '<path fill-rule="evenodd" d="M12 2 1 21h22L12 2zm-1 6h2v6h-2V8zm0 8h2v2h-2v-2z"/>',
    "building": '<path d="M12 2 1 7v2h22V7L12 2zM3 10h3v8H3v-8zm5 0h3v8H8v-8zm5 0h3v8h-3v-8zm5 0h3v8h-3v-8zM2 19h20v3H2v-3z"/>',
    "scale": '<path d="M11 2h2v3h8v2h-2l4 8c0 2-1.8 3-4 3s-4-1-4-3l4-8h-6v12h4v2H7v-2h4V7H5l4 8c0 2-1.8 3-4 3s-4-1-4-3l4-8H3V5h8V2zM3.5 14h3L5 10.5 3.5 14zm14 0h3L19 10.5 17.5 14z"/>',
    "chart": '<path d="M3 3h2v16h16v2H3V3zm4 12 4-5 3 2 5-6 2 1.5-6.5 8-3-2L9 17l-2-2z"/>',
    "file": '<path d="M5 2h9l5 5v15H5V2zm8 2v4h4l-4-4zM8 11v2h8v-2H8zm0 4v2h8v-2H8zm0 4v1h6v-1H8z"/>',
}


def body_icon(name):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
            f'fill="currentColor" aria-hidden="true">{BODY_ICONS[name]}</svg>')


def kpi(ico, val, lbl, sub="", unit="", wide=False):
    subtitle = f'<div class="kc-sub">{sub}</div>' if sub else ""
    suffix = f' <span class="kc-unit">{unit}</span>' if unit else ""
    classes = "kc kc-wide" if wide else "kc"
    return (f'<div class="{classes}"><div class="kc-bar"></div>'
            f'<div class="kc-heading"><span class="kc-ico">{body_icon(ico)}</span>'
            f'<span class="kc-lbl">{lbl}</span></div>'
            f'<div class="kc-val">{val}{suffix}</div>{subtitle}</div>')


def numero_pt(valor):
    return f"{valor:,}".replace(",", ".")


def decimal_pt(valor, casas=1):
    return f"{valor:.{casas}f}".replace(".", ",")


TAB_ICONS = ("graduation", "building", "scale", "chart", "warning", "file")
tab_icon_rules = []
for index, icon_name in enumerate(TAB_ICONS, start=1):
    icon_data = base64.b64encode(body_icon(icon_name).encode()).decode()
    tab_icon_rules.append(
        f'.stTabs [role="tab"]:nth-of-type({index}) '
        f'{{--tab-icon:url("data:image/svg+xml;base64,{icon_data}");}}'
    )
tab_icon_rules.append(
    '.stTabs [role="tab"]:nth-of-type(5):not([aria-selected="true"])::before '
    '{background-color:#D97706;}'
)

def pct(serie, nome="Valor"):
    ct = serie.value_counts().reset_index()
    ct.columns = [nome, "Qtd"]
    ct["%"] = (ct["Qtd"] / ct["Qtd"].sum() * 100).round(1)
    ct["Label"] = ct["Qtd"].astype(str) + " (" + ct["%"].astype(str) + "%)"
    return ct

# ============================================================
# CLASSIFICAÇÕES
# ============================================================
TIT_GRUPO = {
    "DOUTORADO":"Doutorado","PÓS DOUTORADO":"Pós-Doutorado","MESTRADO":"Mestrado",
    "ESPECIALIZAÇÃO":"Especialização","APERFEIÇOAMENTO":"Especialização",
    "PÓS GRADUADO":"Especialização","GRADUAÇÃO":"Graduação",
    "2 GRAU COMPLETO OU TÉCNICO":"Médio/Técnico",
    "1 GRAU COMPLETO - ATÉ 8 SÉRIE COMPLETO":"Fundamental",
    "1 GRAU INCOMPLETO ATÉ 4 SÉRIE INCOMPLETA":"Fundamental",
    "ANALFABETO":"Fundamental","ESCOLARIDADE/TITULAÇÃO INDEFINIDA":"Não informado",
}
ORDEM_TIT = ["Pós-Doutorado","Doutorado","Mestrado","Especialização",
             "Graduação","Médio/Técnico","Fundamental","Não informado"]
# Pesos do IQCD (Índice de Qualificação do Corpo Docente — INEP/SINAES):
# Doutor 5, Mestre 3, Especialista 2, Graduado 1. Pós-doutorado não é
# titulação acadêmica no SIAPE, por isso conta como Doutorado.
PESOS_TIT = {"Pós-Doutorado":5,"Doutorado":5,"Mestrado":3,"Especialização":2,
             "Graduação":1,"Médio/Técnico":0,"Fundamental":0,"Não informado":0}
CAMPUS_KEYS = [
    ("palmas","Palmas"),("araguaína","Araguaína"),("araguaina","Araguaína"),
    ("porto nacional","Porto Nacional"),("gurupi","Gurupi"),("arraias","Arraias"),
    ("tocantinópolis","Tocantinópolis"),("tocantinopolis","Tocantinópolis"),
    ("miracema","Miracema"),("reitoria","Reitoria"),
    ("universidade federal do tocantins","UFT – Geral"),
]
def extrai_campus(s):
    if pd.isna(s) or not str(s).strip(): return "Não informado"
    sl = str(s).lower()
    for kw, nm in CAMPUS_KEYS:
        if kw in sl: return nm
    return "Outras Unidades"

# Campus que não identificam um local específico: não dá para comparar
CAMPUS_INDEF = {"Não informado", "Outras Unidades", "UFT – Geral"}

def grupo_ingresso(v):
    v = str(v).upper()
    if "CONCURSO"  in v: return "Concurso Público"
    if "CONTRAT"   in v: return "Contratação Direta"
    if "CONVIDADO" in v: return "Convidado"
    if "BOLSISTA"  in v: return "Bolsista"
    if "REDISTRIB" in v: return "Redistribuição"
    if "VOLUNTÁRI" in v or "VOLUNTARIO" in v: return "Voluntário"
    return "Outros"

def grupo_carga(v):
    v = str(v).upper().strip()
    if v == "40 HORAS":            return "40 h"
    if v == "DEDICAÇÃO EXCLUSIVA": return "D.E."
    if v == "20 HORAS":            return "20 h"
    if v in ("30 HORAS","25 HORAS","24 HORAS","12 HORAS"): return "Parcial"
    return "Conv./Bol./Vol."

FAIXAS   = [(0,30,"Até 30"),(31,40,"31–40"),(41,50,"41–50"),(51,60,"51–60"),(61,999,"61+")]
ORD_FXAS = [f[2] for f in FAIXAS]
ARQUIVO  = os.path.join(BASE_DIR, "data", "perfil.xlsx")
ABAS     = {"TÉCNICO": ("técnico", "tecnico"), "DOCENTE": ("docente",)}

def acha_aba(nomes, candidatos):
    for n in nomes:
        if n.strip().lower() in candidatos:
            return n
    return None

# ============================================================
# CARREGAMENTO
# ============================================================
@st.cache_data(show_spinner="📂 Carregando dados…")
def carrega():
    if not os.path.exists(ARQUIVO):
        return None, f"Arquivo não encontrado: {ARQUIVO}"
    try:
        xl    = pd.ExcelFile(ARQUIVO, engine="openpyxl")
        partes = []
        for cat, candidatos in ABAS.items():
            aba = acha_aba(xl.sheet_names, candidatos)
            if aba is None:
                return None, (f"Aba '{candidatos[0]}' não encontrada em perfil.xlsx "
                              f"(abas existentes: {', '.join(xl.sheet_names)})")
            parte = xl.parse(aba, dtype=str)
            parte["CATEGORIA"] = cat
            partes.append(parte)
    except Exception as e:
        return None, f"Erro ao ler Excel: {e}"

    df = pd.concat(partes, ignore_index=True)

    for c in ["CPF","CPF_SERVIDOR","RG","DOCUMENTO","NOME"]:
        if c in df.columns: df.drop(columns=c, inplace=True)

    for c in df.select_dtypes(include=["object","string"]).columns:
        df[c] = df[c].str.strip()

    # Linhas idênticas em todas as colunas são registros duplicados
    n_antes = len(df)
    df = df.drop_duplicates(ignore_index=True)
    df.attrs["duplicados"] = n_antes - len(df)

    df["DT_NASC"] = pd.to_datetime(df["DT_NASC"], dayfirst=True, errors="coerce")
    hoje = pd.Timestamp.today().normalize()
    nascimento = df["DT_NASC"]
    aniversario_pendente = ((nascimento.dt.month > hoje.month) |
                            ((nascimento.dt.month == hoje.month) &
                             (nascimento.dt.day > hoje.day)))
    df["IDADE"] = hoje.year - nascimento.dt.year - aniversario_pendente.astype(int)
    df.loc[(df["IDADE"] > 100) | (df["IDADE"] < 14), "IDADE"] = np.nan

    conds  = [(df["IDADE"] >= lo) & (df["IDADE"] <= hi) for lo,hi,_ in FAIXAS]
    rotulos= [r for *_,r in FAIXAS]
    df["FAIXA"] = np.select(conds, rotulos, default="Não inf.")

    tit_up = df["TITULAÇÃO"].str.upper().str.strip().fillna("")
    df["TIT_GRUPO"] = tit_up.map(TIT_GRUPO).fillna("Não informado")
    df["TIT_GRUPO"] = pd.Categorical(df["TIT_GRUPO"], categories=ORDEM_TIT, ordered=True)

    df["CAMPUS"]         = df["LOTAÇÃO_OFICIAL"].apply(extrai_campus)
    df["INGRESSO_GRUPO"] = df["INGRESSO"].apply(grupo_ingresso)
    df["CARGA_GRUPO"]    = df["CARGA"].apply(grupo_carga)
    # Desvio de lotação: compara o CAMPUS das duas lotações, não o texto.
    # Os textos têm níveis diferentes ("Câmpus Universitário de Palmas" x
    # "Direção do Câmpus de Palmas") e quase nunca são iguais.
    # Só é avaliável quando os dois lados apontam para um local específico.
    campus_vinc          = df["LOTAÇÃO_VINCULADA"].apply(extrai_campus)
    df["DESVIO_AVAL"]    = ~df["CAMPUS"].isin(CAMPUS_INDEF) & ~campus_vinc.isin(CAMPUS_INDEF)
    df["DESVIO"]         = df["DESVIO_AVAL"] & (df["CAMPUS"] != campus_vinc)
    return df, None

df_raw, erro = carrega()
if erro:
    st.error(f"❌ {erro}")
    st.stop()

# ============================================================
# ▼▼▼ SIDEBAR — Logo + Filtros ▼▼▼
#
# A logo é exibida com st.sidebar.image().
# O cabeçalho da sidebar usa HTML com as cores P e D definidas acima.
# ============================================================

# ── Logo na sidebar ──────────────────────────────────────────
if LOGO_PATH:
    st.sidebar.image(LOGO_PATH, width=150)
else:
    st.sidebar.markdown(
        '<div style="text-align:center;font-size:2.4rem;padding:.5rem 0;">🎓</div>',
        unsafe_allow_html=True
    )

# =================================================================
# SIDEBAR — BLOCO DE TÍTULO
# -----------------------------------------------------------------
# Caixinha com fundo semi-transparente claro dentro da sidebar escura.
# Bordas: topo dourado (D) + lateral teal suave (VD).
# Textos: branco para título, dourado claro para subtítulo.
# Para mudar cores: ajuste as variáveis D, VD e P na PALETA acima.
# =================================================================
st.sidebar.markdown(f"""
<div class="sidebar-stripe"></div>

<div class="uft-brand">
  <div class="uft-brand-title">PROGRAD</div>
  <div class="uft-brand-subtitle">Pró-Reitoria de Graduação</div>
  <div style="font-size:.64rem;color:#CBD5E1;margin-top:5px;">
    Coordenação de Avaliação e Educação
  </div>
</div>
""", unsafe_allow_html=True)

# Ícones vetoriais locais, com o mesmo traço e acentos do protótipo.
# Não dependem de Font Awesome, fontes de ícones ou conexão externa.
FILTER_ICONS = {
    "category": ('#F3A61E', '<circle cx="9" cy="7" r="4"/><path d="M2 21v-3a7 7 0 0 1 12-5m3 1 2-2 3 3-2 2m-6 1 5-5 3 3-5 5-4 1z"/>'),
    "gender": ('#A5B4FC', '<circle cx="8" cy="9" r="4"/><path d="M8 13v8m-3-3h6m2-7 7-7m-5 0h5v5"/>'),
    "qualification": ('#F3A61E', '<circle cx="12" cy="8" r="5"/><path d="m8 12-2 9 6-3 6 3-2-9"/>'),
    "workload": ('#38BDF8', '<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>'),
    "status": ('#34D399', '<rect x="5" y="4" width="14" height="18" rx="2"/><path d="M9 2h6v4H9zM9 17h6"/><circle cx="12" cy="11" r="2"/>'),
    "legal": ('#C4B5FD', '<path d="M12 3v18M4 21h16M3 7h18M6 7l-4 8h8L6 7zm12 0-4 8h8l-4-8z"/>'),
    "entry": ('#FB923C', '<path d="M14 4h6v16h-6M3 12h12m-4-4 4 4-4 4"/>'),
    "campus": ('#38BDF8', '<path d="m3 9 9-6 9 6H3zm2 3v7m5-7v7m4-7v7m5-7v7M2 22h20"/>'),
}


def filter_icon(name):
    color, paths = FILTER_ICONS[name]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
            f'fill="none" stroke="{color}" stroke-width="1.7" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{paths}</svg>')


icon_rules = []
for icon_name in FILTER_ICONS:
    icon_data = base64.b64encode(filter_icon(icon_name).encode()).decode()
    icon_rules.append(
        '[data-testid="stSidebar"] [data-testid="stExpander"]'
        f':has(.uft-filter-{icon_name}) summary::before '
        f'{{background-image:url("data:image/svg+xml;base64,{icon_data}");}}'
    )
st.sidebar.markdown('<style>' + '\n'.join(icon_rules) + '</style>', unsafe_allow_html=True)


def toggle_filters(title, column, options, icon, labels=None):
    """Seleção independente: ambas as opções podem estar ligadas ou desligadas."""
    st.sidebar.markdown(
        f'<div class="uft-filter-heading">{filter_icon(icon)}{title}</div>',
        unsafe_allow_html=True,
    )
    selected = []
    columns = st.sidebar.columns(2)
    for index, option in enumerate(options):
        label = (labels or {}).get(str(option).upper(), str(option))
        with columns[index % 2]:
            if st.toggle(label, value=True, key=f"uft_filter_{column}_{option}"):
                selected.append(option)
    return selected


def checkbox_filters(title, column, icon, options=None, default=None, expanded=False):
    """Retorna os valores originais da base, mantendo o contrato dos filtros."""
    if options is None:
        options = sorted(df_raw[column].dropna().unique())
    defaults = set(options if default is None else default)
    selected = []
    with st.sidebar.expander(title, expanded=expanded):
        st.markdown(
            f'<span class="uft-filter-marker uft-filter-{icon}"></span>',
            unsafe_allow_html=True,
        )
        for option in options:
            label = str(option)
            if label.isupper():
                label = label.capitalize()
            if st.checkbox(label, value=option in defaults,
                           key=f"uft_filter_{column}_{option}"):
                selected.append(option)
    return selected


cat_sel = toggle_filters(
    "Categoria funcional", "CATEGORIA", ["DOCENTE", "TÉCNICO"], "category",
    {"DOCENTE": "Docente", "TÉCNICO": "Técnico"},
)
sexo_sel = toggle_filters(
    "Sexo / Gênero", "SEXO", sorted(df_raw["SEXO"].dropna().unique()), "gender",
    {"M": "Masculino", "F": "Feminino", "MASCULINO": "Masculino", "FEMININO": "Feminino"},
)

st.sidebar.markdown('<div class="uft-filter-divider">Filtros avançados</div>',
                    unsafe_allow_html=True)
tit_opts = [t for t in ORDEM_TIT if t in df_raw["TIT_GRUPO"].values]
tit_sel = checkbox_filters("Qualificação e titulação", "TIT_GRUPO", "qualification",
                           options=tit_opts, expanded=True)
carga_sel = checkbox_filters("Carga horária / Regime", "CARGA_GRUPO", "workload")
sit_opts = sorted(df_raw["SITUAÇÃO"].dropna().unique())
# Mantém o padrão anterior: somente ativos, se essa situação existir na base.
sit_sel = checkbox_filters("Situação funcional", "SITUAÇÃO", "status",
                           options=sit_opts,
                           default=[s for s in sit_opts if s.upper() == "ATIVO"] or sit_opts)
reg_sel = checkbox_filters("Regime jurídico", "REGIME_JURIDICO", "legal")
ing_sel = checkbox_filters("Forma de ingresso", "INGRESSO_GRUPO", "entry")
campus_sel = checkbox_filters("Campus universitário", "CAMPUS", "campus")


# ============================================================
# FILTROS
# ============================================================
df_f = df_raw[
    df_raw["CATEGORIA"].isin(cat_sel) &
    df_raw["SEXO"].isin(sexo_sel) &
    df_raw["CAMPUS"].isin(campus_sel) &
    df_raw["SITUAÇÃO"].isin(sit_sel) &
    df_raw["TIT_GRUPO"].isin(tit_sel) &
    df_raw["REGIME_JURIDICO"].isin(reg_sel) &
    df_raw["CARGA_GRUPO"].isin(carga_sel) &
    df_raw["INGRESSO_GRUPO"].isin(ing_sel)
].copy()

# Cabeçalho disponível também quando os filtros não retornam registros.
total = len(df_f)
total_formatado = f"{total:,}".replace(",", ".")
with st.container():
    st.markdown('<div class="uft-header-marker" aria-hidden="true"></div>',
                unsafe_allow_html=True)
    col_icone, col_titulo, col_ano, col_badge, col_entrar = st.columns([1, 6, 1, 3, 1.5])
    with col_icone:
        st.markdown('<span class="uft-header-icon" aria-hidden="true">◔</span>',
                    unsafe_allow_html=True)
    with col_titulo:
        st.markdown("""
<div>
    <div class="uft-header-title">Painel Docentes e Técnicos</div>
    <div class="uft-header-meta">Universidade Federal do Tocantins · <strong>PROGRAD</strong></div>
</div>
""", unsafe_allow_html=True)
    with col_ano:
        st.markdown(f'<span class="uft-year-pill">{datetime.now().year}</span>',
                    unsafe_allow_html=True)
    with col_badge:
        st.markdown(f'<div class="count-pill">👥 {total_formatado} registros filtrados</div>',
                    unsafe_allow_html=True)
    with col_entrar:
        if st.button("🔒 Entrar", key="uft_entrar"):
            st.toast("O acesso restrito está em desenvolvimento.")
    align_sidebar_open_button()

if df_f.empty:
    st.warning("⚠️ Nenhum registro com os filtros selecionados.")
    st.markdown(FOOTER_HTML, unsafe_allow_html=True)
    st.stop()

# ============================================================
# KPIs
# ============================================================
docentes = (df_f["CATEGORIA"] == "DOCENTE").sum()
tecnicos = (df_f["CATEGORIA"] == "TÉCNICO").sum()
ativos   = (df_f["SITUAÇÃO"].str.upper() == "ATIVO").sum()
dout_pd  = df_f["TIT_GRUPO"].isin(["Doutorado","Pós-Doutorado"]).sum()
mestres  = (df_f["TIT_GRUPO"] == "Mestrado").sum()
desvios  = int(df_f["DESVIO"].sum())
n_aval   = int(df_f["DESVIO_AVAL"].sum())
pct_desv = round(desvios / n_aval * 100, 1) if n_aval else None

def iqcd(d):
    """Média ponderada da titulação (pesos IQCD). None se não houver registros."""
    if d.empty: return None
    return round(d["TIT_GRUPO"].astype(str).map(PESOS_TIT).fillna(0).mean(), 2)

iqcd_doc = iqcd(df_f[df_f["CATEGORIA"] == "DOCENTE"])
iqcd_s   = decimal_pt(iqcd_doc, 2) if iqcd_doc is not None else "—"
idade_v  = df_f["IDADE"].mean()
idade_s  = decimal_pt(idade_v) if pd.notna(idade_v) else "—"
desvio_s = f"{decimal_pt(pct_desv)}%" if pct_desv is not None else "—"
desvio_sub = (
    f"{numero_pt(desvios)} {'caso' if desvios == 1 else 'casos'} em "
    f"{numero_pt(n_aval)} servidores avaliáveis"
    if n_aval else "Nenhum servidor com lotação avaliável"
)

# ============================================================
# KPI CARDS
# ============================================================
st.markdown(
    '<style>' + '\n'.join(tab_icon_rules) + '</style>'
    + '<section class="kpi-dashboard" aria-label="Indicadores do quadro filtrado">'
    + '<div class="krow">'
    + kpi("people", numero_pt(total), "Total", "Servidores filtrados")
    + kpi("teacher", numero_pt(docentes), "Docentes", f"{decimal_pt(docentes / total * 100)}% do quadro")
    + kpi("tools", numero_pt(tecnicos), "Técnicos", f"{decimal_pt(tecnicos / total * 100)}% do quadro")
    + kpi("check", numero_pt(ativos), "Ativos", f"{decimal_pt(ativos / total * 100)}% do quadro")
    + kpi("graduation", numero_pt(dout_pd), "Doutores / PD", f"{decimal_pt(dout_pd / total * 100)}% do quadro")
    + kpi("book", numero_pt(mestres), "Mestres", f"{decimal_pt(mestres / total * 100)}% do quadro")
    + kpi("star", iqcd_s, "IQCD Docente", "Pesos oficiais INEP", unit="/ 5,0" if iqcd_doc is not None else "")
    + '</div><div class="krow-secondary">'
    + kpi("cake", idade_s, "Média Etária Institucional", "Média das idades informadas no quadro filtrado",
          unit="anos" if pd.notna(idade_v) else "", wide=True)
    + kpi("warning", desvio_s, "Divergência entre Câmpus", desvio_sub, wide=True)
    + '</div></section>',
    unsafe_allow_html=True
)

# ============================================================
# ABAS
# ============================================================
tab1,tab2,tab3,tab4,tab5,tab6 = st.tabs([
    "Qualificação & Titulação", "Lotação & Campus",
    "Regime & Situação", "Perfil Etário",
    "Desvio & Ingresso", "Tabela & Download",
])

with tab1:
    st.markdown(
        qualification_dashboard(df_f, iqcd_doc, {name: body_icon(name) for name in
                                ("graduation", "people", "building", "teacher", "star")}),
        unsafe_allow_html=True,
    )
with tab2:
    st.markdown(
        campus_dashboard(df_f, {name: body_icon(name) for name in ("people", "building")}),
        unsafe_allow_html=True,
    )
    st.markdown(
        lotacao_comparacao_dashboard(df_f, {name: body_icon(name) for name in ("teacher", "tools")}),
        unsafe_allow_html=True,
    )
    st.markdown(exercicio_regime_dashboard(df_f, body_icon("building")), unsafe_allow_html=True)

with tab3:
    st.markdown(
        regime_situacao_dashboard(df_f, {name: body_icon(name) for name in ("scale", "check")}),
        unsafe_allow_html=True,
    )

with tab4:
    render_age_dashboard(df_f)

with tab5:
    st.caption(
        "A comparação usa os câmpus identificados nas lotações oficial e vinculada. "
        "Diferenças são divergências cadastrais a verificar; a base não informa o câmpus "
        "de ingresso nem permite identificar desvio de função ou mudança desde o ingresso."
    )
    render_comparacao(df_f)
    render_ingresso_perfil(df_f)
    render_ingresso_unidades(df_f, extrai_campus, CAMPUS_INDEF)

with tab6:
    sec("📄 Base Consolidada Filtrada")
    cb,ci = st.columns([3,1])
    with cb:
        busca = st.text_input("🔍 Buscar",
                              placeholder="Cargo, campus, situação…",
                              label_visibility="collapsed")
    with ci:
        st.metric("Registros",f"{total:,}")

    EXIB = ["CATEGORIA","SEXO","CARGO","TIT_GRUPO","CARGA_GRUPO","CAMPUS",
            "LOTAÇÃO_EXERCÍCIO","SITUAÇÃO","REGIME_JURIDICO","INGRESSO_GRUPO","IDADE","DESVIO"]
    df_exib = df_f[[c for c in EXIB if c in df_f.columns]].copy()
    df_exib.columns = (df_exib.columns
                       .str.replace("_GRUPO","",regex=False)
                       .str.replace("_"," ",regex=False))

    if busca:
        mask = df_exib.apply(
            lambda col: col.astype(str).str.upper().str.contains(busca.upper(),na=False,regex=False)
        ).any(axis=1)
        df_exib = df_exib[mask]
        st.caption(f"🔎 {len(df_exib):,} resultado(s) para '{busca}'")

    st.dataframe(df_exib,use_container_width=True,height=440)
    c1,c2 = st.columns(2)
    with c1:
        st.download_button(
            "⬇️ Baixar Base Filtrada (.csv)",
            data=(df_f.drop(columns=["DT_NASC","DESVIO","DESVIO_AVAL","FAIXA"],errors="ignore")
                      .to_csv(index=False).encode("utf-8")),
            file_name="base_filtrada_uft.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with c2:
        dup = df_raw.attrs.get("duplicados", 0)
        st.info(f"📁 `perfil.xlsx` · {total:,} registros filtrados"
                + (f" · {dup} linhas duplicadas removidas" if dup else ""))

st.markdown(FOOTER_HTML, unsafe_allow_html=True)
