"""İstek veri modeli.

Analizöre gelen HTTP isteğini temsil eder. Gerçek ağ trafiği
kullanılmaz; istekler test verisi olarak bu sınıfla oluşturulur.
"""

from dataclasses import dataclass, field


@dataclass
class Istek:
    metot: str
    url: str
    basliklar: dict = field(default_factory=dict)
    govde: str = ""

    def tum_metin(self):
        """Güvenlik kurallarının tarayacağı birleşik metin:
        URL + başlık değerleri + gövde."""
        parcalar = [self.url, *self.basliklar.values(), self.govde]
        return " ".join(p for p in parcalar if p)