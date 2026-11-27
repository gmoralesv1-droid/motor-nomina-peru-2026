import io
import zipfile
import pandas as pd
from fpdf import FPDF
from app.motor_calculo import calcular_liquidacion_cese

# --- 1. ENTREGABLES PDF PARA EL TRABAJADOR ---
def crear_pdf_base(titulo: str) -> FPDF:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "EMPRESA EJEMPLO PERU S.A.C. - RUC: 20601234567", ln=True, align="C")
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, titulo, ln=True, align="C")
    pdf.ln(5)
    return pdf

def pdf_boleta_pago(trabajador, boleta) -> bytes:
    pdf = crear_pdf_base(f"BOLETA DE PAGO - PERIODO {boleta.mes:02d}/{boleta.anio}")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"Trabajador: {trabajador.nombres} | DNI: {trabajador.dni}", ln=True)
    pdf.cell(0, 6, f"Cargo: {trabajador.cargo} | Area: {trabajador.area} | Regimen: {trabajador.regimen} {trabajador.afp}", ln=True)
    pdf.cell(0, 6, f"Dias Trabajados: {boleta.dias_trabajados} | Horas Ord: {boleta.horas_ordinarias} | Horas Ext: {boleta.horas_extras}", ln=True)
    pdf.ln(5)
    
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "INGRESOS:", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"  Sueldo Basico Percibido: S/ {boleta.sueldo_percibido:.2f}", ln=True)
    pdf.cell(0, 6, f"  Asignacion Familiar: S/ {boleta.asig_fam_monto:.2f}", ln=True)
    pdf.cell(0, 6, f"  Horas Extras: S/ {boleta.monto_horas_extras:.2f}", ln=True)
    pdf.cell(0, 6, f"  Bono Extraordinario: S/ {boleta.bono_extraordinario:.2f}", ln=True)
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "DESCUENTOS AL TRABAJADOR:", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"  Aporte Pensionario ({trabajador.regimen}): - S/ {boleta.descuento_pension:.2f}", ln=True)
    pdf.cell(0, 6, f"  Impuesto Renta 5ta Categoria: - S/ {boleta.retencion_5ta:.2f}", ln=True)
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, f"NETO A PAGAR: S/ {boleta.neto_pagar:.2f}", ln=True)
    pdf.set_font("Helvetica", "I", 9)
    pdf.cell(0, 6, f"Aporte Patronal EsSalud (9%): S/ {boleta.aporte_essalud:.2f}", ln=True)
    pdf.ln(15)
    pdf.cell(0, 6, "___________________________                    ___________________________", ln=True, align="C")
    pdf.cell(0, 6, "    Firma Digital Empleador                           Recibi Conforme Trabajador", ln=True, align="C")
    return bytes(pdf.output())

def pdf_certificado_5ta(trabajador, boletas_anio: list) -> bytes:
    pdf = crear_pdf_base("CERTIFICADO DE RENTAS Y RETENCIONES DE QUINTA CATEGORIA - 2026")
    pdf.set_font("Helvetica", "", 10)
    total_ing = sum(b.total_ingresos for b in boletas_anio)
    total_ret = sum(b.retencion_5ta for b in boletas_anio)
    rni = max(0.0, total_ing - 38500.0)
    pdf.multi_cell(0, 6, f"Certificamos que {trabajador.nombres}, identificado con DNI {trabajador.dni}, ha percibido durante el ejercicio gravable 2026 los siguientes importes:")
    pdf.ln(5)
    pdf.cell(0, 7, f"1. Remuneracion Bruta Total Percibida: S/ {total_ing:.2f}", ln=True)
    pdf.cell(0, 7, f"2. Deduccion Fija de Ley (7 UIT - S/ 5,500 c/u): S/ 38,500.00", ln=True)
    pdf.cell(0, 7, f"3. Renta Neta Imponible: S/ {rni:.2f}", ln=True)
    pdf.cell(0, 7, f"4. Impuesto a la Renta de 5ta Categoria Retenido: S/ {total_ret:.2f}", ln=True)
    return bytes(pdf.output())

def pdf_liquidacion(trabajador, mes: int) -> bytes:
    liq = calcular_liquidacion_cese(trabajador, mes)
    pdf = crear_pdf_base("HOJA DE LIQUIDACION DE BENEFICIOS SOCIALES")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"Trabajador: {trabajador.nombres} | DNI: {trabajador.dni}", ln=True)
    pdf.cell(0, 6, f"Fecha Ingreso: {trabajador.fecha_ingreso} | Fecha Cese: {trabajador.fecha_cese or '2026-10-31'}", ln=True)
    pdf.cell(0, 6, f"Remuneracion Computable Base: S/ {liq['remuneracion_computable']:.2f}", ln=True)
    pdf.ln(5)
    pdf.cell(0, 7, f"  - Compensacion por Tiempo de Servicios (CTS Trunca): S/ {liq['cts_trunca']:.2f}", ln=True)
    pdf.cell(0, 7, f"  - Gratificacion Trunca: S/ {liq['grati_trunca']:.2f}", ln=True)
    pdf.cell(0, 7, f"  - Bonificacion Extraordinaria 9% (Ley 30334): S/ {liq['bono_ley_30334']:.2f}", ln=True)
    pdf.cell(0, 7, f"  - Vacaciones Truncas: S/ {liq['vacaciones_truncas']:.2f}", ln=True)
    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, f"TOTAL NETO LIQUIDACION A PAGAR: S/ {liq['total_liquidacion']:.2f}", ln=True)
    return bytes(pdf.output())

def pdf_certificado_trabajo(trabajador) -> bytes:
    pdf = crear_pdf_base("CERTIFICADO DE TRABAJO")
    pdf.set_font("Helvetica", "", 11)
    pdf.ln(5)
    pdf.multi_cell(0, 7, f"El Gerente de Recursos Humanos de EMPRESA EJEMPLO PERU S.A.C. certifica que el(la) Sr(a). {trabajador.nombres}, identificado(a) con DNI Nro. {trabajador.dni}, ha laborado en nuestra institucion desempenando el cargo de {trabajador.cargo} en el area de {trabajador.area}, desde el {trabajador.fecha_ingreso} hasta el {trabajador.fecha_cese or 'la actualidad'}.\n\nDurante su permanencia demostro responsabilidad, puntualidad y eficiencia en las labores encomendadas.\n\nSe expide el presente certificado a solicitud del interesado.")
    return bytes(pdf.output())

# --- 2. ENTREGABLES LEGALES (PLAME ZIP, AFPNET, ASISTENCIA SUNAFIL) ---
def generar_zip_plame(ruc: str, anio: int, mes: int, boletas: list) -> bytes:
    prefijo = f"0601{anio}{mes:02d}{ruc}"
    rem, jor, snl = [], [], []
    for b in boletas:
        dni = b.trabajador.dni
        rem.append(f"01|{dni}|0121|{b.sueldo_percibido:.2f}|{b.sueldo_percibido:.2f}|")
        if b.asig_fam_monto > 0:
            rem.append(f"01|{dni}|0201|{b.asig_fam_monto:.2f}|{b.asig_fam_monto:.2f}|")
        if b.retencion_5ta > 0:
            rem.append(f"01|{dni}|0605|{b.retencion_5ta:.2f}|{b.retencion_5ta:.2f}|")
        jor.append(f"01|{dni}|{b.horas_ordinarias}|0|{int(b.horas_extras)}|0|")
        if b.faltas_dias > 0:
            snl.append(f"01|{dni}|07|{b.faltas_dias}|")

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"{prefijo}.rem", "\n".join(rem))
        zf.writestr(f"{prefijo}.jor", "\n".join(jor))
        zf.writestr(f"{prefijo}.snl", "\n".join(snl) or "01|00000000|00|0|")
    return buf.getvalue()

def generar_excel_afpnet(boletas: list) -> bytes:
    filas = []
    for b in boletas:
        if b.trabajador.regimen == "AFP":
            filas.append({
                "Tipo Doc": "0", "Num Doc": b.trabajador.dni, "Nombre Completo": b.trabajador.nombres,
                "Relacion Laboral": "S", "AFP": b.trabajador.afp,
                "Remuneracion Asegurable": b.sueldo_percibido + b.asig_fam_monto + b.monto_horas_extras,
                "Aporte Total Retenido": b.descuento_pension
            })
    buf = io.BytesIO()
    pd.DataFrame(filas).to_excel(buf, index=False, sheet_name="AFPnet")
    return buf.getvalue()

def generar_excel_asistencia(boletas: list) -> bytes:
    filas = [{
        "DNI": b.trabajador.dni, "Trabajador": b.trabajador.nombres, "Area": b.trabajador.area,
        "Dias Laborados": b.dias_trabajados, "Horas Ordinarias": b.horas_ordinarias,
        "Horas Extras": b.horas_extras, "Tardanzas (Min)": b.tardanzas_min, "Faltas (Dias)": b.faltas_dias
    } for b in boletas]
    buf = io.BytesIO()
    pd.DataFrame(filas).to_excel(buf, index=False, sheet_name="Asistencia_SUNAFIL")
    return buf.getvalue()

# --- 3. ENTREGABLES FINANCIEROS (TXT BANCO Y ASIENTO CONTABLE) ---
def generar_txt_banco(boletas: list) -> str:
    total = sum(b.neto_pagar for b in boletas)
    lineas = [f"1|{len(boletas):06d}|20261127|191-000111222-0-99|{total:.2f}"]
    for b in boletas:
        lineas.append(f"2|{b.trabajador.banco}|{b.trabajador.cuenta_bancaria}|{b.trabajador.dni}|{b.trabajador.nombres}|{b.neto_pagar:.2f}")
    return "\n".join(lineas)

def generar_asiento_contable(boletas: list) -> bytes:
    tot_ing = sum(b.total_ingresos for b in boletas)
    tot_essalud = sum(b.aporte_essalud for b in boletas)
    tot_onp = sum(b.descuento_pension for b in boletas if b.trabajador.regimen == "ONP")
    tot_afp = sum(b.descuento_pension for b in boletas if b.trabajador.regimen == "AFP")
    tot_5ta = sum(b.retencion_5ta for b in boletas)
    tot_neto = sum(b.neto_pagar for b in boletas)

    asiento = [
        {"Cuenta PCGE": "6211", "Descripcion": "Sueldos y Salarios", "Debe": tot_ing, "Haber": 0.0},
        {"Cuenta PCGE": "6271", "Descripcion": "Regimen Prestaciones Salud (EsSalud)", "Debe": tot_essalud, "Haber": 0.0},
        {"Cuenta PCGE": "4031", "Descripcion": "EsSalud por Pagar", "Debe": 0.0, "Haber": tot_essalud},
        {"Cuenta PCGE": "4032", "Descripcion": "ONP por Pagar", "Debe": 0.0, "Haber": tot_onp},
        {"Cuenta PCGE": "40173", "Descripcion": "Renta 5ta Categoria por Pagar", "Debe": 0.0, "Haber": tot_5ta},
        {"Cuenta PCGE": "417", "Descripcion": "AFP por Pagar", "Debe": 0.0, "Haber": tot_afp},
        {"Cuenta PCGE": "4111", "Descripcion": "Remuneraciones por Pagar", "Debe": 0.0, "Haber": tot_neto},
    ]
    buf = io.BytesIO()
    pd.DataFrame(asiento).to_excel(buf, index=False, sheet_name="Asiento_PCGE")
    return buf.getvalue()

# --- 4. ENTREGABLES GERENCIALES (SABANA, PROVISIONES Y KPIS) ---
def generar_reporte_gerencial(boletas: list) -> bytes:
    df_sabana = pd.DataFrame([{
        "DNI": b.trabajador.dni, "Trabajador": b.trabajador.nombres, "Area": b.trabajador.area,
        "Centro Costo": b.trabajador.centro_costo, "Total Ingresos": b.total_ingresos,
        "Pensiones": b.descuento_pension, "Renta 5ta": b.retencion_5ta,
        "Neto Pagar": b.neto_pagar, "EsSalud": b.aporte_essalud
    } for b in boletas])

    df_prov = pd.DataFrame([{
        "DNI": b.trabajador.dni, "Trabajador": b.trabajador.nombres,
        "Provision CTS": b.prov_cts, "Provision Gratificacion + 9%": b.prov_grati,
        "Provision Vacaciones": b.prov_vacaciones,
        "Total Provision Mensual": round(b.prov_cts + b.prov_grati + b.prov_vacaciones, 2)
    } for b in boletas])

    total_trab = len(boletas)
    cesados = sum(1 for b in boletas if b.trabajador.fecha_cese)
    tot_faltas = sum(b.faltas_dias for b in boletas)
    tot_he = sum(b.horas_extras for b in boletas)
    tot_ho = sum(b.horas_ordinarias for b in boletas)

    df_kpi = pd.DataFrame([
        {"Indicador KPI": "Indice de Rotacion de Personal (%)", "Valor": round((cesados / max(1, total_trab)) * 100, 2)},
        {"Indicador KPI": "Tasa de Ausentismo Laboral (%)", "Valor": round((tot_faltas / max(1, total_trab * 30)) * 100, 2)},
        {"Indicador KPI": "Incidencia de Horas Extras (%)", "Valor": round((tot_he / max(1, tot_ho)) * 100, 2)},
        {"Indicador KPI": "Costo Laboral Total Empresa (S/)", "Valor": round(sum(b.total_ingresos + b.aporte_essalud + b.prov_cts + b.prov_grati + b.prov_vacaciones for b in boletas), 2)},
    ])

    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_sabana.to_excel(writer, index=False, sheet_name="Planilla_Consolidada")
        df_prov.to_excel(writer, index=False, sheet_name="Provisiones_Mensuales")
        df_kpi.to_excel(writer, index=False, sheet_name="Indicadores_KPI")
    return buf.getvalue()