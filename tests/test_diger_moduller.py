"""Diğer modüllerin birim testleri (Statement + Branch düzeyinde).

istek_modeli, istek_dogrulayici, xss_tespit, dizin_gezinme_tespit ve
komut_tespit modülleri derin (Path) analize alınmamıştır; her karar
dalını en az bir kez çalıştıracak şekilde test edilir.
"""
import pytest

from kaynak.dizin_gezinme_tespit import dizin_gezinme_tespit
from kaynak.istek_dogrulayici import istegi_dogrula
from kaynak.istek_modeli import Istek
from kaynak.komut_tespit import komut_tespit
from kaynak.xss_tespit import xss_tespit

CT = {"Content-Type": "application/json"}


# istek_modeli 
def test_tum_metin_birlesimi():
    """TC-IM-1: URL, başlık değerleri ve gövde tek metinde birleşir."""
    istek = Istek("POST", "/a", {"User-Agent": "tarayici"}, "veri")
    assert istek.tum_metin() == "/a tarayici veri"


def test_tum_metin_bos_parcalar_atlanir():
    """TC-IM-2: Boş gövde ve başlıksız istekte fazladan boşluk olmaz."""
    assert Istek("GET", "/a").tum_metin() == "/a"


#  istek_dogrulayici 
DOGRULAMA = [
    ("TC-DO-1", None, (False, "BOS_ISTEK")),
    ("TC-DO-2", Istek("", "/a"), (False, "GECERSIZ_METOT")),
    ("TC-DO-3", Istek("FETCH", "/a"), (False, "GECERSIZ_METOT")),
    ("TC-DO-4", Istek("GET", ""), (False, "GECERSIZ_URL")),
    ("TC-DO-5", Istek("GET", "a/b"), (False, "GECERSIZ_URL")),
    ("TC-DO-6", Istek("GET", "/" + "a" * 2048), (False, "URL_COK_UZUN")),
    ("TC-DO-7", Istek("GET", "/" + "a" * 2047), (True, "GECERLI")),
    ("TC-DO-8", Istek("POST", "/a"), (False, "EKSIK_CONTENT_TYPE")),
    ("TC-DO-9", Istek("POST", "/a", CT, "{}"), (True, "GECERLI")),
    ("TC-DO-10", Istek("get", "/a"), (True, "GECERLI")),
]


@pytest.mark.parametrize("istek,beklenen", [d[1:] for d in DOGRULAMA],
                         ids=[d[0] for d in DOGRULAMA])
def test_istek_dogrulayici(istek, beklenen):
    assert istegi_dogrula(istek) == beklenen


#  xss_tespit 
XSS = [
    ("TC-XS-1", "", False),
    ("TC-XS-2", "<script>alert(1)</script>", True),
    ("TC-XS-3", "<a href='javascript:alert(1)'>", True),
    ("TC-XS-4", "<img src=x onerror=alert(1)>", True),
    ("TC-XS-5", "<iframe src=//kotu.site>", True),
    ("TC-XS-6", "merhaba dunya <b>kalin</b>", False),
    ("TC-XS-7", "<ScRiPt>", True),
]


@pytest.mark.parametrize("metin,beklenen", [x[1:] for x in XSS],
                         ids=[x[0] for x in XSS])
def test_xss_tespit(metin, beklenen):
    assert xss_tespit(metin) is beklenen


#  dizin_gezinme_tespit
DIZIN = [
    ("TC-DG-1", "", False),
    ("TC-DG-2", "/indir?dosya=../../gizli.txt", True),
    ("TC-DG-3", "/indir?dosya=..\\..\\gizli.txt", True),
    ("TC-DG-4", "/goster?f=/etc/passwd", True),
    ("TC-DG-5", "/goster?f=c:\\windows\\system32", True),
    ("TC-DG-6", "/belgeler/rapor.pdf", False),
    ("TC-DG-7", "/surum/1..2", False),
]


@pytest.mark.parametrize("metin,beklenen", [x[1:] for x in DIZIN],
                         ids=[x[0] for x in DIZIN])
def test_dizin_gezinme_tespit(metin, beklenen):
    assert dizin_gezinme_tespit(metin) is beklenen


#komut_tespit 
KOMUT = [
    ("TC-KO-1", "", False),
    ("TC-KO-2", "/ping?h=8.8.8.8;whoami", True),
    ("TC-KO-3", "/ping?h=1.1.1.1 | cat dosya", True),
    ("TC-KO-4", "/ping?h=1.1.1.1 && ls", True),
    ("TC-KO-5", "/a?x=`id`", True),
    ("TC-KO-6", "/a?x=$(id)", True),
    ("TC-KO-7", "/ara?q=kedi ve kopek", False),
    ("TC-KO-8", "/ara?q=a;b", False),
]


@pytest.mark.parametrize("metin,beklenen", [x[1:] for x in KOMUT],
                         ids=[x[0] for x in KOMUT])
def test_komut_tespit(metin, beklenen):
    assert komut_tespit(metin) is beklenen