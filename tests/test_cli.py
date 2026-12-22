import json
from pathlib import Path

import pytest

from avaliacao.__main__ import main
from avaliacao.leitura import ler_perguntas, ler_resultados
from avaliacao.relatorio import gerar_markdown, resumir

EXEMPLOS = Path(__file__).resolve().parent.parent / "exemplos"
ARGUMENTOS = [
    "--perguntas",
    str(EXEMPLOS / "perguntas.jsonl"),
    "--resultados",
    str(EXEMPLOS / "resultados.jsonl"),
]


def test_resumo_dos_exemplos():
    resumo = resumir(
        ler_perguntas(EXEMPLOS / "perguntas.jsonl"),
        ler_resultados(EXEMPLOS / "resultados.jsonl"),
    )
    assert (resumo.total, resumo.com_gabarito, resumo.deviam_recusar) == (6, 4, 2)
    assert resumo.hit_at_k == 0.75
    assert resumo.mrr == pytest.approx((1 + 0.5 + 1 + 0) / 4)
    assert (resumo.citacoes_validas, resumo.citacoes) == (2, 3)
    assert resumo.recusa_correta == 1.0
    assert resumo.recusa_indevida == 0.25
    assert resumo.citacoes_invalidas == (("ex-004", "lei-exemplo:art-4"),)


def test_relatorio_sem_denominador_mostra_nd():
    relatorio = gerar_markdown(resumir([], []))
    for metrica in ("Hit@5", "MRR", "Citação válida", "Recusa correta", "Latência p95 (ms)"):
        assert f"| {metrica} | n/d |" in relatorio
    assert "%" not in relatorio


def test_cli_imprime_relatorio(capsys):
    assert main(ARGUMENTOS) == 0
    assert "| Hit@5 | 75.0% |" in capsys.readouterr().out


def test_cli_filtra_conjunto_e_grava_arquivo(tmp_path):
    saida = tmp_path / "relatorio.md"
    argumentos = [*ARGUMENTOS, "--conjunto", "teste", "--k", "1", "--saida", str(saida)]
    assert main(argumentos) == 0
    texto = saida.read_text(encoding="utf-8")
    assert "Perguntas avaliadas: 3" in texto
    assert "| Hit@1 | 50.0% |" in texto


def test_cli_recusa_execucao_parcial(tmp_path, capsys):
    parcial = tmp_path / "parcial.jsonl"
    linhas = (EXEMPLOS / "resultados.jsonl").read_text(encoding="utf-8").splitlines()
    parcial.write_text(linhas[0], encoding="utf-8")
    assert main([*ARGUMENTOS[:3], str(parcial)]) == 2
    assert "sem resultado" in capsys.readouterr().err


def test_cli_recusa_resultado_sem_pergunta(tmp_path, capsys):
    extra = tmp_path / "extra.jsonl"
    original = (EXEMPLOS / "resultados.jsonl").read_text(encoding="utf-8")
    intruso = json.loads(original.splitlines()[0]) | {"id": "ex-999"}
    extra.write_text(original + json.dumps(intruso), encoding="utf-8")
    assert main([*ARGUMENTOS[:3], str(extra)]) == 2
    assert "ex-999" in capsys.readouterr().err


def test_cli_rejeita_k_zero():
    with pytest.raises(SystemExit) as saida:
        main([*ARGUMENTOS, "--k", "0"])
    assert saida.value.code == 2
