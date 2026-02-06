from enum import Enum

class ERol(Enum):
    Administrador = 1
    Estudiante = 2
    Coor_outgoing = 3
    Coor_incoming = 4
    Director = 5
    @classmethod
    def list(cls):
        return [{"id": rol.value, "nombre": rol.name} for rol in cls]

class EUEstado(Enum):
    Habilitado = True
    Inhabilitado = False
    @classmethod
    def list(cls):
        return [{"value": x.value} for x in cls]

class EMovilidad(Enum):
    Outgoing = 1
    Incoming = 2
    @classmethod
    def list(cls):
        return [{"id": modalidad.value, "nombre": modalidad.name} for modalidad in cls]

class ESede(Enum):
    Bucaramanga = 1
    Barrancabermeja = 2
    San_gil  = 3
    @classmethod
    def list(cls):
        return [{"id": sede.value, "nombre": sede.name} for sede in cls]

class EModalidad(Enum):
    Presencial = 1
    Remoto = 2
    Virtual = 3 
    
    @classmethod
    def list(cls):
        return [{"id": modalidad.value, "nombre": modalidad.name} for modalidad in cls]

class EEstadoConvocatoria(Enum):
    Activa = "activa"
    Cancelada = "cancelada"
    Finalizada  = "finalizada"
    @classmethod
    def list(cls):
        return [{"value": x.value} for x in cls]
    
class EEstadoPostulacion(Enum):
    Documentar = "documentar"
    Postulado = "postulado"
    Cancelado = "cancelado"
    Aceptado  = "aceptado"
    Rechazado  = "rechazado"
    @classmethod
    def list(cls):
        return [{"value": x.value} for x in cls]
    
class EEstadoMovilidad(Enum):
    Documentar = "documentar"
    Enviado = "enviado"
    Realizacion = "realizacion"
    Cancelado = "cancelada"
    Finalizada  = "finalizada"

    @classmethod
    def list(cls):
        return [{"value": x.value} for x in cls]
    
class EEstadoMovilidadEntrante(Enum):
    Activa = "activa"
    Cancelada = "cancelada"
    Finalizada  = "finalizada"

    @classmethod
    def list(cls):
        return [{"value": x.value} for x in cls]

class EEstadoDoc(Enum):
    Vacio = "vacio"
    Subido = "subido"
    Aceptado  = "aceptado"
    Rechazado  = "rechazado"
    @classmethod
    def list(cls):
        return [{"value": x.value} for x in cls]