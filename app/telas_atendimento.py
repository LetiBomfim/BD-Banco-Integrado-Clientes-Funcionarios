"""Telas de CRUD e operações do módulo de Atendimento."""

import os
from tkinter import filedialog, messagebox, ttk

from arquivos import abrir_arquivo
from crud_base import Campo, CrudFrame
from dao import (
    ClienteDAO,
    ContaDAO,
    DocumentoDAO,
    EmprestimoDAO,
    FuncionarioDAO,
    TipoDeContaDAO,
    TransacaoDAO,
    operacoes,
    traduzir,
)
from estilo import (
    COR_DEBITO,
    COR_DEBITO_CLARO,
    COR_SUCESSO,
    COR_SUCESSO_CLARO,
)
from formatos import numero_da_tela, para_tela

DIGITE = "digite o código ou escolha na lista"


def _opcoes_de(classe_dao, vazio=False):
    def carregar():
        pares = [(v, f"{v} - {r}") for v, r in classe_dao().opcoes()]
        return [(None, "(nenhum)")] + pares if vazio else pares

    return carregar


def _fixas(*itens):
    pares = [i if isinstance(i, tuple) else (i, i) for i in itens]
    return lambda: pares


def _formatar_bytes(valor):
    if valor is None:
        return "—"
    return f"{para_tela(valor)} B"


def _formatar_moeda(valor):
    if valor is None:
        return "—"
    return f"R$ {para_tela(valor)}"


# ---------------------------------------------------------------- Clientes
def tela_cliente(m, funcionario=None):
    frame = CrudFrame(
        m,
        ClienteDAO(),
        campos=[
            Campo("id_cliente", "Código (gerado automaticamente)", so_leitura=True),
            Campo("nome", "Nome completo"),
            Campo("cpf", "CPF (somente números)"),
            Campo("data_nascimento", "Data de nascimento (dia/mês/ano)", "data"),
            Campo("telefone", "Telefone"),
            Campo("email", "E-mail"),
            Campo("endereco", "Endereço"),
            Campo(
                "id_funcionario",
                f"Atendente responsável ({DIGITE})",
                "combo",
                _opcoes_de(FuncionarioDAO),
                digitavel=True,
            ),
        ],
        colunas=[
            ("nome", "Nome", 190),
            ("cpf", "CPF", 115),
            ("telefone", "Telefone", 120),
            ("email", "E-mail", 170),
            ("atendente", "Atendente", 150),
            ("qtd_contas", "Contas", 75),
        ],
        dica="Cadastre e consulte clientes. Todo cliente exige um funcionário responsável.",
        rolagem_formulario=True,
    )
    if funcionario and funcionario.get("id_funcionario"):
        limpar_base = frame.limpar

        def limpar_com_funcionario():
            limpar_base()
            frame.definir("id_funcionario", funcionario["id_funcionario"])

        frame.limpar = limpar_com_funcionario
        limpar_com_funcionario()
    return frame


# ---------------------------------------------------------------- Documentos
class DocumentoFrame(CrudFrame):
    """CRUD de documentos do cliente com upload e visualização de arquivo."""

    def __init__(self, master):
        super().__init__(
            master,
            DocumentoDAO(),
            campos=[
                Campo("id_documento", "Código (gerado automaticamente)", so_leitura=True),
                Campo(
                    "id_cliente",
                    f"Cliente ({DIGITE})",
                    "combo",
                    _opcoes_de(ClienteDAO),
                    so_novo=True,
                    digitavel=True,
                ),
                Campo(
                    "tipo",
                    "Tipo de documento",
                    "combo",
                    _fixas(
                        "RG",
                        "CNH",
                        "Comprovante de residência",
                        "Comprovante de renda",
                        "Outro",
                    ),
                ),
                Campo("nome_arquivo", "Arquivo atual / selecionado", so_leitura=True),
            ],
            colunas=[
                ("cliente", "Cliente", 190),
                ("tipo", "Tipo", 170),
                ("nome_arquivo", "Arquivo", 190),
                ("tamanho_arquivo", "Tamanho", 110, _formatar_bytes),
            ],
            dica=(
                "Selecione um arquivo com 'Anexar arquivo', clique em Salvar para gravar no banco "
                "e use 'Visualizar arquivo' para abrir."
            ),
        )
        self.arquivo_bytes = None
        self.arquivo_nome = None
        self.botoes_edicao.append(
            self._botao("Anexar arquivo", self.anexar_arquivo, "Apoio.TButton")
        )
        self._botao("Visualizar arquivo", self.visualizar_arquivo, "Apoio.TButton")

    def limpar(self):
        self.arquivo_bytes = None
        self.arquivo_nome = None
        super().limpar()

    def ao_selecionar(self, _evento=None):
        self.arquivo_bytes = None
        self.arquivo_nome = None
        super().ao_selecionar(_evento)

    def anexar_arquivo(self):
        if not self.pode_editar:
            return self._so_consulta()
        caminho = filedialog.askopenfilename(
            title="Escolha o documento",
            filetypes=[
                ("PDF e imagens", "*.pdf *.png *.jpg *.jpeg"),
                ("Todos os arquivos", "*.*"),
            ],
        )
        if not caminho:
            return
        with open(caminho, "rb") as arq:
            self.arquivo_bytes = arq.read()
        nome = os.path.basename(caminho)[:100]
        self.arquivo_nome = nome
        self.definir("nome_arquivo", nome)
        self._avisar(f"Arquivo '{nome}' carregado. Clique em Salvar para gravar no banco.")

    def salvar(self):
        if not self.pode_editar:
            return self._so_consulta()
        novo = self.atual is None
        dados = {}
        try:
            for c in self.campos:
                if c.so_leitura or (c.so_novo and not novo):
                    continue
                dados[c.col] = self._get(c)
        except ValueError as ex:
            return messagebox.showwarning("Confira os dados", str(ex))

        if self.arquivo_bytes is not None:
            dados["arquivo"] = self.arquivo_bytes
            dados["nome_arquivo"] = self.arquivo_nome

        if novo and "arquivo" not in dados:
            return messagebox.showwarning(
                "Arquivo obrigatório",
                "Escolha um arquivo com 'Anexar arquivo' antes de salvar.",
            )

        try:
            if novo:
                self.dao.inserir(dados)
            else:
                self.dao.atualizar(self.dao.chave_de(self.atual), dados)
        except Exception as ex:
            return self._erro(ex)

        self.limpar()
        self.carregar()
        self._avisar("✔ Documento salvo com sucesso.")

    def visualizar_arquivo(self):
        conteudo = self.arquivo_bytes or (self.atual or {}).get("arquivo")
        nome = self.arquivo_nome or (self.atual or {}).get("nome_arquivo") or "documento.pdf"
        if not conteudo:
            return messagebox.showinfo(
                "Visualizar arquivo",
                "Selecione um documento na tabela ou anexe um arquivo primeiro.",
            )
        _, ext = os.path.splitext(nome)
        abrir_arquivo(conteudo, sufixo=ext or ".pdf")


def tela_documento(m):
    return DocumentoFrame(m)


# ---------------------------------------------------------------- Tipos de Conta
def tela_tipo_conta(m):
    return CrudFrame(
        m,
        TipoDeContaDAO(),
        campos=[
            Campo("id_tipo", "Código (gerado automaticamente)", so_leitura=True),
            Campo("descricao", "Descrição do tipo de conta"),
            Campo("taxa_manutencao", "Taxa de manutenção (R$)", "decimal"),
        ],
        colunas=[
            ("descricao", "Tipo de Conta", 200),
            ("taxa_manutencao", "Taxa de Manutenção", 140, _formatar_moeda),
            ("qtd_contas", "Contas", 90),
        ],
        dica="Tipos de conta e taxas de manutenção.",
    )


# ---------------------------------------------------------------- Contas
def tela_conta(m):
    return CrudFrame(
        m,
        ContaDAO(),
        campos=[
            Campo("id_conta", "Código (gerado automaticamente)", so_leitura=True),
            Campo("numero", "Número da conta", "int", so_novo=True),
            Campo(
                "id_cliente",
                f"Cliente ({DIGITE})",
                "combo",
                _opcoes_de(ClienteDAO),
                so_novo=True,
                digitavel=True,
            ),
            Campo(
                "id_tipo",
                f"Tipo de conta ({DIGITE})",
                "combo",
                _opcoes_de(TipoDeContaDAO),
                digitavel=True,
            ),
            Campo("data_abertura", "Data de abertura (dia/mês/ano)", "data"),
            Campo(
                "status",
                "Situação",
                "combo",
                _fixas("Ativa", "Bloqueada", "Encerrada"),
            ),
            Campo("saldo", "Saldo (atualizado por transação)", so_leitura=True),
        ],
        colunas=[
            ("numero", "Número", 100),
            ("cliente", "Cliente", 190),
            ("tipo_conta", "Tipo de Conta", 150),
            ("saldo", "Saldo", 120, _formatar_moeda),
            ("status", "Situação", 100),
            ("data_abertura", "Abertura", 110),
        ],
        dica="Cadastre contas e acompanhe situação e saldo. O saldo é alterado apenas pelas transações.",
    )


# ---------------------------------------------------------------- Transações
def tela_transacao(m):
    return CrudFrame(
        m,
        TransacaoDAO(),
        campos=[
            Campo("id_transacao", "Código", so_leitura=True),
            Campo("numero_conta", "Número da conta", so_leitura=True),
            Campo("cliente", "Cliente", so_leitura=True),
            Campo("tipo", "Tipo", so_leitura=True),
            Campo("valor", "Valor", so_leitura=True),
            Campo("data_hora", "Data/Hora", so_leitura=True),
            Campo("descricao", "Descrição", so_leitura=True),
            Campo("funcionario", "Funcionário", so_leitura=True),
        ],
        colunas=[
            ("id_transacao", "ID", 70),
            ("numero_conta", "Conta", 100),
            ("cliente", "Cliente", 180),
            ("tipo", "Tipo", 100),
            ("valor", "Valor", 120, _formatar_moeda),
            ("data_hora", "Data/Hora", 145),
            ("descricao", "Descrição", 220),
            ("funcionario", "Funcionário", 150),
        ],
        dica="Consulta de transações registradas. Para lançar depósito ou saque, use Depósito / Saque.",
        somente_tabela=True,
    )


# ---------------------------------------------------------------- Empréstimos
def tela_emprestimo(m):
    return CrudFrame(
        m,
        EmprestimoDAO(),
        campos=[
            Campo("id_emprestimo", "Código", so_leitura=True),
            Campo("numero_conta", "Número da conta", so_leitura=True),
            Campo("cliente", "Cliente", so_leitura=True),
            Campo("valor_emprestimo", "Valor", so_leitura=True),
            Campo("taxa_juros_mes", "Taxa mensal (%)", so_leitura=True),
            Campo("quantidade_parcelas", "Parcelas", so_leitura=True),
            Campo("data_pedido", "Data do pedido", so_leitura=True),
            Campo("status", "Situação", "combo", _fixas("Ativo", "Quitado", "Cancelado")),
        ],
        colunas=[
            ("id_emprestimo", "ID", 70),
            ("numero_conta", "Conta", 100),
            ("cliente", "Cliente", 180),
            ("valor_emprestimo", "Valor", 120, _formatar_moeda),
            ("taxa_juros_mes", "Taxa (%)", 95),
            ("quantidade_parcelas", "Parcelas", 85),
            ("data_pedido", "Data", 105),
            ("status", "Situação", 100),
            ("aprovado_por", "Aprovado por", 150),
        ],
        dica="Acompanhe os empréstimos cadastrados e atualize a situação quando necessário.",
    )


# ---------------------------------------------------------------- Operação: Depósito e Saque
class DepositoSaqueFrame(ttk.Frame):
    def __init__(self, master, funcionario=None):
        super().__init__(master, padding=16)
        self.funcionario = funcionario
        self._mapa_contas = {}

        ttk.Label(self, text="Depósito e Saque", style="Titulo.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 6)
        )
        ttk.Label(
            self,
            text="Apenas contas ativas podem ser movimentadas. O saldo é atualizado automaticamente pelo banco.",
            style="Dica.TLabel",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 14))

        ttk.Label(self, text="Operação:").grid(row=2, column=0, sticky="w", pady=4)
        self.operacao = ttk.Combobox(
            self, values=["Deposito", "Saque"], state="readonly", width=38
        )
        self.operacao.set("Deposito")
        self.operacao.grid(row=2, column=1, sticky="w", pady=4, padx=(10, 0))

        ttk.Label(self, text="Conta ativa:").grid(row=3, column=0, sticky="w", pady=4)
        self.combo_conta = ttk.Combobox(self, state="readonly", width=38)
        self.combo_conta.grid(row=3, column=1, sticky="w", pady=4, padx=(10, 0))

        ttk.Label(self, text="Valor (R$):").grid(row=4, column=0, sticky="w", pady=4)
        self.entrada_valor = ttk.Entry(self, width=41)
        self.entrada_valor.grid(row=4, column=1, sticky="w", pady=4, padx=(10, 0))

        ttk.Label(self, text="Descrição:").grid(row=5, column=0, sticky="w", pady=4)
        self.entrada_desc = ttk.Entry(self, width=41)
        self.entrada_desc.grid(row=5, column=1, sticky="w", pady=4, padx=(10, 0))

        ttk.Button(
            self, text="Confirmar", command=self.executar, style="Salvar.TButton"
        ).grid(row=6, column=1, sticky="w", pady=(14, 0), padx=(10, 0))

        self.resultado = ttk.Label(self, text="", style="Sucesso.TLabel")
        self.resultado.grid(row=7, column=0, columnspan=2, sticky="w", pady=(12, 0))

        self.atualizar()

    def atualizar(self):
        try:
            contas = ContaDAO().ativas()
        except Exception as ex:
            messagebox.showerror("Não foi possível carregar contas", traduzir(ex))
            return
        self._mapa_contas = {}
        rotulos = []
        for c in contas:
            rotulo = (
                f"{c['id_conta']} - Conta {c['numero']} ({c['cliente']}) "
                f"[Saldo: R$ {para_tela(c['saldo'])}]"
            )
            self._mapa_contas[rotulo] = c["id_conta"]
            rotulos.append(rotulo)
        self.combo_conta["values"] = rotulos
        if rotulos and self.combo_conta.get() not in self._mapa_contas:
            self.combo_conta.set(rotulos[0])
        elif not rotulos:
            self.combo_conta.set("")

    def executar(self):
        id_conta = self._mapa_contas.get(self.combo_conta.get())
        if not id_conta:
            return messagebox.showwarning("Atenção", "Selecione uma conta ativa.")
        try:
            valor = numero_da_tela(self.entrada_valor.get())
            if valor is None or valor <= 0:
                raise ValueError("Informe um valor maior que zero.")
            id_func = (self.funcionario or {}).get("id_funcionario")
            if not id_func:
                raise ValueError("Funcionário autenticado não identificado.")
            desc = self.entrada_desc.get().strip() or None
            if self.operacao.get() == "Deposito":
                res = operacoes.depositar(id_conta, id_func, valor, desc)
            else:
                res = operacoes.sacar(id_conta, id_func, valor, desc)
        except Exception as ex:
            return messagebox.showerror("Não foi possível concluir", traduzir(ex))

        self.resultado.config(
            text=f"✔ Transação #{res['id_transacao']} concluída. Novo saldo: R$ {para_tela(res['saldo'])}"
        )
        self.entrada_valor.delete(0, "end")
        self.entrada_desc.delete(0, "end")
        self.atualizar()


def tela_deposito_saque(m, funcionario=None):
    return DepositoSaqueFrame(m, funcionario=funcionario)


# ---------------------------------------------------------------- Operação: Conceder Empréstimo
class ConcederEmprestimoFrame(ttk.Frame):
    def __init__(self, master, funcionario=None):
        super().__init__(master, padding=16)
        self.funcionario = funcionario
        self._mapa_contas = {}

        ttk.Label(self, text="Conceder Empréstimo", style="Titulo.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 6)
        )
        ttk.Label(
            self,
            text="Registra o empréstimo e credita o valor na conta (sujeito às certificações e situação do funcionário).",
            style="Dica.TLabel",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 14))

        ttk.Label(self, text="Conta:").grid(row=2, column=0, sticky="w", pady=4)
        self.combo_conta = ttk.Combobox(self, state="readonly", width=38)
        self.combo_conta.grid(row=2, column=1, sticky="w", pady=4, padx=(10, 0))

        ttk.Label(self, text="Valor (R$):").grid(row=3, column=0, sticky="w", pady=4)
        self.entrada_valor = ttk.Entry(self, width=41)
        self.entrada_valor.grid(row=3, column=1, sticky="w", pady=4, padx=(10, 0))

        ttk.Label(self, text="Taxa de juros mensal (%):").grid(row=4, column=0, sticky="w", pady=4)
        self.entrada_taxa = ttk.Entry(self, width=41)
        self.entrada_taxa.grid(row=4, column=1, sticky="w", pady=4, padx=(10, 0))

        ttk.Label(self, text="Quantidade de parcelas:").grid(row=5, column=0, sticky="w", pady=4)
        self.entrada_parcelas = ttk.Entry(self, width=41)
        self.entrada_parcelas.grid(row=5, column=1, sticky="w", pady=4, padx=(10, 0))

        ttk.Button(
            self, text="Conceder empréstimo", command=self.conceder, style="Salvar.TButton"
        ).grid(row=6, column=1, sticky="w", pady=(14, 0), padx=(10, 0))

        self.resultado = ttk.Label(self, text="", style="Sucesso.TLabel")
        self.resultado.grid(row=7, column=0, columnspan=2, sticky="w", pady=(12, 0))

        self.atualizar()

    def atualizar(self):
        try:
            contas = ContaDAO().ativas()
        except Exception as ex:
            messagebox.showerror("Não foi possível carregar contas", traduzir(ex))
            return
        self._mapa_contas = {}
        rotulos = []
        for c in contas:
            rotulo = f"{c['id_conta']} - Conta {c['numero']} ({c['cliente']})"
            self._mapa_contas[rotulo] = c["id_conta"]
            rotulos.append(rotulo)
        self.combo_conta["values"] = rotulos
        if rotulos and self.combo_conta.get() not in self._mapa_contas:
            self.combo_conta.set(rotulos[0])
        elif not rotulos:
            self.combo_conta.set("")

    def conceder(self):
        id_conta = self._mapa_contas.get(self.combo_conta.get())
        if not id_conta:
            return messagebox.showwarning("Atenção", "Selecione uma conta.")
        try:
            valor = numero_da_tela(self.entrada_valor.get())
            taxa = numero_da_tela(self.entrada_taxa.get())
            parcelas = numero_da_tela(self.entrada_parcelas.get(), inteiro=True)
            if valor is None or valor <= 0:
                raise ValueError("Informe um valor maior que zero.")
            if taxa is None or taxa < 0:
                raise ValueError("Informe uma taxa de juros válida.")
            if parcelas is None or parcelas <= 0:
                raise ValueError("Informe uma quantidade de parcelas maior que zero.")
            id_func = (self.funcionario or {}).get("id_funcionario")
            if not id_func:
                raise ValueError("Funcionário autenticado não identificado.")
            res = operacoes.conceder_emprestimo(id_conta, id_func, valor, taxa, parcelas)
        except Exception as ex:
            return messagebox.showerror("Não foi possível concluir", traduzir(ex))

        self.resultado.config(
            text=(
                f"✔ Empréstimo #{res['id_emprestimo']} concedido. "
                f"Saldo atual da conta: R$ {para_tela(res['saldo'])}"
            )
        )
        self.entrada_valor.delete(0, "end")
        self.entrada_taxa.delete(0, "end")
        self.entrada_parcelas.delete(0, "end")
        self.atualizar()


def tela_conceder_emprestimo(m, funcionario=None):
    return ConcederEmprestimoFrame(m, funcionario=funcionario)


# ---------------------------------------------------------------- Operação: Extrato
class ExtratoFrame(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=14)
        self._linhas = []

        ttk.Label(self, text="Extrato da Conta", style="Titulo.TLabel").pack(
            anchor="w", pady=(0, 8)
        )

        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=(0, 8))

        ttk.Label(barra, text="Número da conta:").pack(side="left")
        self.entrada_numero = ttk.Entry(barra, width=16)
        self.entrada_numero.pack(side="left", padx=(6, 8))
        self.entrada_numero.bind("<Return>", lambda _e: self.atualizar())

        ttk.Button(barra, text="Consultar", command=self.atualizar).pack(side="left")

        ttk.Label(barra, text="Filtrar tipo:").pack(side="left", padx=(18, 6))
        self.filtro_tipo = ttk.Combobox(
            barra,
            values=["Todas", "Deposito", "Saque"],
            state="readonly",
            width=12,
        )
        self.filtro_tipo.set("Todas")
        self.filtro_tipo.pack(side="left")
        self.filtro_tipo.bind("<<ComboboxSelected>>", lambda _e: self._mostrar())

        self.resumo = ttk.Label(self, text="", style="Resumo.TLabel")
        self.resumo.pack(anchor="w", pady=(0, 6))

        meio = ttk.Frame(self)
        meio.pack(fill="both", expand=True)

        cols = ("data_hora", "tipo", "valor", "descricao", "funcionario_responsavel", "saldo_atual")
        self.tree = ttk.Treeview(meio, columns=cols, show="headings", height=12)
        for col, titulo, largura in [
            ("data_hora", "Data/Hora", 150),
            ("tipo", "Tipo", 100),
            ("valor", "Valor", 120),
            ("descricao", "Descrição", 240),
            ("funcionario_responsavel", "Funcionário", 160),
            ("saldo_atual", "Saldo Atual", 120),
        ]:
            self.tree.heading(col, text=titulo)
            self.tree.column(col, width=largura, anchor="w")

        barra_v = ttk.Scrollbar(meio, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=barra_v.set)
        self.tree.pack(side="left", fill="both", expand=True)
        barra_v.pack(side="right", fill="y")

        self.tree.tag_configure("Deposito", background=COR_SUCESSO_CLARO, foreground=COR_SUCESSO)
        self.tree.tag_configure("Saque", background=COR_DEBITO_CLARO, foreground=COR_DEBITO)

    def atualizar(self):
        numero_texto = self.entrada_numero.get().strip()
        if not numero_texto:
            self._linhas = []
            self.tree.delete(*self.tree.get_children())
            self.resumo.config(text="")
            return
        try:
            numero_conta = numero_da_tela(numero_texto, inteiro=True)
            self._linhas = operacoes.extrato(numero_conta)
        except Exception as ex:
            return messagebox.showerror("Não foi possível consultar", traduzir(ex))

        if not self._linhas:
            self.tree.delete(*self.tree.get_children())
            self.resumo.config(text="Nenhuma movimentação encontrada para esta conta.")
            return

        primeira = self._linhas[0]
        self.resumo.config(
            text=(
                f"Cliente: {primeira['cliente']}  |  Conta: {primeira['numero_conta']}  |  "
                f"Saldo atual: R$ {para_tela(primeira['saldo_atual'])}"
            )
        )
        self._mostrar()

    def _mostrar(self):
        self.tree.delete(*self.tree.get_children())
        tipo_escolhido = self.filtro_tipo.get()
        for r in self._linhas:
            tipo = r.get("tipo")
            if tipo_escolhido != "Todas" and tipo != tipo_escolhido:
                continue
            tags = [tipo] if tipo in ("Deposito", "Saque") else []
            self.tree.insert(
                "",
                "end",
                values=(
                    para_tela(r.get("data_hora")),
                    para_tela(tipo),
                    _formatar_moeda(r.get("valor")),
                    para_tela(r.get("descricao")),
                    para_tela(r.get("funcionario_responsavel")),
                    _formatar_moeda(r.get("saldo_atual")),
                ),
                tags=tags,
            )


def tela_extrato(m):
    return ExtratoFrame(m)