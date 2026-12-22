"""Leitura e validação dos arquivos JSONL de perguntas e de resultados."""

import json
import math
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

CONJUNTOS = ("desenvolvimento", "teste")


class ErroDeDados(Exception):
    """Arquivo de entrada ausente, malformado ou incoerente."""


@dataclass(frozen=True)
class Pergunta:
    id: str
    pergunta: str
    tipo: str
    artigos_gabarito: tuple[str, ...]
    resposta_referencia: str
    deve_recusar: bool
    dificuldade: str
    conjunto: str
    revisada_em: str | None


@dataclass(frozen=True)
class Recuperado:
    id: str
    texto: str


@dataclass(frozen=True)
class Citacao:
    id: str
    trecho: str


@dataclass(frozen=True)
class Resultado:
    id: str
    recuperados: tuple[Recuperado, ...]
    citacoes: tuple[Citacao, ...]
    recusou: bool
    latencia_ms: float


def _campo(objeto: dict[str, Any], nome: str) -> Any:
    if nome not in objeto:
        raise ErroDeDados(f"campo obrigatório ausente: '{nome}'")
    return objeto[nome]


def _texto(objeto: dict[str, Any], nome: str, *, vazio: bool = False) -> str:
    valor = _campo(objeto, nome)
    if not isinstance(valor, str):
        raise ErroDeDados(f"campo '{nome}' deve ser texto")
    if not vazio and not valor.strip():
        raise ErroDeDados(f"campo '{nome}' não pode ser vazio")
    return valor


def _booleano(objeto: dict[str, Any], nome: str) -> bool:
    valor = _campo(objeto, nome)
    if not isinstance(valor, bool):
        raise ErroDeDados(f"campo '{nome}' deve ser true ou false")
    return valor


def _lista(objeto: dict[str, Any], nome: str) -> list[Any]:
    valor = _campo(objeto, nome)
    if not isinstance(valor, list):
        raise ErroDeDados(f"campo '{nome}' deve ser uma lista")
    return valor


def _objetos(objeto: dict[str, Any], nome: str) -> list[dict[str, Any]]:
    itens = _lista(objeto, nome)
    if not all(isinstance(item, dict) for item in itens):
        raise ErroDeDados(f"campo '{nome}' deve conter apenas objetos")
    return itens


def _pergunta(objeto: dict[str, Any]) -> Pergunta:
    gabarito = _lista(objeto, "artigos_gabarito")
    if not all(isinstance(item, str) and item.strip() for item in gabarito):
        raise ErroDeDados("campo 'artigos_gabarito' deve conter apenas textos não vazios")
    conjunto = _texto(objeto, "conjunto")
    if conjunto not in CONJUNTOS:
        raise ErroDeDados(f"campo 'conjunto' deve ser um de: {', '.join(CONJUNTOS)}")
    revisada_em = _campo(objeto, "revisada_em")
    if revisada_em is not None:
        try:
            date.fromisoformat(revisada_em)
        except (TypeError, ValueError):
            raise ErroDeDados("campo 'revisada_em' deve ser uma data AAAA-MM-DD ou null") from None
    return Pergunta(
        id=_texto(objeto, "id"),
        pergunta=_texto(objeto, "pergunta"),
        tipo=_texto(objeto, "tipo"),
        artigos_gabarito=tuple(gabarito),
        # Perguntas que devem ser recusadas podem não ter resposta de referência.
        resposta_referencia=_texto(objeto, "resposta_referencia", vazio=True),
        deve_recusar=_booleano(objeto, "deve_recusar"),
        dificuldade=_texto(objeto, "dificuldade"),
        conjunto=conjunto,
        revisada_em=revisada_em,
    )


def _resultado(objeto: dict[str, Any]) -> Resultado:
    latencia = _campo(objeto, "latencia_ms")
    if (
        isinstance(latencia, bool)
        or not isinstance(latencia, int | float)
        or not math.isfinite(latencia)
        or latencia < 0
    ):
        raise ErroDeDados("campo 'latencia_ms' deve ser um número maior ou igual a zero")
    return Resultado(
        id=_texto(objeto, "id"),
        recuperados=tuple(
            Recuperado(_texto(item, "id"), _texto(item, "texto", vazio=True))
            for item in _objetos(objeto, "recuperados")
        ),
        # Trecho vazio é aceito na leitura e contado como citação inválida.
        citacoes=tuple(
            Citacao(_texto(item, "id"), _texto(item, "trecho", vazio=True))
            for item in _objetos(objeto, "citacoes")
        ),
        recusou=_booleano(objeto, "recusou"),
        latencia_ms=float(latencia),
    )


def _ler_jsonl[T: (Pergunta, Resultado)](
    caminho: Path, converter: Callable[[dict[str, Any]], T]
) -> list[T]:
    try:
        conteudo = caminho.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ErroDeDados(f"{caminho}: o arquivo não está em UTF-8") from None
    except OSError as erro:
        raise ErroDeDados(f"{caminho}: não foi possível ler ({erro.strerror})") from None

    itens: list[T] = []
    ids: set[str] = set()
    # split("\n") e não splitlines(): U+2028 é válido dentro de um texto JSON.
    for numero, linha in enumerate(conteudo.split("\n"), start=1):
        if not linha.strip():
            continue
        try:
            objeto = json.loads(linha)
            if not isinstance(objeto, dict):
                raise ErroDeDados("cada linha deve ser um objeto JSON")
            item = converter(objeto)
            if item.id in ids:
                raise ErroDeDados(f"id repetido: '{item.id}'")
        except json.JSONDecodeError as erro:
            raise ErroDeDados(f"{caminho}, linha {numero}: JSON inválido ({erro.msg})") from None
        except ErroDeDados as erro:
            raise ErroDeDados(f"{caminho}, linha {numero}: {erro}") from None
        ids.add(item.id)
        itens.append(item)

    if not itens:
        raise ErroDeDados(f"{caminho}: nenhum registro encontrado")
    return itens


def ler_perguntas(caminho: Path) -> list[Pergunta]:
    return _ler_jsonl(caminho, _pergunta)


def ler_resultados(caminho: Path) -> list[Resultado]:
    return _ler_jsonl(caminho, _resultado)
