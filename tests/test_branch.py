"""Branch Coverage test takımı.

Bu dosya tek başına çalıştırıldığında ölçülen kapsam, yalnızca Branch
kriteri için tasarlanmış testlerin sağladığı kapsamdır. Test girdileri
tests/vakalar.py içindeki BRANCH tablolarından gelir.
"""
import pytest

from kaynak.guvenlik_motoru import istegi_analiz_et
from kaynak.istek_normallestirici import istegi_normallestir
from kaynak.sql_tespit import sql_enjeksiyonu_tespit
from tests._yardimci import dogrula, idler
from tests.vakalar import MO_BRANCH, NO_BRANCH, RA_BRANCH, SQ_BRANCH


@pytest.mark.parametrize("vaka", MO_BRANCH, ids=idler(MO_BRANCH))
def test_guvenlik_motoru(vaka):
    dogrula(istegi_analiz_et, vaka)


@pytest.mark.parametrize("vaka", RA_BRANCH, ids=idler(RA_BRANCH))
def test_risk_analizci(vaka, risk_fn):
    dogrula(risk_fn, vaka)


@pytest.mark.parametrize("vaka", NO_BRANCH, ids=idler(NO_BRANCH))
def test_normallestirici(vaka):
    dogrula(istegi_normallestir, vaka)


@pytest.mark.parametrize("vaka", SQ_BRANCH, ids=idler(SQ_BRANCH))
def test_sql_tespit(vaka):
    dogrula(sql_enjeksiyonu_tespit, vaka)
