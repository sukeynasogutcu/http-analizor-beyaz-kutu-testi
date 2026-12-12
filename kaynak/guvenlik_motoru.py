"""Güvenlik motoru - ana karar fonksiyonu.

İsteği sırasıyla doğrulama, metot kontrolü, normalleştirme, dört tehdit
dedektörü ve risk analizinden geçirir; ilk tetiklenen kural kararı
belirler (erken dönüş). Sonuç (karar, gerekçe) ikilisidir:
  ALLOW  : istek kabul edilir
  REVIEW : istek şüphelidir, incelemeye yönlendirilir
  BLOCK  : istek engellenir
"""

from kaynak.dizin_gezinme_tespit import dizin_gezinme_tespit
from kaynak.istek_dogrulayici import istegi_dogrula
from kaynak.istek_normallestirici import istegi_normallestir
from kaynak.komut_tespit import komut_tespit
from kaynak.risk_analizci import risk_puani_hesapla
from kaynak.sql_tespit import sql_enjeksiyonu_tespit
from kaynak.xss_tespit import xss_tespit

IZINLI_METOTLAR = {"GET", "POST"}
REVIEW_ESIGI = 70


def istegi_analiz_et(istek, guvenilir_kaynak=False):
    gecerli, sebep = istegi_dogrula(istek)
    if not gecerli:
        return "BLOCK", sebep
    if istek.metot.upper() not in IZINLI_METOTLAR:
        return "BLOCK", "IZINSIZ_METOT"
    metin, asiri_kodlama = istegi_normallestir(istek.tum_metin())
    if sql_enjeksiyonu_tespit(metin):
        return "BLOCK", "SQL_INJECTION"
    if xss_tespit(metin):
        return "BLOCK", "XSS"
    if dizin_gezinme_tespit(metin):
        return "BLOCK", "PATH_TRAVERSAL"
    if komut_tespit(metin):
        return "BLOCK", "COMMAND_INJECTION"
    puan = risk_puani_hesapla(len(istek.govde), asiri_kodlama,
                              guvenilir_kaynak)
    if puan >= REVIEW_ESIGI:
        return "REVIEW", f"RISK_PUANI_{puan}"
    return "ALLOW", "TEHDIT_YOK"