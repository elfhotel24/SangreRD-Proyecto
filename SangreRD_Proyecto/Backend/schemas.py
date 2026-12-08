from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
import datetime

# --- Esquemas para Bancos ---
class RespuestaBanco(BaseModel):
    ID_Banco: int
    Nombre_Centro: str
    Direccion: str
    Latitud: float
    Longitud: float
    Telefono_Contacto: str
    model_config = ConfigDict(from_attributes=True)

# --- Esquemas para Autenticación (Login) ---
class PeticionLogin(BaseModel):
    correo: EmailStr
    contrasena: str

class TokenRespuesta(BaseModel):
    token_acceso: str
    tipo_token: str = "bearer"

# --- Esquemas para el Formulario de Donación ---
class CrearSolicitudDonacion(BaseModel):
    ID_Banco: int
    Nombre_Completo: str
    Cedula: str
    Correo: EmailStr
    Telefono: str
    Edad: int
    Peso_Kg: float
    Sexo: str
    Tipo_Sangre: str
    Historial_Clinico_JSON: str

class RespuestaSolicitudDonacion(CrearSolicitudDonacion):
    ID_Solicitud_Donacion: int
    Estado: str
    Fecha_Envio: datetime.datetime
    model_config = ConfigDict(from_attributes=True)