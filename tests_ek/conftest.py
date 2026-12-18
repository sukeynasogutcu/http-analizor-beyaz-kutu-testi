"""Ek testler için pytest yapılandırması.

Proje kök klasörünü import yoluna ekler; böylece `pytest tests_ek`
komutu hangi klasörden çalıştırılırsa çalıştırılsın `kaynak` paketi
bulunur.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
