import os
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from dotenv import load_dotenv

load_dotenv()

# Configuración del servidor de correo (Ejemplo con Gmail)
configuracion = ConnectionConfig(
    MAIL_USERNAME=os.getenv("CORREO_EMISOR"),
    MAIL_PASSWORD=os.getenv("CONTRASENA_CORREO"),
    MAIL_FROM=os.getenv("CORREO_EMISOR"),
    MAIL_PORT=587,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True
)

async def enviar_correo_banco(correo_banco: str, nombre_banco: str, datos_donante: dict):
    html = f"""
    <h2>🩸 Nueva Solicitud de Donación Recibida</h2>
    <p>El centro <strong>{nombre_banco}</strong> ha recibido una nueva solicitud de donante desde la plataforma SangreRD.</p>
    <h3>Datos del Candidato:</h3>
    <ul>
        <li><strong>Nombre:</strong> {datos_donante['nombre']}</li>
        <li><strong>Cédula:</strong> {datos_donante['cedula']}</li>
        <li><strong>Teléfono:</strong> {datos_donante['telefono']}</li>
        <li><strong>Tipo de Sangre:</strong> {datos_donante['tipo_sangre']}</li>
        <li><strong>Edad:</strong> {datos_donante['edad']} años</li>
    </ul>
    <p>Por favor, ingrese al panel administrativo de SangreRD para revisar el historial clínico completo y contactar al donante.</p>
    """
    
    mensaje = MessageSchema(
        subject=f"🩸 Nueva Solicitud de Donación - {datos_donante['nombre']}",
        recipients=[correo_banco],
        body=html,
        subtype="html"
    )
    
    fm = FastMail(configuracion)
    await fm.send_message(mensaje)