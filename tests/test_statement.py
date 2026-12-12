"""Statement Coverage test takımı.

Bu dosya tek başına çalıştırıldığında ölçülen kapsam, yalnızca Statement
kriteri için tasarlanmış testlerin sağladığı kapsamdır. Test girdileri
tests/vakalar.py içindeki STATEMENT tablolarından gelir.
"""
import pytest

from kaynak.guvenlik_motoru import istegi_analiz_et
from kaynak.istek_normallestirici import istegi_normallestir
from kaynak.sql_tespit import sql_enjeksiyonu_tespit
from tests._yardimci import dogrula, idler
from tests.vakalar import MO_STATEMENT, NO_STATEMENT, RA_STATEMENT, SQ_STATEMENT


@pytest.mark.parametrize("vaka", MO_STATEMENT, ids=idler(MO_STATEMENT))
def test_guvenlik_motoru(vaka):
    dogrula(istegi_analiz_et, vaka)


@pytest.mark.parametrize("vaka", RA_STATEMENT, ids=idler(RA_STATEMENT))
def test_risk_analizci(vaka, risk_fn):
    dogrula(risk_fn, vaka)


@pytest.mark.parametrize("vaka", NO_STATEMENT, ids=idler(NO_STATEMENT))
def test_normallestirici(vaka):
    dogrula(istegi_normallestir, vaka)


@pytest.mark.parametrize("vaka", SQ_STATEMENT, ids=idler(SQ_STATEMENT))
def test_sql_tespit(vaka):
    dogrula(sql_enjeksiyonu_tespit, vaka)