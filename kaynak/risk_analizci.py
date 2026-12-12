"""Risk değerlendirme modülü (v2, DÜZELTİLMİŞ SÜRÜM).

Doğrudan saldırı örüntüsü bulunmayan bir istek için 0-100 arası bir
risk puanı hesaplar. Puan, güvenlik motorunda REVIEW eşiğiyle
karşılaştırılır.

Kurallar (R1-R5):
  R1  Gövde uzunluğu negatifse ValueError.
  R2  Taban puan 10'dur.
  R3  Gövde 5000 karakteri aşıyorsa uzunluk cezası eklenir:
      ceza = (uzunluk - 5000) // 100
  R4  Aşırı (çok katmanlı) URL kodlaması varsa +40 eklenir.
  R5  Güvenilir kaynaktan gelen istekte uzunluk cezasının yarısı silinir.
  Puan 100 ile sınırlanır.

v1 -> v2 değişikliği: 'ceza' değişkeni karar yapısından önce 0 ile
başlatıldı. (v1'de kısa gövdeli + güvenilir kaynaklı isteklerde
UnboundLocalError oluşuyordu; hatayı yalnızca Path Coverage testleri
yakaladı. Bkz. risk_analizci_v1.py ve rapor Bölüm 4.)
"""


def risk_puani_hesapla(govde_uzunlugu, asiri_kodlama, guvenilir_kaynak):
    if govde_uzunlugu < 0:
        raise ValueError("Gövde uzunluğu negatif olamaz")
    puan = 10
    ceza = 0
    if govde_uzunlugu > 5000:
        ceza = (govde_uzunlugu - 5000) // 100
        puan += ceza
    if asiri_kodlama:
        puan += 40
    if guvenilir_kaynak:
        puan -= ceza // 2
    return min(puan, 100)