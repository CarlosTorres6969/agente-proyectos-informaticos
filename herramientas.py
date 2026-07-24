import os

RESULTADOS_DIR = "resultados"
DATOS_DIR = "datos"


def guardar_resultado(nombre_archivo, contenido):
    os.makedirs(RESULTADOS_DIR, exist_ok=True)
    ruta = os.path.join(RESULTADOS_DIR, nombre_archivo)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(contenido)
    return ruta


def leer_archivo(ruta):
    if not os.path.exists(ruta):
        raise FileNotFoundError(f"El archivo '{ruta}' no existe.")
    with open(ruta, "r", encoding="utf-8") as f:
        return f.read()


def validar_ruta(ruta):
    return os.path.exists(ruta)


def listar_archivos(directorio):
    os.makedirs(directorio, exist_ok=True)
    archivos = [f for f in os.listdir(directorio) if os.path.isfile(os.path.join(directorio, f))]
    return archivos
