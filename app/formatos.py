"""Conversões entre o que aparece na tela e o que vai/volta do banco (sem Tkinter)."""
from datetime import date, datetime
from decimal import Decimal


def para_tela(valor):
    if valor is None:
        return ""
    if isinstance(valor, bool):
        return "Sim" if valor else "Não"
    if isinstance(valor, datetime):
        return valor.strftime("%d/%m/%Y %H:%M")
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    if isinstance(valor, Decimal):
        return f"{valor:.2f}".replace(".", ",")
    if isinstance(valor, (bytes, bytearray, memoryview)):
        return f"{len(bytes(valor))} bytes"
    return str(valor)


def data_da_tela(texto):
    """'DD/MM/AAAA' (ou 'AAAA-MM-DD') -> date. Vazio -> None."""
    texto = (texto or "").strip()
    if not texto:
        return None
    for formato in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            pass
    raise ValueError("Data inválida. Use o formato DD/MM/AAAA.")


def numero_da_tela(texto, inteiro=False):
    texto = (texto or "").strip().replace(",", ".")
    if not texto:
        return None
    try:
        return int(texto) if inteiro else float(texto)
    except ValueError:
        raise ValueError("Número inválido.")
