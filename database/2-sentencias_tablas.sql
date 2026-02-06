------------------------------------------------------------------
------------- INFORMACION DE LOS USUARIOS Y ESTUDIANTES ----------

CREATE TABLE rol (
    id INT PRIMARY KEY,
    nombre VARCHAR(15) UNIQUE NOT NULL
);

CREATE TABLE usuario (
    id SERIAL PRIMARY KEY,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(64) NOT NULL,
    estado BOOLEAN NOT NULL,
    id_rol INT NOT NULL,
    FOREIGN KEY (id_rol) REFERENCES rol(id)
);

CREATE TABLE sede (
    id INT PRIMARY KEY,
    nombre VARCHAR(20) UNIQUE NOT NULL
);

CREATE TABLE programa_academico (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE estudiante (
    identificacion INT PRIMARY KEY,
    nombres VARCHAR(50) NOT NULL,
    apellidos VARCHAR(50) NOT NULL,
    direccion VARCHAR(100) NULL,
    celular VARCHAR(15) NULL,
    celular_emergencia VARCHAR(15) null,
    id_usuario INT NOT NULL UNIQUE,
    id_sede INT NULL,
    id_programa_academico INT NULL,
    FOREIGN KEY (id_usuario) REFERENCES usuario(id),
    FOREIGN KEY (id_sede) REFERENCES sede(id),
    FOREIGN KEY (id_programa_academico) REFERENCES programa_academico(id)
);
------------------------------------------------------------------
-------------- Informacion Documentos - Plantillas ---------------

CREATE TABLE Tipo_movilidad (
    id INT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL -- outgoing / incoming
);

CREATE TABLE Categoria_doc (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    nombre_path VARCHAR(20) NOT NULL,
    id_tipo_movilidad INT NOT NULL,
    FOREIGN KEY (id_tipo_movilidad) REFERENCES Tipo_movilidad(id)
);

CREATE TABLE Doc_ori (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    file_name VARCHAR(255) NULL UNIQUE,
    id_categoria INT NOT NULL,
    FOREIGN KEY (id_categoria) REFERENCES Categoria_doc(id)
);

--------------------------------------------------------------------------
--------- Informacion convocatorias y programas de movilidad  ------------

CREATE TABLE Tipo_modalidad (
    id INT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL -- presencial / remoto / virtual
);

CREATE TABLE Programa_movilidad (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    descripcion TEXT NULL,
    requisitos_generales TEXT NULL,
    id_tipo_movilidad INT NOT NULL, -- incoming / outgoing
    id_tipo_modalidad INT NOT NULL
);

CREATE TABLE Convocatoria(
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    descripcion TEXT NULL,
    requisitos_especificos TEXT NULL,
    cupos_disponibles INT NULL,
    fecha_extemporanea DATE NOT NULL,
    fecha_registro DATE NOT NULL,
    estado VARCHAR(11) NOT NULL,
    id_programa_movilidad INT NOT NULL,
    FOREIGN KEY (id_programa_movilidad) REFERENCES Programa_movilidad(id)
);
--------------------------------------------------------------------------
--------------- Informacion del proceso de  postulacion  -----------------

CREATE TABLE Postulacion(
    id SERIAL PRIMARY KEY,
    pais_destino VARCHAR(50) NOT NULL,
    institucion_destino VARCHAR(100) NOT NULL,
    estado VARCHAR(11) NOT NULL,
    fecha_registro DATE NOT NULL,
    path_documentos VARCHAR(60) NOT NULL UNIQUE,
    docs_estudiante JSON NOT NULL,
    id_convocatoria INT NOT NULL,
    identificacion_estudiante INT NOT NULL,

    FOREIGN KEY (id_convocatoria) REFERENCES Convocatoria(id),
    FOREIGN KEY (identificacion_estudiante) REFERENCES Estudiante(identificacion)
);
--------------------------------------------------------------------------
--------- Informacion del proceso de  movilidad saliente  ----------------

CREATE TABLE Movilidad(
    id SERIAL PRIMARY KEY,
    estado VARCHAR(13) NOT NULL,
    fecha_registro DATE NOT NULL,
    fecha_finalizacion DATE NULL,
    id_postulacion INT NOT NULL,
    docs_estudiante JSON NULL,
    FOREIGN KEY (id_postulacion) REFERENCES Postulacion(id)
);

--------------------------------------------------------------------------
--------- Informacion del proceso de  movilidad entrante  ----------------
CREATE TABLE Movilidad_entrante(
    id SERIAL PRIMARY KEY,
    nombre_movilidad VARCHAR(50) NOT NULL,
    nombre_estudiante VARCHAR(60) NOT NULL,
    estado VARCHAR(13) NOT NULL,
    institucion_origen VARCHAR(50) NOT NULL,
    pais_origen VARCHAR(25) NOT NULL,
    fecha_registro DATE NOT NULL,
    fecha_finalizacion DATE NULL,
    path_documentos VARCHAR(60) NOT NULL UNIQUE,
    docs_estudiante JSON NULL,
    id_programa_movilidad INT NOT NULL,
    FOREIGN KEY (id_programa_movilidad) REFERENCES Programa_movilidad(id)
);