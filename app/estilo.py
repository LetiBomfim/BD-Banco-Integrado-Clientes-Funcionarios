"""
Aparência geral do sistema.

>>> A paleta do grupo está na seção PALETA. Para mudar uma cor, troque só o código #RRGGBB.
>>> Todas as telas (login, cabeçalho, abas, tabelas, botões, campos) mudam juntas.
"""
from tkinter import ttk

# =============================== PALETA ===============================
# Paleta do grupo: "Interface BD Banco Integrado"

# --- Base e marca
COR_FUNDO = "#F8FAFC"             # fundo principal das janelas
COR_SUPERFICIE = "#FFFFFF"        # cards, tabelas e campos
COR_BORDA = "#E2E8F0"             # bordas, linhas e abas não selecionadas
COR_TEXTO = "#0F172A"             # texto comum
COR_PRIMARIA = "#0F4C81"          # ações: botões, linha selecionada, cabeçalho
COR_SECUNDARIA = "#0D9488"        # gestão: abas selecionadas e título das colunas
COR_PRIMARIA_TEXTO = "#FFFFFF"    # texto sobre primária/secundária

# --- Cores semânticas (regras de negócio do banco): forte / clara
COR_SUCESSO, COR_SUCESSO_CLARO = "#15803D", "#DCFCE7"   # conforme, crédito
COR_ALERTA, COR_ALERTA_CLARO = "#B45309", "#FEF3C7"     # pendente
COR_ERRO, COR_ERRO_CLARO = "#B91C1C", "#FEE2E2"         # bloqueado, sem saldo
COR_DEBITO, COR_DEBITO_CLARO = "#C2410C", "#FFEDD5"     # débito, saída

# --- Derivadas da paleta (variações para hover, clique e campos travados)
COR_PRIMARIA_HOVER = "#1A62A3"
COR_PRIMARIA_CLICK = "#0B3A63"
COR_SECUNDARIA_CLARA = "#CCFBF1"
COR_SECUNDARIA_HOVER = "#0F766E"
COR_SECUNDARIA_CLICK = "#115E59"
COR_SUCESSO_HOVER = "#166534"
COR_SUCESSO_CLICK = "#14532D"
COR_ALERTA_HOVER = "#92400E"
COR_ALERTA_CLICK = "#78350F"
COR_ERRO_HOVER = "#991B1B"
COR_DESABILITADO = "#EEF2F7"
COR_TEXTO_SUAVE = "#475569"       # textos de ajuda

# --- Situações de conformidade (painel)
COR_REGULAR = COR_SUCESSO_CLARO
COR_PENDENTE = COR_ALERTA_CLARO
COR_IRREGULAR = COR_ERRO_CLARO
COR_VENCIDA = COR_ERRO            # texto de certificação ausente/vencida

FONTE = ("Segoe UI", 11)            # fonte um pouco maior, mais fácil de ler
FONTE_NEGRITO = ("Segoe UI", 11, "bold")
# ======================================================================

# nomes usados pelo cabeçalho do login e da tela principal
COR_CABECALHO = COR_PRIMARIA
COR_CABECALHO_TEXTO = COR_PRIMARIA_TEXTO


def _botao(st, nome, cor, hover, click):
    """Cria um estilo de botão sólido: cor de fundo, hover (mouse em cima) e click (pressionado)."""
    st.configure(nome, background=cor, foreground=COR_PRIMARIA_TEXTO, bordercolor=cor,
                 darkcolor=cor, lightcolor=cor, focuscolor=cor)
    st.map(nome,
           background=[("pressed", click), ("active", hover)],
           bordercolor=[("pressed", click), ("active", hover)])


def aplicar_estilo(janela):
    st = ttk.Style(janela)
    st.theme_use("clam")
    janela.configure(bg=COR_FUNDO)

    # base
    st.configure(".", font=FONTE, background=COR_FUNDO, foreground=COR_TEXTO,
                 bordercolor=COR_BORDA)
    st.configure("TFrame", background=COR_FUNDO)
    st.configure("TLabel", background=COR_FUNDO, foreground=COR_TEXTO)
    st.configure("TCheckbutton", background=COR_FUNDO, foreground=COR_TEXTO)
    st.configure("TLabelframe", background=COR_FUNDO, bordercolor=COR_BORDA)
    st.configure("TLabelframe.Label", background=COR_FUNDO, foreground=COR_PRIMARIA,
                 font=FONTE_NEGRITO)

    # títulos
    st.configure("Titulo.TLabel", font=("Segoe UI", 16, "bold"), foreground=COR_PRIMARIA)
    st.configure("Resumo.TLabel", font=("Segoe UI", 11, "bold"), foreground=COR_PRIMARIA)

    # textos de ajuda e de aviso
    st.configure("Dica.TLabel", foreground=COR_TEXTO_SUAVE, font=("Segoe UI", 10))
    st.configure("Sucesso.TLabel", foreground=COR_SUCESSO, font=FONTE_NEGRITO)
    st.configure("Consulta.TLabel", foreground=COR_ALERTA, font=("Segoe UI", 10, "bold"))

    # botões
    st.configure("TButton", padding=(14, 7), font=FONTE_NEGRITO, relief="flat",
                 background=COR_PRIMARIA, foreground=COR_PRIMARIA_TEXTO,
                 bordercolor=COR_PRIMARIA, darkcolor=COR_PRIMARIA,
                 lightcolor=COR_PRIMARIA, focuscolor=COR_PRIMARIA)
    st.map("TButton",
           background=[("pressed", COR_PRIMARIA_CLICK), ("active", COR_PRIMARIA_HOVER)],
           bordercolor=[("pressed", COR_PRIMARIA_CLICK), ("active", COR_PRIMARIA_HOVER)])

    # Salvar: verde (cor de sucesso da paleta)
    _botao(st, "Salvar.TButton", COR_SUCESSO, COR_SUCESSO_HOVER, COR_SUCESSO_CLICK)

    # Excluir: vermelho (cor de erro da paleta)
    _botao(st, "Perigo.TButton", COR_ERRO, COR_ERRO_HOVER, COR_ERRO_HOVER)

    # Anexar PDF e Abrir PDF: teal (cor secundária, de gestão)
    _botao(st, "Apoio.TButton", COR_SECUNDARIA, COR_SECUNDARIA_HOVER, COR_SECUNDARIA_CLICK)

    # Preencher validade: âmbar (cor de alerta da paleta)
    _botao(st, "Alerta.TButton", COR_ALERTA, COR_ALERTA_HOVER, COR_ALERTA_CLICK)

    # campos
    st.configure("TEntry", fieldbackground=COR_SUPERFICIE, foreground=COR_TEXTO,
                 bordercolor=COR_BORDA, padding=5)
    st.map("TEntry", fieldbackground=[("disabled", COR_DESABILITADO)],
           bordercolor=[("focus", COR_PRIMARIA)])
    st.configure("TCombobox", fieldbackground=COR_SUPERFICIE, foreground=COR_TEXTO,
                 bordercolor=COR_BORDA, arrowcolor=COR_PRIMARIA, padding=5)
    st.map("TCombobox",
           fieldbackground=[("disabled", COR_DESABILITADO), ("readonly", COR_SUPERFICIE)],
           bordercolor=[("focus", COR_PRIMARIA)])

    # abas
    st.configure("TNotebook", background=COR_FUNDO, borderwidth=0, tabmargins=(0, 6, 0, 0))
    st.configure("TNotebook.Tab", padding=(16, 8), font=FONTE,
                 background=COR_BORDA, foreground=COR_TEXTO)
    st.map("TNotebook.Tab",
           background=[("selected", COR_SECUNDARIA), ("active", COR_SECUNDARIA_CLARA)],
           foreground=[("selected", COR_PRIMARIA_TEXTO)])

    # tabelas (borda externa e divisórias do cabeçalho em cinza COR_BORDA)
    st.configure("Treeview", rowheight=30, background=COR_SUPERFICIE,
                 fieldbackground=COR_SUPERFICIE, foreground=COR_TEXTO,
                 bordercolor=COR_BORDA, lightcolor=COR_BORDA, darkcolor=COR_BORDA,
                 borderwidth=1)
    st.map("Treeview",
           background=[("selected", COR_PRIMARIA)],
           foreground=[("selected", COR_PRIMARIA_TEXTO)])
    st.configure("Treeview.Heading", font=FONTE_NEGRITO, padding=(6, 8), relief="flat",
                 background=COR_SECUNDARIA, foreground=COR_PRIMARIA_TEXTO,
                 bordercolor=COR_BORDA, lightcolor=COR_SECUNDARIA, darkcolor=COR_SECUNDARIA)
    st.map("Treeview.Heading", background=[("active", COR_PRIMARIA)])

    # barra de rolagem
    st.configure("Vertical.TScrollbar", background=COR_BORDA, troughcolor=COR_FUNDO,
                 bordercolor=COR_BORDA, arrowcolor=COR_PRIMARIA)


def maximizar(janela):
    """Abre a janela ocupando a tela toda (Windows, Linux e, como reserva, qualquer sistema)."""
    try:
        janela.state("zoomed")                      # Windows
    except Exception:
        try:
            janela.attributes("-zoomed", True)      # Linux
        except Exception:
            largura, altura = janela.winfo_screenwidth(), janela.winfo_screenheight()
            janela.geometry(f"{largura}x{altura}+0+0")