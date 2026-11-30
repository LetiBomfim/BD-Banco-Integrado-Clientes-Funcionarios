import tkinter as tk
from tkinter import messagebox, ttk

from dao import FuncionarioDAO, traduzir

from estilo import COR_CABECALHO, COR_CABECALHO_TEXTO, aplicar_estilo, maximizar


class Login(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema Bancário de Gestão Interna - Login")
        maximizar(self)
        self.resizable(True, True)
        aplicar_estilo(self)
        self.funcionario = None

        self._criar_menu()
        self._criar_cabecalho()
        self._criar_formulario()

        self.usuario.focus()
        self.bind("<Return>", lambda _e: self.entrar())

    # ------------------------------------------------------------------ menu
    def _criar_menu(self):
        barra = tk.Menu(self)

        arquivo = tk.Menu(barra, tearoff=0)
        arquivo.add_command(label="Entrar", command=self.entrar)
        arquivo.add_command(label="Limpar campos", command=self.limpar)
        arquivo.add_separator()
        arquivo.add_command(label="Sair", command=self.destroy)
        barra.add_cascade(label="Arquivo", menu=arquivo)

        ajuda = tk.Menu(barra, tearoff=0)
        ajuda.add_command(label="Como entrar", command=lambda: messagebox.showinfo(
            "Como entrar",
            "Digite o login e a senha do seu cadastro de funcionário.\n"
            "Funcionários desligados não têm acesso ao sistema."))
        ajuda.add_command(label="Sobre", command=lambda: messagebox.showinfo(
            "Sobre",
            "Sistema de Gestão Interna\n"
            "Projeto de Banco de Dados\n"
            "Módulos: Atendimento e Gestão de Equipe"))
        barra.add_cascade(label="Ajuda", menu=ajuda)

        self.config(menu=barra)

    # ------------------------------------------------------------------ cabeçalho
    def _criar_cabecalho(self):
        cab = tk.Frame(self, bg=COR_CABECALHO, padx=30, pady=18)
        cab.pack(fill="x")
        tk.Label(cab, text="Sistema de Gestão Interna", bg=COR_CABECALHO,
                 fg=COR_CABECALHO_TEXTO, font=("Segoe UI", 18, "bold")).pack()
        tk.Label(cab, text="Atendimento  •  Gestão de Equipe", bg=COR_CABECALHO,
                 fg=COR_CABECALHO_TEXTO, font=("Segoe UI", 10)).pack(pady=(2, 0))

    # ------------------------------------------------------------------ formulário
    def _criar_formulario(self):
        f = ttk.Frame(self, padding=(30, 20, 30, 24))
        f.pack()

        ttk.Label(f, text="Acesse sua conta", style="Titulo.TLabel").grid(
            row=0, column=0, columnspan=2, pady=(0, 6))

        ttk.Label(f, text="Use o login e a senha do seu cadastro.",
                  style="Dica.TLabel").grid(row=1, column=0, columnspan=2, pady=(0, 12))

        ttk.Label(f, text="Login").grid(row=2, column=0, sticky="w")
        self.usuario = ttk.Entry(f, width=30)
        self.usuario.grid(row=2, column=1, pady=4, padx=(10, 0))

        ttk.Label(f, text="Senha").grid(row=3, column=0, sticky="w")
        self.senha = ttk.Entry(f, width=30, show="*")
        self.senha.grid(row=3, column=1, pady=4, padx=(10, 0))

        self.mostrar = tk.BooleanVar()
        ttk.Checkbutton(
            f, text="Mostrar senha", variable=self.mostrar,
            command=lambda: self.senha.config(show="" if self.mostrar.get() else "*"),
        ).grid(row=4, column=1, sticky="w", padx=(10, 0))

        ttk.Button(f, text="Entrar", command=self.entrar).grid(
            row=5, column=1, sticky="e", pady=(14, 0))

    # ------------------------------------------------------------------ ações
    def limpar(self):
        self.usuario.delete(0, "end")
        self.senha.delete(0, "end")
        self.usuario.focus()

    def entrar(self):
        try:
            func = FuncionarioDAO().autenticar(self.usuario.get().strip(), self.senha.get())
        except Exception as ex:
            return messagebox.showerror("Login", traduzir(ex))
        if not func:
            return messagebox.showerror("Login", "Login ou senha incorretos.")
        self.funcionario = func
        self.destroy()