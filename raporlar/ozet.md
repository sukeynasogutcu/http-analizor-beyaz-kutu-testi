# Ölçüm Özeti

| Takım | Fonksiyon | Test | Statement | Branch | Path |
|---|---|---|---|---|---|
| statement | MO | 8 | 100.0% (18/18) | 100.0% (14/14) | 100.0% (8/8) |
| statement | RA | 2 | 100.0% (12/12) | 62.5% (5/8) | 22.2% (2/9) |
| statement | NO | 3 | 100.0% (14/14) | 100.0% (8/8) | 50.0% (3/6) |
| statement | SQ | 2 | 100.0% (7/7) | 100.0% (6/6) | 11.8% (2/17) |
| branch | MO | 8 | 100.0% (18/18) | 100.0% (14/14) | 100.0% (8/8) |
| branch | RA | 3 | 100.0% (12/12) | 100.0% (8/8) | 33.3% (3/9) |
| branch | NO | 3 | 100.0% (14/14) | 100.0% (8/8) | 50.0% (3/6) |
| branch | SQ | 2 | 100.0% (7/7) | 100.0% (6/6) | 11.8% (2/17) |
| path | MO | 8 | 100.0% (18/18) | 100.0% (14/14) | 100.0% (8/8) |
| path | RA | 9 | 100.0% (12/12) | 100.0% (8/8) | 100.0% (9/9) |
| path | NO | 6 | 100.0% (14/14) | 100.0% (8/8) | 100.0% (6/6) |
| path | SQ | 17 | 100.0% (7/7) | 100.0% (6/6) | 100.0% (17/17) |

## v1 (hatalı) risk_puani_hesapla

| Takım | pytest | Statement | Branch | Path | Hatayı bulan |
|---|---|---|---|---|---|
| statement | 2 passed, 13 deselected in 0.23s | 100.0% | 62.5% | 22.2% | - |
| branch | 3 passed, 13 deselected in 0.25s | 100.0% | 100.0% | 33.3% | - |
| path | 2 failed, 7 passed, 31 deselected in 0.27s | 100.0% | 100.0% | 100.0% | TC-RA-P3, TC-RA-P5 |

Motor etkisi: {'istek': 'GET /urun?id=5 (güvenilir kaynak)', 'sonuc': "UnboundLocalError: cannot access local variable 'ceza' where it is not associated with a value"}

Yol uzayı taraması: {'girdi_sayisi': 20057, 'yol_dagilimi': {'P1': 1, 'P2': 17442, 'P3': 2559, 'P4': 25, 'P5': 6, 'P6': 24}, 'ulasilamaz_gozlenen': []}

İzlenebilirlik: 71 kayıt, 0 uyumsuz.
Tüm testler: 122 passed in 1.10s