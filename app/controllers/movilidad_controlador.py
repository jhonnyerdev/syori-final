# app/administrativo/routes/operativo_api_routes.py
import json
import bcrypt
from fastapi import APIRouter, Cookie, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import JSONResponse
from app.models.ConvocatoriaModel import Convocatoria
from app.models.DocOriModel import Doc_ori
from app.models.EstudianteModel import Estudiante
from app.models.PostulacionModel import Movilidad, Postulacion
from app.models.ProgramaMovilidadModel import ProgramaMovilidad
from app.models.UsuarioModel import Usuario
from app.models.DocEstudianteModel import Doc_estudiante
from app.models.ProgramaAcademicoModel import ProgramaAcademico
from app.services import JWT
from app.services.Bcrypt_password import verificarPassword
from app.services.JWT import TokenManager
from app.services.PostgresqlConexion import Postgresql
from fastapi import APIRouter, Request, Response, Form, Depends, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Annotated, List
from app.models.Enumerations import EEstadoConvocatoria, EEstadoDoc, EEstadoPostulacion, ERol
from typing import Annotated
from datetime import datetime
from app.services.file_system import *
router = APIRouter(tags=["Movilidades"])

@router.get("/movilidad/id")
async def consultar_movilidades(access_token: str = Cookie(None),
                                  id = int):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing,ERol.Director])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        movilidad = Movilidad.obtener_por_id(id)
        if movilidad:
            return JSONResponse(status_code=200, content={"movilidad": movilidad.to_dict()})
        return JSONResponse(status_code=200, content={"movilidad":None})
    
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={'message': "Error interno del servidor"})

@router.get("/movilidad")
async def consultar_movilidades(access_token: str = Cookie(None),
                                  id_convocatoria: int = Query()):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing,ERol.Director])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        #movilidades = Postulacion.obtener_postulacion_por_id(id_convocatoria)
        movilidades = Movilidad.obtener_todos(id_convocatoria)
        if movilidades:
            return JSONResponse(status_code=200, content={"movilidades": movilidades})
        return JSONResponse(status_code=200, content={"movilidades":[]})
    
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={'message': "Error interno del servidor"})

@router.post("/movilidad/asignar_doc")
async def asignar_documento(
    id_movilidad: int = Form(),
    id_doc_ori: int = Form(),
    access_token: str = Cookie(None)):
    # Validar sesión y permisos
    sesion = TokenManager.validar_sesion_token(access_token, [ERol.Coor_outgoing, ERol.Coor_incoming])
    if not sesion[0]:  
        return JSONResponse(status_code=401, content={"message": sesion[1]})
    
    try:
        # Verificar que existe la postulación
        movilidad = Movilidad.obtener_por_id(id_movilidad)
        if not movilidad:
            return JSONResponse(status_code=409, content={"message": "No hay movilidad"})
        
        # Obtener el documento original
        doc_ori = Doc_ori.obtener_por_id(id_doc_ori)
        if not doc_ori:
            return JSONResponse(status_code=409, content={"message": "Tipo de documento no encontrado"})
        
        # Crear el objeto Doc_estudiante con estado inicial "Subido"
        nuevo_documento = Doc_estudiante(
            estado=EEstadoDoc.Vacio,
            doc_ori=doc_ori
        )
        # Llamar al método para asignar el documento
        documento_asignado = Movilidad.asignarDocumento(
            id_movilidad=movilidad.id, 
            documento=nuevo_documento
        )
        if documento_asignado: 
            return JSONResponse(
                status_code=201, 
                content={"message": "Documento asignado correctamente"}
            )
        else:
            return JSONResponse(
                status_code=409, 
                content={'message': "Ocurrió un error al asignar el documento"}
            )
            
    except ValueError as ve:
        print(str(ve))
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
    




@router.post("/movilidad/subir-archivo")
async def subir_archivo(    
                id_doc_ori: int = Form(),
                file: UploadFile = File(None),
                access_token: str = Cookie(None)):
    
    
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Estudiante,])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    
    try:
        postulacion  = Postulacion.obtener_por_identificacion_usuario(sesion[1].get("id"))
        if not postulacion:
            return JSONResponse(status_code=409,content={"message": "No hay postulación"})

        movilidad =  Movilidad.obtener_por_postulacion(str(postulacion["id_postulacion"]))

        
        if not movilidad:
            return JSONResponse(status_code=409,content={"message": "No hay movilidad"})
        
        encontrado = False
        s_json = (
        movilidad.c.replace("'", '"').replace("None", "null"))
        docs = json.loads(s_json)
        for doc in docs:

            if (id_doc_ori==doc["id_doc_ori"]):
                encontrado = True
                break
        
        if not encontrado:
            return JSONResponse(status_code=409,content={"message": "Documento no encontrado"})
        file_name = None
        
        if file.size != 0:
            subruta = postulacion["path_documentos"]
            await validate_file(file, max_size_mb=5)
            if doc["file_name"]:
                file_name = await save_file(file=file,subRuta=subruta,filenamecustom=doc["file_name"])
            else:
                file_name = await save_file(file=file,subRuta=subruta)
        else:
            return JSONResponse(status_code=409,content={"message": "tamaño excede 5 mb"})
        if not file_name:
            return JSONResponse(status_code=409,content={"message": "documento no creado"})
        nuevo_documento = Doc_estudiante(estado = EEstadoDoc.Subido,
                                         file_name=file_name,
                                         motivo_rechazo="",
                                         doc_ori=Doc_ori.obtener_por_id(doc["id_doc_ori"]))
        
        documento_actualizado = Movilidad.actualizarDocumento(id_movilidad = movilidad.id,documento = nuevo_documento)
        #documento_actualizado = Postulacion.actualizarDocumento(id_postulacion = postulacion["id_postulacion"],documento = nuevo_documento)
        if documento_actualizado: 
            return JSONResponse(status_code=201, content={"message":"Archivo subido correctamente"})
        else:
            eliminar_documento(subRuta=subruta,filename=file_name)
            return JSONResponse(status_code=409, content={'message': "ocurrio un error"})
    except ValueError as ve:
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

@router.get("/movilidad/download/{id}/{id_doc_ori}")
async def descargar_archivo(id: int,
                            id_doc_ori: int,
                            access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Estudiante,ERol.Coor_outgoing, ERol.Director])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        postulacion = Postulacion.obtener_por_id(id)
        if not postulacion:
            return JSONResponse(status_code=409,content={"message": "Postulacion no encontrada"})
  
        movilidad =  Movilidad.obtener_por_postulacion(postulacion["id"])
        if not movilidad:
            return JSONResponse(status_code=409,content={"message": "No hay movilidad"})
        
        s_json = (
        movilidad.c.replace("'", '"').replace("None", "null"))
        docs = json.loads(s_json)
        
        xdoc = None
        for doc in docs:
            if(int(doc["id_doc_ori"]) == id_doc_ori and doc["file_name"]):
                xdoc=doc 
                break
        if xdoc:
            if xdoc["file_name"]:
                return get_file(postulacion["path_documentos"],xdoc["file_name"],str(Path(xdoc["file_name"])), download=True)
            
            return JSONResponse(status_code=404, content={"message":"Este documento no es descargable no tiene plantilla"})
        else:
            return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={'message': str(e)})


@router.post("/movilidad/evaluar_doc")
async def evaluar_documento(
                id_movilidad: int = Form(),    
                id_doc_ori: int = Form(),
                motivo_rechazo: str = Form(None),
                access_token: str = Cookie(None)):
    
    
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Coor_outgoing,ERol.Coor_incoming])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    
    try:
        
        movilidad =  Movilidad.obtener_por_id(id_movilidad)
        if not movilidad:
            return JSONResponse(status_code=409,content={"message": "No hay movilidad"})
        s_json = (
        movilidad.c.replace("'", '"').replace("None", "null"))
        docs = json.loads(s_json)
        
        for doc in docs:
            if(id_doc_ori == doc["id_doc_ori"]):
                if (not doc["file_name"]):
                    return JSONResponse(status_code=409,content={"message": "Documento vacio"})
                doc_estudiante =  Doc_estudiante(estado=EEstadoDoc(doc["estado"]),
                                                 file_name=doc["file_name"],
                                                 motivo_rechazo=doc["motivo_rechazo"],
                                                 doc_ori=Doc_ori.obtener_por_id(doc["id_doc_ori"])
                                                 )
                break
        if not doc_estudiante:
            return JSONResponse(status_code=409,content={"message": "Documento no encontrado"})
        
        if (not motivo_rechazo):
            # proceso aceptar documento
            if (doc_estudiante.estado in [EEstadoDoc.Subido,EEstadoDoc.Rechazado]):
                doc_estudiante.estado = EEstadoDoc.Aceptado
                doc_estudiante.motivo_rechazo = None
            else:
                return JSONResponse(status_code=409,content={"message": "Este documento no se puede aceptar"})
        else:
            # proceso rechazar documento
            if (doc_estudiante.estado in [EEstadoDoc.Subido,EEstadoDoc.Aceptado]):
                doc_estudiante.estado = EEstadoDoc.Rechazado
                if not motivo_rechazo: return JSONResponse(status_code=409,content={"message": "No se incluyo el motivo de rechazo"})
                doc_estudiante.motivo_rechazo = motivo_rechazo
            else:
                return JSONResponse(status_code=409,content={"message": "Este documento no se puede rechazar"})
        documento_actualizado = Movilidad.actualizarDocumento(id_movilidad = movilidad.id,documento = doc_estudiante)
        if documento_actualizado: 
            return JSONResponse(status_code=201, content={"message":"Archivo evaluado correctamente"})
        else:
            return JSONResponse(status_code=409, content={'message': "ocurrio un error"})
    except ValueError as ve:
        print(str(ve))
        return JSONResponse(
            status_code=409, 
            content={"message": "ocurrio un error"}
        )
    except Exception as e:
        print(str(e))
        return JSONResponse(
            status_code=500, 
            content={"message": "Error interno del servidor"}
        )

@router.post("/movilidad/estado")
async def cambiar_estado_movilidad(
                                    id_movilidad: int = Form(),
                                    accion: int = Form(),
                                    access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Coor_outgoing])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        movilidad = Movilidad.obtener_por_id(id_movilidad)
        if not movilidad:
            return JSONResponse(status_code=409,content={"message": "Postulacion no encontrada"})
        if (accion == 1):
            pass
            movilidad.enviar_movilidad()
    
        elif (accion == 2):
            pass
            movilidad.realizar_movilidad()

        elif (accion == 3):
            pass
            movilidad.finalizar_movilidad()

        elif (accion == 4):
            movilidad.cancelar_movilidad()
        else:
            return JSONResponse(status_code=409,content={"message": "Acción no valida"})
        return JSONResponse(status_code=201,content={"message": "Movilidad actualizada con éxito"})
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={'message': str(e)})
