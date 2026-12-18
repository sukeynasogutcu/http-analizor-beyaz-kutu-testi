"""Güvenlik motoru için ek testler (rapor tesliminden sonra eklendi).

Rapordaki 122 testin hiçbiri aşağıdaki iki durumu yakalamıyordu:

  E1  Motor, guvenilir_kaynak bilgisini risk analizcisine iletmezse
      (ör. her zaman False gönderirse) hiçbir test kalmıyordu. Mevcut
      güvenilir kaynak testi (TC-MO-D3) kısa gövdeli olduğu için ceza 0'dır
      ve indirim sonucu değiştirmez. E1'de gövde uzun ve aşırı kodlama var:
      güvenilmeyen kaynakta puan 70 (REVIEW, TC-MO-S7), güvenilir kaynakta
      cezanın yarısı silinir, puan 60 olur (ALLOW).

  E2  Motor küçük harfli HTTP metotlarıyla hiç test edilmiyordu. Doğrulayıcı
      için "get" testi vardı (TC-DO-10), ancak motorun kendi metot kontrolü
      (metot.upper()) sınanmıyordu. E2-E3 küçük harfli GET ve POST ile çalışır.

Bu dosya rapordaki test sayılarını (Statement 15, Branch 16, Path 40,
sınır değer 17, diğer modüller 34; toplam 122) değiştirmemek için ayrı bir
klasörde tutulur. Çalıştırma: pytest tests_ek
"""

import pytest

from kaynak.guvenlik_motoru import istegi_analiz_et
from kaynak.istek_modeli import Istek

CT = {"Content-Type": "text/plain"}

EK_VAKALAR = [
    ("TC-MO-E1",
     (Istek("POST", "/yukle?x=%2525252e", CT, "a" * 7000), True),
     ("ALLOW", "TEHDIT_YOK")),
    ("TC-MO-E2",
     (Istek("get", "/urun?id=5"),),
     ("ALLOW", "TEHDIT_YOK")),
    ("TC-MO-E3",
     (Istek("post", "/giris", CT, "kullanici=ali"),),
     ("ALLOW", "TEHDIT_YOK")),
]


@pytest.mark.parametrize("girdi,beklenen", [v[1:] for v in EK_VAKALAR],
                         ids=[v[0] for v in EK_VAKALAR])
def test_motor_ek(girdi, beklenen):
    assert istegi_analiz_et(*girdi) == beklenen
