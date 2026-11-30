"""Configuração de cada CRUD da Gestão de Equipe (campos do formulário e colunas da tabela)."""
from tkinter import messagebox

from dao import (CargoCertificacaoDAO, CargoDAO, CertificacaoDAO, FuncionarioCertificacaoDAO,
                 FuncionarioDAO, FuncionarioTreinamentoDAO, TreinamentoDAO, traduzir)
from dao import operacoes

from crud_base import Campo, CrudFrame
from formatos import para_tela

DIGITE = "digite o código ou escolha na lista"


def opcoes_de(classe_dao, vazio=False):
    """
    Função que devolve [(código, rótulo)] para uma caixa de seleção.
    O rótulo mostra o código antes do nome ("3 - Gerente"), para a pessoa saber o que digitar.
    """
    def carregar():
        pares = [(v, f"{v} - {r}") for v, r in classe_dao().opcoes()]
        return [(None, "(nenhum)")] + pares if vazio else pares
    return carregar


def fixas(*itens):
    """Opções fixas. Cada item é um texto ou um par (valor_no_banco, texto_na_tela)."""
    pares = [i if isinstance(i, tuple) else (i, i) for i in itens]
    return lambda: pares


def anexo(valor):
    return "Anexado" if valor else "Sem arquivo"


def status_pt(valor):
    return {"Concluido": "Concluído"}.get(valor, para_tela(valor))


def recalcular_situacoes():
    """Cargos exigidos e treinamentos obrigatórios não têm trigger: recalcula depois de salvar."""
    operacoes.atualizar_situacoes()


# ---------------------------------------------------------------- Funcionários
def tela_funcionario(m):
    return CrudFrame(m, FuncionarioDAO(), campos=[
        Campo("id_funcionario", "Código (gerado automaticamente)", so_leitura=True),
        Campo("nome", "Nome completo"),
        Campo("cpf", "CPF (somente números)"),
        Campo("email", "E-mail"),
        Campo("login", "Usuário de acesso"),
        Campo("senha", "Senha (deixe em branco para manter a atual)", tipo="senha"),
        Campo("id_cargo", f"Cargo ({DIGITE})", "combo", opcoes_de(CargoDAO), digitavel=True),
        Campo("id_gerente", f"Gerente ({DIGITE})", "combo",
              opcoes_de(FuncionarioDAO, vazio=True), digitavel=True),
        Campo("data_admissao", "Data de admissão (dia/mês/ano)", "data"),
        Campo("status_vinculo", "Situação no banco", "combo", fixas("Ativo", "Desligado")),
        Campo("situacao_conformidade", "Conformidade (calculada pelo sistema)", so_leitura=True),
    ], colunas=[
        ("nome", "Nome", 190), ("cpf", "CPF", 110), ("cargo", "Cargo", 140),
        ("gerente", "Gerente", 160), ("situacao_conformidade", "Conformidade", 110),
        ("status_vinculo", "Situação", 90),
    ], dica="Cadastre e atualize os funcionários. Para desligar alguém, mude a Situação para Desligado.",
        rolagem_formulario=True)


# ---------------------------------------------------------------- Cargos
def tela_cargo(m):
    return CrudFrame(m, CargoDAO(), campos=[
        Campo("id_cargo", "Código (gerado automaticamente)", so_leitura=True),
        Campo("nome", "Nome do cargo"),
        Campo("nivel", "Nível (de 1 a 5)", "int"),
        Campo("descricao", "Descrição"),
    ], colunas=[
        ("nome", "Cargo", 150), ("nivel", "Nível", 60),
        ("certificacoes_exigidas", "Certificações exigidas", 240),
        ("qtd_funcionarios", "Funcionários", 100), ("descricao", "Descrição", 280),
    ], dica="Cargos da empresa, do nível 1 (simples) ao 5 (gerência). Cargo com funcionários ou certificações exigidas não pode ser excluído.")


# ---------------------------------------------------------------- Certificações
def tela_certificacao(m):
    return CrudFrame(m, CertificacaoDAO(), campos=[
        Campo("id_certificacao", "Código (gerado automaticamente)", so_leitura=True),
        Campo("nome", "Nome da certificação"),
        Campo("entidade_emissora", "Entidade que emite"),
        Campo("validade_anos", "Validade (em anos)", "int"),
        Campo("descricao", "Descrição"),
    ], colunas=[
        ("nome", "Certificação", 150), ("entidade_emissora", "Entidade", 130),
        ("validade_anos", "Validade (anos)", 110), ("qtd_validas", "Em dia", 70),
        ("descricao", "Descrição", 300),
    ], dica="Tipos de certificação (ex.: CPA-10). 'Em dia' mostra quantos funcionários estão com ela válida.")


# ---------------------------------------------------------------- Certificações exigidas por cargo
def tela_exigidas(m):
    return CrudFrame(m, CargoCertificacaoDAO(), campos=[
        Campo("id_cargo", f"Cargo ({DIGITE})", "combo", opcoes_de(CargoDAO),
              so_novo=True, digitavel=True),
        Campo("id_certificacao", f"Certificação exigida ({DIGITE})", "combo",
              opcoes_de(CertificacaoDAO), so_novo=True, digitavel=True),
    ], colunas=[
        ("cargo", "Cargo", 190), ("certificacao", "Certificação exigida", 210),
        ("entidade_emissora", "Entidade", 150),
    ], depois=recalcular_situacoes,
        dica="Escolha o cargo e a certificação exigida e clique em Salvar. Para remover, clique na linha e em Excluir.")


# ---------------------------------------------------------------- Certificados dos funcionários
class CertFuncionarioFrame(CrudFrame):
    """CRUD com PDF e um botão que preenche a validade (data de obtenção + anos da certificação)."""

    def __init__(self, master):
        super().__init__(master, FuncionarioCertificacaoDAO(), campos=[
            Campo("id_funcionario", f"Funcionário ({DIGITE})", "combo",
                  opcoes_de(FuncionarioDAO), so_novo=True, digitavel=True),
            Campo("id_certificacao", f"Certificação ({DIGITE})", "combo",
                  opcoes_de(CertificacaoDAO), so_novo=True, digitavel=True),
            Campo("data_obtencao", "Data em que obteve (dia/mês/ano)", "data"),
            Campo("data_validade", "Válida até (dia/mês/ano)", "data"),
        ], colunas=[
            ("funcionario", "Funcionário", 180), ("certificacao", "Certificação", 140),
            ("data_obtencao", "Obtida em", 100), ("data_validade", "Válida até", 100),
            ("situacao_validade", "Situação", 120), ("tamanho_pdf", "Certificado em PDF", 140, anexo),
        ], pdf_col="pdf_certificado",
            dica="Registre as certificações de cada funcionário. Anexe o PDF e use Preencher validade para calcular o vencimento.")
        self.botoes_edicao.append(
            self._botao("Preencher validade", self.sugerir, "Alerta.TButton"))

    def sugerir(self):
        try:
            id_cert = self.valor("id_certificacao")
            obtencao = self.valor("data_obtencao")
            if id_cert is None or obtencao is None:
                return messagebox.showinfo(
                    "Preencher validade", "Primeiro escolha a certificação e a data em que foi obtida.")
            validade = self.dao.validade_sugerida(id_cert, obtencao)
        except ValueError as ex:
            return messagebox.showwarning("Confira os dados", str(ex))
        except Exception as ex:
            return messagebox.showerror("Não foi possível concluir", traduzir(ex))
        self.definir("data_validade", validade)


def tela_cert_func(m):
    return CertFuncionarioFrame(m)


# ---------------------------------------------------------------- Treinamentos
def tela_treinamento(m):
    return CrudFrame(m, TreinamentoDAO(), campos=[
        Campo("id_treinamento", "Código (gerado automaticamente)", so_leitura=True),
        Campo("nome", "Nome do treinamento"),
        Campo("descricao", "Descrição"),
        Campo("carga_horaria", "Carga horária (em horas)", "decimal"),
        Campo("categoria", "Categoria"),
        Campo("obrigacao", "Obrigatório para todos", "bool"),
    ], colunas=[
        ("nome", "Treinamento", 220), ("categoria", "Categoria", 120),
        ("carga_horaria", "Horas", 70), ("obrigacao", "Obrigatório", 100),
        ("qtd_concluintes", "Já concluíram", 110),
    ], depois=recalcular_situacoes,
        dica="Treinamentos oferecidos. Os obrigatórios precisam ser concluídos por todos os funcionários.")


# ---------------------------------------------------------------- Participação em treinamentos
def tela_participacao(m):
    return CrudFrame(m, FuncionarioTreinamentoDAO(), campos=[
        Campo("id_funcionario", f"Funcionário ({DIGITE})", "combo",
              opcoes_de(FuncionarioDAO), so_novo=True, digitavel=True),
        Campo("id_treinamento", f"Treinamento ({DIGITE})", "combo",
              opcoes_de(TreinamentoDAO), so_novo=True, digitavel=True),
        Campo("data_inscricao", "Data de inscrição (dia/mês/ano)", "data"),
        Campo("data_conclusao", "Data de conclusão (dia/mês/ano)", "data"),
        Campo("progresso", "Progresso (de 0 a 100)", "int"),
        Campo("status", "Andamento", "combo",
              fixas("Inscrito", "Em andamento", ("Concluido", "Concluído"), "Cancelado")),
    ], colunas=[
        ("funcionario", "Funcionário", 180), ("treinamento", "Treinamento", 200),
        ("status", "Andamento", 110, status_pt), ("progresso", "%", 50),
        ("data_inscricao", "Inscrição", 100), ("data_conclusao", "Conclusão", 100),
    ], dica="Acompanhe quem faz cada treinamento. Ao concluir, informe a data de conclusão.")