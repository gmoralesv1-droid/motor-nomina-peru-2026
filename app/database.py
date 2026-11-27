from datetime import date
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

engine = create_engine("sqlite:///./nomina_2026.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Trabajador(Base):
    __tablename__ = "trabajadores"
    id = Column(Integer, primary_key=True, index=True)
    dni = Column(String, unique=True, index=True)
    nombres = Column(String)
    cargo = Column(String)
    area = Column(String)
    centro_costo = Column(String)
    fecha_ingreso = Column(String)
    fecha_cese = Column(String, nullable=True)
    sueldo_basico = Column(Float)
    asignacion_familiar = Column(Boolean, default=False)
    regimen = Column(String)  # AFP o ONP
    afp = Column(String, default="INTEGRA")
    comision = Column(String, default="flujo")
    banco = Column(String, default="BCP")
    cuenta_bancaria = Column(String)
    boletas = relationship("BoletaMensual", back_populates="trabajador")

class BoletaMensual(Base):
    __tablename__ = "boletas"
    id = Column(Integer, primary_key=True, index=True)
    trabajador_id = Column(Integer, ForeignKey("trabajadores.id"))
    anio = Column(Integer, default=2026)
    mes = Column(Integer)
    dias_trabajados = Column(Integer, default=30)
    horas_ordinarias = Column(Integer, default=240)
    horas_extras = Column(Float, default=0.0)
    tardanzas_min = Column(Integer, default=0)
    faltas_dias = Column(Integer, default=0)
    sueldo_percibido = Column(Float)
    asig_fam_monto = Column(Float)
    monto_horas_extras = Column(Float)
    bono_extraordinario = Column(Float)
    total_ingresos = Column(Float)
    descuento_pension = Column(Float)
    retencion_5ta = Column(Float)
    total_descuentos = Column(Float)
    neto_pagar = Column(Float)
    aporte_essalud = Column(Float)
    prov_cts = Column(Float)
    prov_grati = Column(Float)
    prov_vacaciones = Column(Float)
    trabajador = relationship("Trabajador", back_populates="boletas")

Base.metadata.create_all(bind=engine)

def inicializar_datos_prueba():
    db = SessionLocal()
    if db.query(Trabajador).count() == 0:
        ejemplos = [
            Trabajador(
                dni="45891234", nombres="CARLOS ALBERTO MENDOZA RUIZ", cargo="Analista Senior TI",
                area="Tecnología", centro_costo="CC-101", fecha_ingreso="2024-03-01",
                sueldo_basico=6500.00, asignacion_familiar=True, regimen="AFP", afp="INTEGRA",
                comision="flujo", banco="BCP", cuenta_bancaria="191-98765432-0-12"
            ),
            Trabajador(
                dni="71234567", nombres="MARIA FERNANDA TORRES LOPEZ", cargo="Ejecutiva Comercial",
                area="Ventas", centro_costo="CC-202", fecha_ingreso="2025-01-15",
                sueldo_basico=3200.00, asignacion_familiar=False, regimen="ONP", afp="",
                comision="", banco="BBVA", cuenta_bancaria="0011-0123-0200456789"
            ),
            Trabajador(
                dni="40112233", nombres="JORGE LUIS SALAZAR VERA", cargo="Supervisor Operaciones",
                area="Operaciones", centro_costo="CC-303", fecha_ingreso="2023-06-01",
                fecha_cese="2026-10-31", sueldo_basico=4800.00, asignacion_familiar=True,
                regimen="AFP", afp="PROFUTURO", comision="mixta", banco="INTERBANK",
                cuenta_bancaria="200-3001234567"
            )
        ]
        db.add_all(ejemplos)
        db.commit()
    db.close()