"""Kural Tabanlı HTTP İstek Güvenlik Analizörü - örnek çalıştırma.

Gerçek ağ trafiği kullanılmaz; örnek istekler analiz motoruna verilir
ve kararlar tablo hâlinde yazdırılır.
Çalıştırma: python main.py
"""

from kaynak.guvenlik_motoru import istegi_analiz_et
from kaynak.istek_modeli import Istek

ORNEKLER = [
    Istek("GET", "/urun?id=5"),
    Istek("GET", "/urun?id=5' OR 1=1 --"),
    Istek("GET", "/ara?q=<script>alert(1)</script>"),
    Istek("GET", "/indir?dosya=%252e%252e%252fetc%252fpasswd"),
    Istek("GET", "/ping?host=8.8.8.8;whoami"),
    Istek("POST", "/yukle?x=%2525252e", {"Content-Type": "text/plain"},
          "a" * 7000),
    Istek("DELETE", "/urun/5"),
    Istek("POST", "/giris"),
]


def main():
    print(f"{'METOT':7} {'URL':45} {'KARAR':7} GEREKÇE")
    print("-" * 85)
    for istek in ORNEKLER:
        karar, gerekce = istegi_analiz_et(istek)
        url = istek.url if len(istek.url) <= 44 else istek.url[:41] + "..."
        print(f"{istek.metot:7} {url:45} {karar:7} {gerekce}")


if __name__ == "__main__":
    main()