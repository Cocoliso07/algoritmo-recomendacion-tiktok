"""
=============================================================
  PRUEBAS DEL ALGORITMO DE RECOMENDACIÓN TIPO TIKTOK
  Proyecto Integrador - Ingeniería Matemática
  Universidad Francisco de Vitoria
=============================================================

PRUEBAS REALIZADAS:
  1. Prueba de actualización del vector de preferencias
  2. Prueba de ranking y relevancia de recomendaciones
  3. Prueba de aprendizaje con 3 perfiles de usuario distintos
  4. Prueba de exploración (efecto del ruido aleatorio)
  5. Comparativa antes vs después del aprendizaje

Cómo ejecutar:
    python pruebas_algoritmo.py
"""

import random
import sys

# ── Importar el algoritmo principal ──────────────────────────
# Necesitamos las clases y funciones del programa principal
sys.path.insert(0, '.')

# Copiamos aquí las definiciones necesarias para que las pruebas
# funcionen de forma independiente (sin depender del archivo principal)

CATEGORIAS = ["humor", "deportes", "musica", "cocina", "tecnologia",
              "viajes", "moda", "ciencia", "gaming", "naturaleza"]

PESO_LIKE    =  2.0
PESO_TIEMPO  =  1.5
PESO_SKIP    = -1.5
PESO_REPLAY  =  1.0
TASA         =  0.3


class Video:
    def __init__(self, id, titulo, categoria, duracion):
        self.id        = id
        self.titulo    = titulo
        self.categoria = categoria
        self.duracion  = duracion


class Usuario:
    def __init__(self, nombre):
        self.nombre       = nombre
        self.preferencias = {cat: 0.0 for cat in CATEGORIAS}
        self.historial    = []


def actualizar_preferencias(usuario, video, accion):
    if accion == "like":
        delta = PESO_LIKE
    elif accion == "skip":
        delta = PESO_SKIP
    elif accion == "replay":
        delta = PESO_REPLAY
    else:
        delta = 0.6
    pref_actual = usuario.preferencias[video.categoria]
    nueva       = pref_actual + TASA * delta
    usuario.preferencias[video.categoria] = max(-5.0, min(5.0, nueva))


def calcular_puntuacion(usuario, video, ruido=True):
    base = usuario.preferencias[video.categoria]
    r    = random.uniform(-0.5, 0.5) if ruido else 0.0
    return base + r


def rankear(usuario, videos, n=5):
    puntuados = [(calcular_puntuacion(usuario, v, ruido=False), v) for v in videos]
    puntuados.sort(key=lambda x: x[0], reverse=True)
    return [v for _, v in puntuados[:n]]


# ── Vídeos de prueba ─────────────────────────────────────────
VIDEOS_PRUEBA = [
    Video(1,  "Chiste viral",           "humor",      45),
    Video(2,  "Stand-up show",          "humor",      80),
    Video(3,  "Gol imposible",          "deportes",   60),
    Video(4,  "Entrena en 10 min",      "deportes",   90),
    Video(5,  "Beat viral",             "musica",     55),
    Video(6,  "Guitarra en 60s",        "musica",     60),
    Video(7,  "Pasta carbonara",        "cocina",    120),
    Video(8,  "Sushi en casa",          "cocina",    150),
    Video(9,  "iPhone explicado",       "tecnologia", 80),
    Video(10, "Python en 1 min",        "tecnologia", 60),
    Video(11, "Tokyo secretos",         "viajes",    110),
    Video(12, "Playa más bonita",       "viajes",     75),
    Video(13, "Outfit verano",          "moda",       50),
    Video(14, "Combinar colores",       "moda",       65),
    Video(15, "Agujeros negros",        "ciencia",    95),
    Video(16, "El cerebro en 90s",      "ciencia",    90),
    Video(17, "Speedrun Mario",         "gaming",     70),
    Video(18, "Glitch raro del año",    "gaming",     45),
    Video(19, "Amanecer en los Alpes",  "naturaleza", 80),
    Video(20, "Pulpo cambia de color",  "naturaleza", 55),
]


# ─────────────────────────────────────────────────────────────
#  UTILIDADES DE IMPRESIÓN
# ─────────────────────────────────────────────────────────────

SEP  = "=" * 62
SEP2 = "─" * 62

def titulo(texto):
    print(f"\n{SEP}")
    print(f"  {texto}")
    print(SEP)

def subtitulo(texto):
    print(f"\n  {texto}")
    print(f"  {SEP2}")

def barra(valor, ancho=20):
    proporcion = (valor + 5) / 10
    llenos = int(max(0, min(ancho, proporcion * ancho)))
    return "█" * llenos + "░" * (ancho - llenos)

def imprimir_vector(usuario):
    ordenado = sorted(usuario.preferencias.items(), key=lambda x: x[1], reverse=True)
    for cat, val in ordenado:
        print(f"    {cat:<14} {barra(val)}  {val:+.4f}")

def resultado(texto, ok=True):
    icono = "✅" if ok else "❌"
    print(f"\n  {icono} {texto}")


# ─────────────────────────────────────────────────────────────
#  PRUEBA 1: ACTUALIZACIÓN DEL VECTOR DE PREFERENCIAS
#  Verifica que la fórmula matemática funciona correctamente
# ─────────────────────────────────────────────────────────────

def prueba_1_actualizacion_vector():
    titulo("PRUEBA 1: Actualización del vector de preferencias")
    print("""
  Objetivo: verificar que la fórmula
     nueva_pref = pref_actual + tasa × delta
  produce los valores correctos para cada tipo de acción.
    """)

    video_gaming = Video(17, "Speedrun Mario", "gaming", 70)
    usuario      = Usuario("Test_P1")

    casos = [
        ("like",   TASA * PESO_LIKE,   "Like debe subir la preferencia"),
        ("skip",   TASA * PESO_SKIP,   "Skip debe bajar la preferencia"),
        ("replay", TASA * PESO_REPLAY, "Replay debe subir la preferencia"),
        ("ver",    TASA * 0.6,         "Ver debe subir ligeramente"),
    ]

    subtitulo("Valor inicial de gaming: 0.0")

    todos_ok = True
    for accion, delta_esperado, descripcion in casos:
        usuario_test = Usuario("test")
        pref_antes   = usuario_test.preferencias["gaming"]
        actualizar_preferencias(usuario_test, video_gaming, accion)
        pref_despues = usuario_test.preferencias["gaming"]
        cambio_real  = round(pref_despues - pref_antes, 6)
        cambio_esp   = round(delta_esperado, 6)
        ok = abs(cambio_real - cambio_esp) < 0.0001

        print(f"\n  Acción: {accion:<8} | Antes: {pref_antes:+.4f} → Después: {pref_despues:+.4f}")
        print(f"    Cambio real: {cambio_real:+.4f} | Esperado: {cambio_esp:+.4f} | {'✅ OK' if ok else '❌ ERROR'}")
        if not ok:
            todos_ok = False

    resultado("La fórmula de actualización funciona correctamente", todos_ok)


# ─────────────────────────────────────────────────────────────
#  PRUEBA 2: RANKING Y RELEVANCIA
#  Verifica que el algoritmo recomienda primero los vídeos
#  de la categoría favorita del usuario
# ─────────────────────────────────────────────────────────────

def prueba_2_ranking():
    titulo("PRUEBA 2: Ranking y relevancia de recomendaciones")
    print("""
  Objetivo: dado un usuario con preferencia clara por "gaming",
  verificar que los vídeos de gaming aparecen primero en el ranking.
    """)

    usuario = Usuario("Gamer_Test")
    # Simular que le gustan mucho los vídeos de gaming
    for _ in range(8):
        actualizar_preferencias(usuario, VIDEOS_PRUEBA[16], "like")  # Speedrun Mario
        actualizar_preferencias(usuario, VIDEOS_PRUEBA[17], "like")  # Glitch raro

    subtitulo(f"Vector de preferencias de {usuario.nombre}")
    imprimir_vector(usuario)

    subtitulo("Top 5 vídeos recomendados (sin ruido aleatorio)")
    top5 = rankear(usuario, VIDEOS_PRUEBA, n=5)
    cats_top5 = []
    for i, v in enumerate(top5, 1):
        pref = usuario.preferencias[v.categoria]
        print(f"  {i}. [{v.categoria:<12}] '{v.titulo}' (pref: {pref:+.4f})")
        cats_top5.append(v.categoria)

    gaming_en_top3 = cats_top5[:3].count("gaming")
    ok = gaming_en_top3 >= 1
    resultado(f"Gaming aparece {gaming_en_top3} vez/veces en el top 3 recomendaciones", ok)


# ─────────────────────────────────────────────────────────────
#  PRUEBA 3: TRES PERFILES DE USUARIO DISTINTOS
#  Simula comportamientos muy diferentes y comprueba que
#  el algoritmo genera recomendaciones distintas para cada uno
# ─────────────────────────────────────────────────────────────

def prueba_3_perfiles():
    titulo("PRUEBA 3: Simulación con 3 perfiles de usuario distintos")
    print("""
  Objetivo: demostrar que el algoritmo personaliza correctamente
  para usuarios con gustos completamente distintos.

  Perfil A → le encanta la ciencia, odia el humor
  Perfil B → le encanta el humor, odia la ciencia
  Perfil C → gustos mixtos (le gusta todo un poco)
    """)

    # ── Perfil A: científico ──────────────────────────────────
    a = Usuario("Perfil_A_Ciencia")
    for _ in range(6):
        actualizar_preferencias(a, VIDEOS_PRUEBA[14], "like")   # Agujeros negros
        actualizar_preferencias(a, VIDEOS_PRUEBA[15], "replay") # El cerebro
        actualizar_preferencias(a, VIDEOS_PRUEBA[0],  "skip")   # Chiste viral
        actualizar_preferencias(a, VIDEOS_PRUEBA[1],  "skip")   # Stand-up

    # ── Perfil B: humorístico ─────────────────────────────────
    b = Usuario("Perfil_B_Humor")
    for _ in range(6):
        actualizar_preferencias(b, VIDEOS_PRUEBA[0],  "like")   # Chiste viral
        actualizar_preferencias(b, VIDEOS_PRUEBA[1],  "replay") # Stand-up
        actualizar_preferencias(b, VIDEOS_PRUEBA[14], "skip")   # Agujeros negros
        actualizar_preferencias(b, VIDEOS_PRUEBA[15], "skip")   # El cerebro

    # ── Perfil C: mixto ───────────────────────────────────────
    c = Usuario("Perfil_C_Mixto")
    for v in VIDEOS_PRUEBA:
        actualizar_preferencias(c, v, "ver")

    for perfil in [a, b, c]:
        subtitulo(f"Vector de {perfil.nombre}")
        imprimir_vector(perfil)
        top3 = rankear(perfil, VIDEOS_PRUEBA, n=3)
        print(f"\n  Top 3 recomendaciones:")
        for i, v in enumerate(top3, 1):
            print(f"    {i}. [{v.categoria:<12}] '{v.titulo}'")

    # Verificar que los tops 1 son distintos
    top_a = rankear(a, VIDEOS_PRUEBA, n=1)[0].categoria
    top_b = rankear(b, VIDEOS_PRUEBA, n=1)[0].categoria
    ok    = top_a != top_b
    resultado(f"Perfil A recomienda '{top_a}' y Perfil B recomienda '{top_b}' → son distintos", ok)


# ─────────────────────────────────────────────────────────────
#  PRUEBA 4: EXPLORACIÓN (EFECTO DEL RUIDO ALEATORIO)
#  Muestra que el ruido evita que el algoritmo quede atrapado
#  recomendando siempre lo mismo
# ─────────────────────────────────────────────────────────────

def prueba_4_exploracion():
    titulo("PRUEBA 4: Diversidad de recomendaciones (ruido exploratorio)")
    print("""
  Objetivo: verificar que el ruido aleatorio introduce variedad.
  Se generan 20 recomendaciones consecutivas y se mide
  cuántas categorías distintas aparecen.
    """)

    random.seed(42)  # Semilla fija para reproducibilidad
    usuario = Usuario("Test_Exploracion")

    # Usuario con preferencia moderada por gaming
    for _ in range(3):
        actualizar_preferencias(usuario, VIDEOS_PRUEBA[16], "like")

    subtitulo("20 recomendaciones consecutivas (con ruido)")
    categorias_vistas = []
    for i in range(20):
        puntuados = [(calcular_puntuacion(usuario, v, ruido=True), v) for v in VIDEOS_PRUEBA]
        puntuados.sort(key=lambda x: x[0], reverse=True)
        mejor = puntuados[0][1]
        categorias_vistas.append(mejor.categoria)
        if i < 10:
            print(f"  Recomendación {i+1:>2}: [{mejor.categoria:<12}] '{mejor.titulo}'")
    
    print(f"  ...")
    cats_unicas = set(categorias_vistas)
    print(f"\n  Categorías distintas en 20 recomendaciones: {len(cats_unicas)}")
    print(f"  Categorías: {', '.join(sorted(cats_unicas))}")

    ok = len(cats_unicas) >= 3
    resultado(f"El ruido introduce diversidad: {len(cats_unicas)} categorías distintas aparecen", ok)


# ─────────────────────────────────────────────────────────────
#  PRUEBA 5: COMPARATIVA ANTES VS DESPUÉS DEL APRENDIZAJE
#  Mide numéricamente si las recomendaciones mejoran con el uso
# ─────────────────────────────────────────────────────────────

def prueba_5_antes_vs_despues():
    titulo("PRUEBA 5: Comparativa antes vs después del aprendizaje")
    print("""
  Objetivo: demostrar que las recomendaciones son más relevantes
  después de que el usuario interactúa con el sistema.

  Métrica usada: puntuación media de los 5 vídeos recomendados.
  Si el algoritmo aprende bien, esta puntuación debe subir.
    """)

    usuario = Usuario("Test_Aprendizaje")

    # ── ANTES: usuario nuevo, vector a cero ──────────────────
    top_antes = rankear(usuario, VIDEOS_PRUEBA, n=5)
    puntua_antes = [usuario.preferencias[v.categoria] for v in top_antes]
    media_antes  = sum(puntua_antes) / len(puntua_antes)

    subtitulo("ANTES del aprendizaje (vector a cero)")
    print("  Top 5 recomendaciones:")
    for i, v in enumerate(top_antes, 1):
        p = usuario.preferencias[v.categoria]
        print(f"  {i}. [{v.categoria:<12}] '{v.titulo}' | pref: {p:+.4f}")
    print(f"\n  Puntuación media de las recomendaciones: {media_antes:+.4f}")

    # ── SIMULAR 20 INTERACCIONES ──────────────────────────────
    subtitulo("Simulando 20 interacciones del usuario...")
    videos_gustados = [v for v in VIDEOS_PRUEBA if v.categoria in ["gaming", "ciencia", "musica"]]
    videos_no       = [v for v in VIDEOS_PRUEBA if v.categoria in ["moda", "cocina"]]

    for v in videos_gustados:
        actualizar_preferencias(usuario, v, "like")
        print(f"  → Like en '{v.titulo}' [{v.categoria}]")
    for v in videos_no:
        actualizar_preferencias(usuario, v, "skip")
        print(f"  → Skip en '{v.titulo}' [{v.categoria}]")

    # ── DESPUÉS: vector actualizado ───────────────────────────
    top_despues  = rankear(usuario, VIDEOS_PRUEBA, n=5)
    puntua_desp  = [usuario.preferencias[v.categoria] for v in top_despues]
    media_despues = sum(puntua_desp) / len(puntua_desp)

    subtitulo("DESPUÉS del aprendizaje")
    imprimir_vector(usuario)
    print("\n  Top 5 recomendaciones:")
    for i, v in enumerate(top_despues, 1):
        p = usuario.preferencias[v.categoria]
        print(f"  {i}. [{v.categoria:<12}] '{v.titulo}' | pref: {p:+.4f}")
    print(f"\n  Puntuación media de las recomendaciones: {media_despues:+.4f}")

    # ── COMPARATIVA ───────────────────────────────────────────
    mejora = media_despues - media_antes
    subtitulo("COMPARATIVA")
    print(f"  Puntuación media ANTES  : {media_antes:+.4f}")
    print(f"  Puntuación media DESPUÉS: {media_despues:+.4f}")
    print(f"  Mejora                  : {mejora:+.4f}")

    ok = media_despues > media_antes
    resultado(
        f"Las recomendaciones mejoran tras el aprendizaje "
        f"({media_antes:.4f} → {media_despues:.4f})", ok
    )


# ─────────────────────────────────────────────────────────────
#  RESUMEN FINAL
# ─────────────────────────────────────────────────────────────

def resumen_final(resultados):
    titulo("RESUMEN DE PRUEBAS")
    nombres = [
        "Prueba 1: Actualización del vector",
        "Prueba 2: Ranking y relevancia",
        "Prueba 3: Perfiles distintos",
        "Prueba 4: Exploración con ruido",
        "Prueba 5: Antes vs después",
    ]
    aprobadas = sum(resultados)
    for i, (nombre, ok) in enumerate(zip(nombres, resultados), 1):
        print(f"  {'✅' if ok else '❌'}  {nombre}")
    print(f"\n  Resultado: {aprobadas}/{len(resultados)} pruebas superadas")
    print(SEP)


# ─────────────────────────────────────────────────────────────
#  PUNTO DE ENTRADA
# ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print(f"\n{SEP}")
    print("  SISTEMA DE PRUEBAS - ALGORITMO DE RECOMENDACIÓN")
    print("  Proyecto Integrador · Ingeniería Matemática · UFV")
    print(SEP)

    prueba_1_actualizacion_vector()
    prueba_2_ranking()
    prueba_3_perfiles()
    prueba_4_exploracion()
    prueba_5_antes_vs_despues()

    # Nota: los resultados individuales los puedes capturar
    # ejecutando cada prueba y viendo los ✅/❌
    print(f"\n{SEP}")
    print("  Fin de las pruebas. Copia los resultados en la memoria.")
    print(SEP)
