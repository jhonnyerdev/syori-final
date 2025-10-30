# app/administrativo/routes/operativo_api_routes.py
import bcrypt
from fastapi import APIRouter, Cookie, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from app.models.Email import Email
from app.models.Enumerations import ERol, EUEstado
from app.models.EstudianteModel import Estudiante
from app.models.UsuarioModel import Usuario
from app.services import JWT
from app.services.Bcrypt_password import generarPasswordRandom, verificarPassword
from app.services.JWT import TokenManager
from app.services.PostgresqlConexion import Postgresql
from fastapi import APIRouter, Request, Response, Form, Depends, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Annotated
from typing import Annotated
import datetime
router = APIRouter(tags=["Gestión Usuarios"])
#---------------------------- USUARIO API ENDPOINTS --------------------------------#
@router.get("/usuario")
async def getUsuarios(access_token: str = Cookie(None),
                    cantidad: int = Query(10, description="Cantidad de usuarios por página", ge=1, le=100),
                    pagina: int = Query(1, description="Número de página", ge=1)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    if cantidad not in [10,25,50,100]:
        return JSONResponse(status_code=400, content={"message": f"cantidad debe ser uno de 10, 25, 50 o 100"})
    try:
        usuarios = Usuario.obtener_todos(cantidad=cantidad,pagina=pagina)
        if usuarios:
            #print(usuarios)
            return JSONResponse(status_code=200, content={"registrados":usuarios[0],"pagina":pagina,"usuarios": usuarios[1]})
        else:
            return JSONResponse(status_code=200, content={"registrados":usuarios[0],"pagina":pagina,"usuarios":[]})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})

@router.get("/usuario/{id}")
async def getUsuario(id: int):
    try:
        usuario = Usuario.obtener_por_id(id)
        if usuario:
            return JSONResponse(status_code=200, content={"usuario": usuario.to_dict()})
        else:
            return JSONResponse(status_code=404, content={"message":"Usuario no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})

@router.post("/usuario")
async def create_usuario(
        email: Annotated[str, Form()],
        password: Annotated[str, Form()],
        rol: Annotated[int, Form()],):
    try:
        # Crear nuevo usuario
        nuevo_usuario = Usuario(
            email=email,
            password=password,
            estado=EUEstado.Habilitado,
            rol=ERol(rol)
        )
        result = Usuario.create(nuevo_usuario)
        if result[0]: 
            return JSONResponse(status_code=201, content={"message":"creado con exito"}
        )
        else:
            return JSONResponse(status_code=409, content={'message': result[1]}
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})

@router.delete("/usuario/{id}")
async def deleteUsuario(id: int):
    try:
            #sesion = TokenManager.validar_sesion_token(access_token,["admin"])
    #if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
        usuario = Usuario.obtener_por_id(id)
        if usuario:
            if usuario.delete():
                return JSONResponse(status_code=200, content={"message": "eliminado con exito"})
            else:
                return JSONResponse(status_code=200, content={"message": "error al eliminar"})
        else:
            return JSONResponse(status_code=404, content={"message":"Usuario no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})

@router.post("/usuario/cambiarPassword")
async def modificar_password(
        password_anterior: Annotated[str, Form()],
        password_nueva: Annotated[str, Form()],
        access_token: str = Cookie(None)):
    try:
        sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Estudiante, ERol.Coor_outgoing, ERol.Coor_incoming, ERol.Director])
        if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
        usuario = Usuario.obtener_por_id(int(sesion[1].get("id")))
        result = usuario.modificarPassword(anterior_password=password_anterior,nueva_password=password_nueva)
        if result[0]: 
            return JSONResponse(status_code=201, content={"message":"modificada con éxito"}
        )
        else:
            return JSONResponse(status_code=409, content={'message': result[1]}
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})



@router.post("/estudiante")
async def crear_estudiante(
        identificacion:Annotated[str, Form()],
        email: Annotated[str, Form()],
        nombres: Annotated[str, Form()],
        apellidos: Annotated[str, Form()]):
    try:
        passwordRandom = generarPasswordRandom()
        nuevo_estudiante = Estudiante(email=email,
                                      password=passwordRandom,
                                      identificacion=identificacion,
                                      nombres=nombres,
                                      apellidos=apellidos,
                                      rol=ERol.Estudiante,
                                      estado=EUEstado.Habilitado)
        result_estudiante = Estudiante.create_estudiante(nuevo_estudiante)
        response = Email.nuevaCuenta(destinatario=nuevo_estudiante.email,password = passwordRandom)
        if response:
            return JSONResponse(
                status_code=201,content={"message": "Credenciales enviadas al email","estudiante": result_estudiante.to_dict_estudiante()})
        return JSONResponse(
            status_code=201,content={"message": "Estudiante creado con éxito","estudiante": result_estudiante.to_dict_estudiante()})
    except ValueError as ve:
        return JSONResponse(status_code=409, content={"message": str(ve)})
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={"message": "Error interno del servidor"})






@router.get("/estudiante")
async def consultar_estudiantes(access_token: str = Cookie(None),
                    cantidad: int = Query(10, description="Cantidad de usuarios por página", ge=1, le=100),
                    pagina: int = Query(1, description="Número de página", ge=1)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    if cantidad not in [10,25,50,100]:
        return JSONResponse(status_code=400, content={"message": f"cantidad debe ser uno de 10, 25, 50 o 100"})
    try:
        estudiantes = Estudiante.obtener_todos_estudiante(cantidad=cantidad,pagina=pagina)
        if estudiantes:
            return JSONResponse(status_code=200, content={"registrados":estudiantes[0],"pagina":pagina,"usuarios": estudiantes[1]})
        else:
            return JSONResponse(status_code=200, content={"registrados":estudiantes[0],"pagina":pagina,"usuarios":[]})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
    
@router.delete("/estudiante/{identificacion}")
async def eliminar_estudiante(identificacion: int,access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        estudiante = Estudiante.obtener_estudiante_por_id(identificacion)
        if estudiante:
            if estudiante.delete_estudiante():
                return JSONResponse(status_code=200, content={"message": "eliminado con exito"})
            else:
                return JSONResponse(status_code=200, content={"message": "error al eliminar"})
        else:
            return JSONResponse(status_code=404, content={"message":"Estudiante no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
    
