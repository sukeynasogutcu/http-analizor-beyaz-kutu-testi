"""Test dosyalarının ortak doğrulama yardımcısı."""
import inspect

import pytest


def dogrula(fonksiyon, vaka):
    """Vakadaki girdiyle fonksiyonu çağırır ve beklenen sonucu doğrular."""
    if inspect.isclass(vaka.beklenen) and issubclass(vaka.beklenen, Exception):
        with pytest.raises(vaka.beklenen):
            fonksiyon(*vaka.girdi)
    else:
        assert fonksiyon(*vaka.girdi) == vaka.beklenen


def idler(vakalar):
    return [v.id for v in vakalar]