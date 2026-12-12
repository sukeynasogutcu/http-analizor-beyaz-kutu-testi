"""İstek normalleştirme modülü.

Saldırganlar örüntü tabanlı filtreleri atlatmak için girdiyi birden
fazla kez URL kodlayabilir ("../" -> "%2e%2e%2f" -> "%252e%252e%252f").
Bu modül kodlamayı en fazla MAKS_TUR kez çözer; bu sınırdan sonra hâlâ
çözülebilen bir metin "aşırı kodlama" olarak işaretlenir (risk
puanında kullanılır). Son olarak metin küçük harfe çevrilir ve
boşluklar sadeleştirilir.
"""

from urllib.parse import unquote

MAKS_TUR = 3


def istegi_normallestir(metin):
    """(normal_metin, asiri_kodlama) ikilisi döndürür."""
    if not metin:
        return "", False
    sonuc = metin
    tur = 0
    while tur < MAKS_TUR:
        cozulmus = unquote(sonuc)
        if cozulmus == sonuc:
            break
        sonuc = cozulmus
        tur += 1
    asiri_kodlama = False
    if tur == MAKS_TUR and unquote(sonuc) != sonuc:
        asiri_kodlama = True
    return " ".join(sonuc.lower().split()), asiri_kodlama