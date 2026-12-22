"""Métricas de recuperação, recusa e latência.

Toda função devolve ``None`` quando não há denominador. O relatório mostra esses
casos como "n/d", para que ausência de dado não pareça resultado.
"""

import math
from collections.abc import Collection, Iterable, Sequence


def _posicao_primeiro_acerto(recuperados: Sequence[str], gabarito: Collection[str]) -> int | None:
    """Posição (a partir de 1) do primeiro id do gabarito.

    Ids repetidos na lista recuperada contam uma vez só, na primeira posição.
    """
    for posicao, identificador in enumerate(dict.fromkeys(recuperados), start=1):
        if identificador in gabarito:
            return posicao
    return None


def hit_at_k(recuperados: Sequence[str], gabarito: Collection[str], k: int) -> float | None:
    """1.0 se algum id do gabarito está entre os ``k`` primeiros, senão 0.0."""
    if k < 1:
        raise ValueError("k deve ser um inteiro maior ou igual a 1")
    if not gabarito:
        return None
    posicao = _posicao_primeiro_acerto(recuperados, gabarito)
    return 1.0 if posicao is not None and posicao <= k else 0.0


def reciprocal_rank(recuperados: Sequence[str], gabarito: Collection[str]) -> float | None:
    """Inverso da posição do primeiro acerto; 0.0 se não houver acerto."""
    if not gabarito:
        return None
    posicao = _posicao_primeiro_acerto(recuperados, gabarito)
    return 0.0 if posicao is None else 1.0 / posicao


def media(valores: Iterable[float | None]) -> float | None:
    """Média que ignora ``None``."""
    validos = [valor for valor in valores if valor is not None]
    return sum(validos) / len(validos) if validos else None


def mrr(pares: Iterable[tuple[Sequence[str], Collection[str]]]) -> float | None:
    """Média do reciprocal rank sobre pares (recuperados, gabarito)."""
    return media(reciprocal_rank(recuperados, gabarito) for recuperados, gabarito in pares)


def taxas_de_recusa(casos: Iterable[tuple[bool, bool]]) -> tuple[float | None, float | None]:
    """Recebe pares (deve_recusar, recusou) e devolve (correta, indevida).

    Correta: fração das perguntas que deviam ser recusadas e foram.
    Indevida: fração das perguntas respondíveis que foram recusadas.
    """
    deviam: list[float] = []
    nao_deviam: list[float] = []
    for deve_recusar, recusou in casos:
        (deviam if deve_recusar else nao_deviam).append(float(recusou))
    return media(deviam), media(nao_deviam)


def percentil(valores: Sequence[float], p: float) -> float | None:
    """Percentil com interpolação linear entre os vizinhos."""
    if not 0 <= p <= 100:
        raise ValueError("p deve estar entre 0 e 100")
    if not valores:
        return None
    ordenados = sorted(valores)
    posicao = (len(ordenados) - 1) * p / 100
    abaixo = math.floor(posicao)
    acima = math.ceil(posicao)
    return ordenados[abaixo] + (ordenados[acima] - ordenados[abaixo]) * (posicao - abaixo)
