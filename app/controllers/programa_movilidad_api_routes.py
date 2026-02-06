# app/administrativo/routes/operativo_api_routes.py
import bcrypt
from fastapi import APIRouter, Cookie, Depends, HTTPException
from fastapi.responses import JSONResponse
from app.models.Enumerations import EModalidad, EMovilidad, ERol
from app.models.UsuarioModel import Usuario
from app.models.ProgramaMovilidadModel import ProgramaMovilidad
from app.services import JWT
from app.services.Bcrypt_password import verificarPassword
from app.services.JWT import TokenManager
from app.services.PostgresqlConexion import Postgresql
from fastapi import APIRouter, Request, Response, Form, Depends, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Annotated
from typing import Annotated
import datetime
router = APIRouter(tags=["Programas de Movilidad"])
#---------------------------- USUARIO API ENDPOINTS --------------------------------#
@router.get("/programa_movilidad")
async def getProgramas_movilidades(access_token: str = Cookie(None)):
    sesion = None
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        programas_movilidades = ProgramaMovilidad.obtener_todos()
        if programas_movilidades:
            return JSONResponse(status_code=200, content={"programas_movilidades": programas_movilidades})
        else:
            return JSONResponse(status_code=200, content={"programas_movilidades":[]})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})

@router.get("/programa_movilidad/{id}")
async def getProgramaMovilidad(id: int):
    try:
        programa = ProgramaMovilidad.obtener_por_id(id)
        if programa:
            return JSONResponse(status_code=200, content={"programa_movilidad": programa.to_dict()})
        else:
            return JSONResponse(status_code=404, content={"message":"Programa movilidad no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})

@router.post("/programa_movilidad")
def createPrograma(
        nombre: Annotated[str, Form()],
        descripcion: Annotated[str, Form()],
        requisitos: Annotated[str, Form()],
        id_movilidad: Annotated[int, Form()],
        id_modalidad: Annotated[int, Form()]):
    try:
        # Crear nuevo usuario
        nuevo_programa_movilidad = ProgramaMovilidad(nombre=nombre,
                                                     descripcion=descripcion,
                                                     requisitos_generales=requisitos,
                                                     tipo_movilidad=EMovilidad(id_movilidad),
                                                     tipo_modalidad=EModalidad(id_modalidad))
        
        programa_movilidad_creado = ProgramaMovilidad.create(nuevo_programa_movilidad)
        if programa_movilidad_creado: 
            return JSONResponse(status_code=201, content={"message":"creado con exito","programa_movilidad":programa_movilidad_creado.to_dict()}
        )
        else:
            return JSONResponse(status_code=409, content={'message': "no se creo"}
        )
            
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
    
@router.delete("/programa_movilidad/{id}")
async def deleteProgramaMovilidad(id: int,access_token: str = Cookie(None)):
    try:
        #sesion = None
        #sesion = TokenManager.validar_sesion_token(access_token,["admin"])
        #if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
        programa_movilidad= ProgramaMovilidad.obtener_por_id(id)
        if programa_movilidad:
            if programa_movilidad.delete():
                return JSONResponse(status_code=200, content={"message": "eliminado con exito"})
            else:
                return JSONResponse(status_code=200, content={"message": "error al eliminar"})
        else:
            return JSONResponse(status_code=404, content={"message":"Programa movilidad no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})