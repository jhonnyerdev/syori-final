//---------------------- variables globales compartidas ----------------------//
var loaderSpinner = document.getElementById("loaderSpinner");
let filaSeleccionada = false;
var idSeleccionado = false;
//---------------------- funciones de utilidad comun ----------------------//
function buscarNombreMovilidad(id) {
  const x = movilidadesData.find((r) => r.id === id);
  return x ? x.nombre : "Movilidad no encontrado";
}
function buscarNombreModalidad(id) {
  const x = modalidadesData.find((r) => r.id === id);
  return x ? x.nombre : "Modalidad no encontrado";
}
function seleccionarFila(row) {
  var cells = false;
  if (filaSeleccionada) {
    filaSeleccionada.classList.remove("selectedCell");
    if (filaSeleccionada === row) {
      filaSeleccionada = false;
      idSeleccionado = false;
      return;
    }
  }
  filaSeleccionada = row;
  cells = filaSeleccionada.getElementsByTagName("td");
  idSeleccionado = cells[0].innerHTML;
  filaSeleccionada.classList.add("selectedCell");
}
function capitalizarTexto(str) {
  return str
    .split(" ") // Divide el texto en palabras
    .map((word) => {
      // Capitaliza la primera letra y convierte el resto a minúsculas
      return word.charAt(0).toUpperCase() + word.slice(1).toLowerCase();
    })
    .join(" "); // Vuelve a juntar las palabras con un espacio
}
//--------------------------------------------------------------------------//

async function getProgramasAcademicos() {
  try {
    const response = await fetch("/api/programa_movilidad");
    if (!response.ok)
      throw new Error("Error al obtener los programas Academicos");
    const data = await response.json();
    // Oculta la tabla visualmente
    const tablaBody = document.querySelector("#tablaProgramasAcademicos tbody");

    tablaBody.innerHTML = "";
    if (
      data.programas_movilidades &&
      Array.isArray(data.programas_movilidades) &&
      data.programas_movilidades.length > 0
    ) {
      data.programas_movilidades.forEach((programa) => {
        const fila = document.createElement("tr");
        fila.innerHTML = `
            <td style="display:none;">${programa.id}</td>
            <td style="text-transform: capitalize;">${programa.nombre}</td>
            <td style="max-width: 300px;word-wrap: break-word;white-space: normal;">${programa.descripcion}</td>
            <td style="max-width: 300px;word-wrap: break-word;white-space: normal;">${programa.requisitos_generales}</td>
             <td style="text-transform: capitalize;">${buscarNombreMovilidad(programa.id_tipo_movilidad)}</td>
             <td style="text-transform: capitalize;">${buscarNombreModalidad(programa.id_tipo_modalidad)}</td>
           
          `;
        fila.addEventListener("click", function () {
          seleccionarFila(fila);
        });
        tablaBody.appendChild(fila);
      });
    } else {
      const fila = document.createElement("tr");
      fila.innerHTML = `<td colspan="4">No hay programas registrados</td>`;
      tablaBody.appendChild(fila);
    }
    document.querySelector(".table-responsive").style.opacity = "1";
    loaderSpinner.style.visibility = "hidden";
  } catch (error) {
    Swal.fire({
      type: "error",
      type: "error",
      title: "Error",
      text: "Ocurrió un error al cargar programas de movilidad",
    });
    loaderSpinner.style.visibility = "hidden";
  }
}

async function eliminar() {
  if (!idSeleccionado) {
    Swal.fire({
      title: "Seleccionar",
      text: "Columna no seleccionada",
      type: "question",
    });
    return;
  }
  const result = await Swal.fire({
    title: "¿Estás seguro?",
    text: "No hay vuelta atrás",
    type: "warning",
    showCancelButton: true,
    confirmButtonColor: "#3085d6",
    cancelButtonColor: "#d33",
    confirmButtonText: "Sí, eliminar",
  });
  if (!result.value) {
    return;
  }
  try {
    const response = await fetch(`/api/programa_academico/${idSeleccionado}`, {
      method: "DELETE",
      headers: { "Content-Type": "application/json" },
    });

    if (response.ok) {
      filaSeleccionada.remove();
      await Swal.fire({
        type: "success",
        title: "Eliminado",
        text: "Programa Academico eliminado con éxito",
        timer: 2000,
        showConfirmButton: false,
      });
      filaSeleccionada = false;
      idSeleccionado = false;
    } else {
      console.log("Fallo la eliminación con status:", response.status);
      throw new Error("No se pudo eliminar el usuario");
    }
  } catch (error) {
    console.error("Error al eliminar usuario:", error);
    await Swal.fire({
      type: "error",
      title: "Error",
      text: "Ocurrió un error al eliminar el usuario",
    });
    filaSeleccionada = false;
    idSeleccionado = false;
  }
}

document
  .getElementById("agregarProgramaAcademico")
  .addEventListener("submit", async function (event) {
    event.preventDefault(); // Evita el comportamiento predeterminado del formulario

    // Crear el objeto FormData desde el formulario
    const formData = new FormData(event.target);
    // Llamar a la función para crear el programa académico con el FormData
    await crearProgramaAcademico(formData);
    $("#exampleModalCenter").modal("hide");
  });

async function crearProgramaAcademico(formData) {
  try {
    const response = await fetch("/api/programa_academico/", {
      method: "POST",
      body: formData,
      redirect: "follow",
    });

    const data = await response.json();

    if (!response.ok) {
      Swal.fire({
        type: "error", // Cambiado de "type" a "icon"
        title: "Error",
        text: data.message || "Error al crear el programa académico",
      });
      return; // Importante: salir de la función si hay error
    }

    // Si la creación es exitosa, agregar el nuevo programa a la tabla
    const tablaBody = document.querySelector("#tablaProgramasAcademicos tbody");
    
    // Verificar si la tabla existe
    if (!tablaBody) {
      console.warn("No se encontró la tabla para agregar el programa académico");
    } else {
      const fila = document.createElement("tr");
      fila.innerHTML = `
        <td style="display:none;">${data.programa_academico.id}</td>
        <td style="text-transform: capitalize;">${data.programa_academico.nombre}</td>
      `;
      
      // Agregar evento de click si es necesario
      if (typeof seleccionarFila === "function") {
        fila.addEventListener("click", function () {
          seleccionarFila(fila);
        });
      }
      
      tablaBody.appendChild(fila);
    }

    Swal.fire({
      type: "success", // Cambiado de "type" a "icon"
      title: "Programa creado",
      text: data.message || "El programa académico se ha creado exitosamente.",
    });

  } catch (error) {
    console.error("Error al crear programa académico:", error);
    Swal.fire({
      type: "error",
      title: "Error",
      text: "Ocurrió un error al crear el programa académico. Por favor, intente nuevamente.",
    });
  }
}

const inputNombre = document.getElementById("nombre");
// Evento para actualizar el texto mientras escribes
inputNombre.addEventListener("input", function () {
  // Capitaliza la primera letra de cada palabra
  inputNombre.value = capitalizarTexto(inputNombre.value);
});
getProgramasAcademicos();
