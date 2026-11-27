from decimal import Decimal

UIT_2026 = Decimal("5500.00")
DEDUCCION_7_UIT = UIT_2026 * Decimal("7")  # S/ 38,500.00

def obtener_rmv(mes: int) -> Decimal:
    return Decimal("1130.00") if mes <= 9 else Decimal("1230.00")

def obtener_tope_rma(mes: int) -> Decimal:
    return Decimal("12672.65") if mes <= 9 else Decimal("12732.70")

TASA_ONP = Decimal("0.13")
TASA_ESSALUD = Decimal("0.09")
TASA_AFP_OBLIGATORIO = Decimal("0.10")
TASA_AFP_SEGURO = Decimal("0.0137")

COMISIONES_AFP = {
    "INTEGRA": {"flujo": Decimal("0.0155"), "mixta": Decimal("0.00")},
    "PROFUTURO": {"flujo": Decimal("0.0169"), "mixta": Decimal("0.00")},
    "PRIMA": {"flujo": Decimal("0.0160"), "mixta": Decimal("0.00")},
    "HABITAT": {"flujo": Decimal("0.0147"), "mixta": Decimal("0.00")},
}

TRAMOS_5TA = [
    (Decimal("27500.00"), Decimal("0.08")),
    (Decimal("110000.00"), Decimal("0.14")),
    (Decimal("192500.00"), Decimal("0.17")),
    (Decimal("247500.00"), Decimal("0.20")),
    (Decimal("999999999"), Decimal("0.30")),
]