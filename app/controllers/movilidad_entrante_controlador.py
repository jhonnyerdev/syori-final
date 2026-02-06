# app/administrativo/routes/operativo_api_routes.py
import bcrypt
from fastapi import APIRouter, Cookie, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import JSONResponse
from app.models.ConvocatoriaModel import Convocatoria
from app.models.DocOriModel import Doc_ori
from app.models.EstudianteModel import Estudiante
from app.models.MovilidadEntranteModel import MovilidadEntrante
from app.models.PostulacionModel import Movilidad, Postulacion
from app.models.ProgramaMovilidadModel import ProgramaMovilidad
from app.models.UsuarioModel import Usuario
from app.models.DocEstudianteModel import Doc_estudiante, Doc_estudiante_incoming
from app.models.ProgramaAcademicoModel import ProgramaAcademico
from app.services import JWT
from app.services import file_system
from app.services.Bcrypt_password import verificarPassword
from app.services.JWT import TokenManager
from app.services.PostgresqlConexion import Postgresql
from fastapi import APIRouter, Request, Response, Form, Depends, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Annotated, List
from app.models.Enumerations import EEstadoConvocatoria, EEstadoDoc, EEstadoMovilidadEntrante, EEstadoPostulacion, ERol
from typing import Annotated
from datetime import datetime
from app.services.file_system import *
router = APIRouter(tags=["Movilidades Entrantes"])

@router.get("/movilidad_entrante")
async def consultar_movilidades(access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Coor_incoming,ERol.Director])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        movilidades = MovilidadEntrante.obtener_todos()
        if movilidades:
            return JSONResponse(status_code=200, content={"movilidades": movilidades})
        return JSONResponse(status_code=200, content={"movilidades":[]})
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={'message': "Error interno del servidor"})


@router.post("/movilidad_entrante")
def registrar_movilidad_entrante(
        nombre_movilidad: Annotated[str, Form()],
        nombre_estudiante: Annotated[str, Form()],
        institucion_origen: Annotated[str, Form()],
        pais_origen: Annotated[str, Form()],
        id_programa_movilidad: Annotated[str, Form()],
        access_token: str = Cookie(None)):


    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Coor_incoming])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        movilidad_entrante = MovilidadEntrante(nombre_movilidad=nombre_movilidad,
                                               nombre_estudiante=nombre_estudiante,
                                               institucion_origen=institucion_origen,
                                               pais_origen=pais_origen,
                                               estado=EEstadoMovilidadEntrante.Activa,
                                               fecha_registro = datetime.strptime(datetime.now().strftime("%Y-%m-%d"), "%Y-%m-%d").date(),
                                               path_documentos="documentos-movilidades-entrantes/"+ datetime.now().strftime("%Y")+"/"+generarNombreFolder(),
                                               Programa_movilidad=ProgramaMovilidad.obtener_por_id(int(id_programa_movilidad))
                                               )
        movilidad_creada  = MovilidadEntrante.create(movilidad_entrante)
        if movilidad_creada:
            return JSONResponse(
                status_code=201,content={"message": "Movilidad entrante creada con éxito"}
            )  
    except ValueError as ve:
        print(ve)
        return JSONResponse(
            status_code=409, 
            content={"message": str(ve)}
        )
    except Exception as e:
        print(e)
        return JSONResponse(
            status_code=500, 
            content={"message": "Error interno del servidor"}
        )

@router.post("/movilidad_entrante/documento")
async def subir_documento(    
                id_movilidad_entrante: int = Form(),
                nombre: str = Form(None),
                file: UploadFile = File(None),
                access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Coor_incoming])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        movilidad_entrante  = MovilidadEntrante.obtener_por_id(id_movilidad_entrante)
        if not movilidad_entrante:
            return JSONResponse(status_code=409,content={"message": "Movilidad entrante no encontrada"})
        if movilidad_entrante.docs_estudiante:
            for doc in movilidad_entrante.docs_estudiante:
                if (nombre==doc.nombre):
                    return JSONResponse(status_code=409,content={"message": "Documento ya existe"})
        file_name = None
        if file.size != 0:
            subruta = movilidad_entrante.path_documentos
            await validate_file(file, max_size_mb=5)
            file_name = await save_file(file=file,subRuta=subruta)
        else:
            return JSONResponse(status_code=409,content={"message": "tamaño excede 5 mb"})
        if not file_name:
            return JSONResponse(status_code=409,content={"message": "documento no creado"})
        nuevo_documento = Doc_estudiante_incoming(nombre=nombre,file_name=file_name)
        
        documento_actualizado = movilidad_entrante.agregarDocumento(documento = nuevo_documento)
        if documento_actualizado: 
            return JSONResponse(status_code=201, content={"message":"Archivo subido correctamente"})
        else:
            eliminar_documento(subRuta=subruta,filename=file_name)
            return JSONResponse(status_code=409, content={'message': "ocurrio un error"})
    except ValueError as ve:
        print(ve)
        return JSONResponse(
            status_code=409, 
            content={"message": str(ve)}
        )
    except Exception as e:
        print(str(e))
        return JSONResponse(
            status_code=500, 
            content={"message": "Error interno del servidor"}
        ) 
    
@router.get("/movilidad_entrante/documento/{id_movilidad_entrante}/{filename}")
async def descargar_documento(id_movilidad_entrante: int,
                            filename: str,
                            access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Coor_incoming,ERol.Director])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        movilidad = MovilidadEntrante.obtener_por_id(id_movilidad_entrante)
        if not movilidad:
            return JSONResponse(status_code=409,content={"message": "Movilidad no encontrada"})
        documentos = movilidad.docs_estudiante
        doc_encontrado = None
        for doc in documentos:
            if(filename ==  doc.file_name):
                doc_encontrado = doc
                break
        if doc_encontrado:
            return get_file(movilidad.path_documentos,doc_encontrado.file_name,str(Path(doc_encontrado.file_name)), download=True)
        else:
            return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={'message': str(e)})

@router.delete("/movilidad_entrante/documento/{filename}")
async def eliminar_documento(filename: str,
                                  id_movilidad_entrante: int = Form(),
                                  access_token: str = Cookie(None)):
    try:
        sesion = TokenManager.validar_sesion_token(access_token,[ERol.Coor_incoming,ERol.Director])
        if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
        movilidad= MovilidadEntrante.obtener_por_id(id_movilidad_entrante)
        if not movilidad:
            return JSONResponse(status_code=409,content={"message": "Movilidad no encontrada"})
        documentos = movilidad.docs_estudiante
        doc_encontrado = None
        for doc in documentos:
            if(filename ==  doc.file_name):
                doc_encontrado = doc
                break
        if doc_encontrado:
            eliminado_file = file_system.eliminar_documento(subRuta=movilidad.path_documentos,filename=doc_encontrado.file_name)
            if eliminado_file:
                movilidad.eliminarDocumento(doc_encontrado.file_name)
                return JSONResponse(status_code=200, content={"message": f"Archivo '{doc_encontrado.nombre}' eliminado"})
            return {"error": f"Archivo '{doc_encontrado.nombre}' no encontrado"}
        else:
            return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})

@router.post("/movilidad_entrante/estado")
async def cambiar_estado_movilidad(
                                    id_movilidad: int = Form(),
                                    accion: int = Form(),
                                    access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Coor_incoming])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        movilidad =MovilidadEntrante.obtener_por_id(id_movilidad)
        if not movilidad:
            return JSONResponse(status_code=409,content={"message": "Postulacion no encontrada"})
        if (accion == 1):
            pass
            movilidad.finalizar_movilidad()
    
        elif (accion == 2):
            pass
            movilidad.cancelar_movilidad()
        else:
            return JSONResponse(status_code=409,content={"message": "Acción no valida"})
        return JSONResponse(status_code=201,content={"message": "Movilidad actualizada con éxito"})
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={'message': str(e)})