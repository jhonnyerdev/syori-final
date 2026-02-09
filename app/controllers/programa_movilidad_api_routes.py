# app/controllers/programa_movilidad_api_routes.py
from fastapi import APIRouter, Cookie
from fastapi.responses import JSONResponse
from app.models.Enumerations import EModalidad, EMovilidad, ERol
from app.models.ProgramaMovilidadModel import ProgramaMovilidad
from app.services.JWT import TokenManager
from fastapi import APIRouter, Form
from fastapi.responses import JSONResponse
from typing import Annotated
from typing import Annotated
#-------------------------------------------------------------------------------------------------------------#  
router = APIRouter(tags=["Programas de Movilidad"])
#-------------------------------------------------------------------------------------------------------------#  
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
#-------------------------------------------------------------------------------------------------------------#  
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
#-------------------------------------------------------------------------------------------------------------#  
@router.post("/programa_movilidad")
def createPrograma(
        nombre: Annotated[str, Form()],
        descripcion: Annotated[str, Form()],
        requisitos: Annotated[str, Form()],
        id_movilidad: Annotated[int, Form()],
        id_modalidad: Annotated[int, Form()]):
    try:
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
#-------------------------------------------------------------------------------------------------------------#  
@router.delete("/programa_movilidad/{id}")
async def deleteProgramaMovilidad(id: int,access_token: str = Cookie(None)):
    try:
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