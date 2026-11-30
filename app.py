import json
import os
from datetime import datetime

import streamlit as st

# =====================================
# YELLOWCODE | YELLOW DRIVE
# Sistema de gestion para concesionarias
# =====================================

st.set_page_config(
    page_title="Yellow Drive",
    page_icon="🚗",
    layout="wide"
)

ARCHIVO = "yellow_drive_datos.json"


# =====================================
# DATOS: CARGAR, GUARDAR E IDENTIFICADORES
# =====================================

def datos_vacios():
    return {
        "vendedores": [],
        "clientes": [],
        "ventas": []
    }


def cargar_datos():
    if not os.path.exists(ARCHIVO):
        return datos_vacios()

    try:
        with open(ARCHIVO, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        if not isinstance(datos, dict):
            raise ValueError("La estructura principal del archivo no es valida.")

        for clave in ("vendedores", "clientes", "ventas"):
            if clave not in datos or not isinstance(datos[clave], list):
                datos[clave] = []

        # Completa campos que pueden faltar en registros anteriores.
        for vendedor in datos["vendedores"]:
            vendedor.setdefault("activo", True)
            vendedor.setdefault("meta_mensual", 0)

        for cliente in datos["clientes"]:
            cliente.setdefault("telefono", "")
            cliente.setdefault("vehiculo_interes", "")
            cliente.setdefault("vendedor_id", "")
            cliente.setdefault("fecha_registro", "")

        return datos

    except (json.JSONDecodeError, OSError, ValueError) as error:
        st.error(
            "No fue posible leer yellow_drive_datos.json. "
            "No se modifico el archivo para proteger la informacion."
        )
        st.code(str(error))
        st.stop()


def guardar_datos(datos):
    temporal = ARCHIVO + ".tmp"

    try:
        with open(temporal, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, indent=4, ensure_ascii=False)

        os.replace(temporal, ARCHIVO)
        return True

    except OSError as error:
        st.error("No se pudieron guardar los cambios.")
        st.code(str(error))

        if os.path.exists(temporal):
            try:
                os.remove(temporal)
            except OSError:
                pass

        return False


def generar_id(registros, prefijo, campo="id"):
    mayor = 0

    for registro in registros:
        identificador = str(registro.get(campo, ""))

        if identificador.startswith(prefijo):
            try:
                numero = int(identificador[len(prefijo):])
                mayor = max(mayor, numero)
            except ValueError:
                pass

    return f"{prefijo}{mayor + 1:03d}"


def buscar_por_id(registros, identificador, campo="id"):
    for registro in registros:
        if registro.get(campo) == identificador:
            return registro
    return None


def vendedores_activos(datos):
    return [
        vendedor for vendedor in datos["vendedores"]
        if vendedor.get("activo", True)
    ]


def formato_pesos(cantidad):
    return f"${float(cantidad):,.2f}"


def ventas_del_mes(datos, mes=None):
    periodo = mes or datetime.now().strftime("%Y-%m")
    return [
        venta for venta in datos["ventas"]
        if str(venta.get("fecha", "")).startswith(periodo)
    ]


# =====================================
# ESTILOS
# =====================================

st.markdown("""
<style>
.stApp {
    background-color: #F4F4F4;
}
[data-testid="stSidebar"] {
    background-color: #191919;
}
[data-testid="stSidebar"] * {
    color: #FFFFFF;
}
h1, h2, h3 {
    color: #222222;
}
.tarjeta {
    background: #FFFFFF;
    padding: 18px;
    border-radius: 12px;
    border-left: 5px solid #F5C400;
}
div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E8E8E8;
    padding: 14px;
    border-radius: 10px;
}
.stButton > button[kind="primary"],
.stFormSubmitButton > button {
    background-color: #F5C400;
    color: #191919;
    border: 1px solid #D9AD00;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)


# Carga de datos compartidos con el programa de consola.
datos = cargar_datos()


# =====================================
# MENU LATERAL
# =====================================

with st.sidebar:
    st.markdown("# 🟡 YELLOW")
    st.markdown("## DRIVE")
    st.caption("SISTEMA DE GESTIÓN AUTOMOTRIZ")
    st.divider()

    pagina = st.radio(
        "MENÚ PRINCIPAL",
        [
            "Inicio",
            "Vendedores",
            "Clientes",
            "Ventas",
            "Metas y desempeño",
            "Reportes"
        ],
        key="menu_principal"
    )

    st.divider()
    st.caption("YELLOWCODE © 2026")


# =====================================
# ENCABEZADO
# =====================================

st.markdown("# 🟡 YELLOW DRIVE")
st.caption("Sistema de administración y control comercial")
st.divider()


# =====================================
# INICIO
# =====================================

if pagina == "Inicio":
    st.subheader("Panel general")
    st.write("Bienvenido al centro de control de Yellow Drive.")

    activos = vendedores_activos(datos)
    mes = datetime.now().strftime("%Y-%m")
    ventas_mes = ventas_del_mes(datos, mes)
    ingresos_mes = sum(float(v.get("precio", 0)) for v in ventas_mes)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Vendedores activos", len(activos))
    col2.metric("Clientes registrados", len(datos["clientes"]))
    col3.metric("Ventas históricas", len(datos["ventas"]))
    col4.metric("Ingresos del mes", formato_pesos(ingresos_mes))

    st.info("Selecciona una sección del menú lateral para comenzar.")

    st.markdown("### Actividad reciente")
    if datos["ventas"]:
        recientes = sorted(
            datos["ventas"],
            key=lambda venta: str(venta.get("fecha", "")),
            reverse=True
        )[:5]

        filas = []
        for venta in recientes:
            cliente = buscar_por_id(
                datos["clientes"], venta.get("cliente_id", "")
            )
            vendedor = buscar_por_id(
                datos["vendedores"], venta.get("vendedor_id", "")
            )
            filas.append({
                "Folio": venta.get("folio", ""),
                "Fecha": venta.get("fecha", ""),
                "Cliente": cliente.get("nombre", "No disponible") if cliente else "No disponible",
                "Vendedor": vendedor.get("nombre", "No disponible") if vendedor else "No disponible",
                "Vehículo": venta.get("vehiculo", ""),
                "Importe": formato_pesos(venta.get("precio", 0))
            })

        st.dataframe(filas, use_container_width=True, hide_index=True)
    else:
        st.caption("Todavía no hay ventas para mostrar.")


# =====================================
# VENDEDORES
# =====================================

elif pagina == "Vendedores":
    st.subheader("Gestión de vendedores")
    st.write("Administra la información de tu equipo comercial.")

    pestana1, pestana2, pestana3 = st.tabs([
        "Registrar",
        "Consultar",
        "Modificar / Estado"
    ])

    with pestana1:
        st.markdown("### Registrar nuevo vendedor")

        with st.form("form_vendedor", clear_on_submit=True):
            nombre = st.text_input("Nombre completo")
            meta = st.number_input(
                "Meta mensual de vehículos",
                min_value=1,
                step=1,
                value=1
            )
            guardar = st.form_submit_button(
                "Registrar vendedor",
                use_container_width=True
            )

        if guardar:
            if not nombre.strip():
                st.error("Escribe el nombre del vendedor.")
            else:
                nuevo = {
                    "id": generar_id(datos["vendedores"], "V"),
                    "nombre": nombre.strip(),
                    "meta_mensual": int(meta),
                    "activo": True
                }
                datos["vendedores"].append(nuevo)

                if guardar_datos(datos):
                    st.success(f"Vendedor registrado correctamente. ID: {nuevo['id']}")
                    st.rerun()

    with pestana2:
        st.markdown("### Vendedores registrados")

        if datos["vendedores"]:
            for vendedor in datos["vendedores"]:
                estado = "ACTIVO" if vendedor.get("activo", True) else "INACTIVO"

                with st.container(border=True):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.markdown(f"**{vendedor.get('nombre', 'Sin nombre')}**")
                        st.caption(f"ID: {vendedor.get('id', 'Sin ID')}")
                        st.write(
                            f"Meta mensual: {vendedor.get('meta_mensual', 0)} vehículos"
                        )
                    with col2:
                        st.write(estado)
        else:
            st.info("Todavía no hay vendedores registrados.")

    with pestana3:
        st.markdown("### Modificar información y estado")

        if datos["vendedores"]:
            opciones = {
                f"{v.get('id', '')} - {v.get('nombre', 'Sin nombre')}": v.get("id")
                for v in datos["vendedores"]
            }
            seleccionado = st.selectbox(
                "Selecciona un vendedor",
                list(opciones.keys()),
                key="seleccionar_vendedor_editar"
            )
            vendedor = buscar_por_id(datos["vendedores"], opciones[seleccionado])

            if vendedor:
                with st.form("editar_vendedor"):
                    nuevo_nombre = st.text_input(
                        "Nombre",
                        value=vendedor.get("nombre", "")
                    )
                    try:
                        meta_actual = max(1, int(vendedor.get("meta_mensual", 1)))
                    except (TypeError, ValueError):
                        meta_actual = 1

                    nueva_meta = st.number_input(
                        "Meta mensual",
                        min_value=1,
                        step=1,
                        value=meta_actual
                    )
                    actualizar = st.form_submit_button(
                        "Guardar cambios",
                        use_container_width=True
                    )

                if actualizar:
                    if not nuevo_nombre.strip():
                        st.error("El nombre no puede estar vacío.")
                    else:
                        vendedor["nombre"] = nuevo_nombre.strip()
                        vendedor["meta_mensual"] = int(nueva_meta)

                        if guardar_datos(datos):
                            st.success("Información actualizada correctamente.")
                            st.rerun()

                st.divider()
                if vendedor.get("activo", True):
                    st.success("Este vendedor está ACTIVO.")
                    if st.button("Desactivar vendedor", key="desactivar_vendedor"):
                        vendedor["activo"] = False
                        if guardar_datos(datos):
                            st.success("Vendedor desactivado.")
                            st.rerun()
                else:
                    st.warning("Este vendedor está INACTIVO.")
                    if st.button("Activar vendedor", key="activar_vendedor"):
                        vendedor["activo"] = True
                        if guardar_datos(datos):
                            st.success("Vendedor activado.")
                            st.rerun()
        else:
            st.info("Primero registra un vendedor.")


# =====================================
# CLIENTES
# =====================================

elif pagina == "Clientes":
    st.subheader("Gestión de clientes")
    st.write("Registra y administra los datos de tus clientes.")

    pestana1, pestana2, pestana3 = st.tabs([
        "Registrar",
        "Consultar",
        "Modificar"
    ])

    activos = vendedores_activos(datos)

    with pestana1:
        st.markdown("### Registrar nuevo cliente")

        if not activos:
            st.warning("Primero necesitas tener al menos un vendedor activo.")
        else:
            opciones_vendedores = {
                f"{v.get('id')} - {v.get('nombre')}": v.get("id")
                for v in activos
            }

            with st.form("form_cliente", clear_on_submit=True):
                nombre_cliente = st.text_input("Nombre completo")
                telefono = st.text_input(
                    "Teléfono (10 dígitos)",
                    max_chars=10
                )
                vehiculo_interes = st.text_input("Vehículo de interés")
                vendedor_seleccionado = st.selectbox(
                    "Vendedor asignado",
                    list(opciones_vendedores.keys())
                )
                guardar_cliente = st.form_submit_button(
                    "Registrar cliente",
                    use_container_width=True
                )

            if guardar_cliente:
                telefono_limpio = "".join(
                    caracter for caracter in telefono if caracter.isdigit()
                )

                if not nombre_cliente.strip() or not vehiculo_interes.strip():
                    st.error("Completa el nombre y el vehículo de interés.")
                elif len(telefono_limpio) != 10:
                    st.error("El teléfono debe contener exactamente 10 dígitos.")
                elif any(
                    cliente.get("telefono", "") == telefono_limpio
                    for cliente in datos["clientes"]
                ):
                    st.error("Ya existe un cliente con ese teléfono.")
                else:
                    nuevo_cliente = {
                        "id": generar_id(datos["clientes"], "C"),
                        "nombre": nombre_cliente.strip(),
                        "telefono": telefono_limpio,
                        "vehiculo_interes": vehiculo_interes.strip(),
                        "vendedor_id": opciones_vendedores[vendedor_seleccionado],
                        "fecha_registro": datetime.now().strftime("%Y-%m-%d")
                    }
                    datos["clientes"].append(nuevo_cliente)

                    if guardar_datos(datos):
                        st.success(
                            f"Cliente registrado correctamente. ID: {nuevo_cliente['id']}"
                        )
                        st.rerun()

    with pestana2:
        st.markdown("### Clientes registrados")

        if datos["clientes"]:
            filas_clientes = []
            for cliente in datos["clientes"]:
                vendedor = buscar_por_id(
                    datos["vendedores"], cliente.get("vendedor_id", "")
                )
                filas_clientes.append({
                    "ID": cliente.get("id", ""),
                    "Nombre": cliente.get("nombre", ""),
                    "Teléfono": cliente.get("telefono", ""),
                    "Vehículo de interés": cliente.get("vehiculo_interes", ""),
                    "Vendedor": vendedor.get("nombre", "Sin vendedor asignado") if vendedor else "Sin vendedor asignado",
                    "Fecha de registro": cliente.get("fecha_registro", "")
                })

            st.dataframe(
                filas_clientes,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Todavía no hay clientes registrados.")

    with pestana3:
        st.markdown("### Modificar información del cliente")

        if datos["clientes"]:
            opciones_clientes = {
                f"{c.get('id')} - {c.get('nombre')}": c.get("id")
                for c in datos["clientes"]
            }
            cliente_seleccionado = st.selectbox(
                "Selecciona un cliente",
                list(opciones_clientes.keys()),
                key="seleccionar_cliente_editar"
            )
            cliente = buscar_por_id(
                datos["clientes"], opciones_clientes[cliente_seleccionado]
            )

            if cliente:
                vendedor_actual = cliente.get("vendedor_id", "")
                ids_activos = [v.get("id") for v in activos]
                opciones_asignacion = {
                    f"{v.get('id')} - {v.get('nombre')}": v.get("id")
                    for v in activos
                }

                if vendedor_actual and vendedor_actual not in ids_activos:
                    st.warning(
                        "El vendedor asignado actualmente está inactivo. "
                        "Puedes elegir uno activo para cambiar la asignación."
                    )

                with st.form("editar_cliente"):
                    nuevo_nombre_cliente = st.text_input(
                        "Nombre",
                        value=cliente.get("nombre", "")
                    )
                    nuevo_telefono = st.text_input(
                        "Teléfono (10 dígitos)",
                        value=cliente.get("telefono", ""),
                        max_chars=10
                    )
                    nuevo_vehiculo = st.text_input(
                        "Vehículo de interés",
                        value=cliente.get("vehiculo_interes", "")
                    )

                    asignacion_actual = None
                    for etiqueta, identificador in opciones_asignacion.items():
                        if identificador == vendedor_actual:
                            asignacion_actual = etiqueta
                            break

                    etiquetas = list(opciones_asignacion.keys())
                    indice = etiquetas.index(asignacion_actual) if asignacion_actual in etiquetas else 0

                    if etiquetas:
                        nuevo_vendedor_etiqueta = st.selectbox(
                            "Vendedor asignado",
                            etiquetas,
                            index=indice
                        )
                    else:
                        nuevo_vendedor_etiqueta = None
                        st.caption("No hay vendedores activos disponibles.")

                    actualizar_cliente = st.form_submit_button(
                        "Guardar cambios",
                        use_container_width=True
                    )

                if actualizar_cliente:
                    telefono_limpio = "".join(
                        caracter for caracter in nuevo_telefono if caracter.isdigit()
                    )

                    if not nuevo_nombre_cliente.strip() or not nuevo_vehiculo.strip():
                        st.error("El nombre y el vehículo de interés no pueden quedar vacíos.")
                    elif len(telefono_limpio) != 10:
                        st.error("El teléfono debe contener exactamente 10 dígitos.")
                    elif any(
                        otro.get("id") != cliente.get("id")
                        and otro.get("telefono", "") == telefono_limpio
                        for otro in datos["clientes"]
                    ):
                        st.error("Ese teléfono ya pertenece a otro cliente.")
                    elif not nuevo_vendedor_etiqueta:
                        st.error("Necesitas asignar un vendedor activo.")
                    else:
                        cliente["nombre"] = nuevo_nombre_cliente.strip()
                        cliente["telefono"] = telefono_limpio
                        cliente["vehiculo_interes"] = nuevo_vehiculo.strip()
                        cliente["vendedor_id"] = opciones_asignacion[nuevo_vendedor_etiqueta]

                        if guardar_datos(datos):
                            st.success("Cliente actualizado correctamente.")
                            st.rerun()
        else:
            st.info("Primero registra un cliente.")


# =====================================
# VENTAS
# =====================================

elif pagina == "Ventas":
    st.subheader("Control de ventas")
    st.write("Registra operaciones y consulta el historial comercial.")

    pestana1, pestana2 = st.tabs(["Registrar venta", "Historial"])

    with pestana1:
        st.markdown("### Registrar nueva venta")

        if not datos["clientes"]:
            st.warning("Primero registra un cliente.")
        else:
            opciones_clientes_venta = {
                f"{c.get('id')} - {c.get('nombre')}": c.get("id")
                for c in datos["clientes"]
            }

            with st.form("form_venta"):
                cliente_etiqueta = st.selectbox(
                    "Selecciona el cliente",
                    list(opciones_clientes_venta.keys())
                )
                vehiculo_vendido = st.text_input("Vehículo vendido")
                precio_venta = st.number_input(
                    "Precio de venta (pesos)",
                    min_value=0.01,
                    step=1000.0,
                    format="%.2f"
                )
                confirmar_venta = st.checkbox(
                    "Confirmo que los datos de la venta son correctos."
                )
                guardar_venta = st.form_submit_button(
                    "Registrar venta",
                    use_container_width=True
                )

            if guardar_venta:
                cliente_venta = buscar_por_id(
                    datos["clientes"],
                    opciones_clientes_venta[cliente_etiqueta]
                )
                vendedor_venta = buscar_por_id(
                    datos["vendedores"],
                    cliente_venta.get("vendedor_id", "") if cliente_venta else ""
                )

                if not vehiculo_vendido.strip():
                    st.error("Escribe el vehículo vendido.")
                elif not confirmar_venta:
                    st.error("Confirma los datos antes de registrar la venta.")
                elif not cliente_venta:
                    st.error("No se encontró el cliente seleccionado.")
                elif not vendedor_venta or not vendedor_venta.get("activo", True):
                    st.error(
                        "El cliente no tiene un vendedor activo asignado. "
                        "Ve a Clientes y actualiza su asignación."
                    )
                else:
                    nueva_venta = {
                        "folio": generar_id(datos["ventas"], "F", campo="folio"),
                        "cliente_id": cliente_venta["id"],
                        "vendedor_id": vendedor_venta["id"],
                        "vehiculo": vehiculo_vendido.strip(),
                        "precio": round(float(precio_venta), 2),
                        "fecha": datetime.now().strftime("%Y-%m-%d")
                    }
                    datos["ventas"].append(nueva_venta)

                    if guardar_datos(datos):
                        st.success(
                            f"Venta registrada correctamente. Folio: {nueva_venta['folio']}"
                        )
                        st.rerun()

    with pestana2:
        st.markdown("### Historial de ventas")

        if datos["ventas"]:
            filas_ventas = []
            for venta in sorted(
                datos["ventas"],
                key=lambda registro: str(registro.get("fecha", "")),
                reverse=True
            ):
                cliente = buscar_por_id(
                    datos["clientes"], venta.get("cliente_id", "")
                )
                vendedor = buscar_por_id(
                    datos["vendedores"], venta.get("vendedor_id", "")
                )
                filas_ventas.append({
                    "Folio": venta.get("folio", ""),
                    "Fecha": venta.get("fecha", ""),
                    "Cliente": cliente.get("nombre", "No disponible") if cliente else "No disponible",
                    "Vendedor": vendedor.get("nombre", "No disponible") if vendedor else "No disponible",
                    "Vehículo": venta.get("vehiculo", ""),
                    "Precio": formato_pesos(venta.get("precio", 0))
                })

            st.dataframe(
                filas_ventas,
                use_container_width=True,
                hide_index=True
            )

            total_historico = sum(
                float(venta.get("precio", 0))
                for venta in datos["ventas"]
            )
            st.metric("Importe histórico", formato_pesos(total_historico))
        else:
            st.info("Todavía no hay ventas registradas.")


# =====================================
# METAS Y DESEMPEÑO
# =====================================

elif pagina == "Metas y desempeño":
    st.subheader("Metas y desempeño")
    st.write("Consulta el avance mensual de cada vendedor.")

    periodo_actual = datetime.now().strftime("%Y-%m")
    ventas_mes = ventas_del_mes(datos, periodo_actual)

    if datos["vendedores"]:
        for vendedor in datos["vendedores"]:
            ventas_vendedor = [
                venta for venta in ventas_mes
                if venta.get("vendedor_id") == vendedor.get("id")
            ]
            cantidad = len(ventas_vendedor)

            try:
                meta = int(vendedor.get("meta_mensual", 0))
            except (TypeError, ValueError):
                meta = 0

            avance = min(cantidad / meta, 1.0) if meta > 0 else 0.0
            porcentaje = (cantidad / meta * 100) if meta > 0 else 0.0
            importe = sum(
                float(venta.get("precio", 0))
                for venta in ventas_vendedor
            )

            with st.container(border=True):
                col1, col2, col3 = st.columns(3)
                col1.markdown(f"**{vendedor.get('nombre', 'Sin nombre')}**")
                col1.caption(vendedor.get("id", ""))
                col2.metric("Ventas del mes", cantidad)
                col3.metric("Meta mensual", meta)

                if meta > 0:
                    st.progress(avance)
                    st.write(f"Avance: {porcentaje:.1f}%")
                    st.write(f"Ventas restantes: {max(meta - cantidad, 0)}")
                else:
                    st.caption("Este vendedor no tiene una meta mensual válida.")

                st.write(f"Importe vendido este mes: {formato_pesos(importe)}")
                st.caption(
                    "Estado: " +
                    ("Activo" if vendedor.get("activo", True) else "Inactivo")
                )
                if meta > 0 and cantidad >= meta:
                    st.success("¡Meta mensual alcanzada!")

        st.caption(f"Periodo consultado: {periodo_actual}")
    else:
        st.info("No hay vendedores registrados.")


# =====================================
# REPORTES
# =====================================

elif pagina == "Reportes":
    st.subheader("Reportes generales")
    st.write("Indicadores históricos y del mes actual.")

    periodo_actual = datetime.now().strftime("%Y-%m")
    ventas_mes = ventas_del_mes(datos, periodo_actual)
    vendedores_activos_lista = vendedores_activos(datos)

    importe_historico = sum(
        float(venta.get("precio", 0))
        for venta in datos["ventas"]
    )
    importe_mes = sum(
        float(venta.get("precio", 0))
        for venta in ventas_mes
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Vendedores registrados", len(datos["vendedores"]))
    col2.metric("Vendedores activos", len(vendedores_activos_lista))
    col3.metric("Clientes registrados", len(datos["clientes"]))

    col4, col5, col6 = st.columns(3)
    col4.metric("Ventas históricas", len(datos["ventas"]))
    col5.metric("Ventas del mes", len(ventas_mes))
    col6.metric("Ingresos del mes", formato_pesos(importe_mes))

    st.metric("Ingresos históricos", formato_pesos(importe_historico))

    st.markdown("### Desempeño por vendedor")
    if datos["vendedores"]:
        filas_desempeno = []
        for vendedor in datos["vendedores"]:
            ventas_vendedor = [
                venta for venta in ventas_mes
                if venta.get("vendedor_id") == vendedor.get("id")
            ]
            filas_desempeno.append({
                "Vendedor": vendedor.get("nombre", ""),
                "Estado": "Activo" if vendedor.get("activo", True) else "Inactivo",
                "Ventas del mes": len(ventas_vendedor),
                "Meta mensual": vendedor.get("meta_mensual", 0),
                "Importe del mes": formato_pesos(
                    sum(float(v.get("precio", 0)) for v in ventas_vendedor)
                )
            })

        st.dataframe(
            filas_desempeno,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No hay vendedores para generar el reporte.")

    if datos["ventas"]:
        conteo_vendedores = {}
        for venta in datos["ventas"]:
            identificador = venta.get("vendedor_id", "")
            conteo_vendedores[identificador] = (
                conteo_vendedores.get(identificador, 0) + 1
            )

        mejor_id = max(conteo_vendedores, key=conteo_vendedores.get)
        mejor_vendedor = buscar_por_id(datos["vendedores"], mejor_id)

        if mejor_vendedor:
            st.success(
                f"Mayor número de ventas históricas: "
                f"{mejor_vendedor.get('nombre', 'Sin nombre')} "
                f"({conteo_vendedores[mejor_id]} ventas)"
            )
