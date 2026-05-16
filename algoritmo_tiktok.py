"""
=============================================================
  ALGORITMO DE RECOMENDACIÓN TIPO TIKTOK
  Proyecto Integrador - Ingeniería Matemática
  Universidad Francisco de Vitoria
=============================================================

ESTRUCTURA DEL PROGRAMA:
  1. Datos: vídeos y usuarios simulados
  2. Modelado del usuario: vector de preferencias
  3. Puntuación de candidatos: fórmula matemática ponderada
  4. Ranking y recomendación
  5. Feedback: actualización del modelo
  6. Bucle principal: simulación interactiva
"""

import random
import os

# ─────────────────────────────────────────────
#  CONSTANTES Y CONFIGURACIÓN
# ─────────────────────────────────────────────

# Categorías de vídeos disponibles
CATEGORIAS = ["humor", "deportes", "musica", "cocina", "tecnologia",
              "viajes", "moda", "ciencia", "gaming", "naturaleza"]

# Pesos de cada tipo de interacción en la puntuación
# (cuánto "vale" cada acción del usuario)
PESO_LIKE        =  2.0   # like = señal muy positiva
PESO_TIEMPO      =  1.5   # ver mucho tiempo = señal positiva
PESO_SKIP        = -1.5   # saltar = señal negativa
PESO_REPLAY      =  1.0   # repetir = señal positiva

# Tasa de aprendizaje: cuánto cambia el perfil tras cada vídeo
TASA_APRENDIZAJE = 0.3


# ─────────────────────────────────────────────
#  CLASE VIDEO
#  Equivalente a un struct en C
# ─────────────────────────────────────────────

class Video:
    """
    Representa un vídeo de la plataforma.
    
    Atributos:
        id       : identificador único (entero)
        titulo   : nombre del vídeo (string)
        categoria: tema principal del vídeo
        duracion : duración en segundos
        autor    : nombre del creador
    """

    def __init__(self, id, titulo, categoria, duracion, autor):
        self.id        = id
        self.titulo    = titulo
        self.categoria = categoria
        self.duracion  = duracion   # en segundos
        self.autor     = autor

    def mostrar(self):
        """Imprime la información del vídeo."""
        print(f"  [{self.id}] '{self.titulo}'")
        print(f"       Categoría: {self.categoria} | Duración: {self.duracion}s | Autor: @{self.autor}")


# ─────────────────────────────────────────────
#  CLASE USUARIO
# ─────────────────────────────────────────────

class Usuario:
    """
    Representa un usuario de la plataforma.
    
    El núcleo matemático es el VECTOR DE PREFERENCIAS:
    Un vector de longitud = número de categorías, donde cada
    posición indica cuánto le gusta esa categoría al usuario.
    Valores positivos = le gusta | Valores negativos = no le gusta
    
    Ejemplo: preferencias["humor"] = 3.5 significa que le gusta mucho el humor.
    """

    def __init__(self, nombre):
        self.nombre = nombre
        
        # Vector de preferencias: inicializado a 0 (usuario nuevo, sin datos)
        # dict en Python es como un array asociativo
        self.preferencias = {cat: 0.0 for cat in CATEGORIAS}
        
        # Historial: lista de IDs de vídeos ya vistos (para no repetir)
        self.historial = []
        
        # Estadísticas totales
        self.total_likes   = 0
        self.total_skips   = 0
        self.total_vistos  = 0

    def mostrar_perfil(self):
        """Muestra el vector de preferencias del usuario ordenado."""
        print(f"\n  📊 Perfil de {self.nombre}:")
        # Ordenar de mayor a menor preferencia
        ordenado = sorted(self.preferencias.items(), key=lambda x: x[1], reverse=True)
        for categoria, valor in ordenado:
            barra = generar_barra(valor, -5, 5, 20)
            print(f"    {categoria:<14} {barra}  {valor:+.2f}")


# ─────────────────────────────────────────────
#  FUNCIONES AUXILIARES
# ─────────────────────────────────────────────

def generar_barra(valor, minimo, maximo, ancho):
    """
    Genera una barra visual para representar un número.
    Útil para visualizar el vector de preferencias.
    
    Ejemplo: valor=3, min=-5, max=5 → '██████████░░░░░░░░░░'
    """
    rango      = maximo - minimo
    proporcion = (valor - minimo) / rango         # Normalizar entre 0 y 1
    llenos     = int(proporcion * ancho)
    llenos     = max(0, min(ancho, llenos))        # Clamp entre 0 y ancho
    return "█" * llenos + "░" * (ancho - llenos)


def limpiar_pantalla():
    """Limpia la terminal (funciona en Windows y Linux/Mac)."""
    os.system("cls" if os.name == "nt" else "clear")


def pausar():
    """Espera a que el usuario pulse Enter."""
    input("\n  [Pulsa Enter para continuar...]")


# ─────────────────────────────────────────────
#  GENERACIÓN DE DATOS SIMULADOS
# ─────────────────────────────────────────────

def crear_videos_simulados():
    """
    Crea una base de datos simulada de 40 vídeos.
    En un sistema real, estos vendrían de una base de datos.
    
    Returns:
        list[Video]: lista de objetos Video
    """
    datos = [
        # (titulo, categoria, duracion_seg, autor)
        ("El chiste del siglo",           "humor",      45,  "comedyking"),
        ("Cuando el lunes te golpea",      "humor",      30,  "mememaster"),
        ("Fútbol: gol imposible",          "deportes",   60,  "golazo_tv"),
        ("Entrena en 10 minutos al día",   "deportes",   90,  "fitpro"),
        ("Beat viral que no para",         "musica",     55,  "beatmaker99"),
        ("Guitarra en 60 segundos",        "musica",     60,  "guitarrista"),
        ("Receta pasta carbonara fácil",   "cocina",    120,  "chefurbano"),
        ("Sushi en casa paso a paso",      "cocina",    150,  "sushimaster"),
        ("El nuevo iPhone explicado",      "tecnologia", 80,  "techreviews"),
        ("Python en 1 minuto",             "tecnologia", 60,  "codewizard"),
        ("Tokyo: secretos escondidos",     "viajes",    110,  "wanderlust"),
        ("Playa más bonita del mundo",     "viajes",     75,  "travelblog"),
        ("Outfit de verano 2025",          "moda",       50,  "styleicon"),
        ("Cómo combinar colores",          "moda",       65,  "fashionista"),
        ("Agujeros negros explicados",     "ciencia",    95,  "cosmoslab"),
        ("El cerebro humano en 90s",       "ciencia",    90,  "neurobrain"),
        ("Speedrun Mario en 5 min",        "gaming",     70,  "speedrunner"),
        ("El glitch más raro del año",     "gaming",     45,  "glitchhunter"),
        ("Amanecer en los Alpes",          "naturaleza", 80,  "naturelover"),
        ("Pulpo cambia de color",          "naturaleza", 55,  "oceandoc"),
        ("Stand-up sobre el metro",        "humor",      85,  "standupshow"),
        ("Reacción fallo viral",           "humor",      40,  "reactqueen"),
        ("Slam dunk perfecto",             "deportes",   35,  "nbaclips"),
        ("Yoga matutino 5 min",            "deportes",  100,  "yogaflow"),
        ("Piano improvisado en calle",     "musica",     70,  "streetpiano"),
        ("Cómo hacer beatbox",             "musica",     80,  "beatboxpro"),
        ("Burger de 3 ingredientes",       "cocina",     65,  "quickcook"),
        ("Tiramisú express",               "cocina",    110,  "dolcevita"),
        ("Meta Quest 3 review",            "tecnologia", 95,  "vrworld"),
        ("IA explicada con memes",         "tecnologia", 75,  "aihumor"),
        ("Islandia: tierra de fuego",      "viajes",    130,  "adventurer"),
        ("Mercados de Marrakech",          "viajes",     85,  "souklife"),
        ("Minimalismo en 2025",            "moda",       60,  "minimalist"),
        ("DIY ropa vintage",               "moda",       90,  "thriftqueen"),
        ("Volcán en erupción en directo",  "ciencia",    50,  "volcanolog"),
        ("Física cuántica fácil",          "ciencia",   105,  "quantumkid"),
        ("Glitch en GTA online",           "gaming",     55,  "gtaglitch"),
        ("Partida de ajedrez increíble",   "gaming",     80,  "chessgod"),
        ("Ballenas jorobadas migrando",    "naturaleza", 95,  "marinelife"),
        ("Tormenta eléctrica 4K",          "naturaleza", 60,  "stormchaser"),
    ]

    videos = []
    for i, (titulo, cat, dur, autor) in enumerate(datos):
        videos.append(Video(i + 1, titulo, cat, dur, autor))
    return videos


# ─────────────────────────────────────────────
#  NÚCLEO MATEMÁTICO: PUNTUACIÓN Y RANKING
# ─────────────────────────────────────────────

def calcular_puntuacion(usuario, video):
    """
    FUNCIÓN PRINCIPAL DEL ALGORITMO.
    
    Calcula qué tan relevante es un vídeo para un usuario
    usando el vector de preferencias del usuario y el vector
    de características del vídeo.
    
    FÓRMULA:
        puntuacion = preferencia[categoria_video] + ruido_aleatorio
    
    El ruido aleatorio simula la exploración: a veces se recomienda
    algo nuevo para descubrir nuevos gustos (como TikTok real).
    
    Args:
        usuario (Usuario): el usuario que recibe la recomendación
        video   (Video)  : el vídeo candidato
    
    Returns:
        float: puntuación de relevancia (mayor = más recomendable)
    """
    # Preferencia base del usuario por la categoría del vídeo
    pref_base = usuario.preferencias[video.categoria]
    
    # Factor de exploración: 20% del tiempo probamos algo nuevo
    # Esto evita que el algoritmo quede atrapado siempre en lo mismo
    ruido = random.uniform(-0.5, 0.5)
    
    puntuacion = pref_base + ruido
    return puntuacion


def generar_candidatos(usuario, todos_los_videos, n=10):
    """
    Selecciona los N mejores vídeos candidatos para el usuario.
    
    Pasos:
        1. Filtrar vídeos ya vistos
        2. Puntuar cada vídeo candidato
        3. Ordenar por puntuación (ranking)
        4. Devolver los mejores N
    
    Args:
        usuario          : usuario actual
        todos_los_videos : lista completa de vídeos
        n                : cuántos candidatos devolver
    
    Returns:
        list[Video]: los N vídeos más recomendados, ordenados
    """
    # Paso 1: filtrar vídeos ya vistos
    candidatos = [v for v in todos_los_videos if v.id not in usuario.historial]
    
    # Si el usuario ya vio todo, reiniciar historial (como en TikTok)
    if len(candidatos) < n:
        print("  [Sistema] Has visto casi todo. Ampliando catálogo...")
        usuario.historial = []
        candidatos = todos_los_videos.copy()
    
    # Paso 2 y 3: puntuar y ordenar (RANKING)
    candidatos_puntuados = []
    for video in candidatos:
        puntuacion = calcular_puntuacion(usuario, video)
        candidatos_puntuados.append((puntuacion, video))
    
    # Ordenar de mayor a menor puntuación
    candidatos_puntuados.sort(key=lambda x: x[0], reverse=True)
    
    # Paso 4: devolver los N mejores (solo los objetos Video, sin la puntuación)
    return [video for _, video in candidatos_puntuados[:n]]


# ─────────────────────────────────────────────
#  FEEDBACK: ACTUALIZACIÓN DEL MODELO
# ─────────────────────────────────────────────

def actualizar_preferencias(usuario, video, accion, tiempo_visto):
    """
    APRENDIZAJE DEL ALGORITMO.
    
    Actualiza el vector de preferencias del usuario según su
    interacción con el vídeo. Este es el corazón del aprendizaje.
    
    FÓRMULA DE ACTUALIZACIÓN:
        nueva_pref = pref_actual + tasa * delta
    
    Donde delta depende de la acción:
        - like    → delta = PESO_LIKE   (sube mucho)
        - skip    → delta = PESO_SKIP   (baja)
        - replay  → delta = PESO_REPLAY (sube un poco)
        - tiempo  → delta proporcional al % visto del vídeo
    
    Esta fórmula es una versión simplificada del descenso
    de gradiente, usado en machine learning.
    
    Args:
        usuario     : el usuario que interactuó
        video       : el vídeo con el que interactuó
        accion      : "like", "skip", "replay", o "ver"
        tiempo_visto: segundos que estuvo viendo el vídeo
    """
    # Calcular delta según la acción
    if accion == "like":
        delta = PESO_LIKE
    elif accion == "skip":
        delta = PESO_SKIP
    elif accion == "replay":
        delta = PESO_REPLAY
    else:  # "ver" normal
        # Proporción del vídeo vista: entre 0.0 y 1.0
        proporcion = tiempo_visto / video.duracion
        proporcion = max(0.0, min(1.0, proporcion))  # Clamp
        # Si vio >80% = señal positiva | si vio <20% = señal negativa
        delta = PESO_TIEMPO * (proporcion - 0.3)

    # Actualizar preferencia de la categoría del vídeo
    pref_actual = usuario.preferencias[video.categoria]
    nueva_pref  = pref_actual + TASA_APRENDIZAJE * delta
    
    # Limitar el rango de preferencias entre -5 y +5
    nueva_pref = max(-5.0, min(5.0, nueva_pref))
    usuario.preferencias[video.categoria] = nueva_pref
    
    # Actualizar estadísticas del usuario
    if accion == "like":
        usuario.total_likes += 1
    elif accion == "skip":
        usuario.total_skips += 1
    usuario.total_vistos += 1


# ─────────────────────────────────────────────
#  INTERFAZ DE USUARIO (TERMINAL)
# ─────────────────────────────────────────────

def mostrar_bienvenida():
    """Pantalla de bienvenida del programa."""
    limpiar_pantalla()
    print("=" * 60)
    print("   🎵  ALGORITMO DE RECOMENDACIÓN TIPO TIKTOK")
    print("   Proyecto Integrador - Ingeniería Matemática")
    print("   Universidad Francisco de Vitoria")
    print("=" * 60)
    print()


def pedir_usuario():
    """Pide el nombre del usuario o selecciona uno simulado."""
    print("  ¿Cómo quieres continuar?")
    print("  [1] Introducir mi nombre")
    print("  [2] Usar usuario de prueba aleatorio")
    print()
    
    opcion = input("  Elige (1/2): ").strip()
    
    if opcion == "1":
        nombre = input("  Tu nombre: ").strip()
        if not nombre:
            nombre = "Usuario"
    else:
        nombres = ["Gonzalo", "Valentín", "Guillermo", "Jacobo", "Visitante"]
        nombre  = random.choice(nombres)
        print(f"  → Usuario seleccionado: {nombre}")
    
    return Usuario(nombre)


def reproducir_video(usuario, video):
    """
    Simula la reproducción de un vídeo y recoge el feedback.
    
    Muestra el vídeo al usuario y pregunta qué hizo:
    like, skip, replay, o simplemente verlo hasta el final.
    
    Returns:
        tuple: (accion, tiempo_visto)
    """
    print()
    print("  ▶  REPRODUCIENDO VÍDEO")
    print("  " + "─" * 50)
    video.mostrar()
    print("  " + "─" * 50)
    print()
    print("  ¿Qué haces con este vídeo?")
    print("  [1] 👍 Like  (me encanta)")
    print("  [2] ⏭  Skip  (no me interesa, lo salto)")
    print("  [3] 🔁 Replay (lo veo otra vez)")
    print("  [4] ▶  Ver   (lo veo hasta el final sin más)")
    print()
    
    opcion = input("  Elige (1/2/3/4): ").strip()
    
    # Mapear opción a acción y tiempo visto
    if opcion == "1":
        accion       = "like"
        tiempo_visto = video.duracion           # vio todo el vídeo
    elif opcion == "2":
        accion       = "skip"
        tiempo_visto = int(video.duracion * 0.1)  # solo vio un 10%
    elif opcion == "3":
        accion       = "replay"
        tiempo_visto = video.duracion * 2       # lo vio dos veces
    else:
        accion       = "ver"
        tiempo_visto = video.duracion           # vio todo
    
    # Registrar en historial para no repetirlo
    usuario.historial.append(video.id)
    
    # Feedback al usuario
    mensajes = {
        "like":   "  ✅ ¡Like dado! El algoritmo aprende que te gusta: " + video.categoria,
        "skip":   "  ⏭  Vídeo saltado. El algoritmo reduce: " + video.categoria,
        "replay": "  🔁 ¡Lo repetiste! El algoritmo refuerza: " + video.categoria,
        "ver":    "  ✔  Vídeo visto. El algoritmo registra tu interés.",
    }
    print(mensajes[accion])
    
    return accion, tiempo_visto


def mostrar_menu_principal():
    """Muestra el menú principal y devuelve la opción elegida."""
    print()
    print("  ─── MENÚ ───────────────────────────────────────")
    print("  [1] 🎬  Ver siguiente vídeo recomendado")
    print("  [2] 📋  Ver cola de recomendaciones (top 5)")
    print("  [3] 📊  Ver mi perfil de preferencias")
    print("  [4] 📈  Ver mis estadísticas")
    print("  [5] 🚪  Salir")
    print("  ────────────────────────────────────────────────")
    return input("  Elige una opción: ").strip()


def mostrar_estadisticas(usuario):
    """Muestra estadísticas de uso del usuario."""
    print(f"\n  📈 Estadísticas de {usuario.nombre}:")
    print(f"     Vídeos vistos : {usuario.total_vistos}")
    print(f"     Likes dados   : {usuario.total_likes}")
    print(f"     Vídeos saltados: {usuario.total_skips}")
    if usuario.total_vistos > 0:
        tasa_satisfaccion = (usuario.total_likes / usuario.total_vistos) * 100
        print(f"     Satisfacción  : {tasa_satisfaccion:.1f}%")
    
    # Categoría favorita
    favorita = max(usuario.preferencias, key=usuario.preferencias.get)
    menos    = min(usuario.preferencias, key=usuario.preferencias.get)
    print(f"     Categoría favorita : {favorita}")
    print(f"     Categoría menos gusta: {menos}")


def mostrar_cola_recomendaciones(usuario, videos):
    """Muestra el top 5 de vídeos recomendados sin reproducirlos."""
    print(f"\n  📋 Próximas recomendaciones para {usuario.nombre}:")
    candidatos = generar_candidatos(usuario, videos, n=5)
    for i, video in enumerate(candidatos, 1):
        pref = usuario.preferencias[video.categoria]
        print(f"  {i}. [{video.categoria:<12}] '{video.titulo}' (pref: {pref:+.2f})")


# ─────────────────────────────────────────────
#  PROGRAMA PRINCIPAL
# ─────────────────────────────────────────────

def main():
    """
    Función principal. Equivale al main() de C.
    Controla el flujo completo del programa.
    
    Flujo (según el diagrama del proyecto):
        INICIO
          → Crear usuario y vídeos (Entrada de datos)
          → Bucle principal:
              → Generar candidatos (Modelado + Generación)
              → Seleccionar mejor vídeo (Ranking)
              → Reproducir y recoger feedback (Feedback)
              → Actualizar preferencias (Aprendizaje)
          → FIN
    """
    mostrar_bienvenida()
    
    # ── FASE 1: Inicialización ──────────────────────
    print("  Cargando base de datos de vídeos...")
    todos_los_videos = crear_videos_simulados()
    print(f"  ✅ {len(todos_los_videos)} vídeos cargados.")
    print()
    
    usuario = pedir_usuario()
    print(f"\n  ¡Bienvenido/a, {usuario.nombre}! 🎉")
    print("  El algoritmo aprenderá tus gustos según interactúes.")
    pausar()
    
    # ── FASE 2: Bucle principal ─────────────────────
    cola_recomendaciones = []   # Cola de vídeos precalculados
    
    ejecutando = True
    while ejecutando:
        limpiar_pantalla()
        print(f"  👤 Usuario: {usuario.nombre}  |  Vistos: {usuario.total_vistos}  |  Likes: {usuario.total_likes}")
        print()
        
        opcion = mostrar_menu_principal()
        
        if opcion == "1":
            # ── VER SIGUIENTE VÍDEO ──────────────────
            # Regenerar cola si está vacía
            if not cola_recomendaciones:
                cola_recomendaciones = generar_candidatos(usuario, todos_los_videos, n=10)
            
            # Tomar el primer vídeo de la cola (el mejor rankeado)
            video_actual = cola_recomendaciones.pop(0)
            
            # Reproducir y recoger feedback
            accion, tiempo = reproducir_video(usuario, video_actual)
            
            # ── APRENDIZAJE: actualizar preferencias ──
            actualizar_preferencias(usuario, video_actual, accion, tiempo)
            
            # Regenerar cola tras feedback (el perfil cambió)
            cola_recomendaciones = generar_candidatos(usuario, todos_los_videos, n=10)
            
            pausar()

        elif opcion == "2":
            # ── VER COLA ────────────────────────────
            if not cola_recomendaciones:
                cola_recomendaciones = generar_candidatos(usuario, todos_los_videos, n=10)
            mostrar_cola_recomendaciones(usuario, todos_los_videos)
            pausar()

        elif opcion == "3":
            # ── VER PERFIL ───────────────────────────
            usuario.mostrar_perfil()
            pausar()

        elif opcion == "4":
            # ── VER ESTADÍSTICAS ─────────────────────
            mostrar_estadisticas(usuario)
            pausar()

        elif opcion == "5":
            # ── SALIR ────────────────────────────────
            limpiar_pantalla()
            print(f"\n  👋 ¡Hasta luego, {usuario.nombre}!")
            print(f"  Viste {usuario.total_vistos} vídeos y diste {usuario.total_likes} likes.")
            print()
            usuario.mostrar_perfil()
            print()
            print("  [El algoritmo ha guardado tu perfil en memoria de sesión]")
            print()
            ejecutando = False
        
        else:
            print("  ⚠  Opción no válida. Elige entre 1 y 5.")
            pausar()


# ─────────────────────────────────────────────
#  PUNTO DE ENTRADA
# ─────────────────────────────────────────────

if __name__ == "__main__":
    # Esto es equivalente a: if (argv[0] == "main") en C
    # Solo ejecuta main() si corres este archivo directamente
    main()
