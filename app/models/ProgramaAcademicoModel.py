import re
from pydantic import BaseModel, field_validator
from typing import Optional, List, Union
import psycopg2.extras
from app.services import PostgresqlConexion

class ProgramaAcademico(BaseModel):
    id:Optional[int] = None
    nombre:str
    
    @staticmethod
    def obtener_por_id(id: str) -> Optional["ProgramaAcademico"]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute("""
                SELECT id, nombre
                FROM programa_academico
                WHERE id = %s;
            """, (id,))
            row = cursor.fetchone()
            if row:
                return ProgramaAcademico.from_dict(row)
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
                "SELECT * FROM programa_academico;"
            )
            usuarios = cursor.fetchall()
            return usuarios
        except Exception as e:
            raise Exception(f"Error al obtener usuarios: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    @staticmethod
    def create(programaAcademico: "ProgramaAcademico") -> "ProgramaAcademico":
        conn = None
        try:
            # Validar con Pydantic (si estás usando Pydantic, deberías validar aquí)
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
            # Verificar si el programa académico ya existe
            cursor.execute("SELECT * FROM programa_academico WHERE nombre = %s", (programaAcademico.nombre,))
            
            if cursor.fetchone():
                raise ValueError("Programa Academico ya existe")
    
            # Insertar en la base de datos
            cursor.execute(
                "INSERT INTO programa_academico (nombre) VALUES (%s) RETURNING id", 
                (programaAcademico.nombre,)
            )
            programaAcademico.id = cursor.fetchone()["id"]
            conn.commit()
            return programaAcademico
            
        except ValueError as ve:
            raise ve
        except Exception as e:
            if conn:
                conn.rollback()
            raise Exception(f"Error al crear programa académico: {str(e)}")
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
            "nombre": self.nombre
        }
    @classmethod
    def from_dict(cls, data: dict) -> "ProgramaAcademico":
        return cls(**data)
    
    @field_validator('nombre')
    def validar_nombres(cls, n: str):
        # Permitimos letras, espacios, comas y letras con tildes (á, é, í, ó, ú)
        if not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚ\s,]+$', n):
            raise ValueError('Los nombres solo pueden contener letras, comas, espacios y tildes.')
        return n.lower()

