from pydantic import BaseModel
from typing import Optional

from app.models.DocOriModel import Doc_ori
from app.models.Enumerations import EEstadoDoc

class Doc_estudiante(BaseModel):
    estado: EEstadoDoc
    file_name: str = None
    motivo_rechazo: Optional[str] = None
    doc_ori: Doc_ori

    def to_dict(self):
        return {
            "id_doc_ori": self.doc_ori.id,
            "file_name": self.file_name,
            "estado":self.estado.value,
            "motivo_rechazo": self.motivo_rechazo
            }
    

class Doc_estudiante_incoming(BaseModel):
    nombre: str
    file_name: str

    def to_dict(self):
        return {
            "nombre": self.nombre,
            "file_name": self.file_name
            }