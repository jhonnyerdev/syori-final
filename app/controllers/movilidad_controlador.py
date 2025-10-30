# app/administrativo/routes/operativo_api_routes.py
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
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        movilidad = Movilidad.obtener_por_id(id)
        if movilidad:
            return JSONResponse(status_code=200, content={"movilidad": movilidad.to_dict()})
        return JSONResponse(status_code=200, content={"movilidad":None})
    
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={'message': "Error interno del servidor"})

#@router.get("/movilidad")
#async def consultar_movilidades(access_token: str = Cookie(None),
#                                  id_convocatoria: int = Query()):
#    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
#    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
#    try:
#        postulacion = Postulacion.obtener_por_id()
#        movilidades = Movilidad.obtener_todos(id_convocatoria)
#        if movilidades:
#            return JSONResponse(status_code=200, content={"movilidades": movilidades})
#        return JSONResponse(status_code=200, content={"movilidades":[]})
#    
#    except Exception as e:
#        print(e)
#        return JSONResponse(status_code=500, content={'message': "Error interno del servidor"})

#@router.post("/movilidad")
#def postular_estudiante(
#    id_convocatoria : int = Form(...),
#    identificacion: int = Form(...),
#    institucion: str = Form(...),
#    pais: str = Form(...),
#    documentos: str = Form(...),access_token: str = Cookie(None)):
#    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
#    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
#    try:
#        print(id_convocatoria)
#        print(identificacion)
#        print(institucion)
#        print(pais)
#        print(documentos)
#        documentos_list = [int(x) for x in documentos.split(",")]
#        convocatoria = Convocatoria.obtener_por_id(id_convocatoria)
#        if not convocatoria:
#            return JSONResponse(status_code=409,content={"message": "Convocatoria no existe"})
#        
#        estudiante = Estudiante.obtener_estudiante_por_id(identificacion)
#        if not estudiante:
#               return JSONResponse(status_code=409,content={"message": "Estudiante no existe"})
#        
#        listDocumentos = []
#        for i in documentos_list:
#            doc_ori = Doc_ori.obtener_por_id(i)
#            if not doc_ori:
#                return JSONResponse(status_code=409,content={"message": "documento no existe"})
#            nuevo_doc = Doc_estudiante(estado=EEstadoDoc.Vacio,doc_ori=doc_ori)
#            listDocumentos.append(nuevo_doc)
#        #Crear nueva movilidad
#        nueva_postulacion  = Movilidad(estudiante= estudiante,
#                                        pais_destino = pais,
#                                        institucion_destino= institucion,
#                                        estado = EEstadoPostulacion.Documentar,
#                                        fecha_registro =  datetime.strptime(datetime.now().strftime("%Y-%m-%d"), "%Y-%m-%d").date(),
#                                        path_documentos = "documentos-estudiantes/"+ datetime.now().strftime("%Y")+"/"+str(convocatoria.id)+str(estudiante.identificacion),
#                                        docs_estudiante = listDocumentos)
#        estudiantePostulado = convocatoria.postular_estudiante(nueva_postulacion)
#        if estudiantePostulado:
#            return JSONResponse(
#                status_code=201,content={"message": "Postulación creada con éxito"}
#            )
#            
#    except ValueError as ve:
#        # Manejar errores de negocio (como duplicados)
#        return JSONResponse(
#            status_code=409, 
#            content={"message": str(ve)}
#        )
#    except Exception as e:
#        # Manejar errores inesperados
#        print(e)
#        return JSONResponse(
#            status_code=500, 
#            content={"message": "Error interno del servidor"}
#        )
#
#
#@router.post("/movilidad/subir-archivo")
#async def subir_archivo(    
#                id_doc_ori: int = Form(),
#                file: UploadFile = File(None),
#                access_token: str = Cookie(None)):
#    
#    
#    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Estudiante,])
#    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
#    
#    try:
#        movilidad  = Movilidad.obtener_por_identificacion_usuario(sesion[1].get("id"))
#        if not movilidad:
#            return JSONResponse(status_code=409,content={"message": "No hay postulación"})
#        encontrado = False
#        for doc in movilidad["docs_estudiante"]:
#            if (id_doc_ori==doc["id_doc_ori"]):
#                encontrado = True
#                break
#        if not encontrado:
#            return JSONResponse(status_code=409,content={"message": "Documento no encontrado"})
#        file_name = None
#        if file.size != 0:
#            subruta = movilidad["path_documentos"]
#            await validate_file(file, max_size_mb=5)
#            if doc["file_name"]:
#                file_name = await save_file(file=file,subRuta=subruta,filenamecustom=doc["file_name"])
#            else:
#                file_name = await save_file(file=file,subRuta=subruta)
#        else:
#            return JSONResponse(status_code=409,content={"message": "tamaño excede 5 mb"})
#        if not file_name:
#            return JSONResponse(status_code=409,content={"message": "documento no creado"})
#        nuevo_documento = Doc_estudiante(estado = EEstadoDoc.Subido,
#                                         file_name=file_name,
#                                         motivo_rechazo="",
#                                         doc_ori=Doc_ori.obtener_por_id(doc["id_doc_ori"]))
#        documento_actualizado = Movilidad.actualizarDocumento(id_postulacion = movilidad["id_postulacion"],documento = nuevo_documento)
#        if documento_actualizado: 
#            return JSONResponse(status_code=201, content={"message":"Archivo subido correctamente"})
#        else:
#            eliminar_documento(subRuta=subruta,filename=file_name)
#            return JSONResponse(status_code=409, content={'message': "ocurrio un error"})
#    except ValueError as ve:
#        return JSONResponse(
#            status_code=409, 
#            content={"message": str(ve)}
#        )
#    except Exception as e:
#        print(str(e))
#        return JSONResponse(
#            status_code=500, 
#            content={"message": "Error interno del servidor"}
#        )
#
#
#
#@router.post("/movilidad/evaluar_doc")
#async def aceptar_archivo(
#                id_postulacion: int = Form(),    
#                id_doc_ori: int = Form(),
#                motivo_rechazo: str = Form(None),
#                access_token: str = Cookie(None)):
#    
#    
#    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Coor_outgoing,ERol.Coor_incoming])
#    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
#    
#    try:
#        movilidad  = Movilidad.obtener_por_id(id_postulacion)
#        if not movilidad:
#            return JSONResponse(status_code=409,content={"message": "No hay postulación"})
#        doc_estudiante = None
#        for doc in movilidad["docs_estudiante"]:
#            if (id_doc_ori==doc["id_doc_ori"]):
#                doc_estudiante =  Doc_estudiante(estado=EEstadoDoc(doc["estado"]),
#                                                 file_name=doc["file_name"],
#                                                 motivo_rechazo=doc["motivo_rechazo"],
#                                                 doc_ori=Doc_ori.obtener_por_id(doc["id_doc_ori"])
#                                                 )
#                break
#        if not doc_estudiante:
#            return JSONResponse(status_code=409,content={"message": "Documento no encontrado"})
#        
#        if (not motivo_rechazo):
#            # proceso aceptar documento
#            if (doc_estudiante.estado in [EEstadoDoc.Subido,EEstadoDoc.Rechazado]):
#                doc_estudiante.estado = EEstadoDoc.Aceptado
#            else:
#                return JSONResponse(status_code=409,content={"message": "Este documento no se puede aceptar"})
#        else:
#            # proceso rechazar documento
#            if (doc_estudiante.estado in [EEstadoDoc.Subido,EEstadoDoc.Aceptado]):
#                doc_estudiante.estado = EEstadoDoc.Rechazado
#                if not motivo_rechazo: return JSONResponse(status_code=409,content={"message": "No se incluyo el motivo de rechazo"})
#                doc_estudiante.motivo_rechazo = motivo_rechazo
#            else:
#                return JSONResponse(status_code=409,content={"message": "Este documento no se puede rechazar"})
#        documento_actualizado = Movilidad.actualizarDocumento(id_postulacion = movilidad["id"],documento = doc_estudiante)
#        if documento_actualizado: 
#            return JSONResponse(status_code=201, content={"message":"Archivo evaluado correctamente"})
#        else:
#            return JSONResponse(status_code=409, content={'message': "ocurrio un error"})
#    except ValueError as ve:
#        print(str(ve))
#        return JSONResponse(
#            status_code=409, 
#            content={"message": "ocurrio un error"}
#        )
#    except Exception as e:
#        print(str(e))
#        return JSONResponse(
#            status_code=500, 
#            content={"message": "Error interno del servidor"}
#        )
#
#
#
#
#@router.get("/movilidad/download/{id}/{id_doc_ori}")
#async def descargar_archivo(id: int,
#                            id_doc_ori: int,
#                            access_token: str = Cookie(None)):
#    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Estudiante,ERol.Coor_outgoing])
#    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
#    try:
#        movilidad = Movilidad.obtener_por_id(id)
#        if not movilidad:
#            return JSONResponse(status_code=409,content={"message": "Movilidad no encontrada"})
#        documentos = movilidad["docs_estudiante"]
#
#        xdoc = None
#        for doc in documentos:
#            if(int(doc["id_doc_ori"]) == id_doc_ori and doc["file_name"]):
#                xdoc=doc 
#                break
#        if xdoc:
#            if xdoc["file_name"]:
#                return get_file(movilidad["path_documentos"],xdoc["file_name"],str(Path(xdoc["file_name"])), download=True)
#            
#            return JSONResponse(status_code=404, content={"message":"Este documento no es descargable no tiene plantilla"})
#        else:
#            return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
#    except Exception as e:
#        print(e)
#        return JSONResponse(status_code=500, content={'message': str(e)})
#    
#
#@router.post("/movilidad/estado")
#async def cambiar_estado_postulacion(id: int,
#                                     accion: int,
#                            access_token: str = Cookie(None)):
#    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Estudiante,ERol.Coor_outgoing])
#    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
#    try:
#        movilidad = Movilidad.obtener_postulacion_por_id(id)
#        if not movilidad:
#            return JSONResponse(status_code=409,content={"message": "Movilidad no encontrada"})
#        if (accion == 1):
#            movilidad.aceptar_postulacion()
#        elif (accion == 2):
#            movilidad.postular_postulacion()
#        elif (accion == 3):
#            movilidad.cancelar_postulacion()
#        elif (accion == 3):
#            movilidad.rechazar_postulacion()
#        else:
#            return JSONResponse(status_code=409,content={"message": "No se realizaron cambios"})
#        return JSONResponse(status_code=201,content={"message": "Postulación actualizada con éxito"})
#    except Exception as e:
#        print(e)
#        return JSONResponse(status_code=500, content={'message': str(e)})
##@router.get("/convocatoria/{id}")
##async def consultar_convocatoria(id: int):
##    try:
##        convocatoria = Convocatoria.obtener_por_id(id)
##        if convocatoria:
##            return JSONResponse(status_code=200, content={"convocatoria": convocatoria.to_dict()}) 
##        return JSONResponse(status_code=404, content={"message":"convocatoria no encontrado"})
##    
##    except Exception as e:
##        print(e)
##        return JSONResponse(status_code=500, content={'message': "Error interno del servidor"})
##
##@router.post("/convocatoria")
##async def iniciar_convocatoria(
##    nombre: Annotated[str, Form()],
##    descripcion: Annotated[str, Form()],
##    requisitos_especificos: Annotated[str, Form()],
##    cupos_disponibles: Annotated[int, Form()],
##    fecha_extemporanea: Annotated[str, Form()],
##    id_programa_movilidad: Annotated[int, Form()]):
##
##    try:
##        # Obtener el programa de movilidad
##        programa_movilidad = ProgramaMovilidad.obtener_por_id(id_programa_movilidad)
##        # Crear la nueva convocatoria
##        nueva_convocatoria = Convocatoria(
##            nombre=nombre,
##            descripcion=descripcion,
##            requisitos_especificos=requisitos_especificos,
##            cupos_disponibles=cupos_disponibles,
##            fecha_extemporanea= datetime.strptime(fecha_extemporanea, "%Y-%m-%d").date(),
##            fecha_registro=datetime.strptime(datetime.now().strftime("%Y-%m-%d"), "%Y-%m-%d").date(),
##            estado=EEstadoConvocatoria.Activa,
##            programa_movilidad=programa_movilidad)
##        
##        convocatoria_creada = Convocatoria.iniciar(nueva_convocatoria)
##        return JSONResponse(status_code=201,
##            content={"message": "Convocatoria creada con éxito",
##                     "convocatoria": convocatoria_creada.to_dict()
##                     })
##
##    except ValueError as ve:
##        return JSONResponse(status_code=409,content={"message": str(ve)})
##    
##    except Exception as e:
##        print(e)
##        return JSONResponse(status_code=500,content={"message": "Error interno del servidor"})
##    
###@router.delete("/programa_academico/{id}")
###async def deleteProgramaAcademico(id: int,access_token: str = Cookie(None)):
###    try:
###        #sesion = None
###        #sesion = TokenManager.validar_sesion_token(access_token,["admin"])
###        #if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
###        programa_academico= ProgramaAcademico.obtener_por_id(id)
###        if programa_academico:
###            if programa_academico.delete():
###                return JSONResponse(status_code=200, content={"message": "eliminado con exito"})
###            else:
###                return JSONResponse(status_code=200, content={"message": "error al eliminar"})
###        else:
###            return JSONResponse(status_code=404, content={"message":"Programa Academico no encontrado"})
###    except Exception as e:
###        return JSONResponse(status_code=500, content={'message': str(e)})