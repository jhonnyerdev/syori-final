# app/administrativo/routes/operativo_api_routes.py
import bcrypt
from fastapi import APIRouter, Cookie, Depends, HTTPException
from fastapi.responses import JSONResponse
from app.models.UsuarioModel import Usuario
from app.models.ProgramaAcademicoModel import ProgramaAcademico
from app.services import JWT
from app.services.Bcrypt_password import verificarPassword
from app.services.JWT import TokenManager
from app.services.PostgresqlConexion import Postgresql
from fastapi import APIRouter, Request, Response, Form, Depends, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Annotated
from app.models.Enumerations import ERol
from typing import Annotated
import datetime
router = APIRouter(tags=["Programas Academicos"])
#---------------------------- USUARIO API ENDPOINTS --------------------------------#
@router.get("/programa_academico")
async def getProgramas_academicos(access_token: str = Cookie(None)):
    sesion = None
    sesion = TokenManager.validar_sesion_token(token = access_token,roles = [ERol.Administrador])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        programas_academicos = ProgramaAcademico.obtener_todos()
        if programas_academicos:
            return JSONResponse(status_code=200, content={"programas_academicos": programas_academicos})
        else:
            return JSONResponse(status_code=200, content={"programas_academicos":[]})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})

@router.get("/programa_academico/{id}")
async def getProgramaAcademico(id: int):
    try:
        programa = ProgramaAcademico.obtener_por_id(id)
        if programa:
            return JSONResponse(status_code=200, content={"usuario": programa.to_dict()})
        else:
            return JSONResponse(status_code=404, content={"message":"Usuario no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})

@router.post("/programa_academico")
def createPrograma(nombre: Annotated[str, Form()]):
    try:
        # Validar datos de entrada
        if not nombre or nombre.strip() == "":
            return JSONResponse(
                status_code=400, 
                content={"message": "El nombre del programa académico es requerido"}
            )
        
        # Crear nuevo programa académico
        nuevo_programa_academico = ProgramaAcademico(nombre=nombre.strip())
        programa_creado = ProgramaAcademico.create(nuevo_programa_academico)
        
        return JSONResponse(
            status_code=201,content={"message": "Programa académico creado con éxito","programa_academico": programa_creado.to_dict()}
        )
            
    except ValueError as ve:
        # Manejar errores de negocio (como duplicados)
        return JSONResponse(
            status_code=409, 
            content={"message": str(ve)}
        )
    except Exception as e:
        # Manejar errores inesperados
        return JSONResponse(
            status_code=500, 
            content={"message": "Error interno del servidor"}
        )
    
@router.delete("/programa_academico/{id}")
async def deleteProgramaAcademico(id: int,access_token: str = Cookie(None)):
    try:
        #sesion = None
        #sesion = TokenManager.validar_sesion_token(access_token,["admin"])
        #if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
        programa_academico= ProgramaAcademico.obtener_por_id(id)
        if programa_academico:
            if programa_academico.delete():
                return JSONResponse(status_code=200, content={"message": "eliminado con exito"})
            else:
                return JSONResponse(status_code=200, content={"message": "error al eliminar"})
        else:
            return JSONResponse(status_code=404, content={"message":"Programa Academico no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})