import sys
import os
from datetime import datetime

import agente
import herramientas
from configuracion import client


def verificar_conexion():
    try:
        client.models.list()
        return True
    except Exception:
        return False


def limpiar_pantalla():
    os.system("cls" if os.name == "nt" else "clear")


def mostrar_menu():
    limpiar_pantalla()
    print("=" * 60)
    print("         AGENTE LOCAL DE PROYECTOS INFORMÁTICOS")
    print("=" * 60)
    print()
    print("  1. Crear un nuevo análisis de proyecto")
    print("  2. Consultar al agente")
    print("  3. Guardar resultado")
    print("  4. Leer proyecto guardado")
    print("  5. Mostrar historial")
    print("  6. Salir")
    print()
    print("=" * 60)


def capturar_datos_proyecto():
    print("\n--- CAPTURA DE DATOS DEL PROYECTO ---\n")
    nombre = input("Nombre del proyecto: ").strip()
    objetivo = input("Objetivo general: ").strip()
    duracion = input("Duración estimada: ").strip()
    recursos = input("Recursos disponibles: ").strip()
    restricciones = input("Restricciones: ").strip()
    entregables = input("Principales entregables: ").strip()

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
    return prompt


def opcion_crear_analisis():
    print()
    if not verificar_conexion():
        print("\n[ERROR] No fue posible conectarse con LM Studio.")
        print("Verifique lo siguiente:")
        print("  1. LM Studio está abierto.")
        print("  2. El modelo está cargado.")
        print("  3. El servidor está iniciado.")
        print("  4. El puerto configurado es 1234.")
        input("\nPresione Enter para continuar...")
        return

    prompt = capturar_datos_proyecto()
    print("\n[INFO] Enviando datos al agente. Espere la respuesta...\n")
    try:
        respuesta = agente.enviar_mensaje(prompt)
        print("\n--- RESPUESTA DEL AGENTE ---\n")
        print(respuesta)
        print("\n-----------------------------")
    except Exception as e:
        print(f"\n[ERROR] {e}")
    input("\nPresione Enter para continuar...")


def opcion_consultar():
    print()
    if not verificar_conexion():
        print("\n[ERROR] No fue posible conectarse con LM Studio.")
        print("Verifique lo siguiente:")
        print("  1. LM Studio está abierto.")
        print("  2. El modelo está cargado.")
        print("  3. El servidor está iniciado.")
        print("  4. El puerto configurado es 1234.")
        input("\nPresione Enter para continuar...")
        return

    consulta = input("\nEscriba su consulta para el agente: ").strip()
    if not consulta:
        print("\n[ERROR] La consulta no puede estar vacía.")
        input("\nPresione Enter para continuar...")
        return

    print("\n[INFO] Consultando al agente. Espere la respuesta...\n")
    try:
        respuesta = agente.enviar_mensaje(consulta)
        print("\n--- RESPUESTA DEL AGENTE ---\n")
        print(respuesta)
        print("\n-----------------------------")
    except Exception as e:
        print(f"\n[ERROR] {e}")
    input("\nPresione Enter para continuar...")


def opcion_guardar():
    historial = agente.obtener_historial()
    if not historial:
        print("\n[ERROR] No hay respuestas del agente para guardar.")
        input("\nPresione Enter para continuar...")
        return

    ultima_respuesta = None
    for m in reversed(historial):
        if m["role"] == "assistant":
            ultima_respuesta = m["content"]
            break

    if not ultima_respuesta:
        print("\n[ERROR] No hay respuestas del agente para guardar.")
        input("\nPresione Enter para continuar...")
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_archivo = f"plan_proyecto_{timestamp}.txt"

    try:
        ruta = herramientas.guardar_resultado(nombre_archivo, ultima_respuesta)
        print(f"\n[OK] Resultado guardado en: {ruta}")
    except Exception as e:
        print(f"\n[ERROR] No se pudo guardar el archivo: {e}")
    input("\nPresione Enter para continuar...")


def opcion_leer():
    print()
    archivos = herramientas.listar_archivos(herramientas.RESULTADOS_DIR)
    if not archivos:
        print("\n[INFO] No hay archivos guardados en la carpeta 'resultados/'.")
        input("\nPresione Enter para continuar...")
        return

    print("\n--- ARCHIVOS GUARDADOS ---\n")
    for i, archivo in enumerate(archivos, 1):
        print(f"  {i}. {archivo}")

    seleccion = input("\nSeleccione el número del archivo a leer (Enter para cancelar): ").strip()
    if not seleccion:
        return

    try:
        indice = int(seleccion) - 1
        if indice < 0 or indice >= len(archivos):
            print("\n[ERROR] Número inválido.")
            input("\nPresione Enter para continuar...")
            return
        ruta = os.path.join(herramientas.RESULTADOS_DIR, archivos[indice])
        contenido = herramientas.leer_archivo(ruta)
        print(f"\n--- CONTENIDO DE: {archivos[indice]} ---\n")
        print(contenido)
        print("\n----------------------------------------")
    except (ValueError, IndexError):
        print("\n[ERROR] Número inválido.")
    except FileNotFoundError as e:
        print(f"\n[ERROR] {e}")
    input("\nPresione Enter para continuar...")


def opcion_historial():
    historial = agente.obtener_historial()
    if not historial:
        print("\n[INFO] No hay mensajes en el historial aún.")
        input("\nPresione Enter para continuar...")
        return

    print("\n--- HISTORIAL DE LA CONVERSACIÓN ---\n")
    for i, msg in enumerate(historial, 1):
        rol = "Usuario" if msg["role"] == "user" else "Agente"
        print(f"[{i}] {rol}:")
        print(f"     {msg['content'][:200]}{'...' if len(msg['content']) > 200 else ''}")
        print()
    print("--------------------------------------")
    input("\nPresione Enter para continuar...")


def main():
    while True:
        mostrar_menu()
        opcion = input("\nSeleccione una opción (1-6): ").strip()

        if opcion == "1":
            opcion_crear_analisis()
        elif opcion == "2":
            opcion_consultar()
        elif opcion == "3":
            opcion_guardar()
        elif opcion == "4":
            opcion_leer()
        elif opcion == "5":
            opcion_historial()
        elif opcion == "6":
            print("\n[INFO] Saliendo del programa. ¡Hasta luego!")
            sys.exit(0)
        else:
            print("\n[ERROR] Opción inválida. Seleccione un número del 1 al 6.")
            input("\nPresione Enter para continuar...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[INFO] Programa interrumpido por el usuario. Saliendo...")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Ocurrió un error inesperado: {e}")
        print("Revise la configuración y vuelva a intentarlo.")
        sys.exit(1)
