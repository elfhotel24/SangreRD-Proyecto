from sqlalchemy import Column, Integer, String, Boolean, DateTime, DECIMAL, Date, CHAR, ForeignKey
from database import Base
import datetime

class Usuario(Base):
    __tablename__ = "Usuarios"
    ID_Usuario = Column(Integer, primary_key=True, index=True)
    Correo = Column(String(120), unique=True, index=True)
    Contrasena_Hash = Column(String(255))
    Rol = Column(String(20))
    Estado_Cuenta = Column(Boolean, default=True)
    Consentimiento_Ley172 = Column(Boolean, default=False)
    Fecha_Registro = Column(DateTime, default=datetime.datetime.now)

class BancoSangre(Base):
    __tablename__ = "Bancos_Sangre"
    ID_Banco = Column(Integer, primary_key=True, index=True)
    Nombre_Centro = Column(String(150))
    Direccion = Column(String(200))
    Latitud = Column(DECIMAL(9,6))
    Longitud = Column(DECIMAL(9,6))
    Telefono_Contacto = Column(String(15))
    Correo_Electronico = Column(String(120))

class Personal_Banco(Base):
    __tablename__ = "Personal_Banco"
    ID_Personal = Column(Integer, primary_key=True, index=True)
    ID_Usuario = Column(Integer, ForeignKey("Usuarios.ID_Usuario"), unique=True)
    ID_Banco = Column(Integer, ForeignKey("Bancos_Sangre.ID_Banco"))
    Cedula = Column(String(13), unique=True)
    Nombre_Completo = Column(String(120))
    Cargo = Column(String(60))

class Donante(Base):
    __tablename__ = "Donantes"
    ID_Donante = Column(Integer, primary_key=True, index=True)
    ID_Usuario = Column(Integer, ForeignKey("Usuarios.ID_Usuario"))
    Cedula = Column(String(13), unique=True)
    Nombres = Column(String(60))
    Apellidos = Column(String(60))
    Sexo = Column(CHAR(1))
    Grupo_Sanguineo = Column(String(3))
    Telefono = Column(String(15))
    Estado_Elegibilidad = Column(String(20), default='APTO')

class SolicitudDonacion(Base):
    __tablename__ = "Solicitudes_Donacion"
    ID_Solicitud_Donacion = Column(Integer, primary_key=True, index=True)
    ID_Banco = Column(Integer, ForeignKey("Bancos_Sangre.ID_Banco"))
    Nombre_Completo = Column(String(120))
    Cedula = Column(String(13))
    Correo = Column(String(120))
    Telefono = Column(String(15))
    Edad = Column(Integer)
    Peso_Kg = Column(DECIMAL(5,2))
    Sexo = Column(CHAR(1))
    Tipo_Sangre = Column(String(3))
    Historial_Clinico_JSON = Column(String)
    Estado = Column(String(20), default='PENDIENTE')
    Fecha_Envio = Column(DateTime, default=datetime.datetime.now)

class UnidadSangre(Base):
    __tablename__ = "Unidades_Sangre"
    ID_Unidad = Column(Integer, primary_key=True, index=True)
    Codigo_Bolsa_ISBT = Column(String(30), unique=True)
    ID_Banco_Actual = Column(Integer, ForeignKey("Bancos_Sangre.ID_Banco"))
    ID_Donante = Column(Integer, ForeignKey("Donantes.ID_Donante"))
    Tipo_Componente = Column(String(25))
    Grupo_Sanguineo = Column(String(3))
    Resultado_Tamizaje = Column(String(25), nullable=True)
    Fecha_Extraccion = Column(DateTime)
    Fecha_Vencimiento = Column(DateTime)
    Estado_Inventario = Column(String(20))

class TrazabilidadEvento(Base):
    __tablename__ = "Trazabilidad_Eventos"
    ID_Evento = Column(Integer, primary_key=True, index=True)
    ID_Unidad = Column(Integer, ForeignKey("Unidades_Sangre.ID_Unidad"))
    ID_Banco = Column(Integer, ForeignKey("Bancos_Sangre.ID_Banco"))
    ID_Personal = Column(Integer, ForeignKey("Personal_Banco.ID_Personal"))
    Etapa_Proceso = Column(String(30))
    Descripcion_Publica = Column(String(200))
    Hash_Integridad = Column(String(64))
    Fecha_Evento = Column(DateTime)