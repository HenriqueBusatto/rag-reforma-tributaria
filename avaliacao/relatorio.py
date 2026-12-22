"""Cálculo do resumo de uma execução e geração do relatório em Markdown."""

from dataclasses import dataclass

from avaliacao import metricas
from avaliacao.citacoes import citacao_valida
from avaliacao.leitura import ErroDeDados, Pergunta, Resultado


@dataclass(frozen=True)
class Resumo:
    total: int
    k: int
    com_gabarito: int
    hit_at_k: float | None
    mrr: float | None
    citacoes: int
    citacoes_validas: int
    respondidas: int
    respondidas_sem_citacao: int
    citacoes_invalidas: tuple[tuple[str, str], ...]
    deviam_recusar: int
    recusa_correta: float | None
    recusa_indevida: float | None
    latencia_p50_ms: float | None
    latencia_p95_ms: float | None


def resumir(perguntas: list[Pergunta], resultados: list[Resultado], k: int = 5) -> Resumo:
    """Cruza perguntas e resultados pelo id.

    Os resultados precisam cobrir todas as perguntas recebidas: uma execução
    parcial produziria números que parecem comparáveis e não são.
    """
    por_id = {resultado.id: resultado for resultado in resultados}
    faltando = [pergunta.id for pergunta in perguntas if pergunta.id not in por_id]
    if faltando:
        raise ErroDeDados(f"perguntas sem resultado: {', '.join(faltando)}")
    pares = [(pergunta, por_id[pergunta.id]) for pergunta in perguntas]

    # Recuperação só faz sentido em perguntas respondíveis e com gabarito.
    recuperacao = [
        ([item.id for item in resultado.recuperados], set(pergunta.artigos_gabarito))
        for pergunta, resultado in pares
        if not pergunta.deve_recusar and pergunta.artigos_gabarito
    ]

    citacoes = [
        (pergunta.id, citacao.id, citacao_valida(citacao, resultado.recuperados))
        for pergunta, resultado in pares
        for citacao in resultado.citacoes
    ]
    respondidas = [resultado for _, resultado in pares if not resultado.recusou]
    correta, indevida = metricas.taxas_de_recusa(
        (pergunta.deve_recusar, resultado.recusou) for pergunta, resultado in pares
    )
    latencias = [resultado.latencia_ms for _, resultado in pares]

    return Resumo(
        total=len(pares),
        k=k,
        com_gabarito=len(recuperacao),
        hit_at_k=metricas.media(metricas.hit_at_k(r, g, k) for r, g in recuperacao),
        mrr=metricas.mrr(recuperacao),
        citacoes=len(citacoes),
        citacoes_validas=sum(valida for _, _, valida in citacoes),
        respondidas=len(respondidas),
        respondidas_sem_citacao=sum(not resultado.citacoes for resultado in respondidas),
        citacoes_invalidas=tuple(
            (pergunta_id, citado) for pergunta_id, citado, valida in citacoes if not valida
        ),
        deviam_recusar=sum(pergunta.deve_recusar for pergunta, _ in pares),
        recusa_correta=correta,
        recusa_indevida=indevida,
        latencia_p50_ms=metricas.percentil(latencias, 50),
        latencia_p95_ms=metricas.percentil(latencias, 95),
    )


def _percentual(valor: float | None) -> str:
    return "n/d" if valor is None else f"{valor * 100:.1f}%"


def _decimal(valor: float | None, casas: int) -> str:
    return "n/d" if valor is None else f"{valor:.{casas}f}"


def gerar_markdown(resumo: Resumo, conjunto: str | None = None) -> str:
    taxa_citacao = resumo.citacoes_validas / resumo.citacoes if resumo.citacoes else None
    respondiveis = resumo.total - resumo.deviam_recusar
    linhas = [
        "# Relatório de avaliação",
        "",
        f"- Conjunto: {conjunto or 'todos'}",
        f"- Perguntas avaliadas: {resumo.total}",
        "",
        "| Métrica | Valor | Base de cálculo |",
        "| --- | --- | --- |",
        f"| Hit@{resumo.k} | {_percentual(resumo.hit_at_k)} "
        f"| {resumo.com_gabarito} perguntas com gabarito |",
        f"| MRR | {_decimal(resumo.mrr, 3)} | {resumo.com_gabarito} perguntas com gabarito |",
        f"| Citação válida | {_percentual(taxa_citacao)} "
        f"| {resumo.citacoes_validas} de {resumo.citacoes} citações |",
        f"| Respostas sem citação | {resumo.respondidas_sem_citacao} "
        f"| {resumo.respondidas} perguntas respondidas |",
        f"| Recusa correta | {_percentual(resumo.recusa_correta)} "
        f"| {resumo.deviam_recusar} perguntas que deviam ser recusadas |",
        f"| Recusa indevida | {_percentual(resumo.recusa_indevida)} "
        f"| {respondiveis} perguntas respondíveis |",
        f"| Latência p50 (ms) | {_decimal(resumo.latencia_p50_ms, 0)} | {resumo.total} execuções |",
        f"| Latência p95 (ms) | {_decimal(resumo.latencia_p95_ms, 0)} | {resumo.total} execuções |",
    ]
    if resumo.citacoes_invalidas:
        linhas += ["", "## Citações inválidas", ""]
        linhas += [
            f"- Pergunta `{pergunta_id}`: id citado `{citado}`"
            for pergunta_id, citado in resumo.citacoes_invalidas
        ]
    return "\n".join(linhas) + "\n"
