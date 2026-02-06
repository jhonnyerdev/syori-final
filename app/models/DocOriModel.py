import re
from fastapi import HTTPException
from pydantic import BaseModel,  field_validator
from typing import Optional, List
from app.models.Categoria_doc import *
from app.services import  PostgresqlConexion

class Doc_ori(BaseModel):
    id:Optional[int] = None
    nombre: str
    descripcion: str
    file_name:Optional[str] = "" #nombre que contendra el archivo 
    categoria: Categoria_doc
    
    @staticmethod
    def obtener_por_id(id: int) -> Optional["Doc_ori"]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute("SELECT id,nombre,descripcion,file_name,id_categoria FROM doc_ori where id = %s;", (str(id),))
            row = cursor.fetchone()
            if row:
                return Doc_ori(
                    id=row["id"],
                    nombre=row["nombre"],
                    descripcion=row["descripcion"],
                    file_name=row["file_name"],
                    categoria= Categoria_doc.obtener_por_id(row["id_categoria"])
                    )
            return None

        except Exception as e:
            raise HTTPException(f"Error al obtener documento: {str(e)}")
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
                "SELECT * FROM doc_ori;"
            )
            documentos = cursor.fetchall()
            return documentos
        except Exception as e:
            raise Exception(f"Error al obtener documentos: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)


    @staticmethod
    def obtener_select(tipo_movilidad:EMovilidad) -> List[dict]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute(
                """select d.id id, d.nombre nombre,d.file_name file_name, c.id id_categoria 
                    from 
                    doc_ori d,
                        categoria_doc c
                    where d.id_categoria = c.id AND c.id_tipo_movilidad = %s
                    ;""", (str(tipo_movilidad.value))
            )
            documentos = cursor.fetchall()
            return documentos
        except Exception as e:
            raise Exception(f"Error al obtener documentos: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    @staticmethod
    def create(documento: "Doc_ori") -> "Doc_ori":
        conn = None
        try:
            # Validar con Pydantic
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            # Verificar si el usuario ya existe
            cursor.execute("SELECT id FROM doc_ori WHERE file_name = %s",
                           (documento.file_name,))
            if cursor.fetchone():
                return [False, "Documento ya existente"]
            # Insertar en la base de datos
            cursor.execute("""
                INSERT INTO doc_ori(nombre, descripcion, file_name, id_categoria) 
                VALUES (%s, %s, %s, %s) RETURNING id
            """, (
                documento.nombre,
                documento.descripcion,
                documento.file_name,
                documento.categoria.id
            ))
            resultado = cursor.fetchone()
            documento.id = resultado['id']
            conn.commit()
            return documento
        except Exception as e:
            print("Error al registrar documento:", e)
            return None
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def delete(self) -> bool:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute("DELETE FROM doc_ori WHERE id = %s;", (self.id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error al eliminar doc_ori: {str(e)}")
            return False
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "file_name": self.file_name,
            "id_categoria": self.categoria.id
            }

    @field_validator('id')
    def validar_id(cls, i:int):
        if i <= 0:
            raise ValueError("El ID debe ser un número entero positivo.")
        return i

    @field_validator('nombre')
    def validar_nombres(cls, n: str):
        # Permitimos letras, espacios, comas, números y letras con tildes
        if not re.match(r'^[a-zA-Z0-9áéíóúÁÉÍÓÚ\s,]+$', n):
            raise ValueError('El nombre solo puede contener letras, números, comas, espacios y tildes.')
        return n.lower()
