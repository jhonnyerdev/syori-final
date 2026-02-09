# app/controllers/doc_ori_controlador.py
import json
import re
from fastapi import APIRouter, Cookie, File, UploadFile
from fastapi.responses import JSONResponse
from app.models import Categoria_doc
from app.models.Enumerations import EMovilidad, ERol
from app.models.MovilidadModel import Movilidad
from app.models.PostulacionModel import Postulacion
from app.models.DocOriModel import Doc_ori
from app.models.Categoria_doc import Categoria_doc
from app.services.JWT import TokenManager
from fastapi import APIRouter, Form
from fastapi.responses import JSONResponse
from typing import Annotated
from unidecode import unidecode
from app.services.file_system import *
#-------------------------------------------------------------------------------------------------------------#
router = APIRouter(tags=["Documentación ORI"])
#-------------------------------------------------------------------------------------------------------------#
@router.get("/doc_ori")
async def obtener_todos(access_token: str = Cookie(None),):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        documentos = Doc_ori.obtener_todos()
        if documentos:
            return JSONResponse(status_code=200, content={"documentos": documentos})
        else:
            return JSONResponse(status_code=200, content={"documentos":[]})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#
@router.get("/doc_ori_select_outgoing")
async def obtener_todos(access_token: str = Cookie(None),):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        documentos = Doc_ori.obtener_select(EMovilidad.Outgoing)
        if documentos:
            return JSONResponse(status_code=200, content={"documentos": documentos})
        else:
            return JSONResponse(status_code=200, content={"documentos":[]})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#
@router.get("/doc_ori/{id}")
async def obtener_por_id(id: int):
    try:
        documento= Doc_ori.obtener_por_id(id)
        if documento:
            return JSONResponse(status_code=200, content={"documento": documento.to_dict()})
        else:
            return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#
@router.get("/doc_ori/download/{id}")
async def descargar_archivo(id: int,access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        documento = Doc_ori.obtener_por_id(id)
        if documento:
            if documento.file_name:
                subRuta =  f"documentos-ori/{documento.categoria.tipo_movilidad.name}/{documento.categoria.nombre_path}"
                return get_file(subRuta,documento.file_name,formatear_nombre_archivo(documento.nombre), download=True)
            return JSONResponse(status_code=404, content={"message":"Este documento no es descargable no tiene plantilla"})
        else:
            return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#
@router.get("/doc_ori/postulacion-download/{id}")
async def descargar_archivo(id: int,access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Estudiante,ERol.Coor_outgoing,ERol.Director])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        if ERol(sesion[1].get("rol")) == ERol.Estudiante:
            encontrado = False
            postulacion = Postulacion.obtener_por_identificacion_usuario(sesion[1].get("id"))
            if not postulacion:
                return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
            for doc in postulacion["docs_estudiante"]:
                if (doc["id_doc_ori"] == id):
                    encontrado = True
                    break
            if not encontrado:
                return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
        documento = Doc_ori.obtener_por_id(id)
        if documento:
            if documento.file_name:
                subRuta =  f"documentos-ori/{documento.categoria.tipo_movilidad.name}/{documento.categoria.nombre_path}"
                return get_file(subRuta,documento.file_name,formatear_nombre_archivo(documento.nombre), download=True)
            return JSONResponse(status_code=404, content={"message":"Este documento no es descargable no tiene plantilla"})
        else:
            return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#
@router.get("/doc_ori/movilidad-download/{id}")
async def descargar_archivo(id: int,access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Estudiante,ERol.Coor_outgoing,ERol.Director])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        if ERol(sesion[1].get("rol")) == ERol.Estudiante:
            encontrado = False
            postulacion = Postulacion.obtener_por_identificacion_usuario(sesion[1].get("id"))
            if not postulacion:
                return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
            movilidad =  Movilidad.obtener_por_postulacion(id_postulacion=postulacion["id_postulacion"])
            if not movilidad:
                return JSONResponse(status_code=409,content={"message": "No hay movilidad"})
            s_json = (
            movilidad.c.replace("'", '"').replace("None", "null"))
            docs = json.loads(s_json)    
            for doc in docs:
                if (doc["id_doc_ori"] == id):
                    encontrado = True
                    break
            if not encontrado:
                return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
        documento = Doc_ori.obtener_por_id(id)
        if documento:
            if documento.file_name:
                subRuta =  f"documentos-ori/{documento.categoria.tipo_movilidad.name}/{documento.categoria.nombre_path}"
                return get_file(subRuta,documento.file_name,formatear_nombre_archivo(documento.nombre), download=True)
            return JSONResponse(status_code=404, content={"message":"Este documento no es descargable no tiene plantilla"})
        else:
            return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#
@router.post("/doc_ori")
async def create(nombre: Annotated[str, Form()],
                        descripcion: str = Form(""),   
                        id_categoria: int = Form(),
                        file: UploadFile = File(None),
                        access_token: str = Cookie(None),
                        ):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        categoria = Categoria_doc.obtener_por_id(id_categoria)
        if not categoria:
             return JSONResponse(status_code=404, content={"message":"Categoria no existe"})
        print(file.size)
        if file.size != 0:
            print(2.1)
            subruta = f"documentos-ori/{categoria.tipo_movilidad.name}/{categoria.nombre_path}"
            await validate_file(file, max_size_mb=5)
            file_name = await save_file(file=file,subRuta=subruta)
        else:
            file_name = None
        nuevo_documento = Doc_ori(nombre = nombre,
                                           descripcion= descripcion,
                                           file_name= file_name,
                                           categoria=categoria)
        documento_creado = Doc_ori.create(nuevo_documento)
        if documento_creado: 
            return JSONResponse(status_code=201, content={"message":"Archivo subido correctamente", "documento": documento_creado.to_dict()})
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
#-------------------------------------------------------------------------------------------------------------#
@router.delete("/doc_ori/{id}")
async def eliminar_documento_ori(id: int):
        documento = Doc_ori.obtener_por_id(id)
        if documento:
            subRuta = f"documentos-ori/{documento.categoria.tipo_movilidad.name}/{documento.categoria.nombre_path}"
            if documento.delete():
                eliminado = eliminar_documento(subRuta=subRuta,filename=documento.file_name)
                if eliminado:
                    return JSONResponse(status_code=200, content={"message": f"Archivo '{documento.file_name}' eliminado"})
            return {"error": f"Archivo '{documento.file_name}' no encontrado"}
        else:
            return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
#-------------------------------------------------------------------------------------------------------------#
@router.put("/replace/{old_filename}")
async def replace_file_endpoint(old_filename: str, new_file: UploadFile = File(...)):
    ruta = await replace_file(old_filename, new_file)
    return {"message": f"Archivo '{old_filename}' reemplazado", "path": ruta}
#-------------------------------------------------------------------------------------------------------------#
@router.get("/doc_ori/view/{id}")
async def descargar_archivo(id: int):
    try:
        documento = Doc_ori.obtener_por_id(id)
        if documento:
            subRuta =  f"documentos-ori/{documento.categoria.tipo_movilidad.name}/{documento.categoria.nombre_path}"
            return get_file(subRuta,documento.file_name,formatear_nombre_archivo(documento.nombre), download=False)
        else:
            return JSONResponse(status_code=404, content={"message":"Documento no encontrado"})
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#
@router.get("/categoria_doc")
async def obtener_todas_categorias(access_token: str = Cookie(None),):
    #sesion = TokenManager.validar_sesion_token(access_token,["admin"])
    #if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        categorias = Categoria_doc.obtener_todos()
        if categorias:
            return JSONResponse(status_code=200, content={"categorias": categorias})
        else:
            return JSONResponse(status_code=200, content={"categorias":[]})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#
@router.post("/categoria_doc")
def crear_categoria_doc(nombre: Annotated[str, Form()],
                        id_tipo_movilidad: Annotated[int, Form()]):
    try:
        # Validar datos de entrada
        if not nombre or nombre.strip() == "":
            return JSONResponse(
                status_code=400, 
                content={"message": "El nombre del programa académico es requerido"})
        nuevo_programa_academico = Categoria_doc(nombre=nombre,nombre_path = generarNombreFolder(), tipo_movilidad= EMovilidad(id_tipo_movilidad))
        programa_creado = Categoria_doc.create(nuevo_programa_academico)
        return JSONResponse(
            status_code=201, 
            content={
                "message": "Categoria creado con éxito",
                "programa_academico": programa_creado.to_dict()
            }
        )
    except ValueError as ve:
        return JSONResponse(
            status_code=409, 
            content={"message": str(ve)})
    except Exception as e:
        return JSONResponse(
            status_code=500, 
            content={"message": "Error interno del servidor"+str(e)})
#-------------------------------------------------------------------------------------------------------------#
@router.get("/categoria_doc/outgoing")
async def obtener_categorias_outgoing(access_token: str = Cookie(None),):
    try:
        categorias = Categoria_doc.obtener_todos(EMovilidad.Outgoing)
        if categorias:
            return JSONResponse(status_code=200, content={"categorias": categorias})
        else:
            return JSONResponse(status_code=200, content={"categorias":[]})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})    
    
@router.get("/categoria_doc/incoming")
async def obtener_categorias_incoming(access_token: str = Cookie(None),):
    try:
        categorias = Categoria_doc.obtener_todos(EMovilidad.Incoming)
        if categorias:
            return JSONResponse(status_code=200, content={"categorias": categorias})
        else:
            return JSONResponse(status_code=200, content={"categorias":[]})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})    
#-------------------------------------------------------------------------------------------------------------#
def formatear_nombre_archivo(nombre: str) -> str:
    """
    Convierte un texto a un formato seguro para nombres de archivo:
    - Sin tildes
    - Minúsculas
    - Espacios y caracteres no válidos → guión bajo
    """
    # Quitar tildes y acentos
    nombre = unidecode(nombre)
    # Pasar a minúsculas
    nombre = nombre.lower()
    # Reemplazar cualquier carácter no alfanumérico por guión bajo
    nombre = re.sub(r'[^a-z0-9]+', '_', nombre)
    # Quitar guiones bajos al inicio o final
    nombre = nombre.strip('_')
    return nombre