import json

import pytest

from avaliacao.leitura import ErroDeDados, ler_perguntas, ler_resultados

PERGUNTA = {
    "id": "p1",
    "pergunta": "Pergunta fictícia?",
    "tipo": "direta",
    "artigos_gabarito": ["ex:art-1"],
    "resposta_referencia": "Resposta fictícia.",
    "deve_recusar": False,
    "dificuldade": "facil",
    "conjunto": "desenvolvimento",
    "revisada_em": None,
}
RESULTADO = {
    "id": "p1",
    "recuperados": [{"id": "ex:art-1", "texto": "Texto."}],
    "citacoes": [{"id": "ex:art-1", "trecho": ""}],
    "recusou": False,
    "latencia_ms": 100,
}


def gravar(tmp_path, *linhas, encoding="utf-8"):
    caminho = tmp_path / "dados.jsonl"
    conteudo = "\n".join(
        linha if isinstance(linha, str) else json.dumps(linha, ensure_ascii=False)
        for linha in linhas
    )
    caminho.write_text(conteudo, encoding=encoding)
    return caminho


def test_le_perguntas_ignorando_linhas_vazias_e_bom(tmp_path):
    caminho = gravar(tmp_path, PERGUNTA, "", encoding="utf-8-sig")
    assert [p.id for p in ler_perguntas(caminho)] == ["p1"]


def test_separador_de_linha_unicode_dentro_do_texto(tmp_path):
    caminho = gravar(tmp_path, PERGUNTA | {"pergunta": "antes\u2028depois"})
    assert ler_perguntas(caminho)[0].pergunta == "antes\u2028depois"


@pytest.mark.parametrize(
    ("linha", "mensagem"),
    [
        ("{quebrado", "JSON inválido"),
        ("[1, 2]", "objeto JSON"),
        ({k: v for k, v in PERGUNTA.items() if k != "tipo"}, "ausente: 'tipo'"),
        (PERGUNTA | {"id": "  "}, "não pode ser vazio"),
        (PERGUNTA | {"deve_recusar": "false"}, "true ou false"),
        (PERGUNTA | {"artigos_gabarito": "ex:art-1"}, "deve ser uma lista"),
        (PERGUNTA | {"artigos_gabarito": [1]}, "textos não vazios"),
        (PERGUNTA | {"conjunto": "validacao"}, "'conjunto'"),
        (PERGUNTA | {"revisada_em": "31/12/2026"}, "'revisada_em'"),
    ],
)
def test_erros_de_pergunta_indicam_linha_e_motivo(tmp_path, linha, mensagem):
    with pytest.raises(ErroDeDados, match="linha 1") as erro:
        ler_perguntas(gravar(tmp_path, linha))
    assert mensagem in str(erro.value)


def test_id_repetido(tmp_path):
    with pytest.raises(ErroDeDados, match="linha 2: id repetido"):
        ler_perguntas(gravar(tmp_path, PERGUNTA, PERGUNTA))


def test_arquivo_vazio_ausente_ou_fora_de_utf8(tmp_path):
    with pytest.raises(ErroDeDados, match="nenhum registro"):
        ler_perguntas(gravar(tmp_path, ""))
    with pytest.raises(ErroDeDados, match="não foi possível ler"):
        ler_perguntas(tmp_path / "nao-existe.jsonl")
    with pytest.raises(ErroDeDados, match="UTF-8"):
        ler_perguntas(gravar(tmp_path, PERGUNTA, encoding="latin-1"))


def test_le_resultado_com_trecho_vazio(tmp_path):
    (resultado,) = ler_resultados(gravar(tmp_path, RESULTADO))
    assert resultado.citacoes[0].trecho == ""
    assert resultado.latencia_ms == 100.0


@pytest.mark.parametrize("latencia", [-1, True, "100", None, float("nan"), float("inf")])
def test_latencia_invalida(tmp_path, latencia):
    with pytest.raises(ErroDeDados, match="latencia_ms"):
        ler_resultados(gravar(tmp_path, RESULTADO | {"latencia_ms": latencia}))


def test_recuperado_precisa_ser_objeto(tmp_path):
    with pytest.raises(ErroDeDados, match="apenas objetos"):
        ler_resultados(gravar(tmp_path, RESULTADO | {"recuperados": ["ex:art-1"]}))
