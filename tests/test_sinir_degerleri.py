"""Sınır değer ve ek testler.

Beyaz kutu analizinde her karşılaştırma operatörünün (>=, >, <) tam
sınır değerinde doğru dala gittiği ve regex kurallarındaki
alternatiflerin (drop|delete|truncate, --|/*) ayrı ayrı çalıştığı
kontrol edilir.
"""
import pytest

from kaynak.guvenlik_motoru import istegi_analiz_et
from kaynak.istek_normallestirici import istegi_normallestir
from kaynak.sql_tespit import sql_enjeksiyonu_tespit
from tests._yardimci import dogrula, idler
from tests.vakalar import SINIR_MO, SINIR_NO, SINIR_RA, SINIR_SQ


@pytest.mark.parametrize("vaka", SINIR_MO, ids=idler(SINIR_MO))
def test_motor_sinir(vaka):
    dogrula(istegi_analiz_et, vaka)


@pytest.mark.parametrize("vaka", SINIR_RA, ids=idler(SINIR_RA))
def test_risk_sinir(vaka, risk_fn):
    dogrula(risk_fn, vaka)


@pytest.mark.parametrize("vaka", SINIR_NO, ids=idler(SINIR_NO))
def test_normallestirici_sinir(vaka):
    dogrula(istegi_normallestir, vaka)


@pytest.mark.parametrize("vaka", SINIR_SQ, ids=idler(SINIR_SQ))
def test_sql_sinir(vaka):
    dogrula(sql_enjeksiyonu_tespit, vaka)