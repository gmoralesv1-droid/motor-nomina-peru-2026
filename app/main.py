from fastapi import FastAPI, Request, Depends, Form
from fastapi.responses import HTMLResponse, Response, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import SessionLocal, Trabajador, BoletaMensual, inicializar_datos_prueba
from app.motor_calculo import procesar_boleta_trabajador
from app.exportadores import (
    pdf_boleta_pago, pdf_certificado_5ta, pdf_liquidacion, pdf_certificado_trabajo,
    generar_zip_plame, generar_excel_afpnet, generar_excel_asistencia,
    generar_txt_banco, generar_asiento_contable, generar_reporte_gerencial
)

app = FastAPI(title="Sistema Integral de Nómina Perú 2026")
templates = Jinja2Templates(directory="templates")
inicializar_datos_prueba()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/", response_class=HTMLResponse)
def home(request: Request, mes: int = 10, db: Session = Depends(get_db)):
    trabajadores = db.query(Trabajador).all()
    boletas = db.query(BoletaMensual).filter(BoletaMensual.mes == mes).all()
    return templates.TemplateResponse(
        request,
        "index.html",
        {"trabajadores": trabajadores, "boletas": boletas, "mes": mes},
    )

@app.post("/agregar-trabajador")
def agregar_trabajador(
    dni: str = Form(...), nombres: str = Form(...), cargo: str = Form(...),
    area: str = Form(...), centro_costo: str = Form("CC-100"),
    fecha_ingreso: str = Form("2026-01-01"), fecha_cese: str = Form(""),
    sueldo_basico: float = Form(...), asignacion_familiar: bool = Form(False),
    regimen: str = Form(...), afp: str = Form("INTEGRA"), comision: str = Form("flujo"),
    banco: str = Form("BCP"), cuenta_bancaria: str = Form("191-00000000-0-00"),
    db: Session = Depends(get_db)
):
    nuevo = Trabajador(
        dni=dni, nombres=nombres.upper(), cargo=cargo, area=area, centro_costo=centro_costo,
        fecha_ingreso=fecha_ingreso, fecha_cese=fecha_cese if fecha_cese else None,
        sueldo_basico=sueldo_basico, asignacion_familiar=asignacion_familiar,
        regimen=regimen, afp=afp, comision=comision, banco=banco, cuenta_bancaria=cuenta_bancaria
    )
    db.add(nuevo)
    db.commit()
    return RedirectResponse(url="/", status_code=303)

@app.post("/procesar-planilla")
def procesar_planilla(
    mes: int = Form(...), horas_extras: float = Form(0.0),
    bono_extra: float = Form(0.0), faltas: int = Form(0),
    db: Session = Depends(get_db)
):
    db.query(BoletaMensual).filter(BoletaMensual.mes == mes).delete()
    for t in db.query(Trabajador).all():
        calc = procesar_boleta_trabajador(t, mes, horas_extras, bono_extra, faltas)
        db.add(BoletaMensual(trabajador_id=t.id, mes=mes, **calc))
    db.commit()
    return RedirectResponse(url=f"/?mes={mes}", status_code=303)

# --- ENDPOINTS DE DESCARGA DE LOS 12 ENTREGABLES ---
@app.get("/pdf/boleta/{boleta_id}")
def descargar_boleta(boleta_id: int, db: Session = Depends(get_db)):
    b = db.query(BoletaMensual).get(boleta_id)
    return Response(pdf_boleta_pago(b.trabajador, b), media_type="application/pdf")

@app.get("/pdf/certificado-5ta/{trabajador_id}")
def descargar_5ta(trabajador_id: int, db: Session = Depends(get_db)):
    t = db.query(Trabajador).get(trabajador_id)
    return Response(pdf_certificado_5ta(t, t.boletas), media_type="application/pdf")

@app.get("/pdf/liquidacion/{trabajador_id}")
def descargar_liquidacion(trabajador_id: int, mes: int = 10, db: Session = Depends(get_db)):
    t = db.query(Trabajador).get(trabajador_id)
    return Response(pdf_liquidacion(t, mes), media_type="application/pdf")

@app.get("/pdf/certificado-trabajo/{trabajador_id}")
def descargar_trabajo(trabajador_id: int, db: Session = Depends(get_db)):
    t = db.query(Trabajador).get(trabajador_id)
    return Response(pdf_certificado_trabajo(t), media_type="application/pdf")

@app.get("/exportar/plame/{mes}")
def exportar_plame(mes: int, db: Session = Depends(get_db)):
    boletas = db.query(BoletaMensual).filter(BoletaMensual.mes == mes).all()
    data = generar_zip_plame("20601234567", 2026, mes, boletas)
    return Response(data, media_type="application/zip", headers={"Content-Disposition": f"attachment; filename=PLAME_2026_{mes:02d}.zip"})

@app.get("/exportar/afpnet/{mes}")
def exportar_afpnet(mes: int, db: Session = Depends(get_db)):
    boletas = db.query(BoletaMensual).filter(BoletaMensual.mes == mes).all()
    return Response(generar_excel_afpnet(boletas), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": f"attachment; filename=AFPnet_2026_{mes:02d}.xlsx"})

@app.get("/exportar/asistencia/{mes}")
def exportar_asistencia(mes: int, db: Session = Depends(get_db)):
    boletas = db.query(BoletaMensual).filter(BoletaMensual.mes == mes).all()
    return Response(generar_excel_asistencia(boletas), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": f"attachment; filename=Asistencia_SUNAFIL_{mes:02d}.xlsx"})

@app.get("/exportar/banco/{mes}")
def exportar_banco(mes: int, db: Session = Depends(get_db)):
    boletas = db.query(BoletaMensual).filter(BoletaMensual.mes == mes).all()
    return Response(generar_txt_banco(boletas), media_type="text/plain", headers={"Content-Disposition": f"attachment; filename=Pago_Haberes_Banco_{mes:02d}.txt"})

@app.get("/exportar/contabilidad/{mes}")
def exportar_contabilidad(mes: int, db: Session = Depends(get_db)):
    boletas = db.query(BoletaMensual).filter(BoletaMensual.mes == mes).all()
    return Response(generar_asiento_contable(boletas), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": f"attachment; filename=Asiento_Contable_PCGE_{mes:02d}.xlsx"})

@app.get("/exportar/gerencial/{mes}")
def exportar_gerencial(mes: int, db: Session = Depends(get_db)):
    boletas = db.query(BoletaMensual).filter(BoletaMensual.mes == mes).all()
    return Response(generar_reporte_gerencial(boletas), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": f"attachment; filename=Reporte_Gerencial_KPI_{mes:02d}.xlsx"})