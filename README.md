# Agente de Proyectos Informáticos

## Propósito del agente
Agente de inteligencia artificial que analiza descripciones de proyectos informáticos y genera un plan básico de gestión que incluye resumen ejecutivo, actividades, fases, riesgos, recomendaciones, prioridades y próxima acción.

Tiene dos modos de uso:
- **Web con Streamlit** (`streamlit_app.py`) — **modo principal**: interfaz web desplegada en **Streamlit Community Cloud**, conectada a una API en la nube compatible con OpenAI (Groq por defecto, gratuita). No requiere nada instalado en la máquina del usuario.
- **Consola** (`app.py`) — modo alternativo local, utilizando LM Studio como servidor de inferencia.

## Requisitos
- Windows, Linux o macOS
- Python 3.10 o superior
- LM Studio instalado
- Modelo de lenguaje local descargado desde LM Studio
- Conexión a internet (solo para descargas iniciales)

## Instalación

### 1. Instalar dependencias del sistema
- Descargar e instalar Python 3.10+ desde [python.org](https://python.org)
- Descargar e instalar LM Studio desde [lmstudio.ai](https://lmstudio.ai)

### 2. Configurar LM Studio
1. Abrir LM Studio
2. Buscar y descargar un modelo de instrucciones compatible con su equipo (se recomienda un modelo cuantizado pequeño o mediano)
3. Cargar el modelo en memoria
4. Verificar que el modelo responda desde el chat interno

### 3. Iniciar el servidor de LM Studio
**Desde la interfaz gráfica:**
- Ir a la sección Developer
- Activar la opción **Start Server**

**Desde la terminal:**
```bash
lms server start
```

El servidor se iniciará en `http://localhost:1234`.

> **Nota:** La opción *Serve on Local Network* debe permanecer desactivada.

### 4. Crear entorno virtual
```bash
python -m venv venv
```

**Activar en Windows:**
```bash
venv\Scripts\activate
```

**Activar en Linux/macOS:**
```bash
source venv/bin/activate
```

### 5. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 6. Configurar el archivo .env
Copiar `.env.example` como `.env` y verificar que los valores sean correctos:

```
LM_STUDIO_BASE_URL=http://localhost:1234/v1
LM_STUDIO_API_KEY=lm-studio
LM_STUDIO_MODEL=modelo-local
```

Reemplazar `modelo-local` con el nombre exacto del modelo cargado en LM Studio (se puede verificar en la interfaz de Developer).

## Ejecución

**Versión de consola:**
```bash
python app.py
```

**Versión web (Streamlit) en local:**
```bash
streamlit run streamlit_app.py
```
Se abrirá automáticamente en `http://localhost:8501`. La app usa por defecto la API de Groq en la nube; la conexión puede cambiarse desde la barra lateral o con variables de entorno.

## Despliegue en Streamlit Community Cloud

LM Studio corre en `localhost`, por lo que la app desplegada en la nube **no puede** usarlo. Para que la app funcione desplegada se usa una API compatible con OpenAI. Recomendada: **Groq** (gratuita).

### 1. Obtener una API key gratuita de Groq
1. Crear una cuenta en [console.groq.com](https://console.groq.com)
2. Ir a **API Keys** → **Create API Key**
3. Copiar la clave generada (empieza con `gsk_...`)

### 2. Desplegar la app
1. Entrar a [share.streamlit.io](https://share.streamlit.io) e iniciar sesión con GitHub
2. Clic en **Create app** → **Deploy a public app from GitHub**
3. Seleccionar este repositorio, rama `main` y archivo principal `streamlit_app.py`
4. En **Advanced settings → Secrets**, pegar:

```toml
API_KEY = "gsk_TU_CLAVE_AQUI"
```

(La URL base y el modelo ya vienen configurados por defecto: Groq con `llama-3.3-70b-versatile`. Si se quiere usar otro proveedor, se pueden agregar también `API_BASE_URL` y `MODEL`.)

5. Clic en **Deploy**

La app quedará publicada en una URL del tipo `https://<nombre>.streamlit.app`. Los secrets también pueden agregarse o cambiarse después desde **Manage app → Settings → Secrets**.

## Uso
El programa muestra un menú con las siguientes opciones:

1. **Crear un nuevo análisis de proyecto** - Captura los datos del proyecto y genera un plan completo
2. **Consultar al agente** - Enviar una consulta libre al agente
3. **Guardar resultado** - Guarda la última respuesta en un archivo de texto
4. **Leer proyecto guardado** - Muestra el contenido de un archivo guardado previamente
5. **Mostrar historial** - Muestra el historial de la conversación actual
6. **Salir** - Termina el programa

## Instrucciones de ejecución

1. Abrir LM Studio y cargar el modelo seleccionado.
2. Iniciar el servidor (verificar que esté activo en `http://localhost:1234`).
3. Abrir una terminal en la carpeta del proyecto.
4. Crear el entorno virtual:
   ```bash
   python -m venv venv
   ```
5. Activar el entorno virtual:
   - Windows: `venv\Scripts\activate`
   - Linux/macOS: `source venv/bin/activate`
6. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
7. Ejecutar el agente:
   ```bash
   python app.py
   ```

## Ejemplo de uso

Seleccione la opción **1. Crear un nuevo análisis de proyecto** e ingrese los siguientes datos:

- **Nombre del proyecto:** Sistema de control de inventario
- **Objetivo general:** Desarrollar una aplicación para controlar las entradas, salidas y existencias de productos de una pequeña empresa.
- **Duración estimada:** 12 semanas
- **Recursos disponibles:** Dos programadores, un analista y un representante del cliente.
- **Restricciones:** Presupuesto limitado, información incompleta de los productos y disponibilidad parcial del cliente.
- **Principales entregables:** Base de datos, aplicación web, manual de usuario, pruebas y capacitación.

El agente generará un análisis completo con fases, actividades, riesgos, prioridades, recomendaciones y próxima acción. El resultado puede guardarse con la opción **3. Guardar resultado**.

## Estructura del proyecto
```
.
├── app.py                  # Versión de consola con el menú
├── streamlit_app.py        # Versión web con Streamlit (desplegable en la nube)
├── agente.py               # Instrucción del sistema, historial y comunicación con el modelo
├── herramientas.py         # Funciones para guardar y leer archivos
├── configuracion.py        # Configuración del cliente y conexión con LM Studio
├── requirements.txt        # Dependencias del proyecto
├── README.md               # Este archivo
├── .env                    # Configuración de conexión (no compartir)
├── .env.example            # Plantilla de configuración
├── datos/                  # Archivos de ejemplo
│   └── ejemplo_proyecto.txt
└── resultados/             # Archivos generados por el agente
    └── ejemplo_resultado.txt
```

## Puerto utilizado
| Componente      | Dirección              | Puerto | Función                          |
|-----------------|------------------------|--------|----------------------------------|
| LM Studio       | localhost              | 1234   | Servidor local del modelo        |
| API compatible  | localhost:1234/v1      | 1234   | Endpoint para comunicación       |
| Aplicación Python | Local                | N/A    | Interfaz de consola              |

## Errores comunes

### "No fue posible conectarse con LM Studio"
- Verificar que LM Studio esté abierto
- Verificar que el modelo esté cargado
- Verificar que el servidor esté iniciado (sección Developer)
- Confirmar que el puerto configurado sea 1234

### "El modelo devolvió una respuesta vacía"
- Verificar que el modelo esté correctamente cargado en LM Studio
- Reducir la longitud de la consulta

### Error de dependencias
- Asegurarse de tener activado el entorno virtual
- Ejecutar `pip install -r requirements.txt`

### Puerto ocupado
- Cerrar otras aplicaciones que usen el puerto 1234
- Configurar un puerto diferente en LM Studio y actualizar `.env`

## Autor
José Carlos Torres · 20211920141
