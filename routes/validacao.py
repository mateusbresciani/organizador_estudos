from flask import request


def ler_dados():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return None
    return dados


def texto_valido(valor, limite):
    return isinstance(valor, str) and 0 < len(valor.strip()) <= limite
