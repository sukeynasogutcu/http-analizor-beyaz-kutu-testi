"""pytest yapılandırması.

Ek komut satırı seçenekleri:
  --surum v1|v2      Risk analizcinin hatalı ilk sürümünü (v1) ya da
                     düzeltilmiş sürümünü (v2, varsayılan) test et.
  --yol-kaydi DOSYA  Path Coverage ölçümü için yol izleyiciyi aç; her
                     fonksiyon çağrısının satır dizisini ve yolunu JSON
                     dosyasına yaz.
"""

import json
import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from kaynak import risk_analizci, risk_analizci_v1  # noqa: E402


def pytest_addoption(parser):
    parser.addoption("--surum", default="v2", choices=["v1", "v2"])
    parser.addoption("--yol-kaydi", default=None)


@pytest.fixture
def risk_fn(request):
    if request.config.getoption("--surum") == "v1":
        return risk_analizci_v1.risk_puani_hesapla
    return risk_analizci.risk_puani_hesapla


# Path Coverage yol izleyicisi 
_izleyici = None


def pytest_configure(config):
    global _izleyici
    if config.getoption("--yol-kaydi"):
        from yol_izleyici.izleyici import YolIzleyici
        from yol_izleyici.yol_tanimlari import HEDEF_FONKSIYONLAR
        _izleyici = YolIzleyici(HEDEF_FONKSIYONLAR)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    if _izleyici is None:
        yield
        return
    _izleyici.baslat(item.nodeid)
    try:
        yield
    finally:
        _izleyici.durdur()


def pytest_unconfigure(config):
    hedef = config.getoption("--yol-kaydi")
    if _izleyici is not None and hedef:
        from yol_izleyici.yol_tanimlari import SINIFLANDIRICILAR
        for kayit in _izleyici.kayitlar:
            kayit["yol"] = SINIFLANDIRICILAR[kayit["fonksiyon"]](
                kayit["satirlar"])
        Path(hedef).write_text(
            json.dumps(_izleyici.kayitlar, ensure_ascii=False, indent=1),
            encoding="utf-8")