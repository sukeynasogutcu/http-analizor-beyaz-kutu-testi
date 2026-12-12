"""Path Coverage raporu (komut satırı).

Yol izleyicinin ürettiği JSON kaydından, seçilen test takımı için her
fonksiyonun hangi yollarının kapsandığını tablo olarak yazdırır.
Bir fonksiyonun yolları yalnızca o fonksiyonun kendi testleriyle sayılır.

Kullanım:
    python -m pytest tests/test_path.py --yol-kaydi=yol.json
    python araclar/yol_raporu.py yol.json
"""

import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from yol_izleyici.yol_tanimlari import FONKSIYONLAR  # noqa: E402


def main(dosya):
    kayitlar = json.loads(Path(dosya).read_text(encoding="utf-8"))
    print(f"PATH COVERAGE RAPORU  ({Path(dosya).name})")
    print("-" * 66)
    for kod, (tam_ad, _, yollar, ulasilamaz) in FONKSIYONLAR.items():
        # Yalnızca fonksiyonun KENDİ testlerinden gelen çağrılar sayılır
        # (ör. motor testinin dolaylı olarak çağırdığı SQL tespiti, SQL
        # fonksiyonunun Path Coverage'ına eklenmez).
        gorulen = {k["yol"] for k in kayitlar if k["fonksiyon"] == tam_ad
                   and f"-{kod.split('_')[0]}-" in k["test"]}
        if not gorulen:
            continue
        kapsanan = [y for y in yollar if y in gorulen]
        yuzde = 100 * len(kapsanan) / len(yollar)
        print(f"{tam_ad.split('.')[-1]:24} {len(kapsanan):2}/{len(yollar):<2} "
              f"yol  {yuzde:5.1f}%   ulaşılamaz: {len(ulasilamaz)}")
        satir = "   "
        for y in yollar:
            parca = f"{y}{'✓' if y in gorulen else '·'} "
            if len(satir) + len(parca) > 66:
                print(satir)
                satir = "   "
            satir += parca
        print(satir)
    print("-" * 66)
    print("✓ = en az bir testle çalıştırıldı    · = hiç çalıştırılmadı")

if __name__ == "__main__":
    main(sys.argv[1])