"""Tela de CRUD genérica: serve para todas as tabelas, configurada em telas_equipe.py."""

import tkinter as tk
from dataclasses import dataclass
from tkinter import messagebox, ttk
from typing import Callable, Optional

from dao import traduzir
from arquivos import abrir_arquivo, escolher_pdf
from estilo import COR_BORDA, COR_FUNDO
from formatos import data_da_tela, numero_da_tela, para_tela


TEXTO_CONSULTA = "Somente consulta: só gerentes podem cadastrar, alterar ou excluir."

DICA_PADRAO = (
    "Clique em uma linha para ver ou alterar. "
    "Para cadastrar, clique em Novo, preencha e salve."
)


@dataclass
class Campo:
    col: str
    rotulo: str
    tipo: str = "texto"
    opcoes: Optional[Callable] = None
    so_leitura: bool = False
    so_novo: bool = False
    digitavel: bool = False     # combo em que também se pode DIGITAR o código (ou parte do nome)


class CrudFrame(ttk.Frame):
    """
    dao     : um DAO de dao/entidades.py
    campos  : lista de Campo (o formulário)
    colunas : lista de (chave_do_listar, titulo, largura[, função_de_formatação])
    pdf_col : coluna BYTEA para os botões de PDF
    depois  : função chamada após salvar/excluir com sucesso
    dica    : frase de ajuda mostrada no topo da tela
    """

    def __init__(
        self,
        master,
        dao,
        campos,
        colunas,
        pdf_col=None,
        depois=None,
        dica=DICA_PADRAO,
        rolagem_formulario=False,
        somente_tabela=False,
        mostrar_ver_pdf=False
    ):
        super().__init__(master)

        self.dao = dao
        self.campos = campos
        self.colunas = colunas

        self.pdf_col = pdf_col
        self.depois = depois
        self.somente_tabela = bool(somente_tabela)
        self.mostrar_ver_pdf = bool(mostrar_ver_pdf)

        self.linhas = {}
        self.atual = None
        self.pdf_novo = None

        self.widgets = {}
        self.vars = {}
        self.mapas = {}

        self.pode_editar = True
        self.area_form = None       # quadro que contém o formulário (escondido na consulta)

        # ==========================================================
        # AJUDA
        # ==========================================================

        ttk.Label(
            self,
            text=dica,
            style="Dica.TLabel",
            wraplength=1100,
            justify="left"
        ).pack(
            fill="x",
            padx=10,
            pady=(8, 0)
        )

        # ==========================================================
        # BUSCA
        # ==========================================================

        self.topo = ttk.Frame(self)

        self.topo.pack(
            fill="x",
            padx=8,
            pady=6
        )

        ttk.Label(
            self.topo,
            text="Buscar:"
        ).pack(
            side="left",
            padx=(0, 6)
        )

        self.busca = tk.StringVar()

        entrada = ttk.Entry(
            self.topo,
            textvariable=self.busca
        )

        entrada.pack(
            side="left",
            fill="x",
            expand=True
        )

        entrada.bind(
            "<Return>",
            lambda _e: self.carregar()
        )

        ttk.Button(
            self.topo,
            text="Buscar",
            command=self.carregar
        ).pack(
            side="left",
            padx=4
        )

        ttk.Button(
            self.topo,
            text="Mostrar todos",
            command=self._limpar_busca
        ).pack(side="left")

        # ==========================================================
        # 1. TABELA
        # ==========================================================
        # A tabela é a única área que utiliza expand=True.
        # Assim, ela ocupa o espaço disponível sem empurrar
        # o formulário e os botões para fora da tela.

        contorno = tk.Frame(
            self,
            bg=COR_BORDA
        )

        contorno.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(0, 6)
        )

        meio = ttk.Frame(contorno)

        meio.pack(
            fill="both",
            expand=True,
            padx=1,
            pady=1
        )

        chaves = [c[0] for c in colunas]

        self.tree = ttk.Treeview(
            meio,
            columns=chaves,
            show="headings",
            height=4
        )

        for chave, titulo, largura, *_ in colunas:
            self.tree.heading(
                chave,
                text=titulo
            )

            self.tree.column(
                chave,
                width=largura,
                anchor="w"
            )

        barra = ttk.Scrollbar(
            meio,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=barra.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        barra.pack(
            side="right",
            fill="y"
        )

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.ao_selecionar
        )

        # ==========================================================
        # 2. DADOS PARA INSERIR
        # ==========================================================

        self.rolagem_formulario = bool(rolagem_formulario and not self.somente_tabela)

        if self.somente_tabela:
            # Mantém os widgets internos para preservar os métodos genéricos
            # de seleção/consulta, mas não exibe o formulário na tela.
            self.form = ttk.LabelFrame(self, text="Dados do registro")

        elif self.rolagem_formulario:
            # Área com altura reservada: só os campos rolam;
            # os botões ficam sempre visíveis logo abaixo.
            area_form = ttk.Frame(self)
            area_form.pack(fill="x", padx=8, pady=4)
            self.area_form = area_form

            canvas_form = tk.Canvas(
                area_form,
                height=210,
                highlightthickness=0,
                borderwidth=0,
                bg=COR_FUNDO
            )
            barra_form = ttk.Scrollbar(
                area_form,
                orient="vertical",
                command=canvas_form.yview
            )
            canvas_form.configure(
                yscrollcommand=barra_form.set
            )

            barra_form.pack(side="right", fill="y")
            canvas_form.pack(side="left", fill="both", expand=True)

            self.form = ttk.LabelFrame(
                canvas_form,
                text="Dados para inserir"
            )
            janela_form = canvas_form.create_window(
                (0, 0),
                window=self.form,
                anchor="nw"
            )

            def atualizar_area(_evento=None):
                canvas_form.configure(
                    scrollregion=canvas_form.bbox("all")
                )

            def ajustar_largura(evento):
                canvas_form.itemconfigure(
                    janela_form,
                    width=evento.width
                )

            self.form.bind("<Configure>", atualizar_area)
            canvas_form.bind("<Configure>", ajustar_largura)

            def rolar_mouse(evento):
                if getattr(evento, "delta", 0):
                    canvas_form.yview_scroll(
                        int(-evento.delta / 120), "units"
                    )
                elif getattr(evento, "num", None) == 4:
                    canvas_form.yview_scroll(-1, "units")
                elif getattr(evento, "num", None) == 5:
                    canvas_form.yview_scroll(1, "units")

            def ativar_rolagem(_evento):
                canvas_form.bind_all("<MouseWheel>", rolar_mouse)
                canvas_form.bind_all("<Button-4>", rolar_mouse)
                canvas_form.bind_all("<Button-5>", rolar_mouse)

            def desativar_rolagem(_evento):
                canvas_form.unbind_all("<MouseWheel>")
                canvas_form.unbind_all("<Button-4>")
                canvas_form.unbind_all("<Button-5>")

            canvas_form.bind("<Enter>", ativar_rolagem)
            canvas_form.bind("<Leave>", desativar_rolagem)
            self.canvas_formulario = canvas_form

        else:
            self.form = ttk.LabelFrame(
                self,
                text="Dados para inserir"
            )
            self.form.pack(
                fill="x",
                padx=8,
                pady=4
            )
            self.area_form = self.form

        for i, c in enumerate(campos):

            ttk.Label(
                self.form,
                text=c.rotulo
            ).grid(
                row=i,
                column=0,
                sticky="w",
                padx=6,
                pady=3
            )

            if c.tipo == "bool":

                var = tk.BooleanVar()

                w = ttk.Checkbutton(
                    self.form,
                    variable=var
                )

                self.vars[c.col] = var

            elif c.tipo == "combo":

                # digitável: dá para escrever o código (ou parte do nome) ou escolher na lista
                w = ttk.Combobox(
                    self.form,
                    width=44,
                    state="normal" if c.digitavel else "readonly"
                )

                if c.digitavel:
                    w.bind(
                        "<KeyRelease>",
                        lambda _e, campo=c: self._filtrar_opcoes(campo)
                    )

            else:

                w = ttk.Entry(
                    self.form,
                    width=47,
                    show="*" if c.tipo == "senha" else ""
                )

            w.grid(
                row=i,
                column=1,
                sticky="w",
                padx=6,
                pady=3
            )

            self.widgets[c.col] = w

        # ==========================================================
        # 3. BOTÕES
        # ==========================================================
        # Os botões ficam sempre abaixo do formulário.
        # Esta área não utiliza expand=True.

        self.botoes = ttk.Frame(self)

        self.botoes.pack(
            fill="x",
            padx=8,
            pady=(2, 6)
        )

        self.botoes_interno = ttk.Frame(
            self.botoes
        )

        self.botoes_interno.pack(
            anchor="center"
        )

        if self.somente_tabela:
            # Nesta tela não há ações de cadastro, edição ou exclusão.
            self.botoes_edicao = []
            if self.mostrar_ver_pdf:
                self.botao_ver_pdf = self._botao(
                    "Ver PDF",
                    self.ver_pdf,
                    "Apoio.TButton"
                )
        else:
            self.botoes_edicao = [
                self._botao("Novo", self.limpar),
                self._botao("Salvar", self.salvar, "Salvar.TButton"),
                self._botao("Excluir", self.excluir, "Perigo.TButton"),
            ]

            if pdf_col:
                self.botoes_edicao.append(
                    self._botao("Anexar PDF", self.anexar, "Apoio.TButton")
                )

                # Abrir PDF também fica disponível para consulta.
                self._botao("Abrir PDF", self.ver_pdf, "Apoio.TButton")

        # ==========================================================
        # AVISO DE CONSULTA
        # ==========================================================

        self.faixa = ttk.Label(
            self,
            text=TEXTO_CONSULTA,
            style="Consulta.TLabel"
        )

        # ==========================================================
        # AVISO DE RESULTADO
        # ==========================================================

        self.aviso = ttk.Label(
            self,
            text="",
            style="Sucesso.TLabel"
        )

        self.aviso.pack(
            pady=(0, 6)
        )

        # ==========================================================
        # INICIALIZAÇÃO
        # ==========================================================

        self.limpar()
        self.carregar()

    # ==============================================================
    # UTILIDADES
    # ==============================================================

    def _erro(self, ex):

        messagebox.showerror(
            "Não foi possível concluir",
            traduzir(ex)
        )

    def _avisar(self, texto):

        self.aviso.config(
            text=texto
        )

        self.after(
            6000,
            lambda: self.aviso.config(text="")
        )

    def _campo(self, col):

        return next(
            c for c in self.campos
            if c.col == col
        )

    def valor(self, col):
        """Valor atual de um campo do formulário (já convertido)."""

        return self._get(
            self._campo(col)
        )

    def definir(self, col, valor):

        self._set(
            self._campo(col),
            valor
        )

    def recarregar_opcoes(self):

        for c in self.campos:

            if c.tipo == "combo":

                pares = list(
                    c.opcoes()
                )

                self.mapas[c.col] = {
                    rotulo: v
                    for v, rotulo in pares
                }

                self.widgets[c.col]["values"] = [
                    rotulo
                    for _v, rotulo in pares
                ]

    def _filtrar_opcoes(self, c):
        """Enquanto a pessoa digita, a lista mostra só as opções que combinam."""

        digitado = self.widgets[c.col].get().strip().lower()

        todas = list(self.mapas.get(c.col, {}))

        self.widgets[c.col]["values"] = (
            [r for r in todas if digitado in r.lower()]
            if digitado
            else todas
        )

    def _valor_combo(self, c, texto):
        """Aceita o item escolhido na lista, ou (se digitável) o código ou o nome digitado."""

        if not texto:
            return None

        mapa = self.mapas.get(c.col, {})

        if texto in mapa:
            return mapa[texto]

        if c.digitavel:

            minusculo = texto.lower()

            # nome digitado (com ou sem o código na frente)
            iguais = [
                valor
                for rotulo, valor in mapa.items()
                if minusculo in (rotulo.lower(), rotulo.split(" - ", 1)[-1].lower())
            ]

            if len(iguais) == 1:
                return iguais[0]

            if len(iguais) > 1:
                raise ValueError(
                    f"Existe mais de um item chamado '{texto}'. "
                    "Digite o código ou escolha na lista."
                )

            codigo = texto.split(" - ")[0].strip()

            for valor in mapa.values():
                if valor is not None and str(valor) == codigo:
                    return valor

            raise ValueError(
                f"Não encontrei '{texto}'. Digite um código que exista "
                "ou escolha um item na lista."
            )

        return None

    def _set(self, c, valor):

        w = self.widgets[c.col]

        if c.tipo == "bool":

            self.vars[c.col].set(
                bool(valor)
            )

            return

        w.configure(
            state="normal"
        )

        if c.tipo == "combo":

            inverso = {
                v: rotulo
                for rotulo, v
                in self.mapas.get(c.col, {}).items()
            }

            w.set(
                inverso.get(valor, "")
            )

        else:

            w.delete(
                0,
                "end"
            )

            if c.tipo != "senha" and valor is not None:

                w.insert(
                    0,
                    para_tela(valor)
                    if c.tipo == "data"
                    else str(valor)
                )

    def _get(self, c):

        if c.tipo == "bool":

            return self.vars[c.col].get()

        texto = self.widgets[c.col].get().strip()

        try:

            if c.tipo == "combo":

                return self._valor_combo(c, texto)

            if c.tipo == "data":

                return data_da_tela(texto)

            if c.tipo == "int":

                return numero_da_tela(
                    texto,
                    inteiro=True
                )

            if c.tipo == "decimal":

                return numero_da_tela(texto)

        except ValueError as ex:

            raise ValueError(
                f"{c.rotulo.split(' (')[0]}: {ex}"
            )

        return texto or None

    def _botao(self, texto, comando, estilo=None):

        opcoes = (
            {"style": estilo}
            if estilo
            else {}
        )

        b = ttk.Button(
            self.botoes_interno,
            text=texto,
            command=comando,
            **opcoes
        )

        b.pack(
            side="left",
            padx=6,
            pady=4,
            ipadx=4,
            ipady=2
        )

        return b

    def definir_edicao(self, pode):
        """
        Chamado pela Home logo após criar a tela.

        Com pode=False (funcionário que não é gerente), a tela vira somente consulta:
        esconde o formulário "Dados para inserir" e os botões de cadastro
        (Novo/Salvar/Excluir/Anexar...). Só sobra a tabela com a busca e,
        nas telas que têm PDF, o botão Abrir PDF.
        """

        self.pode_editar = bool(pode)

        if self.pode_editar:
            return

        for b in self.botoes_edicao:

            b.pack_forget()

        if self.area_form is not None:

            self.area_form.pack_forget()

        if not self.pdf_col and not self.mostrar_ver_pdf:

            self.botoes.pack_forget()

        if not self.somente_tabela:
            self.faixa.pack(
                fill="x",
                padx=10,
                pady=(2, 0),
                before=self.topo
            )

        self._travar(
            novo=False
        )

    def _so_consulta(self):

        messagebox.showinfo(
            "Somente consulta",
            "Apenas gerentes podem cadastrar, alterar ou excluir."
        )

    def _travar(self, novo):

        for c in self.campos:

            if not self.pode_editar:

                if c.tipo == "bool":

                    self.widgets[c.col].state(
                        ["disabled"]
                    )

                else:

                    self.widgets[c.col].configure(
                        state="disabled"
                    )

                continue

            if c.tipo == "bool":
                continue

            bloquear = (
                c.so_leitura
                or (c.so_novo and not novo)
            )

            if bloquear:
                estado = "disabled"
            elif c.tipo == "combo":
                estado = "normal" if c.digitavel else "readonly"
            else:
                estado = "normal"

            self.widgets[c.col].configure(
                state=estado
            )

    # ==============================================================
    # AÇÕES
    # ==============================================================

    def _limpar_busca(self):

        self.busca.set("")

        self.carregar()

    def atualizar(self):
        """Recarrega a lista e as opções dos combos."""

        self.carregar()

        try:

            self.recarregar_opcoes()

        except Exception as ex:

            self._erro(ex)

    def carregar(self):

        texto = self.busca.get().strip()

        try:

            linhas = self.dao.listar(
                texto or None
            )

        except Exception as ex:

            return self._erro(ex)

        self.tree.delete(
            *self.tree.get_children()
        )

        self.linhas.clear()

        for linha in linhas:

            valores = []

            for col in self.colunas:

                formatar = (
                    col[3]
                    if len(col) > 3
                    else para_tela
                )

                valores.append(
                    formatar(linha.get(col[0]))
                )

            iid = self.tree.insert(
                "",
                "end",
                values=valores
            )

            self.linhas[iid] = linha

        if not linhas:

            if texto:
                mensagem = "Nenhum resultado para a busca."
            elif self.pode_editar:
                mensagem = "Ainda não há nada cadastrado aqui. Clique em Novo para começar."
            else:
                mensagem = "Ainda não há nada cadastrado aqui."

            self._avisar(mensagem)

    def ao_selecionar(self, _evento=None):

        sel = self.tree.selection()

        if not sel:
            return

        linha = self.linhas[sel[0]]

        try:

            # O listar traz nomes (JOINs).
            # O buscar traz os códigos e o arquivo (BYTEA).

            completo = (
                self.dao.buscar(
                    self.dao.chave_de(linha)
                ) or {}
            )

            self.recarregar_opcoes()

        except Exception as ex:

            return self._erro(ex)

        self.atual = {
            **linha,
            **completo
        }

        self.pdf_novo = None

        for c in self.campos:

            self._set(
                c,
                self.atual.get(c.col)
            )

        self._travar(
            novo=False
        )

    def limpar(self):

        self.atual = None
        self.pdf_novo = None

        try:

            self.recarregar_opcoes()

        except Exception as ex:

            self._erro(ex)

        for c in self.campos:

            self._set(
                c,
                None
            )

        self._travar(
            novo=True
        )

        if self.tree.selection():

            self.tree.selection_remove(
                self.tree.selection()
            )

    def salvar(self):

        if not self.pode_editar:

            return self._so_consulta()

        novo = self.atual is None

        dados = {}

        try:

            for c in self.campos:

                if c.so_leitura or (
                    c.so_novo and not novo
                ):
                    continue

                dados[c.col] = self._get(c)

        except ValueError as ex:

            return messagebox.showwarning(
                "Confira os dados",
                str(ex)
            )

        if self.pdf_col and self.pdf_novo is not None:

            dados[self.pdf_col] = self.pdf_novo

        if not novo and not dados:

            return messagebox.showinfo(
                "Nada para alterar",
                "Este registro não tem campos que possam ser alterados."
            )

        try:

            if novo:

                self.dao.inserir(dados)

            else:

                self.dao.atualizar(
                    self.dao.chave_de(self.atual),
                    dados
                )

            self._apos()

        except Exception as ex:

            return self._erro(ex)

        self.limpar()
        self.carregar()

        self._avisar(
            "✔ Cadastro realizado com sucesso."
            if novo
            else "✔ Alterações salvas com sucesso."
        )

    def excluir(self):

        if not self.pode_editar:

            return self._so_consulta()

        if self.atual is None:

            return messagebox.showwarning(
                "Atenção",
                "Clique primeiro em uma linha da tabela para escolher o que excluir."
            )

        if not messagebox.askyesno(
            "Confirmar exclusão",
            "Deseja realmente excluir este registro?\n"
            "Esta ação não pode ser desfeita."
        ):
            return

        try:

            self.dao.excluir(
                self.dao.chave_de(self.atual)
            )

            self._apos()

        except Exception as ex:

            return self._erro(ex)

        self.limpar()
        self.carregar()

        self._avisar(
            "✔ Registro excluído."
        )

    def _apos(self):

        if self.depois:

            self.depois()

    # ==============================================================
    # PDF
    # ==============================================================

    def anexar(self):

        if not self.pode_editar:

            return self._so_consulta()

        nome, conteudo = escolher_pdf()

        if conteudo:

            self.pdf_novo = conteudo

            messagebox.showinfo(
                "PDF escolhido",
                f"O arquivo '{nome}' foi escolhido.\n"
                "Clique em Salvar para guardá-lo no sistema."
            )

    def ver_pdf(self):

        if not self.pdf_col:
            return messagebox.showinfo(
                "PDF",
                "A consulta de PDF ainda não está configurada para funcionários. "
                "É necessário informar qual coluna do banco armazena o arquivo."
            )

        dados = (
            self.pdf_novo
            or (self.atual or {}).get(self.pdf_col)
        )

        if not dados:

            return messagebox.showinfo(
                "PDF",
                "Ainda não há PDF guardado neste registro."
            )

        abrir_arquivo(dados)