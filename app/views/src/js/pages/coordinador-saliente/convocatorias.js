    // Clase para representar una Convocatoria
    class Convocatoria {
      constructor(id, tipoMovilidad, destino, requisitos, cupos, fechaApertura, fechaFinalizacion) {
        this.id = id;
        this.tipoMovilidad = tipoMovilidad;
        this.destino = destino;
        this.requisitos = requisitos;
        this.cupos = cupos;
        this.fechaApertura = fechaApertura;
        this.fechaFinalizacion = fechaFinalizacion;
        this.estado = 'Iniciada'; // Estados posibles: Iniciada, Finalizada, Cancelada
        this.postulaciones = []; // Lista de postulaciones asociadas a la convocatoria
      }

      // Método para finalizar la convocatoria
      finalizar() {
        if (this.postulaciones.length > 0) {
          this.estado = 'Finalizada';
          console.log(`Convocatoria ${this.id} finalizada con éxito.`);
        } else {
          this.estado = 'Cancelada';
          console.log(`No hay postulaciones para la convocatoria ${this.id}, se ha cancelado.`);
        }
      }

      // Método para registrar una postulación
      registrarPostulacion(postulacion) {
        if (this.estado === 'Iniciada') {
          this.postulaciones.push(postulacion);
          console.log(`Postulación registrada para la convocatoria ${this.id}.`);
        } else {
          console.log(`La convocatoria ${this.id} no está activa para recibir postulaciones.`);
        }
      }
    }

    // Clase para representar una Postulación
    class Postulacion {
      constructor(id, idEstudiante, documentos) {
        this.id = id;
        this.idEstudiante = idEstudiante;
        this.documentos = documentos; // Lista de documentos (ej. carta de interés, semáforo de notas, etc.)
        this.estado = 'Pendiente'; // Estados posibles: Pendiente, Aprobada, Desaprobada
      }

      // Método para aprobar una postulación
      aprobar() {
        if (this.documentos.length > 0) {
          this.estado = 'Aprobada';
        } else {
          this.estado = 'Desaprobada';
        }
      }
    }


    // Clase para representar al Coordinador Saliente
    class CoordinadorSaliente {
      constructor(id, nombre) {
        this.id = id;
        this.nombre = nombre;
        this.convocatorias = []; // Lista de convocatorias gestionadas por el coordinador
      }

      // Método para iniciar una convocatoria
      iniciarConvocatoria(id, tipoMovilidad, destino, requisitos, cupos, fechaApertura, fechaFinalizacion) {
        const convocatoria = new Convocatoria(id, tipoMovilidad, destino, requisitos, cupos, fechaApertura, fechaFinalizacion);
        this.convocatorias.push(convocatoria);
        return convocatoria;
      }
    }

    // Crear un coordinador
    const coordinador = new CoordinadorSaliente(1, "Juan Pérez");

    // Función para iniciar convocatoria desde el HTML
    function iniciarConvocatoria() {
      const id = document.getElementById("convocatoria-id").value;
      const tipoMovilidad = document.getElementById("tipo-movilidad").value;
      const destino = document.getElementById("destino").value;
      const requisitos = document.getElementById("requisitos").value.split(",");
      const cupos = parseInt(document.getElementById("cupos").value);
      const fechaApertura = document.getElementById("fecha-apertura").value;
      const fechaCierre = document.getElementById("fecha-cierre").value;

      const convocatoria = coordinador.iniciarConvocatoria(id, tipoMovilidad, destino, requisitos, cupos, fechaApertura, fechaCierre);
      actualizarConvocatorias();
    }

    // Función para registrar postulación
    function registrarPostulacion() {
      const id = document.getElementById("postulacion-id").value;
      const estudiante = document.getElementById("estudiante").value;
      const documentos = document.getElementById("documentos").value.split(",");
      const postulacion = new Postulacion(id, estudiante, documentos);

      // Seleccionamos la convocatoria donde se registrará la postulación
      const convocatoriaId = document.getElementById("convocatoria-id").value;
      const convocatoria = coordinador.convocatorias.find(c => c.id === convocatoriaId);
      
      if (convocatoria) {
        convocatoria.registrarPostulacion(postulacion);
      }
      actualizarPostulaciones();
    }

    // Función para finalizar convocatoria
    function finalizarConvocatoria() {
      const convocatoriaId = document.getElementById("convocatoria-id").value;
      const convocatoria = coordinador.convocatorias.find(c => c.id === convocatoriaId);
      if (convocatoria) {
        convocatoria.finalizar();
      }
      actualizarConvocatorias();
    }

    // Actualizar la lista de convocatorias en el HTML
    function actualizarConvocatorias() {
      const listaConvocatorias = document.getElementById("convocatorias-lista");
      listaConvocatorias.innerHTML = "";

      coordinador.convocatorias.forEach(c => {
        const li = document.createElement("li");
        li.textContent = `Convocatoria ${c.id} (${c.estado})`;
        listaConvocatorias.appendChild(li);
      });
    }

    // Actualizar la lista de postulaciones en el HTML
    function actualizarPostulaciones() {
      const listaPostulaciones = document.getElementById("postulaciones-lista");
      listaPostulaciones.innerHTML = "";

      coordinador.convocatorias.forEach(c => {
        c.postulaciones.forEach(p => {
          const li = document.createElement("li");
          li.textContent = `Postulación ${p.id} de ${p.idEstudiante} (${p.estado})`;
          listaPostulaciones.appendChild(li);
        });
      });
    }