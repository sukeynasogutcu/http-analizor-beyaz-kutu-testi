"""Path Coverage test takımı.

Bu dosya tek başına çalıştırıldığında ölçülen kapsam, yalnızca Path
kriteri için tasarlanmış testlerin sağladığı kapsamdır. Test girdileri
tests/vakalar.py içindeki PATH tablolarından gelir.
"""
import pytest

from kaynak.guvenlik_motoru import istegi_analiz_et
from kaynak.istek_normallestirici import istegi_normallestir
from kaynak.sql_tespit import sql_enjeksiyonu_tespit
from tests._yardimci import dogrula, idler
from tests.vakalar import MO_PATH, NO_PATH, RA_PATH, SQ_PATH


@pytest.mark.parametrize("vaka", MO_PATH, ids=idler(MO_PATH))
def test_guvenlik_motoru(vaka):
    dogrula(istegi_analiz_et, vaka)


@pytest.mark.parametrize("vaka", RA_PATH, ids=idler(RA_PATH))
def test_risk_analizci(vaka, risk_fn):
    dogrula(risk_fn, vaka)


@pytest.mark.parametrize("vaka", NO_PATH, ids=idler(NO_PATH))
def test_normallestirici(vaka):
    dogrula(istegi_normallestir, vaka)


@pytest.mark.parametrize("vaka", SQ_PATH, ids=idler(SQ_PATH))
def test_sql_tespit(vaka):
    dogrula(sql_enjeksiyonu_tespit, vaka)
