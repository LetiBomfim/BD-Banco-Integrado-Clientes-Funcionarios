import tkinter as tk
from tkinter import ttk

from dao import traduzir
from estilo import COR_CABECALHO, COR_CABECALHO_TEXTO, aplicar_estilo, maximizar

try:
    import telas_equipe as T
    from tela_conformidade import PainelConformidade
    _TEM_EQUIPE = True
except ImportError:
    T = None
    PainelConformidade = None
    _TEM_EQUIPE = False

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
] if _TEM_EQUIPE else []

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

NOMES_EQUIPE = {nome for nome, _ in ABAS_EQUIPE}


class Home(tk.Tk):
    def __init__(self, funcionario, abas_extras=()):
        super().__init__()
        self.funcionario = funcionario
        maximizar(self)
        self.voltar_ao_login = False
        self.abas_extras = list(abas_extras)
        self.telas = {}
        self.aba_para_modulo = {}
        self.pode_editar = eh_gerente(funcionario)  # só gerentes alteram dados

        self.title("Sistema de Gestão Interna")
        self.geometry("1100x760")
        self.minsize(900, 600)
        aplicar_estilo(self)

        self._criar_cabecalho()

        self.container_modulos = ttk.Frame(self)
        self.container_modulos.pack(fill="both", expand=True, padx=8, pady=(6, 8))

        self.nb_atendimento = ttk.Notebook(self.container_modulos)
        self.nb_equipe = ttk.Notebook(self.container_modulos)
        self.nb_ativo = None

        for nome, fabrica in self.abas_extras:
            self._adicionar_aba(self.nb_atendimento, "atendimento", nome, fabrica, restrita=False)

        # Gestão de Equipe: só gerentes cadastram, alteram e excluem; os demais consultam
        for nome, fabrica in ABAS_EQUIPE:
            self._adicionar_aba(self.nb_equipe, "equipe", nome, fabrica, restrita=True)

        self._criar_menu()

        if self.abas_extras:
            self.ir(self.abas_extras[0][0])
        elif _TEM_EQUIPE:
            self.ir("Conformidade")

        self.nb_atendimento.bind("<<NotebookTabChanged>>", self._ao_trocar_de_aba)
        self.nb_equipe.bind("<<NotebookTabChanged>>", self._ao_trocar_de_aba)

    # ------------------------------------------------------------------ montagem
    def _criar_cabecalho(self):
        cab = tk.Frame(self, bg=COR_CABECALHO, padx=14, pady=10)
        cab.pack(fill="x")
        tk.Label(
            cab,
            text="Sistema Bancário de Gestão Interna",
            bg=COR_CABECALHO,
            fg=COR_CABECALHO_TEXTO,
            font=("Segoe UI", 15, "bold"),
        ).pack(side="left")
        tk.Label(
            cab,
            text=f"{self.funcionario['nome']}  ({self.funcionario['cargo']})",
            bg=COR_CABECALHO,
            fg=COR_CABECALHO_TEXTO,
            font=("Segoe UI", 10),
        ).pack(side="right")

    def _adicionar_aba(self, notebook, modulo, nome, fabrica, restrita=False):
        """Se uma tela falhar ao abrir, mostra o erro dentro da aba e as outras continuam."""
        try:
            tela = fabrica(notebook)
            if restrita and not self.pode_editar and hasattr(tela, "definir_edicao"):
                tela.definir_edicao(False)
        except Exception as ex:
            tela = ttk.Frame(notebook)
            ttk.Label(
                tela,
                justify="center",
                text=f"Não foi possível abrir esta tela:\n\n{traduzir(ex)}",
            ).pack(expand=True)
        notebook.add(tela, text=nome)
        self.telas[nome] = tela
        self.aba_para_modulo[nome] = modulo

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
            menu_atend.add_command(
                label="Abrir módulo Atendimento",
                command=lambda: self.mostrar_modulo("atendimento"),
            )
            menu_atend.add_separator()
            for i, grupo in enumerate(GRUPOS_MENU_ATENDIMENTO):
                if i > 0:
                    menu_atend.add_separator()
                for nome in grupo:
                    if nome in self.telas:
                        menu_atend.add_command(label=nome, command=lambda n=nome: self.ir(n))
            barra.add_cascade(label="Atendimento", menu=menu_atend)

        if _TEM_EQUIPE:
            menu_equipe = tk.Menu(barra, tearoff=0)
            menu_equipe.add_command(
                label="Abrir módulo Gestão de Equipe",
                command=lambda: self.mostrar_modulo("equipe"),
            )
            menu_equipe.add_separator()
            for i, grupo in enumerate(GRUPOS_MENU):
                if i > 0:
                    menu_equipe.add_separator()
                for nome in grupo:
                    if nome in self.telas:
                        menu_equipe.add_command(label=nome, command=lambda n=nome: self.ir(n))
            barra.add_cascade(label="Gestão de Equipe", menu=menu_equipe)

        self.config(menu=barra)

    # ------------------------------------------------------------------ ações
    def mostrar_modulo(self, modulo):
        """Exibe apenas o Notebook do módulo escolhido ('atendimento' ou 'equipe')."""
        if modulo == "atendimento" and self.abas_extras:
            self.nb_equipe.pack_forget()
            self.nb_atendimento.pack(fill="both", expand=True)
            self.nb_ativo = self.nb_atendimento
            self.atualizar_atual()
        elif modulo == "equipe" and _TEM_EQUIPE:
            self.nb_atendimento.pack_forget()
            self.nb_equipe.pack(fill="both", expand=True)
            self.nb_ativo = self.nb_equipe
            self.atualizar_atual()

    def ir(self, nome):
        """Abre o módulo correspondente e seleciona a aba pelo nome."""
        if nome not in self.telas:
            return
        modulo = self.aba_para_modulo.get(nome, "equipe")
        if modulo == "atendimento" and self.abas_extras:
            self.nb_equipe.pack_forget()
            self.nb_atendimento.pack(fill="both", expand=True)
            self.nb_ativo = self.nb_atendimento
            self.nb_atendimento.select(self.telas[nome])
        elif _TEM_EQUIPE:
            self.nb_atendimento.pack_forget()
            self.nb_equipe.pack(fill="both", expand=True)
            self.nb_ativo = self.nb_equipe
            self.nb_equipe.select(self.telas[nome])
        self.atualizar_atual()

    def atualizar_atual(self):
        if self.nb_ativo is None:
            return
        try:
            selecionada = self.nb_ativo.select()
            if not selecionada:
                return
            tela = self.nametowidget(selecionada)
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