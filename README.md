# 🩸 SangreRD - Sistema Integral de Gestión y Trazabilidad Digital

![Estado del Proyecto](https://img.shields.io/badge/Estado-Completado-success)
![Versión](https://img.shields.io/badge/Versión-1.0.0-blue)
![Licencia](https://img.shields.io/badge/Licencia-Académica-lightgrey)

**SangreRD** es una plataforma tecnológica Full-Stack diseñada para conectar de manera eficiente a los **bancos de sangre, donantes voluntarios y personas que buscan componentes sanguíneos** en el Gran Santo Domingo, República Dominicana. 

Este proyecto fue desarrollado como propuesta de solución para el **Proyecto Final de la carrera de Tecnólogo en Desarrollo de Software (TDS 2026-C3) del Instituto Tecnológico de Las Américas (ITLA)**.

## 🚀 Características Principales

*   **Portal Web Público:** Landing page interactiva con mapa de geolocalización (Leaflet) para encontrar centros de donación reales, formulario de captación de donantes y visualización de solicitudes urgentes.
*   **Panel Administrativo para Bancos:** Dashboard operativo que incluye control de inventario de hemocomponentes, gestión de solicitudes de donantes recibidas y sistema de alertas **FEFO** (First Expired, First Out) para unidades próximas a vencer.
*   **Trazabilidad Completa:** Generación de una línea de tiempo (Timeline) auditable para cada unidad de sangre, desde la extracción hasta la transfusión, garantizando transparencia.
*   **Aplicación Móvil para Donantes:** App desarrollada en Flutter que permite al donante ver su perfil, tipo de sangre y consultar el destino final de su donación.
*   **Automatización de Correos:** El sistema envía notificaciones automáticas al banco de sangre seleccionado cuando un donante llena el formulario web.

## 🛠️ Stack Tecnológico

El proyecto está construido bajo una arquitectura cliente-servidor desacoplada:

**Backend (API REST):**
*   Python 3
*   FastAPI
*   SQLAlchemy (ORM)
*   Uvicorn (Servidor ASGI)

**Base de Datos:**
*   Microsoft SQL Server

**Frontend (Web):**
*   HTML5, CSS3, JavaScript (Vanilla)
*   Leaflet.js (Mapas interactivos)
*   Lucide Icons (Iconografía)
*   Diseño 100% Responsive (Mobile-First)

**Mobile:**
*   Flutter / Dart
*   Paquetes: `http`, `shared_preferences`, `google_fonts`

**Despliegue y Herramientas:**
*   Netlify (Hosting del Frontend)
*   Ngrok (Túnel seguro para exponer el backend local)
*   GitHub (Control de versiones)

## 📋 Requisitos Previos para Ejecución Local

Para correr este proyecto en tu computadora, necesitas tener instalado:
*   [Python 3.9+](https://www.python.org/)
*   [Microsoft SQL Server](https://www.microsoft.com/en-us/sql-server/sql-server-downloads) y SSMS
*   [Git](https://git-scm.com/)
*   [Flutter SDK](https://flutter.dev/) (Opcional, para la app móvil)
*   [Ngrok](https://ngrok.com/) (Opcional, para exponer la API)

## ⚙️ Instalación y Ejecución

### 1. Clonar el repositorio
```bash
git clone https://github.com/elfhotel24/SangreRD-Proyecto.git
cd SangreRD-Proyecto

2. Configurar la Base de Datos
Abre SQL Server Management Studio (SSMS).

Ejecuta el script SQL incluido en la carpeta database/ para crear la base de datos SangreRD_DB y las tablas correspondientes.

3. Levantar el Backend
bash
# Entrar a la carpeta del backend
cd backend

# Crear y activar entorno virtual
python -m venv venv
venv\Scripts\activate  # En Windows
source venv/bin/activate # En Mac/Linux

# Instalar dependencias
pip install -r requirements.txt

# Iniciar el servidor
uvicorn main:app --reload
La documentación de la API estará disponible en http://127.0.0.1:8000/docs

4. Levantar el Frontend
Simplemente abre el archivo frontend/index.html en tu navegador web o usa la extensión Live Server de VS Code.

5. Ejecutar la App Móvil (Flutter)
bash
cd app_donantes
flutter pub get
flutter run
🔐 Credenciales de Prueba (Entorno de Demostración)
Para acceder al Panel Administrativo del Banco:

URL Local: http://127.0.0.1:8000/login.html (o mediante Netlify)

Correo: admin@sangrerd.do

Contraseña: demo2026

👨‍💻 Autor
Leonardo Alexander Ventura Diaz

Matrícula: 2023-0548

Carrera: Tecnólogo en Desarrollo de Software

Institución: Instituto Tecnológico de Las Américas (ITLA)

Período Académico: 3-2026

