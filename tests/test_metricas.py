import pytest

from avaliacao.metricas import hit_at_k, mrr, percentil, reciprocal_rank, taxas_de_recusa


def test_hit_respeita_o_corte_k():
    assert hit_at_k(["a", "b", "c"], {"c"}, 3) == 1.0
    assert hit_at_k(["a", "b", "c"], {"c"}, 2) == 0.0


def test_hit_sem_gabarito_nao_tem_valor():
    assert hit_at_k(["a"], set(), 5) is None


def test_hit_sem_recuperados_e_erro_de_busca():
    assert hit_at_k([], {"a"}, 5) == 0.0


def test_hit_rejeita_k_invalido():
    with pytest.raises(ValueError):
        hit_at_k(["a"], {"a"}, 0)


def test_ids_repetidos_contam_uma_vez():
    assert reciprocal_rank(["a", "a", "b"], {"b"}) == 0.5
    assert hit_at_k(["a", "a", "b"], {"b"}, 2) == 1.0


def test_mrr_ignora_pares_sem_gabarito():
    assert mrr([(["a"], {"a"}), (["x", "b"], {"b"}), (["c"], set())]) == 0.75


def test_mrr_sem_denominador():
    assert mrr([]) is None
    assert mrr([(["a"], set())]) is None


def test_taxas_de_recusa():
    casos = [(True, True), (True, False), (False, True), (False, False), (False, False)]
    correta, indevida = taxas_de_recusa(casos)
    assert correta == 0.5
    assert indevida == pytest.approx(1 / 3)


def test_taxas_de_recusa_sem_denominador():
    assert taxas_de_recusa([]) == (None, None)
    assert taxas_de_recusa([(False, False)]) == (None, 0.0)
    assert taxas_de_recusa([(True, True)]) == (1.0, None)


def test_percentil_interpola_e_nao_depende_da_ordem():
    assert percentil([40, 10, 30, 20], 50) == 25
    assert percentil([10, 20, 30, 40], 95) == pytest.approx(38.5)


def test_percentil_casos_extremos():
    assert percentil([], 50) is None
    assert percentil([7], 95) == 7
    with pytest.raises(ValueError):
        percentil([1], 101)
