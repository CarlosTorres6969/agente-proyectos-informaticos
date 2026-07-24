from configuracion import client, LM_STUDIO_MODEL

INSTRUCCION_SISTEMA = (
    "Eres un agente especializado en planificación y gerencia de proyectos informáticos. "
    "Tu función es analizar la información proporcionada por el usuario, identificar actividades, "
    "riesgos, prioridades y próximos pasos. Debes responder de forma organizada, realista y profesional. "
    "No debes inventar datos que no hayan sido proporcionados. Cuando falte información, debes indicarlo claramente."
)

historial = [{"role": "system", "content": INSTRUCCION_SISTEMA}]


def enviar_mensaje(mensaje_usuario):
    historial.append({"role": "user", "content": mensaje_usuario})
    try:
        respuesta = client.chat.completions.create(
            model=LM_STUDIO_MODEL,
            messages=historial,
            temperature=0.7,
            max_tokens=2048,
        )
        contenido = respuesta.choices[0].message.content
        if not contenido or not contenido.strip():
            raise ValueError("El modelo devolvió una respuesta vacía.")
        historial.append({"role": "assistant", "content": contenido})
        return contenido
    except Exception as e:
        raise RuntimeError(f"Error al comunicarse con LM Studio: {e}")


def obtener_historial():
    return [m for m in historial if m["role"] != "system"]
