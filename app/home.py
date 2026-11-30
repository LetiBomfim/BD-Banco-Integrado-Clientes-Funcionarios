import tkinter as tk
from tkinter import messagebox, ttk

from dao import traduzir

import telas_equipe as T
from estilo import COR_CABECALHO, COR_CABECALHO_TEXTO, aplicar_estilo
from tela_conformidade import PainelConformidade

# (nome da aba, função que recebe o Notebook e devolve a tela)
ABAS_EQUIPE = [
    ("Conformidade", PainelConformidade),
    ("Funcionários", T.tela_funcionario),
    ("Cargos", T.tela_cargo),
    ("Certificações", T.tela_certificacao),
    ("Exigidas por cargo", T.tela_exigidas),
    ("Cert. dos funcionários", T.tela_cert_func),
    ("Treinamentos", T.tela_treinamento),
    ("Participações", T.tela_participacao),
]

# como os itens aparecem no menu "Gestão de Equipe" (separador entre os grupos)
GRUPOS_MENU = [
    ["Conformidade"],
    ["Funcionários", "Cargos"],
    ["Certificações", "Exigidas por cargo", "Cert. dos funcionários"],
    ["Treinamentos", "Participações"],
]

GRUPOS_MENU_ATENDIMENTO = [
    ["Clientes", "Documentos"],
    ["Contas", "Tipos de Conta"],
    ["Depósito / Saque", "Transações", "Extrato"],
    ["Conceder Empréstimo", "Empréstimos"],
]


class Home(tk.Tk):
    def __init__(self, funcionario, abas_extras=()):
        super().__init__()
        self.funcionario = funcionario
        self.state("zoomed")
        self.voltar_ao_login = False
        self.abas_extras = list(abas_extras)
        self.telas = {}
        self.pode_editar = eh_gerente(funcionario)   # só gerentes alteram dados

        self.title("Sistema de Gestão Interna")
        self.geometry("1100x760")
        self.minsize(900, 600)
        aplicar_estilo(self)

        self._criar_cabecalho()
        self.abas = ttk.Notebook(self)
        self.abas.pack(fill="both", expand=True, padx=8, pady=(6, 8))

        for nome, fabrica in self.abas_extras:
            self._adicionar_aba(nome, fabrica)
        # Gestão de Equipe: só gerentes cadastram, alteram e excluem; os demais consultam
        for nome, fabrica in ABAS_EQUIPE:
            self._adicionar_aba(nome, fabrica, restrita=True)

        self._criar_menu()
        primeira_aba = self.abas_extras[0][0] if self.abas_extras else "Conformidade"
        self.ir(primeira_aba)
        # só depois de montar tudo: ao trocar de aba, os dados são recarregados
        self.abas.bind("<<NotebookTabChanged>>", self._ao_trocar_de_aba)

    # ------------------------------------------------------------------ montagem
    def _criar_cabecalho(self):
        cab = tk.Frame(self, bg=COR_CABECALHO, padx=14, pady=10)
        cab.pack(fill="x")
        tk.Label(cab, text="Sistema Bancário de Gestão Interna", bg=COR_CABECALHO,
                 fg=COR_CABECALHO_TEXTO, font=("Segoe UI", 15, "bold")).pack(side="left")
        tk.Label(cab, text=f"{self.funcionario['nome']}  ({self.funcionario['cargo']})",
                 bg=COR_CABECALHO, fg=COR_CABECALHO_TEXTO,
                 font=("Segoe UI", 10)).pack(side="right")

    def _adicionar_aba(self, nome, fabrica, restrita=False):
        """Se uma tela falhar ao abrir, mostra o erro dentro da aba e as outras continuam."""
        try:
            tela = fabrica(self.abas)
            if restrita and not self.pode_editar and hasattr(tela, "definir_edicao"):
                tela.definir_edicao(False)
        except Exception as ex:
            tela = ttk.Frame(self.abas)
            ttk.Label(tela, justify="center",
                      text=f"Não foi possível abrir esta tela:\n\n{traduzir(ex)}").pack(expand=True)
        self.abas.add(tela, text=nome)
        self.telas[nome] = tela

    def _criar_menu(self):
        barra = tk.Menu(self)

        arquivo = tk.Menu(barra, tearoff=0)
        arquivo.add_command(label="Atualizar tela atual   (F5)", command=self.atualizar_atual)
        arquivo.add_separator()
        arquivo.add_command(label="Trocar de usuário", command=self.trocar_usuario)
        arquivo.add_command(label="Sair", command=self.destroy)
        barra.add_cascade(label="Arquivo", menu=arquivo)
        self.bind("<F5>", lambda _e: self.atualizar_atual())

        if self.abas_extras:
            menu_atend = tk.Menu(barra, tearoff=0)
            for i, grupo in enumerate(GRUPOS_MENU_ATENDIMENTO):
                if i > 0:
                    menu_atend.add_separator()
                for nome in grupo:
                    if nome in self.telas:
                        menu_atend.add_command(label=nome, command=lambda n=nome: self.ir(n))
            barra.add_cascade(label="Atendimento", menu=menu_atend)

        menu_equipe = tk.Menu(barra, tearoff=0)
        for i, grupo in enumerate(GRUPOS_MENU):
            if i > 0:
                menu_equipe.add_separator()
            for nome in grupo:
                if nome in self.telas:
                    menu_equipe.add_command(label=nome, command=lambda n=nome: self.ir(n))
        barra.add_cascade(label="Gestão de Equipe", menu=menu_equipe)

        self.config(menu=barra)

    # ------------------------------------------------------------------ ações
    def ir(self, nome):
        """Abre a aba pelo nome (usado pelo menu)."""
        if nome in self.telas:
            self.abas.select(self.telas[nome])

    def atualizar_atual(self):
        try:
            tela = self.nametowidget(self.abas.select())
        except Exception:
            return
        atualizar = getattr(tela, "atualizar", None)
        if atualizar:
            atualizar()

    def _ao_trocar_de_aba(self, _evento=None):
        self.atualizar_atual()

    def trocar_usuario(self):
        self.voltar_ao_login = True
        self.destroy()

"""Permissões: apenas gerentes podem excluir, atualizar, adicionar alguma informação"""

NIVEL_GERENTE = 5

def eh_gerente(funcionario):
    """Recebe o dicionário devolvido pelo login (ele traz o 'nivel' do cargo)."""
    try:
        return int(funcionario.get("nivel") or 0) >= NIVEL_GERENTE
    except (AttributeError, TypeError, ValueError):
        return False