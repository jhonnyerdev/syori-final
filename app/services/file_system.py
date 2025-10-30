# file_system.py
from datetime import datetime
import os
from pathlib import Path
import random
from typing import Tuple, Union
from fastapi import HTTPException, UploadFile
from fastapi.responses import FileResponse
import filetype
import string
# Definimos un directorio base para guardar archivos
BASE_DIR = Path("appData")
BASE_DIR.mkdir(exist_ok=True)

MIME_TYPES = {
    "pdf": ["application/pdf"], #.pdf
    "imagen": ["image/jpeg", #.jpg - .jpeg 
              "image/png", #.png
              "image/webp"],
    "json":["application/json"], #.json
    "world":["application/vnd.openxmlformats-officedocument.wordprocessingml.document", # .docx
             "application/msword"], # .doc .dot
    "excel":["application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"], # .xlsx
    "diapositiva":["application/vnd.openxmlformats-officedocument.presentationml.presentation"] # .pptx
}
MIME_ALL_ACCEPTS = ["application/pdf","image/jpeg",
            "image/png", #.png
            "image/webp","application/json", #.json
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document", # .docx
            "application/msword", # .doc .dot
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", # .xlsx
            "application/vnd.openxmlformats-officedocument.presentationml.presentation"]# .pptx

async def validate_file(file: UploadFile, max_size_mb: int = 10, expected_type: str = None) -> None:
    # 1️⃣ Validar tamaño
    file.file.seek(0, 2)  # mover puntero al final
    size_bytes = file.file.tell()
    file.file.seek(0)  # resetear puntero

    if size_bytes > max_size_mb * 1024 * 1024:
        raise HTTPException(400, f"Archivo excede el límite de {max_size_mb}MB")

    # 2️⃣ Detectar tipo real
    sample = await file.read(2048)
    file.file.seek(0)  # resetear puntero

    kind = filetype.guess(sample)
    if not kind:
        raise HTTPException(400, "No se pudo determinar el tipo del archivo")
    if (expected_type):
        allowed_mimes = MIME_TYPES.get(expected_type, [])
    else:
        allowed_mimes = MIME_ALL_ACCEPTS
    if kind.mime not in allowed_mimes:
        raise HTTPException(
            400,
            f"Formato {kind.mime} no permitido,  Permitidos: ({allowed_mimes})"
        )
    
async def save_file(file: UploadFile, subRuta:str, filenamecustom = None) -> str:
    _, ext = os.path.splitext(file.filename)
    if filenamecustom:
        x,_= os.path.splitext(filenamecustom)
        filename = x + ext
    else:
        filename = generarNombreArchivo()+ ext
    path = BASE_DIR / subRuta
    os.makedirs(path, exist_ok=True)
    full_path = BASE_DIR / subRuta / filename
    if filenamecustom:
        eliminar_documento(subRuta,filenamecustom)
    if os.path.exists(full_path):
        raise HTTPException(
            status_code=409,  # 409 Conflict
            detail=f"El archivo '{filename}' ya existe en el destino."
        )
    # ✅ leer en chunks para evitar problemas con archivos grandes
    with open(full_path, "wb") as f:
        while chunk := await file.read(1024 * 1024):  # lee de a 1MB
            f.write(chunk)
    # Resetear puntero para poder reutilizar el archivo
    await file.seek(0)
    return str(filename)


def eliminar_documento(subRuta:str,filename: str) -> bool:
    file_path = BASE_DIR / subRuta / filename
    if file_path.exists():
        file_path.unlink()
        return True
    return False


#async def replace_file(old_filename: str, new_file: UploadFile, new_filename: Union[str, None] = None) -> str:
#    """
#    Reemplaza un archivo existente con uno nuevo.
#    """
#    delete_file(old_filename)
#    return await save_file(new_file, new_filename or old_filename)




def get_file(subRuta: str,filename:str,filenamedownload:str, download: bool = False) -> FileResponse:
    """
    Recupera un archivo del sistema de archivos.
    - Si download=True, fuerza la descarga del archivo.
    - Si download=False, intenta mostrarlo en el navegador.
    """
    file_path = BASE_DIR / subRuta / filename
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    
    # Determinar el media type basado en la extensión
    media_type = get_media_type(file_path)
    
    if download:
        # Forzar descarga
        return FileResponse(
            path=file_path,
            filename=filenamedownload+Path(file_path).suffix.lower(),
            media_type='application/octet-stream'
        )
    else:
        # Intentar mostrar en navegador
        return FileResponse(
            path=file_path,
            media_type=media_type
        )

def get_media_type(filename: str) -> str:
    """
    Determina el media type basado en la extensión del archivo
    """
    extension = Path(filename).suffix.lower()
    
    media_types = {
        '.pdf': 'application/pdf',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.webp': 'image/webp',
        '.gif': 'image/gif',
        '.json': 'application/json',
        '.txt': 'text/plain',
        '.html': 'text/html',
        '.doc': 'application/msword',
        '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    }
    
    return media_types.get(extension, 'application/octet-stream')


def generarNombreArchivo()-> str:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S") # fecha y segundos del dia 'yyyyMMdd-HHmmss'
    length = 4 #tamaño letras aleatoreas ejemplo: dfcx
    random_str = ''.join(random.choices(string.ascii_lowercase, k=length))
    return f"{timestamp}-{random_str}"

def generarNombreFolder()-> str:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S") # fecha y segundos del dia 'yyyyMMdd-HHmmss'
    length = 1 #tamaño letras aleatoreas ejemplo: a
    random_str = ''.join(random.choices(string.ascii_lowercase, k=length))
    return f"{timestamp}-{random_str}"