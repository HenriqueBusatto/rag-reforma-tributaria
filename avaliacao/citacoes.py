"""Validação de citação sobre a resposta bruta do modelo.

Uma citação é válida quando o id citado está entre os recuperados e o trecho
citado aparece no texto recuperado com aquele id.
"""

import unicodedata
from collections.abc import Iterable

from avaliacao.leitura import Citacao, Recuperado

# NFKC não unifica aspas tipográficas; a troca é feita à parte.
_ASPAS = str.maketrans(
    {
        "\u2018": "'",
        "\u2019": "'",
        "\u201a": "'",
        "\u201b": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u201e": '"',
        "\u201f": '"',
        "\u00ab": '"',
        "\u00bb": '"',
    }
)


def normalizar(texto: str) -> str:
    """Aplica NFKC, unifica aspas e colapsa espaços (inclusive NBSP).

    Maiúsculas, acentos e pontuação são preservados.
    """
    texto = unicodedata.normalize("NFKC", texto).translate(_ASPAS)
    return " ".join(texto.split())


def citacao_valida(citacao: Citacao, recuperados: Iterable[Recuperado]) -> bool:
    trecho = normalizar(citacao.trecho)
    if not trecho:
        return False
    return any(item.id == citacao.id and trecho in normalizar(item.texto) for item in recuperados)
