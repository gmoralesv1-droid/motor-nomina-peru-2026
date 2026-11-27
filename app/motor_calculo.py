from decimal import Decimal, ROUND_HALF_UP
from app.config import (
    DEDUCCION_7_UIT, TRAMOS_5TA, TASA_ONP, TASA_ESSALUD,
    TASA_AFP_OBLIGATORIO, TASA_AFP_SEGURO, COMISIONES_AFP,
    obtener_rmv, obtener_tope_rma
)

def red(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def calcular_impuesto_anual_5ta(rba: Decimal) -> Decimal:
    rni = max(Decimal("0.00"), rba - DEDUCCION_7_UIT)
    if rni == Decimal("0.00"):
        return Decimal("0.00")
    impuesto = Decimal("0.00")
    lim_ant = Decimal("0.00")
    for lim_sup, tasa in TRAMOS_5TA:
        if rni > lim_ant:
            impuesto += (min(rni, lim_sup) - lim_ant) * tasa
            lim_ant = lim_sup
        else:
            break
    return red(impuesto)

def procesar_boleta_trabajador(trabajador, mes: int, horas_extras: float = 0.0, bono_extra: float = 0.0, faltas: int = 0, tardanzas_min: int = 0) -> dict:
    rmv = obtener_rmv(mes)
    basico = Decimal(str(trabajador.sueldo_basico))
    asig_fam = red(rmv * Decimal("0.10")) if trabajador.asignacion_familiar else Decimal("0.00")
    
    # Descuento proporcional por faltas
    valor_dia = basico / Decimal("30")
    basico_efectivo = red(basico - (valor_dia * Decimal(str(faltas))))
    
    # Horas extras (recargo 25% primeras 2h)
    valor_hora = (basico + asig_fam) / Decimal("240")
    monto_he = red(valor_hora * Decimal("1.25") * Decimal(str(horas_extras)))
    bono = red(Decimal(str(bono_extra)))

    base_social = basico_efectivo + asig_fam + monto_he
    total_ingresos = base_social + bono

    # 1. Pensiones (ONP o AFP con tope RMA en prima de seguro)
    if trabajador.regimen == "ONP":
        desc_pension = red(base_social * TASA_ONP)
    else:
        aporte_ob = red(base_social * TASA_AFP_OBLIGATORIO)
        base_seguro = min(base_social, obtener_tope_rma(mes))
        prima_seg = red(base_seguro * TASA_AFP_SEGURO)
        tasa_com = COMISIONES_AFP.get(trabajador.afp, COMISIONES_AFP["INTEGRA"])[trabajador.comision or "flujo"]
        comision = red(base_social * tasa_com)
        desc_pension = aporte_ob + prima_seg + comision

    # 2. Quinta Categoría (Proyección anual + retención adicional por bono)
    meses_faltantes = Decimal(13 - mes)
    gratificaciones_est = (basico + asig_fam) * Decimal("2")
    acumulado_previo = (basico + asig_fam) * Decimal(mes - 1)
    rba_base = (base_social * meses_faltantes) + gratificaciones_est + acumulado_previo
    iap_base = calcular_impuesto_anual_5ta(rba_base)
    
    divisores = {1:12, 2:12, 3:12, 4:9, 5:8, 6:8, 7:8, 8:5, 9:4, 10:4, 11:4, 12:1}
    ret_ord = red(iap_base / Decimal(divisores[mes]))
    
    ret_adic = Decimal("0.00")
    if bono > Decimal("0.00"):
        iap_ext = calcular_impuesto_anual_5ta(rba_base + bono)
        ret_adic = max(Decimal("0.00"), red(iap_ext - iap_base))

    retencion_5ta = ret_ord + ret_adic
    total_descuentos = desc_pension + retencion_5ta
    neto_pagar = total_ingresos - total_descuentos

    # 3. EsSalud (9% mínimo sobre RMV)
    base_essalud = max(base_social, rmv)
    aporte_essalud = red(base_essalud * TASA_ESSALUD)

    # 4. Provisiones Mensuales (CTS, Gratificación + 9%, Vacaciones)
    rem_comp = basico + asig_fam
    prov_grati = red((rem_comp / Decimal("6")) * Decimal("1.09"))
    prov_cts = red((rem_comp + (rem_comp / Decimal("6"))) / Decimal("12"))
    prov_vac = red(rem_comp / Decimal("12"))

    return {
        "dias_trabajados": 30 - faltas,
        "horas_ordinarias": (30 - faltas) * 8,
        "horas_extras": float(horas_extras),
        "tardanzas_min": tardanzas_min,
        "faltas_dias": faltas,
        "sueldo_percibido": float(basico_efectivo),
        "asig_fam_monto": float(asig_fam),
        "monto_horas_extras": float(monto_he),
        "bono_extraordinario": float(bono),
        "total_ingresos": float(total_ingresos),
        "descuento_pension": float(desc_pension),
        "retencion_5ta": float(retencion_5ta),
        "total_descuentos": float(total_descuentos),
        "neto_pagar": float(neto_pagar),
        "aporte_essalud": float(aporte_essalud),
        "prov_cts": float(prov_cts),
        "prov_grati": float(prov_grati),
        "prov_vacaciones": float(prov_vac)
    }

def calcular_liquidacion_cese(trabajador, mes_cese: int) -> dict:
    rmv = obtener_rmv(mes_cese)
    rem_comp = Decimal(str(trabajador.sueldo_basico)) + (red(rmv * Decimal("0.10")) if trabajador.asignacion_familiar else Decimal("0.00"))
    # Simulación de 4 meses truncos para el periodo de liquidación
    meses_truncos = Decimal("4")
    cts_trunca = red((rem_comp + (rem_comp / Decimal("6"))) * (meses_truncos / Decimal("12")))
    grati_trunca = red(rem_comp * (meses_truncos / Decimal("6")))
    bono_9 = red(grati_trunca * Decimal("0.09"))
    vac_truncas = red(rem_comp * (meses_truncos / Decimal("12")))
    return {
        "remuneracion_computable": float(rem_comp),
        "cts_trunca": float(cts_trunca),
        "grati_trunca": float(grati_trunca),
        "bono_ley_30334": float(bono_9),
        "vacaciones_truncas": float(vac_truncas),
        "total_liquidacion": float(cts_trunca + grati_trunca + bono_9 + vac_truncas)
    }