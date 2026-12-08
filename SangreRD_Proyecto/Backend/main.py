from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from correos import enviar_correo_banco
import models, schemas
from database import engine, get_db
from fastapi.middleware.cors import CORSMiddleware

# Crear tablas
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="API SangreRD", description="Backend para el sistema de gestión de sangre")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# CONFIGURACIÓN DE SEGURIDAD (JWT)
# ==========================================
CLAVE_SECRETA = "mi_clave_super_secreta_para_sangrerd_2026"
ALGORITMO = "HS256"
TIEMPO_EXPIRACION_MINUTOS = 120

contexto_criptografico = CryptContext(schemes=["bcrypt"], deprecated="auto")
esquema_oauth2 = OAuth2PasswordBearer(tokenUrl="api/login")

def crear_token_acceso(datos: dict):
    datos_a_codificar = datos.copy()
    expiracion = datetime.utcnow() + timedelta(minutes=TIEMPO_EXPIRACION_MINUTOS)
    datos_a_codificar.update({"exp": expiracion})
    token_jwt = jwt.encode(datos_a_codificar, CLAVE_SECRETA, algorithm=ALGORITMO)
    return token_jwt

def obtener_usuario_actual(token: str = Depends(esquema_oauth2), db: Session = Depends(get_db)):
    excepcion_credenciales = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenciales inválidas",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, CLAVE_SECRETA, algorithms=[ALGORITMO])
        correo: str = payload.get("sub")
        if correo is None:
            raise excepcion_credenciales
    except JWTError:
        raise excepcion_credenciales
        
    usuario = db.query(models.Usuario).filter(models.Usuario.Correo == correo).first()
    if usuario is None:
        raise excepcion_credenciales
    return usuario

# ==========================================
# RUTAS PÚBLICAS
# ==========================================
ruta_frontend = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))

@app.get("/")
def inicio():
    # En lugar de un mensaje de texto, devolvemos el archivo HTML
    return FileResponse(os.path.join(ruta_frontend, "index.html"))

@app.get("/api/bancos", response_model=List[schemas.RespuestaBanco])
def obtener_bancos(db: Session = Depends(get_db)):
    lista_bancos = db.query(models.BancoSangre).all()
    return lista_bancos

# LOGIN
@app.post("/api/login", response_model=schemas.TokenRespuesta)
def iniciar_sesion(peticion: schemas.PeticionLogin, db: Session = Depends(get_db)):
    # Buscar usuario por correo
    usuario = db.query(models.Usuario).filter(models.Usuario.Correo == peticion.correo).first()
    
    # Verificar contraseña (en un caso real, usaríamos contexto_criptografico.verify)
    # Para esta prueba, como guardamos "hash_de_prueba_123", hacemos una validación directa.
    if not usuario or usuario.Contrasena_Hash != peticion.contrasena: 
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos"
        )
    
    # Crear token
    token_acceso = crear_token_acceso(datos={"sub": usuario.Correo, "rol": usuario.Rol})
    return {"token_acceso": token_acceso, "tipo_token": "bearer"}

# FORMULARIO DE DONACIÓN
@app.post("/api/solicitudes-donacion", response_model=schemas.RespuestaSolicitudDonacion)
async def crear_solicitud_donacion(solicitud: schemas.CrearSolicitudDonacion, db: Session = Depends(get_db)):
    
    # 1. Validar si ya existe
    solicitud_existente = db.query(models.SolicitudDonacion).filter(
        models.SolicitudDonacion.Cedula == solicitud.Cedula,
        models.SolicitudDonacion.Estado == 'PENDIENTE'
    ).first()

    if solicitud_existente:
        raise HTTPException(status_code=400, detail="Ya existe una solicitud pendiente.")

    # 2. Buscar el banco para obtener su correo
    banco = db.query(models.BancoSangre).filter(models.BancoSangre.ID_Banco == solicitud.ID_Banco).first()
    if not banco:
        raise HTTPException(status_code=404, detail="Banco de sangre no encontrado")

    # 3. Guardar en BD
    nueva_solicitud = models.SolicitudDonacion(
        ID_Banco=solicitud.ID_Banco,
        Nombre_Completo=solicitud.Nombre_Completo,
        Cedula=solicitud.Cedula,
        Correo=solicitud.Correo,
        Telefono=solicitud.Telefono,
        Edad=solicitud.Edad,
        Peso_Kg=solicitud.Peso_Kg,
        Sexo=solicitud.Sexo,
        Tipo_Sangre=solicitud.Tipo_Sangre,
        Historial_Clinico_JSON=solicitud.Historial_Clinico_JSON
    )
    
    db.add(nueva_solicitud)
    db.commit()
    db.refresh(nueva_solicitud)
    
    # 4. Enviar correo al banco (usando await porque es asíncrono)
    try:
        await enviar_correo_banco(
            correo_banco=banco.Correo_Electronico,
            nombre_banco=banco.Nombre_Centro,
            datos_donante={
                "nombre": solicitud.Nombre_Completo,
                "cedula": solicitud.Cedula,
                "telefono": solicitud.Telefono,
                "tipo_sangre": solicitud.Tipo_Sangre,
                "edad": solicitud.Edad
            }
        )
    except Exception as e:
        print(f"Error enviando correo: {e}")
        # Nota: Aunque falle el correo, la solicitud ya se guardó en la BD.
    
    return nueva_solicitud

# ==========================================
# ENDPOINT PARA QUE EL BANCO CAMBIE EL ESTADO DE UNA SOLICITUD
# ==========================================
@app.put("/api/solicitudes/{solicitud_id}/estado")
def cambiar_estado_solicitud(
    solicitud_id: int, 
    nuevo_estado: str, 
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual), 
    db: Session = Depends(get_db)
):
    # Validar que el estado sea correcto
    if nuevo_estado not in ['CONTACTADO', 'RECHAZADO']:
        raise HTTPException(status_code=400, detail="Estado no válido")

    # Buscar la solicitud
    solicitud = db.query(models.SolicitudDonacion).filter(models.SolicitudDonacion.ID_Solicitud_Donacion == solicitud_id).first()
    if not solicitud:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")

    # (Opcional: Validar que el usuario pertenezca al banco de esta solicitud)

    solicitud.Estado = nuevo_estado
    db.commit()
    
    return {"mensaje": f"La solicitud ha sido marcada como {nuevo_estado} exitosamente."}
    return nueva_solicitud

# ==========================================
# RUTAS PROTEGIDAS (Requieren Token)
# ==========================================
@app.get("/api/mis-solicitudes")
def obtener_solicitudes_del_banco(
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual), 
    db: Session = Depends(get_db)
):
    # Verificar que el usuario sea personal de banco
    if usuario_actual.Rol != 'BANCO_STAFF' and usuario_actual.Rol != 'ADMIN':
        raise HTTPException(status_code=403, detail="No tienes permisos para ver esta información")
        
    # Buscar a qué banco pertenece este usuario
    personal = db.query(models.Personal_Banco).filter(models.Personal_Banco.ID_Usuario == usuario_actual.ID_Usuario).first()
    
    if not personal:
        raise HTTPException(status_code=404, detail="El usuario no está vinculado a ningún banco")

    # Obtener las solicitudes dirigidas a ese banco
    solicitudes = db.query(models.SolicitudDonacion).filter(
        models.SolicitudDonacion.ID_Banco == personal.ID_Banco
    ).all()
    
    return solicitudes

# ==========================================
# ENDPOINTS DE INVENTARIO Y TRAZABILIDAD
# ==========================================
@app.get("/api/inventario")
def obtener_inventario_banco(
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual), 
    db: Session = Depends(get_db)
):
    # Obtener el banco del usuario
    personal = db.query(models.Personal_Banco).filter(models.Personal_Banco.ID_Usuario == usuario_actual.ID_Usuario).first()
    if not personal:
        raise HTTPException(status_code=404, detail="Usuario no vinculado a un banco")

    # Obtener unidades
    unidades = db.query(models.UnidadSangre).filter(models.UnidadSangre.ID_Banco_Actual == personal.ID_Banco).all()
    return unidades

@app.get("/api/trazabilidad/{id_unidad}")
def obtener_trazabilidad(
    id_unidad: int, 
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual), 
    db: Session = Depends(get_db)
):
    eventos = db.query(models.TrazabilidadEvento).filter(models.TrazabilidadEvento.ID_Unidad == id_unidad).order_by(models.TrazabilidadEvento.Fecha_Evento.asc()).all()
    return eventos

# ==========================================
# ENDPOINT PARA LA APP MÓVIL (DONANTES)
# ==========================================
@app.get("/api/mi-perfil-donante")
def obtener_perfil_donante(
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual), 
    db: Session = Depends(get_db)
):
    # Verificar que el usuario sea un donante
    if usuario_actual.Rol != 'DONANTE':
        raise HTTPException(status_code=403, detail="Acceso exclusivo para donantes")
        
    # Buscar los datos del donante en la base de datos
    donante = db.query(models.Donante).filter(models.Donante.ID_Usuario == usuario_actual.ID_Usuario).first()
    
    if not donante:
        raise HTTPException(status_code=404, detail="Perfil de donante no encontrado")
        
    return {
        "nombre": f"{donante.Nombres} {donante.Apellidos}",
        "tipo_sangre": donante.Grupo_Sanguineo,
        "cedula": donante.Cedula,
        "telefono": donante.Telefono,
        "estado": donante.Estado_Elegibilidad
    }

@app.get("/api/mis-trazabilidades")
def obtener_trazabilidades_donante(
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual), 
    db: Session = Depends(get_db)
):
    # 1. Buscar el perfil del donante
    donante = db.query(models.Donante).filter(models.Donante.ID_Usuario == usuario_actual.ID_Usuario).first()
    if not donante:
        raise HTTPException(status_code=404, detail="Perfil no encontrado")

    # 2. Buscar las unidades de sangre que donó
    unidades = db.query(models.UnidadSangre).filter(models.UnidadSangre.ID_Donante == donante.ID_Donante).all()
    
    resultado = []
    for u in unidades:
        # 3. Buscar los eventos de cada unidad
        eventos = db.query(models.TrazabilidadEvento).filter(models.TrazabilidadEvento.ID_Unidad == u.ID_Unidad).order_by(models.TrazabilidadEvento.Fecha_Evento.asc()).all()
        
        resultado.append({
            "unidad_id": u.ID_Unidad,
            "codigo_bolsa": u.Codigo_Bolsa_ISBT,
            "componente": u.Tipo_Componente,
            "fecha_extraccion": u.Fecha_Extraccion,
            "estado": u.Estado_Inventario,
            "eventos": [
                {
                    "etapa": e.Etapa_Proceso, 
                    "descripcion": e.Descripcion_Publica, 
                    "fecha": e.Fecha_Evento, 
                    "hash": e.Hash_Integridad
                } for e in eventos
            ]
        })
    return resultado