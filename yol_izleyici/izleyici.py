"""Yol İzleyici - Path Coverage ölçümü için çalışma zamanı izleyicisi.

coverage.py ve pytest-cov yalnızca Statement ve Branch Coverage ölçer;
Path Coverage ölçmez. Bu modül, Python'un sys.settrace mekanizmasıyla
hedef fonksiyonların HER ÇAĞRISINDA çalışan satırların sırasını kaydeder.
Kaydedilen satır dizisi, yol_tanimlari.py içindeki sınıflandırıcılar
tarafından kontrol akış diyagramındaki (CFG) yol kimliğine (P1, P2, ...)
dönüştürülür.

Not: sys.settrace, coverage.py ile aynı anda kullanılamaz (ikisi de aynı
izleme kancasını kullanır). Bu yüzden ölçüm iki ayrı geçişte yapılır:
  1. geçiş: pytest --cov  (Statement + Branch)
  2. geçiş: pytest --yol-kaydi=...  (Path)
"""

import sys


class YolIzleyici:
    def __init__(self, hedef_fonksiyonlar):
        # code nesnesi -> fonksiyonun görünen adı
        self._hedefler = {f.__code__: f"{f.__module__}.{f.__name__}"
                          for f in hedef_fonksiyonlar}
        self.kayitlar = []          # her çağrı için bir sözlük
        self._aktif_test = None
        self._onceki_iz = None

    #  sys.settrace geri çağrıları 
    def _global_iz(self, frame, olay, arg):
        if olay == "call" and frame.f_code in self._hedefler:
            satirlar = []
            kayit = {
                "test": self._aktif_test,
                "fonksiyon": self._hedefler[frame.f_code],
                "satirlar": satirlar,
                "sonuc": None,
            }
            self.kayitlar.append(kayit)

            def yerel_iz(fr, ol, ar):
                if ol == "line":
                    satirlar.append(fr.f_lineno)
                elif ol == "exception":
                    kayit["sonuc"] = f"HATA:{ar[0].__name__}"
                elif ol == "return" and kayit["sonuc"] is None:
                    kayit["sonuc"] = repr(ar)
                return yerel_iz

            return yerel_iz
        return None

    # dış arayüz 
    def baslat(self, test_adi):
        self._aktif_test = test_adi
        self._onceki_iz = sys.gettrace()
        sys.settrace(self._global_iz)

    def durdur(self):
        sys.settrace(self._onceki_iz)
        self._aktif_test = None