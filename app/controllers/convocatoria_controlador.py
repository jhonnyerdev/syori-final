# app/administrativo/routes/operativo_api_routes.py
import bcrypt
from fastapi import APIRouter, Cookie, Depends, HTTPException
from fastapi.responses import JSONResponse
from app.models.ConvocatoriaModel import Convocatoria
from app.models.ProgramaMovilidadModel import ProgramaMovilidad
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
from app.models.Enumerations import EEstadoConvocatoria, ERol
from typing import Annotated
from datetime import datetime
router = APIRouter(tags=["Convocatorias"])

@router.get("/convocatoria")
async def consultar_convocatorias(access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing,ERol.Director])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        convocatorias = Convocatoria.obtener_todos()
        if convocatorias:
            return JSONResponse(status_code=200, content={"convocatorias": convocatorias})
        return JSONResponse(status_code=200, content={"convocatorias":[]})
    
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={'message': "Error interno del servidor"})

@router.get("/convocatoria/{id}")
async def consultar_convocatoria(id: int,access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing,ERol.Director])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        convocatoria = Convocatoria.obtener_por_id(id)
        if convocatoria:
            return JSONResponse(status_code=200, content={"convocatoria": convocatoria.to_dict()}) 
        return JSONResponse(status_code=404, content={"message":"convocatoria no encontrado"})
    
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={'message': "Error interno del servidor"})

@router.post("/convocatoria")
async def iniciar_convocatoria(
    nombre: Annotated[str, Form()],
    descripcion: Annotated[str, Form()],
    requisitos_especificos: Annotated[str, Form()],
    cupos_disponibles: Annotated[int, Form()],
    fecha_extemporanea: Annotated[str, Form()],
    id_programa_movilidad: Annotated[int, Form()],access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        # Obtener el programa de movilidad
        programa_movilidad = ProgramaMovilidad.obtener_por_id(id_programa_movilidad)
        # Crear la nueva convocatoria
        nueva_convocatoria = Convocatoria(
            nombre=nombre,
            descripcion=descripcion,
            requisitos_especificos=requisitos_especificos,
            cupos_disponibles=cupos_disponibles,
            fecha_extemporanea= datetime.strptime(fecha_extemporanea, "%Y-%m-%d").date(),
            fecha_registro=datetime.strptime(datetime.now().strftime("%Y-%m-%d"), "%Y-%m-%d").date(),
            estado=EEstadoConvocatoria.Activa,
            programa_movilidad=programa_movilidad)
        
        convocatoria_creada = Convocatoria.iniciar(nueva_convocatoria)
        return JSONResponse(status_code=201,
            content={"message": "Convocatoria creada con éxito",
                     "convocatoria": convocatoria_creada.to_dict()
                     })

    except ValueError as ve:
        return JSONResponse(status_code=409,content={"message": str(ve)})
    
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500,content={"message": "Error interno del servidor"})
    

@router.delete("/convocatoria/{id}")
async def finalizar_convocatoria(id: int,access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing,ERol.Director])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        convocatoria = Convocatoria.obtener_por_id(id)
        if convocatoria:
            finalizada  = convocatoria.finalizar()
            if finalizada:
                return JSONResponse(status_code=200, content={"message": "Se ha finalizado con éxito"}) 
        return JSONResponse(status_code=404, content={"message":"convocatoria no encontrado"})
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={'message': "Error interno del servidor"})
#@router.delete("/programa_academico/{id}")
#async def deleteProgramaAcademico(id: int,access_token: str = Cookie(None)):
#    try:
#        #sesion = None
#        #sesion = TokenManager.validar_sesion_token(access_token,["admin"])
#        #if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
#        programa_academico= ProgramaAcademico.obtener_por_id(id)
#        if programa_academico:
#            if programa_academico.delete():
#                return JSONResponse(status_code=200, content={"message": "eliminado con exito"})
#            else:
#                return JSONResponse(status_code=200, content={"message": "error al eliminar"})
#        else:
#            return JSONResponse(status_code=404, content={"message":"Programa Academico no encontrado"})
#    except Exception as e:
#        return JSONResponse(status_code=500, content={'message': str(e)})