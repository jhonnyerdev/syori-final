-- ###################### INSERTS PARA EL FUNCIONAMIENTO CORRECTO ############################

INSERT INTO rol (id,nombre) VALUES 
(1,'administrador'),
(2,'estudiante'),
(3,'coor_outgoing'),
(4,'coor_incoming'),
(5,'director');

-- PRIMER USUARIO ADMINISTRADOR - SE RECOMIENDA AL PRIMER INICIO DESDE EL DASHBOARD CAMBIAR LA CONTRASEÑA
INSERT INTO usuario (email,password,estado,id_rol)
VALUES 
    ('admin@udi.edu.co', -- email = admin@udi.edu.co
    '$2b$12$jBCFGSo/4MVHUK7S5rIn6eHSBZvPFz4seNXYgJ0acCIvPiSN7Fdlq', -- password = 123
    true,
    1 );
 
INSERT INTO Tipo_movilidad (id,nombre) VALUES 
(1,'outgoing'), 
(2,'incoming'); 

INSERT INTO Tipo_modalidad (id,nombre) VALUES 
(1,'presencial'), 
(2,'remoto'), 
(3,'virtual');

INSERT INTO Categoria_doc(nombre,nombre_path,id_tipo_movilidad) VALUES 
('general','general',1), 
('general','general',2); 

INSERT INTO sede (id,nombre) VALUES
(1,'bucaramanga'),
(2,'barrancabermeja'),
(3,'san gil');


--################################## INSERTS Reales #################################
INSERT  INTO Programa_academico (nombre) VALUES
('administración de empresas'),
('comunicación social'),
('derecho'),
('diseño gráfico'),
('diseño industrial'),
('ingenierías civil'),
('ingenierías electrónica'),
('ingenierías industrial'),
('ingenierías de sistemas'),
('mecatrónica'),
('negocios internacionales'),
('psicología');
 
--########################################################################################
-- ################################ INSERTS DE PRUEBA ####################################
INSERT INTO programa_movilidad (nombre,descripcion,requisitos_generales,id_tipo_movilidad,id_tipo_modalidad)
VALUES ('Intercambio Presencial','bla bla','4 niveles de ingles, 8 semestre',1,1),
       ('Intercambio Beca parcial','bla bla','4 niveles de ingles, 8 semestre',1,1),
        ('Practicas Internacionales','bla bla','4 niveles de ingles, 8 semestre',1,2),
        ('Intercambio','bla bla','4 niveles de ingles, 8 semestre',1,3);

INSERT INTO Convocatoria (nombre, descripcion, cupos_disponibles, requisitos_especificos, fecha_extemporanea, fecha_registro, estado, id_programa_movilidad)
VALUES
('Convocatoria Movilidad Estudiantil 2023', 'Programa de intercambio estudiantil para universidades asociadas en Europa y América del Norte.', 2,'tener visa americana', '2023-11-30', '2023-09-15', 'activa', 1),
('Programa de Pasantías Internacionales', 'Oportunidad de realizar pasantías en empresas líderes del sector tecnológico.' , 2,  'tener menos de 22 años','2023-10-15', '2023-08-20', 'activa', 2),
('Intercambio Cultural Asia-Pacífico', 'Programa de intercambio cultural con universidades de Japón, Corea y Australia.', 2, NULL,  '2023-07-30', '2023-05-10', 'finalizada', 3);

--##############################################################################

-- usuarios para probar
INSERT INTO usuario (email,password,estado,id_rol)
VALUES 
    -- Coordinador Outgoing
    ('outgoing@udi.edu.co',
    '$2b$12$jBCFGSo/4MVHUK7S5rIn6eHSBZvPFz4seNXYgJ0acCIvPiSN7Fdlq', -- password = 123
    true,
    3 ),
    -- Coordinador Incoming
    ('incoming@udi.edu.co',
    '$2b$12$jBCFGSo/4MVHUK7S5rIn6eHSBZvPFz4seNXYgJ0acCIvPiSN7Fdlq', -- password = 123
    true,
    4 ),
    -- Director
    ('director@udi.edu.co', 
    '$2b$12$jBCFGSo/4MVHUK7S5rIn6eHSBZvPFz4seNXYgJ0acCIvPiSN7Fdlq', -- password = 123
    true,
    5 );
