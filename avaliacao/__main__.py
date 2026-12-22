"""Interface de linha de comando: ``python -m avaliacao``."""

import argparse
import sys
from pathlib import Path

from avaliacao.leitura import CONJUNTOS, ErroDeDados, ler_perguntas, ler_resultados
from avaliacao.relatorio import gerar_markdown, resumir


def _inteiro_positivo(valor: str) -> int:
    try:
        numero = int(valor)
    except ValueError:
        numero = 0
    if numero < 1:
        raise argparse.ArgumentTypeError("use um inteiro maior ou igual a 1")
    return numero


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m avaliacao",
        description="Gera um relatório em Markdown a partir de perguntas e resultados em JSONL.",
    )
    parser.add_argument("--perguntas", type=Path, required=True, help="JSONL de perguntas")
    parser.add_argument("--resultados", type=Path, required=True, help="JSONL de resultados")
    parser.add_argument("--conjunto", choices=CONJUNTOS, help="avalia apenas um conjunto")
    parser.add_argument("--k", type=_inteiro_positivo, default=5, help="corte do Hit@k")
    parser.add_argument("--saida", type=Path, help="arquivo de saída (padrão: terminal)")
    args = parser.parse_args(argv)

    # Evita acentos corrompidos quando a saída é redirecionada no Windows.
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8")

    try:
        perguntas = ler_perguntas(args.perguntas)
        resultados = ler_resultados(args.resultados)
        desconhecidos = {r.id for r in resultados} - {p.id for p in perguntas}
        if desconhecidos:
            raise ErroDeDados(f"resultados sem pergunta: {', '.join(sorted(desconhecidos))}")
        if args.conjunto:
            perguntas = [p for p in perguntas if p.conjunto == args.conjunto]
            if not perguntas:
                raise ErroDeDados(f"nenhuma pergunta no conjunto '{args.conjunto}'")
        relatorio = gerar_markdown(resumir(perguntas, resultados, args.k), args.conjunto)
    except ErroDeDados as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 2

    if args.saida is None:
        print(relatorio, end="")
        return 0
    try:
        args.saida.write_text(relatorio, encoding="utf-8", newline="\n")
    except OSError as erro:
        print(f"erro: {args.saida}: não foi possível gravar ({erro.strerror})", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
