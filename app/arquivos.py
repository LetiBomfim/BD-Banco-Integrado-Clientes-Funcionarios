"""Escolher um PDF do computador e abrir um arquivo guardado no banco."""
import os
import subprocess
import sys
import tempfile
from tkinter import filedialog


def escolher_pdf():
    """Devolve (nome_do_arquivo, bytes) ou (None, None) se o usuário cancelar."""
    caminho = filedialog.askopenfilename(title="Escolha o PDF", filetypes=[("PDF", "*.pdf")])
    if not caminho:
        return None, None
    with open(caminho, "rb") as f:
        return os.path.basename(caminho)[:100], f.read()


def abrir_arquivo(conteudo, sufixo=".pdf"):
    """Grava num arquivo temporário e abre no programa padrão do sistema."""
    with tempfile.NamedTemporaryFile(delete=False, suffix=sufixo) as f:
        f.write(bytes(conteudo))
        caminho = f.name
    if sys.platform.startswith("win"):
        os.startfile(caminho)
    elif sys.platform == "darwin":
        subprocess.run(["open", caminho])
    else:
        subprocess.run(["xdg-open", caminho])
