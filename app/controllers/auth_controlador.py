# app/controllers/auth_controlador.py
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from app.models.Enumerations import *
from app.models.UsuarioModel import Usuario
from app.services.JWT import TokenManager
from fastapi import APIRouter,  Response, Form
from fastapi.responses import JSONResponse
from typing import Annotated
from app.models.Enumerations import  EUEstado
#-------------------------------------------------------------------------------------------------------------#
router = APIRouter(tags=["Auth"])
#-------------------------------------------------------------------------------------------------------------#
@router.post("/auth/login")
def iniciar_sesion(
    response: Response,
    email: Annotated[str, Form()],
    password: Annotated[str, Form()]):
    try:
        usuario = Usuario.obtener_por_email(email)
        if usuario:
            if usuario.estado == EUEstado.Habilitado:
                response = usuario.iniciarSesion(password)
                if response:
                    token = TokenManager.generar_token(id=usuario.id,rol=usuario.rol)
                    res = JSONResponse(
                        status_code=200,
                        content={"message": "successful", "user": usuario.to_dict()}
                    )
                    # Agregamos el token como cookie segura
                    res.set_cookie(
                        key="access_token",
                        value=token,
                        httponly=True,       # Protege contra JS (XSS)
                        secure=False,         # Solo se envía por HTTPS 
                        samesite="Lax",      # Protección CSRF (cross-site)
                        max_age=604800,        # Opcional: tiempo de expiración (en segundos)
                        path="/"
                    )
                    return res
            return JSONResponse(status_code=404, content={"message":"Credenciales Incorrectas"})
        return JSONResponse(status_code=404, content={"message":"Estas inhabilitado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'success': False, 'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#  
@router.post("/auth/logout")
def cerrar_sesion(response: Response):
    try:
        response= JSONResponse(status_code=200, content={"message": "Sesión cerrada exitosamente"})
        response.delete_cookie("access_token", path="/")
        return response
    except Exception as e:
        return JSONResponse(status_code=500, content={'success': False, 'message': str(e)})