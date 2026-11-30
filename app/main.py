"""Ponto de entrada. Rode de dentro da pasta app/:   python main.py"""
import db
from home import Home
from login import Login

if __name__ == "__main__":
    try:
        while True:
            login = Login()
            login.mainloop()
            if not login.funcionario:
                break                      # fechou a janela de login
            home = Home(login.funcionario)
            home.mainloop()
            if not home.voltar_ao_login:
                break                      # "Sair": encerra o programa
    finally:
        db.fechar()
