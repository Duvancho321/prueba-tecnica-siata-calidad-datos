"""Verifica que los CSV en data/raw/ coincidan con las sumas SHA-256 del enunciado."""
import hashlib
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
ESPERADO = {
    "Estacion_meteorologica_367_2025-12-01_2026-04-30.csv": "be842695ed19",
    "Estacion_nivel_803_2025-12-01_2026-04-30.csv": "2599ff306a22",
    "Estacion_piranometro_6004_2025-12-01_2026-04-30.csv": "f5ca2bdc6485",
    "Estacion_pluviometrica_35_2025-12-01_2026-04-30.csv": "423eddaa1be6",
}

ok = True
for nombre, prefijo in ESPERADO.items():
    ruta = RAW / nombre
    if not ruta.exists():
        print(f"FALTA     {nombre}")
        ok = False
        continue
    sha = hashlib.sha256(ruta.read_bytes()).hexdigest()
    estado = "OK" if sha.startswith(prefijo) else "DISTINTO"
    ok &= estado == "OK"
    print(f"{estado:9} {nombre}  {sha[:12]}")

raise SystemExit(0 if ok else 1)
