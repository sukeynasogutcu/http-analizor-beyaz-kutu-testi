"""Risk değerlendirme modülü (v1, İLK SÜRÜM - HATALI).

Bu dosya, Path Coverage testlerinin bulduğu hatayı raporda
göstermek amacıyla bilerek korunmuştur. Sistemde kullanılan sürüm
risk_analizci.py dosyasıdır.

Hata: 'ceza' değişkeni yalnızca gövde 5000 karakteri aştığında
tanımlanıyor. Kısa gövdeli ve güvenilir kaynaklı istekte (en sık
görülen istek türlerinden biri) son if bloğu tanımsız değişkeni
okuduğu için UnboundLocalError fırlatılır.
"""


def risk_puani_hesapla(govde_uzunlugu, asiri_kodlama, guvenilir_kaynak):
    if govde_uzunlugu < 0:
        raise ValueError("Gövde uzunluğu negatif olamaz")
    puan = 10
    if govde_uzunlugu > 5000:
        ceza = (govde_uzunlugu - 5000) // 100
        puan += ceza
    if asiri_kodlama:
        puan += 40
    if guvenilir_kaynak:
        puan -= ceza // 2
    return min(puan, 100)