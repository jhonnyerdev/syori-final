import re
from fastapi import HTTPException
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List, Union
import psycopg2.extras
from app.models.Enumerations import EMovilidad
from app.services import  PostgresqlConexion

class Categoria_doc(BaseModel):
    id:Optional[int] = None
    nombre: str
    nombre_path:str
    tipo_movilidad: EMovilidad


    @staticmethod
    def obtener_por_id(id: str) -> Optional["Categoria_doc"]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute("SELECT * FROM Categoria_doc where id = %s;", (id,))
            row = cursor.fetchone()
            if row:
                return Categoria_doc(
                        id = row["id"],
                        nombre = row["nombre"],
                        nombre_path = row["nombre_path"],
                        tipo_movilidad = EMovilidad(row["id_tipo_movilidad"])

                )
            raise HTTPException(status_code=400,  detail="categoria no existe")
        except Exception as e:
            raise Exception(f"Error al obtener categoria: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)


    @staticmethod
    def obtener_todos(tipo_movilidad:EMovilidad= None) -> List[dict]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            query = "SELECT id,nombre,id_tipo_movilidad FROM Categoria_doc"
            params = []
            if tipo_movilidad:
                query += " WHERE id_tipo_movilidad = %s"
                params.append(str(tipo_movilidad.value))
            cursor.execute(query, params)
            categorias = cursor.fetchall()
            return categorias
        except Exception as e:
            raise Exception(f"Error al obtener categorias: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "id_tipo_movilidad": self.tipo_movilidad.value}


    @staticmethod
    def create(categoria: "Categoria_doc") -> "Categoria_doc":
        conn = None
        try:
            # Validar con Pydantic (si estás usando Pydantic, deberías validar aquí)
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
            # Verificar si el programa académico ya existe
            cursor.execute("SELECT * FROM categoria_doc WHERE nombre = %s", (categoria.nombre,))
            if cursor.fetchone():
                raise ValueError("Categoria ya existe")
    
            # Insertar en la base de datos
            cursor.execute(
                "INSERT INTO categoria_doc (nombre,nombre_path, id_tipo_movilidad) VALUES (%s,%s,%s) RETURNING id", 
                (categoria.nombre,categoria.nombre_path,categoria.tipo_movilidad.value)
            )
            resultado = cursor.fetchone()
            categoria.id = resultado['id']
            conn.commit()
            return categoria
            
        except ValueError as ve:
            # Relanzar excepciones de negocio para manejarlas en el endpoint
            raise ve
        except Exception as e:
            # Rollback en caso de error
            if conn:
                conn.rollback()
            raise Exception(f"Error al crear programa académico: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)



    ################################## VALIDACION DE LOS ATRIBUTOS ############################
    @field_validator('id')
    def validar_id(cls, i:int):
        if i <= 0:
            raise ValueError("El ID debe ser un número entero positivo.")
        return i

    @field_validator('nombre_path')
    def validar_nombre_carpeta(cls, n: str):
        # Validamos que solo contenga letras, números, espacios, guiones, guiones bajos y tildes
        if not re.match(r'^[\w\sáéíóúÁÉÍÓÚüÜñÑ-]+$', n):
            raise ValueError('El nombre de la carpeta solo puede contener letras, números, espacios, guiones, guiones bajos y tildes.')
        
        # Validamos que no comience ni termine con espacio
        if n != n.strip():
            raise ValueError('El nombre no puede comenzar ni terminar con espacios.')

        # Evitar nombres reservados en Windows (opcional, si aplica)
        nombres_reservados = {'CON', 'PRN', 'AUX', 'NUL', 'COM1', 'LPT1'}
        if n.upper() in nombres_reservados:
            raise ValueError(f'“{n}” es un nombre reservado y no puede usarse como nombre de carpeta.')

        return n.strip()

    @field_validator('tipo_movilidad')
    def validar_rol(cls, tipo_movilidad):
        if (EMovilidad(tipo_movilidad)):
            return EMovilidad(tipo_movilidad)
        raise ValueError(f"Movilidad no válido")