import pytest

from avaliacao.citacoes import citacao_valida, normalizar
from avaliacao.leitura import Citacao, Recuperado

TEXTO = "Art. 1º O “registro”\u00a0vale por dois\n anos, salvo disposição em contrário."
RECUPERADOS = (Recuperado("ex:art-1", TEXTO), Recuperado("ex:art-2", "Outro texto."))


@pytest.mark.parametrize(
    "trecho",
    [
        "vale por dois anos",
        'O "registro" vale',
        "  vale   por\u00a0dois ",
        "disposic\u0327a\u0303o em contra\u0301rio",  # forma decomposta (NFD)
    ],
)
def test_trecho_presente(trecho):
    assert citacao_valida(Citacao("ex:art-1", trecho), RECUPERADOS)


@pytest.mark.parametrize("trecho", ["", "   ", "\u00a0\n\t"])
def test_trecho_vazio_e_invalido(trecho):
    assert not citacao_valida(Citacao("ex:art-1", trecho), RECUPERADOS)


def test_id_nao_recuperado_e_invalido():
    assert not citacao_valida(Citacao("ex:art-9", "vale por dois anos"), RECUPERADOS)


def test_trecho_de_outro_id_e_invalido():
    assert not citacao_valida(Citacao("ex:art-2", "vale por dois anos"), RECUPERADOS)


def test_parafrase_e_invalida():
    assert not citacao_valida(Citacao("ex:art-1", "vale por 2 anos"), RECUPERADOS)


def test_mesmo_id_em_mais_de_um_fragmento():
    recuperados = (Recuperado("ex:art-1", "primeira parte"), Recuperado("ex:art-1", "segunda"))
    assert citacao_valida(Citacao("ex:art-1", "segunda"), recuperados)


def test_normalizar_preserva_maiusculas_e_acentos():
    assert normalizar(" É  ‘Assim’ ") == "É 'Assim'"
