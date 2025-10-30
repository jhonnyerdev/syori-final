import re
from pydantic import BaseModel, field_validator
from typing import Optional, List, Union
import psycopg2.extras
from app.models.Enumerations import EMovilidad, EModalidad
from app.services import PostgresqlConexion

class ProgramaMovilidad(BaseModel):
    id:Optional[int] = None
    nombre:str
    descripcion:Optional[str] = ""
    requisitos_generales: Optional[str] = ""
    tipo_movilidad: EMovilidad
    tipo_modalidad: EModalidad

    @staticmethod
    def obtener_por_id(id: str) -> Optional["ProgramaMovilidad"]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute("""
                SELECT id, nombre, descripcion, requisitos_generales, id_tipo_movilidad, id_tipo_modalidad
                FROM programa_movilidad
                WHERE id = %s;
            """, (id,))
            row = cursor.fetchone()
            if row:
                return ProgramaMovilidad(id=row["id"],
                                         nombre=row["nombre"],
                                         descripcion=row["descripcion"],
                                         requisitos_generales=row["requisitos_generales"],
                                         tipo_movilidad=EMovilidad(row["id"]),
                                         tipo_modalidad=EModalidad(row["id"]))
            return None
        except Exception as e:
            raise Exception(f"Error al obtener programa academico: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    @staticmethod
    def obtener_todos() -> List[dict]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute(
                "SELECT * FROM programa_movilidad;"
            )
            programas_movilidad = cursor.fetchall()
            return programas_movilidad
        except Exception as e:
            raise Exception(f"Error al obtener programas movilidad: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    @staticmethod
    def create(ProgramaMovilidad: "ProgramaMovilidad") -> List[Union[bool, str]]:
        conn = None
        try:
            # Validar con Pydantic
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            # Verificar si el usuario ya existe
            cursor.execute("SELECT id,nombre FROM programa_academico where nombre = %s", (ProgramaMovilidad.nombre))

            if cursor.fetchone():
                return [False, "Programa Academico ya existe"]
    
            # Insertar en la base de datos
            cursor.execute("INSERT INTO programa_academico (nombre) VALUES (%s)", (ProgramaMovilidad.nombre))
            conn.commit()
            return [True, ""]
        except Exception as e:
            raise Exception(f"Error al obtener usuarios: {str(e)}")
            print("Error al crear el programa academico:", e)
            return [False, str(e)]
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def delete(self) -> bool:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute("DELETE FROM programa_academico WHERE id = %s;", (self.id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error al eliminar programa academico: {str(e)}")
            return False
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)
                
    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion":self.descripcion,
            "requisitos_generales": self.requisitos_generales,
            "tipo_movilidad": self.tipo_movilidad.value,
            "tipo_modalidad": self.tipo_modalidad.value
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ProgramaMovilidad":
        return cls(**data)
    
    @field_validator('nombre')
    def validar_nombres(cls, n: str):
        # Permitimos letras, espacios, comas y letras con tildes (á, é, í, ó, ú)
        if not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚ\s,]+$', n):
            raise ValueError('Los nombres solo pueden contener letras, comas, espacios y tildes.')
        return n.lower()

