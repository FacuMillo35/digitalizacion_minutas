from PyQt6.QtWidgets import QMessageBox
from PyQt6.QtWidgets import QMessageBox, QTableWidgetItem
import mysql.connector


def guardar_inmueble(ventana):
    partida = ventana.txt_partida.text().strip()
    n_circ = ventana.txt_nom_circunscripcion.text().strip()
    n_sec = ventana.txt_nom_seccion.text().strip()
    n_manz = ventana.txt_nom_manzana.text().strip()
    n_parc = ventana.txt_nom_parcela.text().strip()
    domicilio = ventana.txt_domicilio_inm.text().strip()
    superficie = ventana.txt_superficie_inm.text().strip()
    depto = ventana.txt_depto.text().strip()
    localidad = ventana.txt_localidad_inm.text().strip()
    registro = ventana.txt_registro.text().strip()
    folio_real = ventana.txt_folio_real.text().strip()
    tomo_numero = ventana.txt_tomo_numero.text().strip()
    anio = ventana.txt_anio.text().strip()

    entre_calles = ventana.txt_inmueble_entre_calles.text().strip()
    lote = ventana.txt_inmueble_lote.text().strip()
    manzana = ventana.txt_inmueble_manzana.text().strip()

    tipo_prop = ventana.cmb_tipo_propiedad.currentText().strip()

    # Validación de todos los campos obligatorios
    campos_obligatorios = {
        "Partida Inmobiliaria": partida,
        "Circunscripción": n_circ,
        "Sección": n_sec,
        "Manzana (Nomenclatura)": n_manz,
        "Parcela": n_parc,
        "Domicilio del Inmueble": domicilio,
        "Entre Calles": entre_calles,
        "Lote": lote,
        "Manzana": manzana,
        "Superficie": superficie,
        "Departamento": depto,
        "Localidad": localidad,
        "Registro de la Propiedad": registro,
        "Folio Real": folio_real,
        "Tomo / Número": tomo_numero,
        "Año de Inscripción": anio,
        "Tipo de Propiedad": tipo_prop,
    }

    faltantes = [nombre for nombre, valor in campos_obligatorios.items() if not valor]

    # Datos y validación condicional de Propiedad Horizontal (PH)
    if "Horizontal" in tipo_prop:
        ph_unidad = (ventana.ventana_secundaria_ph.datos_temporales.get("unidad") or "").strip()
        ph_polig = (ventana.ventana_secundaria_ph.datos_temporales.get("poligono") or "").strip()
        ph_porcent = (ventana.ventana_secundaria_ph.datos_temporales.get("porcentaje") or "").strip()

        if not ph_unidad:
            faltantes.append("Unidad Funcional (PH)")
        if not ph_polig:
            faltantes.append("Polígono (PH)")
        if not ph_porcent:
            faltantes.append("Porcentaje (PH)")
    else:
        ph_unidad = None
        ph_polig = None
        ph_porcent = None

    if faltantes:
        lista_errores = "\n• ".join(faltantes)
        QMessageBox.warning(
            ventana,
            "Campos obligatorios incompletos",
            f"Debe completar todos los campos antes de guardar el inmueble:\n\n• {lista_errores}",
        )
        return

    conexion = None
    try:
        conexion = mysql.connector.connect(
            host="localhost", user="root", password="admin123", database="proyecto_final_bd"
        )
        cursor = conexion.cursor()

        query = """INSERT INTO inmuebles 
               (partida_inmobiliaria, nom_circunscripcion, nom_seccion, nom_manzana, nom_parcela, 
                domicilio_inmueble, entre_calles, lote, manzana, superficie, 
                departamento, localidad, registro_propiedad, folio_real, tomo_numero, anio_inscripcion,
                tipo_propiedad, ph_unidad_funcional, ph_poligono, ph_porcentaje) 
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

        valores = (
            partida, n_circ, n_sec, n_manz, n_parc,
            domicilio, entre_calles, lote, manzana, superficie,
            depto, localidad, registro, folio_real, tomo_numero, anio,
            tipo_prop, ph_unidad, ph_polig, ph_porcent,
        )

        cursor.execute(query, valores)
        conexion.commit()

        QMessageBox.information(
            ventana,
            "Registro exitoso",
            f"El inmueble ({tipo_prop}) en {domicilio} fue registrado con éxito.",
        )

        # Limpieza general
        ventana.txt_partida.clear()
        ventana.txt_domicilio_inm.clear()
        ventana.txt_superficie_inm.clear()
        ventana.txt_depto.clear()
        ventana.txt_localidad_inm.clear()
        ventana.txt_registro.clear()
        ventana.txt_folio_real.clear()
        ventana.txt_tomo_numero.clear()
        ventana.txt_anio.clear()
        ventana.txt_inmueble_entre_calles.clear()
        ventana.txt_inmueble_lote.clear()
        ventana.txt_inmueble_manzana.clear()
        ventana.txt_nom_circunscripcion.clear()
        ventana.txt_nom_seccion.clear()
        ventana.txt_nom_manzana.clear()
        ventana.txt_nom_parcela.clear()

        if hasattr(ventana, "ventana_secundaria_ph"):
            ventana.ventana_secundaria_ph.limpiar_campos()
        ventana.cargar_combos_minutas()
        cargar_tabla_inmuebles(ventana)
    except mysql.connector.Error as error:
        QMessageBox.critical(
            ventana,
            "Error de base de datos",
            f"No se pudo guardar el inmueble:\n{error}",
        )
    finally:
        if conexion and conexion.is_connected():
            cursor.close()
            conexion.close()


def eliminar_inmueble(ventana, id_inmueble):
    if not id_inmueble:
        QMessageBox.warning(
            ventana,
            "Selección requerida",
            "Seleccione un inmueble de la lista antes de eliminar.",
        )
        return

    confirmacion = QMessageBox.question(
        ventana,
        "Confirmar eliminación",
        "¿Está seguro de que desea eliminar este inmueble? Esta acción no se puede deshacer.",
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

        # Verificá que el nombre de tu columna PK sea id_inmueble (o cambialo por 'id' si corresponde)
        cursor.execute("DELETE FROM inmuebles WHERE id_inmueble = %s", (id_inmueble,))
        conexion.commit()

        QMessageBox.information(
            ventana,
            "Inmueble eliminado",
            "El inmueble fue eliminado correctamente.",
        )
        ventana.cargar_combos_minutas()
        cargar_tabla_inmuebles(ventana)
    except mysql.connector.errors.IntegrityError:
        QMessageBox.warning(
            ventana,
            "No se puede eliminar",
            "Este inmueble no puede eliminarse porque ya está asociado a una o más Minutas C registradas.",
        )
    except mysql.connector.Error as error:
        QMessageBox.critical(
            ventana,
            "Error de base de datos",
            f"Ocurrió un error al intentar eliminar el inmueble:\n{error}",
        )
    finally:
        if conexion and conexion.is_connected():
            cursor.close()
            conexion.close()
def cargar_tabla_inmuebles(ventana):
    conexion = None
    try:
        conexion = mysql.connector.connect(
            host="localhost", user="root", password="admin123", database="proyecto_final_bd"
        )
        cursor = conexion.cursor()

        # Verificá que tu clave primaria se llame id_inmueble (o cambiala por 'id')
        cursor.execute("""
            SELECT id_inmueble, partida_inmobiliaria, domicilio_inmueble, localidad, tipo_propiedad
            FROM inmuebles
            ORDER BY id_inmueble DESC
        """)
        registros = cursor.fetchall()

        tabla = ventana.tbl_inmuebles
        tabla.setRowCount(0)
        tabla.setColumnCount(5)
        tabla.setHorizontalHeaderLabels(["ID", "Partida", "Domicilio", "Localidad", "Tipo"])

        for fila_idx, fila_datos in enumerate(registros):
            tabla.insertRow(fila_idx)
            for col_idx, valor in enumerate(fila_datos):
                texto = "" if valor is None else str(valor)
                tabla.setItem(fila_idx, col_idx, QTableWidgetItem(texto))

        tabla.resizeColumnsToContents()

    except mysql.connector.Error as error:
        QMessageBox.critical(
            ventana,
            "Error al cargar inmuebles",
            f"No se pudo obtener la lista de inmuebles:\n{error}",
        )
    finally:
        if conexion and conexion.is_connected():
            cursor.close()
            conexion.close()