#los siguientes paquetes permiten que el laboratorio virtual funcione correctamente
import csv
import math
import statistics

# Lista global que almacena cada medición como una tupla (L, T)
 
mediciones: list[tuple[float, float]] = []

ARCHIVO_CSV = "datos_pendulo.csv"
UMBRAL_Z = 2.0
EPSILON_PENDIENTE = 1e-12


def solicitar_numero_positivo(mensaje: str) -> float:
    """Solicita un número positivo por consola y reintenta hasta recibir uno válido."""
    while True:
        entrada = input(mensaje).strip().replace(",", ".")
        try:
            valor = float(entrada)
        except ValueError:
            print("Error: debes ingresar un número válido.")
            continue

        if math.isnan(valor) or math.isinf(valor) or valor <= 0:
            print("Error: el valor debe ser un número positivo mayor que cero.")
            continue

        return valor


def calcular_g_individual(longitud: float, periodo: float) -> float:
    """Calcula la aceleración de la gravedad g = 4 * pi^2 * L / T^2."""
    return (4.0 * (math.pi ** 2) * longitud) / (periodo ** 2)


def obtener_valores_g(lista_mediciones: list[tuple[float, float]]) -> list[float]:
    """Devuelve la lista de valores de g correspondientes a cada tupla (L, T)."""
    return [calcular_g_individual(L, T) for L, T in lista_mediciones]


def opcion_agregar_medicion() -> None:
    """Opción 1: pide L y T positivos y guarda la tupla (L, T) en mediciones."""
    print("\n--- Agregar medición ---")
    longitud = solicitar_numero_positivo("Longitud L (m): ")
    periodo = solicitar_numero_positivo("Periodo T (s): ")
    mediciones.append((longitud, periodo))
    print("Medición agregada correctamente.")


def opcion_mostrar_tabla() -> None:
    """Opción 2: muestra una tabla con índice, L, T y g formateados a 4 decimales."""
    print("\n--- Tabla de datos ---")
    if not mediciones:
        print("No hay mediciones registradas.")
        return

    print(f"{'N°':>4} | {'L (m)':>10} | {'T (s)':>10} | {'g (m/s^2)':>12}")
    print("-" * 45)
    for idx, (L, T) in enumerate(mediciones, start=1):
        g_val = calcular_g_individual(L, T)
        print(f"{idx:>4d} | {L:>10.4f} | {T:>10.4f} | {g_val:>12.4f}")


def opcion_estadisticas_g() -> None:
    """Opción 3: calcula media, desviación estándar muestral e incertidumbre estándar."""
    print("\n--- Calcular g promedio e incertidumbre ---")
    n = len(mediciones)
    if n < 2:
        print("Se requieren al menos 2 mediciones para calcular la desviación estándar e incertidumbre.")
        return

    valores_g = obtener_valores_g(mediciones)
    for idx, g_val in enumerate(valores_g, start=1):
        print(f"Medición {idx}: g = {g_val:.4f} m/s^2")

    media_g = statistics.mean(valores_g)
    desviacion_g = statistics.stdev(valores_g)
    incertidumbre_g = desviacion_g / math.sqrt(n)

    print(f"\nNúmero de mediciones: {n}")
    print(f"g promedio: {media_g:.4f} m/s^2")
    print(f"Desviación estándar muestral: {desviacion_g:.4f} m/s^2")
    print(f"Incertidumbre estándar de la media: {incertidumbre_g:.4f} m/s^2")
    print(f"Resultado: g = {media_g:.4f} +/- {incertidumbre_g:.4f} m/s^2")


def ajustar_recta_minimos_cuadrados(
    xs: list[float], ys: list[float]
) -> tuple[float, float]:
    """Calcula pendiente m e intercepto b para y = m*x + b por mínimos cuadrados."""
    x_media = statistics.mean(xs)
    y_media = statistics.mean(ys)

    numerador = sum((x - x_media) * (y - y_media) for x, y in zip(xs, ys))
    denominador = sum((x - x_media) ** 2 for x in xs)

    if abs(denominador) < EPSILON_PENDIENTE:
        return 0.0, y_media

    pendiente = numerador / denominador
    intercepto = y_media - pendiente * x_media
    return pendiente, intercepto


def opcion_ajuste_lineal() -> None:
    """Opción 4: ajusta T^2 = m*L + b y estima g a partir de la pendiente m."""
    print("\n--- Ajuste lineal T^2 vs L ---")
    if len(mediciones) < 2:
        print("Se requieren al menos 2 mediciones para realizar el ajuste lineal.")
        return

    longitudes_L = [L for L, _ in mediciones]
    periodos_cuadrado = [T ** 2 for _, T in mediciones]

    m, b = ajustar_recta_minimos_cuadrados(longitudes_L, periodos_cuadrado)
    signo_b = "+" if b >= 0 else "-"
    print(f"Ecuación ajustada: T^2 = {m:.4f} * L {signo_b} {abs(b):.4f}")

    if abs(m) < EPSILON_PENDIENTE:
        print("La pendiente es prácticamente cero; no es posible estimar g a partir del ajuste.")
        return

    g_ajuste = (4.0 * (math.pi ** 2)) / m
    print(f"g estimado por ajuste lineal: {g_ajuste:.4f} m/s^2")


def opcion_detectar_outliers() -> None:
    """Opción 5: detecta mediciones con |z| > 2 a partir de los valores de g."""
    print("\n--- Detectar posibles outliers ---")
    if len(mediciones) < 3:
        print("Se requieren al menos 3 mediciones para detectar posibles outliers.")
        return

    valores_g = obtener_valores_g(mediciones)
    media_g = statistics.mean(valores_g)
    desviacion_g = statistics.stdev(valores_g)

    if desviacion_g == 0:
        print("La desviación estándar es cero; no hay dispersión para calcular puntuaciones z.")
        return

    outliers = []
    for idx, ((L, T), g_val) in enumerate(zip(mediciones, valores_g), start=1):
        z_score = (g_val - media_g) / desviacion_g
        if abs(z_score) > UMBRAL_Z:
            outliers.append((idx, L, T, g_val, z_score))

    if not outliers:
        print("No se detectaron posibles outliers (|z| > 2).")
        return

    print("Posibles outliers detectados (|z| > 2):")
    for idx, L, T, g_val, z_score in outliers:
        print(
            f"  N° {idx}: L = {L:.4f} m, T = {T:.4f} s, "
            f"g = {g_val:.4f} m/s^2, z = {z_score:.4f}"
        )


def opcion_guardar_csv() -> None:
    """Opción 6: guarda las mediciones en datos_pendulo.csv con encabezados L_m y T_s."""
    print("\n--- Guardar datos en CSV ---")
    if not mediciones:
        print("No hay mediciones para guardar.")
        return

    try:
        with open(ARCHIVO_CSV, mode="w", newline="", encoding="utf-8") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(["L_m", "T_s"])
            for L, T in mediciones:
                escritor.writerow([L, T])
        print(f"Datos guardados correctamente en '{ARCHIVO_CSV}'.")
    except OSError as exc:
        print(f"Error al guardar el archivo CSV: {exc}")


def opcion_cargar_csv() -> None:
    """Opción 7: carga mediciones válidas desde datos_pendulo.csv y reemplaza la lista."""
    print("\n--- Cargar datos desde CSV ---")
    try:
        with open(ARCHIVO_CSV, mode="r", newline="", encoding="utf-8") as archivo:
            lector = csv.reader(archivo)
            filas = list(lector)
    except FileNotFoundError:
        print(f"Error: el archivo '{ARCHIVO_CSV}' no existe.")
        return
    except OSError as exc:
        print(f"Error al leer el archivo '{ARCHIVO_CSV}': {exc}")
        return

    if not filas:
        print(f"Error: el archivo '{ARCHIVO_CSV}' está vacío.")
        return

    encabezados = [col.strip() for col in filas[0]]
    if encabezados != ["L_m", "T_s"]:
        print(f"Error: encabezados inválidos en '{ARCHIVO_CSV}'. Se esperaba L_m,T_s.")
        return

    nuevas_mediciones: list[tuple[float, float]] = []
    for num_fila, fila in enumerate(filas[1:], start=2):
        if not fila or all(celda.strip() == "" for celda in fila):
            continue
        if len(fila) != 2:
            print(f"Error en la fila {num_fila}: se esperaban exactamente 2 columnas (L_m, T_s).")
            return
        try:
            L = float(fila[0].strip())
            T = float(fila[1].strip())
        except ValueError:
            print(f"Error en la fila {num_fila}: los valores deben ser numéricos.")
            return

        if math.isnan(L) or math.isnan(T) or math.isinf(L) or math.isinf(T) or L <= 0 or T <= 0:
            print(f"Error en la fila {num_fila}: L y T deben ser números positivos.")
            return

        nuevas_mediciones.append((L, T))

    if not nuevas_mediciones:
        print(f"Error: el archivo '{ARCHIVO_CSV}' no contiene mediciones válidas.")
        return

    mediciones.clear()
    mediciones.extend(nuevas_mediciones)
    print(f"Se cargaron {len(mediciones)} mediciones desde '{ARCHIVO_CSV}'.")


def mostrar_menu() -> None:
    """Imprime el menú interactivo del laboratorio virtual."""
    print("\n===== LABORATORIO VIRTUAL DEL PENDULO =====")
    print("1. Agregar medicion")
    print("2. Mostrar tabla de datos")
    print("3. Calcular g promedio e incertidumbre")
    print("4. Ajuste lineal T^2 vs L")
    print("5. Detectar posibles outliers")
    print("6. Guardar datos en CSV")
    print("7. Cargar datos desde CSV")
    print("8. Salir")


def ejecutar_programa() -> None:
    """Ejecuta el ciclo principal del menú interactivo."""
    acciones = {
        "1": opcion_agregar_medicion,
        "2": opcion_mostrar_tabla,
        "3": opcion_estadisticas_g,
        "4": opcion_ajuste_lineal,
        "5": opcion_detectar_outliers,
        "6": opcion_guardar_csv,
        "7": opcion_cargar_csv,
    }

    while True:
        mostrar_menu()
        opcion = input("Elige una opcion: ").strip()

        if opcion == "8":
            print("Saliendo del laboratorio virtual. ¡Hasta pronto!")
            break

        accion = acciones.get(opcion)
        if accion is not None:
            accion()
        else:
            print("Opción no válida. Elige un número entre 1 y 8.")


if __name__ == "__main__":
    ejecutar_programa()


