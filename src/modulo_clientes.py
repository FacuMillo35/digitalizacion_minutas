from PyQt6.QtWidgets import QMessageBox, QTableWidgetItem
import mysql.connector


def guardar_cliente(ventana):
    nombre = ventana.txt_nombre.text().strip()
    apellido = ventana.txt_apellido.text().strip()
    dni = ventana.txt_dni.text().strip()
    domicilio = ventana.txt_domicilio.text().strip()
    estado_civil = ventana.cmb_estado_civil.currentText().strip()

    if not hasattr(ventana, "datos_conyuge_temp"):
        ventana.datos_conyuge_temp = {"nombre": None, "nupcias": None, "dni": None}

    # Validación de campos obligatorios principales
    campos_obligatorios = {
        "Nombre": nombre,
        "Apellido": apellido,
        "DNI": dni,
        "Domicilio": domicilio,
        "Estado Civil": estado_civil,
    }

    faltantes = [campo for campo, valor in campos_obligatorios.items() if not valor]

    es_casado = estado_civil in ["Casado", "Casada", "Casado/a"]

    if es_casado:
        conyuge = (ventana.datos_conyuge_temp.get("nombre") or "").strip()
        dni_conyuge = (ventana.datos_conyuge_temp.get("dni") or "").strip()
        nupcias = (ventana.datos_conyuge_temp.get("nupcias") or "").strip()
        if nupcias == "-":
            nupcias = ""

        if not conyuge:
            faltantes.append("Nombre y Apellido del Cónyuge")
        if not dni_conyuge:
            faltantes.append("DNI del Cónyuge")
        if not nupcias:
            faltantes.append("Nupcias")
    else:
        conyuge = None
        dni_conyuge = None
        nupcias = None

    if faltantes:
        lista_errores = "\n• ".join(faltantes)
        QMessageBox.warning(
            ventana,
            "Campos obligatorios incompletos",
            f"Debe completar todos los campos antes de guardar el cliente:\n\n• {lista_errores}",
        )
        return

    conexion = None
    try:
        conexion = mysql.connector.connect(
            host="localhost", user="root", password="admin123", database="proyecto_final_bd"
        )
        cursor = conexion.cursor()

        query = """INSERT INTO personas 
                   (nombre, apellido, dni, domicilio, estado_civil, nombre_conyuge, nupcias, dni_conyuge) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
        valores = (nombre, apellido, dni, domicilio, estado_civil, conyuge, nupcias, dni_conyuge)

        cursor.execute(query, valores)
        conexion.commit()

        QMessageBox.information(
            ventana,
            "Registro exitoso",
            f"El cliente {nombre} {apellido} fue registrado con éxito.",
        )

        ventana.txt_nombre.clear()
        ventana.txt_apellido.clear()
        ventana.txt_dni.clear()
        ventana.txt_domicilio.clear()
        ventana.cmb_estado_civil.setCurrentIndex(0)

        ventana.datos_conyuge_temp = {"nombre": None, "nupcias": None, "dni": None}

        # Refrescamos listas en Minutas y la tabla de Clientes
        ventana.cargar_combos_minutas()
        cargar_tabla_clientes(ventana)

    except mysql.connector.Error as error:
        QMessageBox.critical(
            ventana,
            "Error de base de datos",
            f"No se pudo guardar el cliente:\n{error}",
        )
    finally:
        if conexion and conexion.is_connected():
            cursor.close()
            conexion.close()


def cargar_tabla_clientes(ventana):
    if not hasattr(ventana, "tbl_clientes"):
        return

    conexion = None
    try:
        conexion = mysql.connector.connect(
            host="localhost", user="root", password="admin123", database="proyecto_final_bd"
        )
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT id_persona, apellido, nombre, dni, domicilio, estado_civil
            FROM personas
            ORDER BY id_persona DESC
        """)
        registros = cursor.fetchall()

        tabla = ventana.tbl_clientes
        tabla.setRowCount(0)
        tabla.setColumnCount(6)
        tabla.setHorizontalHeaderLabels(["ID", "Apellido", "Nombre", "DNI", "Domicilio", "Estado Civil"])

        for fila_idx, fila_datos in enumerate(registros):
            tabla.insertRow(fila_idx)
            for col_idx, valor in enumerate(fila_datos):
                texto = "" if valor is None else str(valor)
                tabla.setItem(fila_idx, col_idx, QTableWidgetItem(texto))

        tabla.resizeColumnsToContents()

    except mysql.connector.Error as error:
        QMessageBox.critical(
            ventana,
            "Error al cargar clientes",
            f"No se pudo obtener la lista de clientes:\n{error}",
        )
    finally:
        if conexion and conexion.is_connected():
            cursor.close()
            conexion.close()


def eliminar_cliente(ventana, id_persona):
    if not id_persona:
        QMessageBox.warning(
            ventana,
            "Selección requerida",
            "Seleccione un cliente de la lista antes de eliminar.",
        )
        return

    confirmacion = QMessageBox.question(
        ventana,
        "Confirmar eliminación",
        "¿Está seguro de que desea eliminar este cliente? Esta acción no se puede deshacer.",
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No,
    )

    if confirmacion != QMessageBox.StandardButton.Yes:
        return

    conexion = None
    try:
        conexion = mysql.connector.connect(
            host="localhost", user="root", password="admin123", database="proyecto_final_bd"
        )
        cursor = conexion.cursor()

        cursor.execute("DELETE FROM personas WHERE id_persona = %s", (id_persona,))
        conexion.commit()

        QMessageBox.information(
            ventana,
            "Cliente eliminado",
            "El cliente fue eliminado correctamente.",
        )
        ventana.cargar_combos_minutas()
        cargar_tabla_clientes(ventana)

    except mysql.connector.errors.IntegrityError:
        QMessageBox.warning(
            ventana,
            "No se puede eliminar",
            "Este cliente no puede eliminarse porque ya participa en una o más Minutas C registradas.",
        )
    except mysql.connector.Error as error:
        QMessageBox.critical(
            ventana,
            "Error de base de datos",
            f"Ocurrió un error al intentar eliminar el cliente:\n{error}",
        )
    finally:
        if conexion and conexion.is_connected():
            cursor.close()
            conexion.close()    