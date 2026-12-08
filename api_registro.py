from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, field_validator
from enum import Enum
from typing import Optional
import re

# Inicializar la aplicación FastAPI
app = FastAPI(title="API de Registro de Usuarios", version="1.0.0")

# Simulación de base de datos (en producción usarías una BD real)
usuarios_db = {}

# Enum para validar los roles permitidos
class Rol(str, Enum):
    USUARIO = "usuario"
    ADMIN = "admin"

# Modelo Pydantic para la entrada de datos
class UsuarioCreate(BaseModel):
    nombre: str
    email: EmailStr
    password: str
    rol: Optional[Rol] = Rol.USUARIO  # Por defecto 'usuario'

    @field_validator("password")
    @classmethod
    def validar_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        return v

    @field_validator("nombre")
    @classmethod
    def validar_nombre(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("El nombre no puede estar vacío")
        return v.strip()

# Modelo Pydantic para la respuesta de éxito
class UsuarioResponse(BaseModel):
    nombre: str
    email: str
    rol: str
    message: str

# Endpoint para registrar un nuevo usuario
@app.post("/usuarios", response_model=UsuarioResponse)
def registrar_usuario(usuario: UsuarioCreate):
    # Verificar si el email ya existe
    if usuario.email in usuarios_db:
        raise HTTPException(
            status_code=400,
            detail="El usuario con este email ya existe"
        )

    # Guardar el usuario en la "base de datos" simulada
    usuarios_db[usuario.email] = {
        "nombre": usuario.nombre,
        "email": usuario.email,
        "password": usuario.password,  # En producción, usar hash de contraseña
        "rol": usuario.rol.value
    }

    # Retornar mensaje de éxito
    return UsuarioResponse(
        nombre=usuario.nombre,
        email=usuario.email,
        rol=usuario.rol.value,
        message="Usuario registrado exitosamente"
    )

# Endpoint de salud para verificar que la API está funcionando
@app.get("/")
def health_check():
    return {"status": "ok", "message": "API de Registro de Usuarios activa"}


# =============================================================================
# INSTRUCCIONES DE EJECUCIÓN Y PRUEBA
# =============================================================================
#
# 1. INSTALACIÓN DE DEPENDENCIAS:
#    Abre una terminal y ejecuta:
#    pip install fastapi uvicorn pydantic[email]
#
# 2. EJECUTAR EL SERVIDOR:
#    Guarda este código en un archivo llamado "main.py" y ejecuta:
#    uvicorn main:app --reload --host 0.0.0.0 --port 8000
#
#    El servidor estará disponible en: http://localhost:8000
#    La documentación interactiva (Swagger UI) estará en: http://localhost:8000/docs
#
# 3. PROBAR EL ENDPOINT CON CURL:
#
#    a) Registrar un usuario con rol por defecto ('usuario'):
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "Juan Pérez",
#             "email": "juan.perez@example.com",
#             "password": "contraseña123"
#           }'
#
#    b) Registrar un usuario con rol 'admin':
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "Ana García",
#             "email": "ana.garcia@example.com",
#             "password": "admin12345",
#             "rol": "admin"
#           }'
#
#    c) Intentar registrar un usuario duplicado (debe devolver error 400):
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "Juan Pérez",
#             "email": "juan.perez@example.com",
#             "password": "contraseña123"
#           }'
#
#    d) Intentar registrar con contraseña inválida (menos de 8 caracteres):
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "Carlos López",
#             "email": "carlos.lopez@example.com",
#             "password": "123"
#           }'
#
#    e) Intentar registrar con un rol inválido:
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "María Ruiz",
#             "email": "maria.ruiz@example.com",
#             "password": "contraseña123",
#             "rol": "superadmin"
#           }'
#
# 4. PROBAR DESDE EL NAVEGADOR:
#    - Ve a http://localhost:8000/docs
#    - Busca el endpoint "registrar_usuario"
#    - Haz clic en "Try it out"
#    - Ingresa los datos en el campo "Body"
#    - Haz clic en "Execute"
#    - Verás la respuesta JSON en la sección "Response Body"
#
# 5. RESPUESTAS ESPERADAS:
#
#    Éxito (200 OK):
#    {
#      "nombre": "Juan Pérez",
#      "email": "juan.perez@example.com",
#      "rol": "usuario",
#      "message": "Usuario registrado exitosamente"
#    }
#
#    Error - Usuario ya existe (400 Bad Request):
#    {
#      "detail": "El usuario con este email ya existe"
#    }
#
#    Error - Validación de datos (422 Unprocessable Entity):
#    {
#      "detail": [
#        {
#          "loc": ["body", "password"],
#          "msg": "Value error, La contraseña debe tener al menos 8 caracteres",
#          "type": "value_error"
#        }
#      ]
#    }
#
# =============================================================================