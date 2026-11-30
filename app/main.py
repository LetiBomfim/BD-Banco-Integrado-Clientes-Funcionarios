import db
import telas_atendimento as A
from home import Home
from login import Login


def _abas_atendimento(funcionario):
    return [
        ("Clientes", lambda m, f=funcionario: A.tela_cliente(m, funcionario=f)),
        ("Documentos", A.tela_documento),
        ("Contas", A.tela_conta),
        ("Tipos de Conta", A.tela_tipo_conta),
        ("Transações", A.tela_transacao),
        ("Empréstimos", A.tela_emprestimo),
        ("Depósito / Saque", lambda m, f=funcionario: A.tela_deposito_saque(m, funcionario=f)),
        ("Conceder Empréstimo", lambda m, f=funcionario: A.tela_conceder_emprestimo(m, funcionario=f)),
        ("Extrato", A.tela_extrato),
    ]


if __name__ == "__main__":
    try:
        while True:
            login = Login()
            login.mainloop()
            if not login.funcionario:
                break

            home = Home(
                login.funcionario,
                abas_extras=_abas_atendimento(login.funcionario),
            )
            home.mainloop()
            if not home.voltar_ao_login:
                break
    finally:
        db.fechar()