import os
import sys
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import herramientas
from agente import INSTRUCCION_SISTEMA

load_dotenv()

st.set_page_config(
    page_title="Agente de Proyectos Informáticos",
    page_icon="🤖",
    layout="wide",
)


# ---------------------------------------------------------------------------
# Configuración de conexión: st.secrets > variables de entorno > Groq (nube)
# ---------------------------------------------------------------------------
def leer_config(nombre, defecto=""):
    try:
        valor = st.secrets.get(nombre, "")
        if valor:
            return valor
    except Exception:
        pass
    return os.getenv(nombre, defecto)


DEFAULTS = {
    "base_url": leer_config("API_BASE_URL", leer_config("LM_STUDIO_BASE_URL", "https://api.groq.com/openai/v1")),
    "api_key": leer_config("API_KEY", leer_config("LM_STUDIO_API_KEY", "")),
    "model": leer_config("MODEL", leer_config("LM_STUDIO_MODEL", "llama-3.3-70b-versatile")),
}

if "config" not in st.session_state:
    st.session_state.config = dict(DEFAULTS)

if "historial" not in st.session_state:
    st.session_state.historial = [{"role": "system", "content": INSTRUCCION_SISTEMA}]

if "ultimo_analisis" not in st.session_state:
    st.session_state.ultimo_analisis = None


def crear_cliente():
    cfg = st.session_state.config
    return OpenAI(base_url=cfg["base_url"], api_key=cfg["api_key"], timeout=120)


def verificar_conexion():
    try:
        crear_cliente().with_options(timeout=10).models.list()
        return True
    except Exception:
        return False


def generar_respuesta_stream(mensajes):
    cliente = crear_cliente()
    stream = cliente.chat.completions.create(
        model=st.session_state.config["model"],
        messages=mensajes,
        temperature=0.7,
        max_tokens=2048,
        stream=True,
    )
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


def enviar_mensaje(mensaje_usuario, contenedor):
    """Envía un mensaje al modelo, muestra la respuesta en streaming y actualiza el historial."""
    mensajes = st.session_state.historial + [{"role": "user", "content": mensaje_usuario}]
    with contenedor:
        respuesta = st.write_stream(generar_respuesta_stream(mensajes))
    if not respuesta or not respuesta.strip():
        raise ValueError("El modelo devolvió una respuesta vacía.")
    st.session_state.historial.append({"role": "user", "content": mensaje_usuario})
    st.session_state.historial.append({"role": "assistant", "content": respuesta})
    return respuesta


def ultima_respuesta_agente():
    for m in reversed(st.session_state.historial):
        if m["role"] == "assistant":
            return m["content"]
    return None


def mensaje_error_conexion():
    base_url = st.session_state.config["base_url"]
    if "localhost" in base_url or "127.0.0.1" in base_url:
        return (
            "No fue posible conectarse con LM Studio. Verifica que: "
            "1) LM Studio esté abierto, 2) el modelo esté cargado, "
            "3) el servidor esté iniciado y 4) el puerto sea el configurado."
        )
    return (
        "No fue posible conectarse con el servicio del modelo. "
        "Verifica la URL base, la API key y el nombre del modelo en la barra lateral "
        "(o en los Secrets si la app está desplegada)."
    )


# ---------------------------------------------------------------------------
# Barra lateral: configuración de la conexión
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Conexión del modelo")
    st.caption(
        "La app usa una API en la nube compatible con OpenAI (Groq por defecto, gratuita). "
        "En la app desplegada la conexión se configura con los Secrets; aquí puedes cambiarla "
        "solo para esta sesión."
    )

    with st.form("config_form"):
        base_url = st.text_input("URL base", value=st.session_state.config["base_url"])
        api_key = st.text_input("API key", value=st.session_state.config["api_key"], type="password")
        model = st.text_input("Modelo", value=st.session_state.config["model"])
        if st.form_submit_button("Aplicar configuración", use_container_width=True):
            st.session_state.config = {
                "base_url": base_url.strip(),
                "api_key": api_key.strip(),
                "model": model.strip(),
            }
            st.success("Configuración aplicada.")

    if st.button("🔌 Probar conexión", use_container_width=True):
        with st.spinner("Verificando conexión..."):
            if verificar_conexion():
                st.success("● Servidor conectado")
            else:
                st.error("● Sin conexión")
                st.caption(mensaje_error_conexion())

    st.divider()
    st.caption(
        "💡 Para una API gratuita: crea una cuenta en console.groq.com, genera una API key y usa:\n\n"
        "URL: `https://api.groq.com/openai/v1`\n\n"
        "Modelo: `llama-3.3-70b-versatile`"
    )


# ---------------------------------------------------------------------------
# Encabezado
# ---------------------------------------------------------------------------
st.title("🤖 Agente de Proyectos Informáticos")
st.caption(
    "Analiza descripciones de proyectos informáticos y genera un plan de gestión con "
    "actividades, fases, riesgos, prioridades y próximos pasos."
)

if not st.session_state.config["api_key"]:
    st.warning(
        "⚠️ Falta configurar la API key. Si eres el administrador, agrégala en los Secrets "
        "de Streamlit Cloud; también puedes ingresarla en la barra lateral para esta sesión."
    )

tab_nuevo, tab_consultar, tab_resultados, tab_historial = st.tabs(
    ["📝 Nuevo análisis", "💬 Consultar al agente", "💾 Resultados", "📋 Historial"]
)


# ---------------------------------------------------------------------------
# Pestaña: Nuevo análisis
# ---------------------------------------------------------------------------
with tab_nuevo:
    st.subheader("Datos del proyecto")
    with st.form("form_analisis"):
        col1, col2 = st.columns(2)
        with col1:
            nombre = st.text_input("Nombre del proyecto", placeholder="Ej: Sistema de control de inventario")
            duracion = st.text_input("Duración estimada", placeholder="Ej: 12 semanas")
            recursos = st.text_area(
                "Recursos disponibles",
                placeholder="Ej: Dos programadores, un analista y un representante del cliente.",
            )
        with col2:
            objetivo = st.text_area(
                "Objetivo general",
                placeholder="Ej: Desarrollar una aplicación para controlar entradas, salidas y existencias...",
            )
            restricciones = st.text_area(
                "Restricciones",
                placeholder="Ej: Presupuesto limitado, información incompleta de los productos...",
            )
            entregables = st.text_area(
                "Principales entregables",
                placeholder="Ej: Base de datos, aplicación web, manual de usuario, pruebas y capacitación.",
            )
        generar = st.form_submit_button("🚀 Generar análisis", use_container_width=True)

    if generar:
        campos = [nombre, objetivo, duracion, recursos, restricciones, entregables]
        if not all(c.strip() for c in campos):
            st.error("Todos los campos son obligatorios.")
        else:
            prompt = f"""
Nombre del proyecto: {nombre}
Objetivo general: {objetivo}
Duración estimada: {duracion}
Recursos disponibles: {recursos}
Restricciones: {restricciones}
Principales entregables: {entregables}

Con base en la información anterior, genera un análisis completo que incluya:
1. Resumen ejecutivo del proyecto.
2. Lista de actividades principales.
3. Propuesta de fases del proyecto.
4. Riesgos identificados.
5. Recomendaciones para reducir los riesgos.
6. Prioridades de ejecución.
7. Próxima acción recomendada.
"""
            st.markdown("#### ✅ Resultado del análisis")
            contenedor = st.container(border=True)
            try:
                respuesta = enviar_mensaje(prompt, contenedor)
                st.session_state.ultimo_analisis = respuesta
                st.download_button(
                    "⬇️ Descargar análisis (.txt)",
                    data=respuesta,
                    file_name=f"plan_proyecto_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                )
            except Exception as e:
                st.error(f"{mensaje_error_conexion()}\n\nDetalle: {e}")
    elif st.session_state.ultimo_analisis:
        st.markdown("#### Último análisis generado")
        with st.container(border=True):
            st.markdown(st.session_state.ultimo_analisis)
        st.download_button(
            "⬇️ Descargar análisis (.txt)",
            data=st.session_state.ultimo_analisis,
            file_name=f"plan_proyecto_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
        )


# ---------------------------------------------------------------------------
# Pestaña: Consultar al agente
# ---------------------------------------------------------------------------
with tab_consultar:
    st.subheader("Conversación con el agente")

    for msg in st.session_state.historial:
        if msg["role"] == "system":
            continue
        with st.chat_message("user" if msg["role"] == "user" else "assistant"):
            st.markdown(msg["content"])

    with st.form("form_consulta", clear_on_submit=True):
        consulta = st.text_area(
            "Escribe tu consulta",
            placeholder="Ej: ¿Qué actividades son críticas para el proyecto de inventario?",
        )
        enviar = st.form_submit_button("📤 Enviar consulta")

    if enviar:
        if not consulta.strip():
            st.error("La consulta no puede estar vacía.")
        else:
            with st.chat_message("user"):
                st.markdown(consulta)
            with st.chat_message("assistant"):
                contenedor = st.container()
                try:
                    enviar_mensaje(consulta.strip(), contenedor)
                except Exception as e:
                    st.error(f"{mensaje_error_conexion()}\n\nDetalle: {e}")


# ---------------------------------------------------------------------------
# Pestaña: Resultados (guardar y leer archivos)
# ---------------------------------------------------------------------------
with tab_resultados:
    st.subheader("💾 Guardar última respuesta")
    ultima = ultima_respuesta_agente()

    if not ultima:
        st.info("No hay respuestas del agente para guardar. Primero genera un análisis o haz una consulta.")
    else:
        with st.expander("Vista previa de la última respuesta"):
            st.markdown(ultima)

        nombre_defecto = f"plan_proyecto_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        nombre_archivo = st.text_input("Nombre del archivo", value=nombre_defecto)
        col_g, col_d = st.columns(2)
        with col_g:
            if st.button("💾 Guardar en resultados/", use_container_width=True):
                try:
                    nombre_final = nombre_archivo.strip() or nombre_defecto
                    if not nombre_final.endswith(".txt"):
                        nombre_final += ".txt"
                    ruta = herramientas.guardar_resultado(os.path.basename(nombre_final), ultima)
                    st.success(f"Resultado guardado en: {ruta}")
                except Exception as e:
                    st.error(f"No se pudo guardar el archivo: {e}")
        with col_d:
            st.download_button(
                "⬇️ Descargar como .txt",
                data=ultima,
                file_name=os.path.basename(nombre_archivo.strip() or nombre_defecto),
                mime="text/plain",
                use_container_width=True,
            )
        st.caption(
            "Nota: en Streamlit Cloud el almacenamiento es temporal; usa el botón de descarga "
            "para conservar tus resultados."
        )

    st.divider()
    st.subheader("📂 Proyectos guardados")
    archivos = herramientas.listar_archivos(herramientas.RESULTADOS_DIR)
    if not archivos:
        st.info("No hay archivos guardados en la carpeta 'resultados/'.")
    else:
        for archivo in archivos:
            with st.expander(f"📄 {archivo}"):
                try:
                    contenido = herramientas.leer_archivo(os.path.join(herramientas.RESULTADOS_DIR, archivo))
                    st.text(contenido)
                    st.download_button(
                        "⬇️ Descargar",
                        data=contenido,
                        file_name=archivo,
                        mime="text/plain",
                        key=f"dl_{archivo}",
                    )
                except Exception as e:
                    st.error(f"No se pudo leer el archivo: {e}")


# ---------------------------------------------------------------------------
# Pestaña: Historial
# ---------------------------------------------------------------------------
with tab_historial:
    st.subheader("📋 Historial de la conversación")
    mensajes = [m for m in st.session_state.historial if m["role"] != "system"]

    if not mensajes:
        st.info("No hay mensajes en el historial aún.")
    else:
        for i, msg in enumerate(mensajes, 1):
            rol = "👤 Usuario" if msg["role"] == "user" else "🤖 Agente"
            with st.expander(f"[{i}] {rol}: {msg['content'][:80].strip()}..."):
                st.markdown(msg["content"])

        if st.button("🗑️ Limpiar historial"):
            st.session_state.historial = [{"role": "system", "content": INSTRUCCION_SISTEMA}]
            st.session_state.ultimo_analisis = None
            st.rerun()

st.divider()
st.caption("AgenteIA · José Carlos Torres · 20211920141")
