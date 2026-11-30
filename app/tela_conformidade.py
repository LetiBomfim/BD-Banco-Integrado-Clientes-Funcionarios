"""Painel de conformidade: usa operacoes.conformidade_equipe() (view_conformidade_equipe)."""
import tkinter as tk
from datetime import date, datetime
from tkinter import messagebox, ttk

from dao import operacoes, traduzir

from estilo import COR_IRREGULAR, COR_PENDENTE, COR_REGULAR, COR_VENCIDA
from formatos import para_tela

COLUNAS = [
    ("funcionario", "Funcionário", 180), ("cargo", "Cargo", 130), ("gerente", "Gerente", 160),
    ("situacao_conformidade", "Situação", 100), ("certificacao_exigida", "Certificação exigida", 170),
    ("data_validade", "Válida até", 100), ("status_vinculo", "Vínculo", 90),
]

LEGENDA = ("Cada linha mostra uma certificação que o cargo do funcionário exige.   "
           "Verde: tudo em dia.   Amarelo: alguma certificação vence em até 30 dias ou falta concluir "
           "um treinamento obrigatório.   Vermelho: falta uma certificação ou ela está vencida.")

BOTOES = ("Recarregar lista: busca os dados de novo no banco.   "
          "Atualizar situações: pede ao sistema para recalcular a situação de todos os funcionários.")


class PainelConformidade(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.dados = []

        ttk.Label(self, text=LEGENDA, style="Dica.TLabel", wraplength=1100,
                  justify="left").pack(fill="x", padx=10, pady=(8, 0))

        ttk.Label(self, text=BOTOES, style="Dica.TLabel", wraplength=1100,
                  justify="left").pack(fill="x", padx=10, pady=(2, 0))

        self.pode_editar = True
        self.resumo = ttk.Label(self, style="Resumo.TLabel")
        self.resumo.pack(pady=(10, 4))

        topo = ttk.Frame(self)
        topo.pack(fill="x", padx=8, pady=4)
        ttk.Label(topo, text="Mostrar situação:").pack(side="left")
        self.filtro = ttk.Combobox(topo, state="readonly", width=12,
                                   values=["Todas", "Regular", "Pendente", "Irregular"])
        self.filtro.set("Todas")
        self.filtro.pack(side="left", padx=6)
        self.filtro.bind("<<ComboboxSelected>>", lambda _e: self.mostrar())
        self.botao_recalcular = ttk.Button(topo, text="Atualizar situações", command=self.recalcular)
        self.botao_recalcular.pack(side="right")
        ttk.Button(topo, text="Recarregar lista",
                   command=lambda: self.carregar(avisar=True)).pack(side="right", padx=6)

        self.aviso = ttk.Label(self, text="", style="Sucesso.TLabel")
        self.aviso.pack(pady=(0, 2))

        meio = ttk.Frame(self)
        meio.pack(fill="both", expand=True, padx=8, pady=(4, 10))
        self.tree = ttk.Treeview(meio, columns=[c[0] for c in COLUNAS], show="headings")
        for chave, titulo, largura in COLUNAS:
            self.tree.heading(chave, text=titulo)
            self.tree.column(chave, width=largura)
        barra = ttk.Scrollbar(meio, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=barra.set)
        self.tree.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        self.tree.tag_configure("Regular", background=COR_REGULAR)
        self.tree.tag_configure("Pendente", background=COR_PENDENTE)
        self.tree.tag_configure("Irregular", background=COR_IRREGULAR)
        self.tree.tag_configure("Vencida", foreground=COR_VENCIDA)
        self.carregar()

    def atualizar(self):
        self.carregar()

    def definir_edicao(self, pode):
        """Só gerentes mandam recalcular as situações; os demais apenas consultam."""
        self.pode_editar = bool(pode)
        if not self.pode_editar:
            self.botao_recalcular.pack_forget()

    def _avisar(self, texto):
        self.aviso.config(text=texto)
        self.after(6000, lambda: self.aviso.config(text=""))

    def carregar(self, avisar=False):
        try:
            self.dados = operacoes.conformidade_equipe()
            resumo = operacoes.resumo_situacoes()
        except Exception as ex:
            return messagebox.showerror("Não foi possível concluir", traduzir(ex))
        self.resumo.config(text="Funcionários ativos:   " + "   |   ".join(
            f"{situacao}: {qtd}" for situacao, qtd in resumo.items()))
        self.mostrar()
        if avisar:
            self._avisar(f"✔ Lista atualizada às {datetime.now():%H:%M:%S}.")

    def mostrar(self):
        self.tree.delete(*self.tree.get_children())
        escolhida = self.filtro.get()
        for linha in self.dados:
            if escolhida != "Todas" and linha["situacao_conformidade"] != escolhida:
                continue
            tags = [linha["situacao_conformidade"]]
            validade = linha.get("data_validade")
            if linha.get("certificacao_exigida") and (validade is None or validade < date.today()):
                tags.append("Vencida")
            valores = [para_tela(linha.get(c[0])) or "—" for c in COLUNAS]
            self.tree.insert("", "end", values=valores, tags=tags)

    def recalcular(self):
        try:
            operacoes.atualizar_situacoes()
        except Exception as ex:
            return messagebox.showerror("Não foi possível concluir", traduzir(ex))
        self.carregar()
        self._avisar(f"✔ Situações recalculadas às {datetime.now():%H:%M:%S}.")
        messagebox.showinfo("Situações atualizadas", "A situação de todos os funcionários foi recalculada.")