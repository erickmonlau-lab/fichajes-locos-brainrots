# -*- coding: utf-8 -*-
# =============================================================================
#  MOLDE BASE MAESTRO PARA SKINS DE ROBLOX
#  Construye esqueleto (Base_Rig) + maniquí con pesos y UV (Base_Mesh).
#
#  Compatible con Blender 4.2 o superior. La versión se detecta sola.
#  Uso: pestaña Scripting > Open (o New y pegar) > Run Script (Alt+P).
#
#  Ejes: el personaje mira a -Y, arriba es +Z, los pies apoyan en Z = 0.
#        Su lado IZQUIERDO ("Left" / ".L") está en +X.
# =============================================================================

import math
import os

import bpy
from mathutils import Matrix, Vector

# =============================================================================
#  1. PARÁMETROS EDITABLES
# =============================================================================

# Qué hace el script al ejecutarlo:
#   "BUILD"    -> construye el molde base (y lo valida)
#   "VALIDATE" -> solo valida lo que ya hay en la escena
#   "EXPORT"   -> solo exporta a FBX lo que ya hay (no reconstruye nada)
ACTION = "BUILD"

HEIGHT = 1.80                 # Altura total en metros
HEADS_TALL = 7.4              # Altura en cabezas (6.0 - 7.6; 7.4 = medido en referencias)
BODY_TYPE = "medium_masc"     # "medium_masc" | "medium_fem" | "large"
A_POSE_ANGLE_DEG = 42.0       # Separación brazo-torso (0 = pegado, 90 = Pose T)
ELBOW_BEND_DEG = 8.0          # Flexión natural del codo (el codo apunta atrás)

RIG_MODE = "R15"              # "R15" | "CUSTOM"
ROOT_BONE_NAME = "HumanoidRootPart"  # Raíz en modo R15
INCLUDE_NECK_BONE = False     # R15: añade "HeadBase" (cráneo) como hijo de "Head"
                              #   (cuello), que es el esquema oficial de Roblox.
                              #   CUSTOM siempre lleva cuello.
INCLUDE_FINGERS = False       # Añade 3 huesos por dedo (nombres oficiales Roblox)

SUBDIVISION_LEVEL = 1         # 0 = jaula low poly | 1 = maniquí | 2 = solo esculpir (supera 20000 tris)
ADD_CHECKER_MATERIAL = False  # True = material de cuadros para revisar las UV
ADD_HEIGHT_GUIDE = True       # Regla de altura en 01_Reference
PROTECT_BASE = True           # Bloquea transformaciones y selección de Base_Mesh

# Si ya tienes objetos en 02_Skins, reconstruir la base podría romper sus
# modificadores. Por eso el script se detiene salvo que pongas esto en True.
ALLOW_REBUILD_WITH_SKINS = False

# --- Exportación ---
AUTO_EXPORT_FBX = False       # True = exporta la base al terminar BUILD
EXPORT_CONTENT = "BASE"       # "BASE" = Base_Mesh | "SKINS" = mallas de 02_Skins
EXPORT_PATH = "//molde_base_roblox.fbx"   # "//" = carpeta del .blend guardado
# Altura final deseada en studs, importando en Studio con Scale Unit = Studs.
# None = exporta en metros a tamaño real (1.80).
EXPORT_TARGET_STUDS = 5.25

METERS_PER_STUD = 0.28        # Equivalencia oficial de Roblox

# Arquetipos: multiplicadores sobre el cuerpo neutro interno (1.00 = neutro).
# "medium_masc" está ajustado con medidas tomadas sobre imágenes públicas de
# personajes medios de shooter estilizado: cabeza pequeña, hombros altos, cintura
# firme, manos grandes y gemelos que se afinan hasta un tobillo estrecho.
BODY_PRESETS = {
    "medium_masc": dict(shoulders=0.88, chest=0.96, bust=0.00, waist=1.04,
                        hips=0.99, neck=0.93, arms=0.98, forearms=1.00,
                        legs=0.96, calves=0.96, head=1.00, hands=1.07, feet=1.04),
    "medium_fem":  dict(shoulders=0.92, chest=0.92, bust=1.00, waist=0.86,
                        hips=1.06, neck=0.88, arms=0.84, forearms=0.96,
                        legs=1.02, calves=1.06, head=1.00, hands=1.00, feet=1.02),
    "large":       dict(shoulders=1.24, chest=1.27, bust=0.00, waist=1.24,
                        hips=1.13, neck=1.36, arms=1.36, forearms=1.52,
                        legs=1.20, calves=1.26, head=1.00, hands=1.26, feet=1.20),
}

# =============================================================================
#  2. NOMBRES Y CONSTANTES INTERNAS
# =============================================================================

COL_BASE, COL_REF, COL_SKINS = "00_Master_Base", "01_Reference", "02_Skins"
RIG_NAME, MESH_NAME = "Base_Rig", "Base_Mesh"
MAX_INFLUENCES = 4
FINGERS = ("Index", "Middle", "Ring", "Pinky")   # De delante hacia atrás

REF_H = 1.80   # Todas las medidas internas están dadas para 1.80 m


def check_config():
    """Detiene el script con un mensaje claro si algún parámetro no es válido."""
    if bpy.app.version < (4, 2, 0):
        raise RuntimeError("Este script necesita Blender 4.2 o superior "
                           f"(tienes {bpy.app.version_string}).")
    options = (("ACTION", ACTION, ("BUILD", "VALIDATE", "EXPORT")),
               ("BODY_TYPE", BODY_TYPE, tuple(BODY_PRESETS)),
               ("RIG_MODE", RIG_MODE, ("R15", "CUSTOM")),
               ("EXPORT_CONTENT", EXPORT_CONTENT, ("BASE", "SKINS")),
               ("SUBDIVISION_LEVEL", SUBDIVISION_LEVEL, (0, 1, 2)))
    for name, value, valid in options:
        if value not in valid:
            raise ValueError(f"{name} = {value!r} no es válido. Usa: {valid}")
    ranges = (("HEIGHT", HEIGHT, 0.1, 100.0), ("HEADS_TALL", HEADS_TALL, 6.0, 7.6),
              ("A_POSE_ANGLE_DEG", A_POSE_ANGLE_DEG, 30.0, 60.0),
              ("ELBOW_BEND_DEG", ELBOW_BEND_DEG, 0.0, 25.0))
    for name, value, lo, hi in ranges:
        if not lo <= value <= hi:
            raise ValueError(f"{name} = {value} fuera de rango ({lo} - {hi}).")


# =============================================================================
#  3. MEDIDAS DEL CUERPO (puntos articulares)
# =============================================================================

class Body:
    """Calcula las articulaciones del lado izquierdo (+X) para 1.80 m."""

    def __init__(self):
        p = self.p = BODY_PRESETS[BODY_TYPE]
        self.head_h = REF_H / HEADS_TALL
        self.chin_z = REF_H - self.head_h

        # --- Tronco ---
        self.pelvis = Vector((0, 0.004, 0.945))
        self.spine = Vector((0, 0.000, 1.080))     # Cintura (LowerTorso/UpperTorso)
        self.chest = Vector((0, 0.008, 1.235))     # Solo en modo CUSTOM
        self.neck = Vector((0, 0.022, 1.495))      # Base del cuello
        self.skull = Vector((0, 0.006, self.chin_z + 0.030))
        self.head_top = Vector((0, 0.006, REF_H))

        # --- Brazo en Pose A ---
        a = math.radians(A_POSE_ANGLE_DEG)
        self.arm_dir = Vector((math.sin(a), 0, -math.cos(a)))   # Hacia la mano
        self.arm_up = Vector((math.cos(a), 0, math.sin(a)))     # Dorso / exterior
        half = math.radians(ELBOW_BEND_DEG) * 0.5
        back = Vector((0, 1, 0))
        upper = self.arm_dir * math.cos(half) + back * math.sin(half)
        lower = self.arm_dir * math.cos(half) - back * math.sin(half)
        self.clavicle = Vector((0.022, 0.006, 1.449))
        self.shoulder = Vector((0.203 * p["shoulders"], 0.012, 1.435))
        self.elbow = self.shoulder + upper * 0.272
        self.wrist = self.elbow + lower * 0.245
        self.hand_scale = 1.25 * p["hands"]        # Con hands = 1.00, mano ~12 % mayor que la real
        self.palm_len = 0.092 * self.hand_scale
        self.knuckles = self.wrist + self.arm_dir * self.palm_len

        # --- Pierna ---
        hip_x = 0.094 * p["hips"]
        self.hip = Vector((hip_x, 0.004, 0.915))
        self.knee = Vector((hip_x + 0.012, -0.006, 0.515))
        self.ankle = Vector((hip_x + 0.022, 0.014, 0.092))
        self.foot_scale = 1.22 * p["feet"]         # Con feet = 1.00, pie ~8 % mayor que el real
        self.ball = Vector((self.ankle.x + 0.010, -0.105 * self.foot_scale, 0.030))
        self.toe = Vector((self.ankle.x + 0.015, -0.182 * self.foot_scale, 0.026))


# =============================================================================
#  4. DEFINICIÓN DEL ESQUELETO
# =============================================================================

def side_name(base, side):
    """R15: 'LeftHand' / CUSTOM: 'hand.L'."""
    if RIG_MODE == "R15":
        return ("Left" if side > 0 else "Right") + base
    return base + (".L" if side > 0 else ".R")


# Clave interna -> nombre de hueso en cada modo.
LIMB_NAMES = {
    "clavicle": ("Clavicle", "clavicle"),
    "upper_arm": ("UpperArm", "upper_arm"), "lower_arm": ("LowerArm", "forearm"),
    "hand": ("Hand", "hand"),
    "upper_leg": ("UpperLeg", "thigh"), "lower_leg": ("LowerLeg", "shin"),
    "foot": ("Foot", "foot"),
}
AXIAL_NAMES = {
    "root": (None, "root"), "pelvis": ("LowerTorso", "pelvis"),
    "spine": ("UpperTorso", "spine"), "chest": ("UpperTorso", "chest"),
    "neck": ("Head", "neck"), "head": ("Head", "head"),
}


def bone_name(key, side=0):
    """Traduce una clave interna al nombre del hueso del modo elegido."""
    r15 = RIG_MODE == "R15"
    if key == "root" and r15:
        return ROOT_BONE_NAME
    if key == "head" and r15 and INCLUDE_NECK_BONE:
        return "HeadBase"
    if key in AXIAL_NAMES:
        return AXIAL_NAMES[key][0 if r15 else 1]
    if key.startswith("finger:"):                 # finger:Index:2
        _, finger, num = key.split(":")
        if not INCLUDE_FINGERS:
            return bone_name("hand", side)
        if r15:                                   # LeftHandIndex2
            return side_name(f"Hand{finger}{num}", side)
        return side_name(f"{finger.lower()}_{num}", side)
    if key == "clavicle" and r15:                 # R15 estándar no lleva clavícula
        return "UpperTorso"
    return side_name(LIMB_NAMES[key][0 if r15 else 1], side)


def bone_definitions(b, finger_joints):
    """Lista de (nombre, padre, cabeza, cola, eje_Z_deseado), a 1.80 m.

    REGLA DE ORIENTACIÓN: el eje X local de cada hueso es su bisagra y su signo
    es siempre el mismo en los dos lados:
        rotar en X NEGATIVO = llevar el miembro hacia DELANTE / cerrar la mano
        rotar en X POSITIVO = llevarlo hacia ATRÁS
    Codo: X negativo. Rodilla: X positivo. Así doblan sin torsión y funciona
    'Paste Pose Flipped'.
    """
    back, down = Vector((0, 1, 0)), Vector((0, 0, -1))
    n = bone_name
    custom = RIG_MODE == "CUSTOM"
    defs = [
        # La raíz apunta a +Y con Z arriba: su matriz de reposo es la identidad.
        (n("root"), None, Vector((0, 0, 0)), Vector((0, 0.20, 0)), Vector((0, 0, 1))),
        (n("pelvis"), n("root"), b.pelvis, b.spine, back),
    ]
    if custom:
        defs += [(n("spine"), n("pelvis"), b.spine, b.chest, back),
                 (n("chest"), n("spine"), b.chest, b.neck, back)]
    else:
        defs += [(n("spine"), n("pelvis"), b.spine, b.neck, back)]
    if custom or INCLUDE_NECK_BONE:
        defs += [(n("neck"), n("chest"), b.neck, b.skull, back),
                 (n("head"), n("neck"), b.skull, b.head_top, back)]
    else:
        defs += [(n("head"), n("chest"), b.neck, b.head_top, back)]

    for side in (1, -1):
        def m(v, s=side):
            return Vector((v.x * s, v.y, v.z))
        arm_parent = n("chest")
        if custom:
            defs.append((n("clavicle", side), arm_parent, m(b.clavicle), m(b.shoulder), back))
            arm_parent = n("clavicle", side)
        hand = n("hand", side)
        defs += [
            (n("upper_arm", side), arm_parent, m(b.shoulder), m(b.elbow), back),
            (n("lower_arm", side), n("upper_arm", side), m(b.elbow), m(b.wrist), back),
            (hand, n("lower_arm", side), m(b.wrist), m(b.knuckles), back),
        ]
        if INCLUDE_FINGERS:
            for finger, (pts, dorsal) in finger_joints.items():
                parent = hand
                for i in range(3):
                    name = n(f"finger:{finger}:{i + 1}", side)
                    defs.append((name, parent, m(pts[i]), m(pts[i + 1]), m(dorsal)))
                    parent = name
        defs += [
            (n("upper_leg", side), n("pelvis"), m(b.hip), m(b.knee), back),
            (n("lower_leg", side), n("upper_leg", side), m(b.knee), m(b.ankle), back),
            (n("foot", side), n("lower_leg", side), m(b.ankle), m(b.ball), down),
        ]
    return defs


# =============================================================================
#  5. JAULA DE MODELADO (solo quads, mitad izquierda + espejo exacto)
# =============================================================================
#  Todo el cuerpo es UNA superficie cerrada hecha de anillos conectados:
#    - Torso y cabeza: 16 columnas (en la mitad izquierda: 0 = centro del pecho,
#      4 = costado, 8 = centro de la espalda).
#    - Brazos y piernas: anillos de 12 vértices que nacen del propio torso.
#    - Dedos: anillos de 6 vértices que nacen de la palma.
#  Cada vértice lleva ya sus pesos, que se suavizan al subdividir la malla.

class Cage:
    def __init__(self):
        self.co, self.weights, self.center = [], [], []
        self.faces, self.seams = [], set()
        self.soft = set()      # Pliegues que no se inflan al compensar (axila, ingle...)

    def vert(self, co, weights, center=False):
        co = Vector(co)
        if center:
            co.x = 0.0
        self.co.append(co)
        self.weights.append(dict(weights))
        self.center.append(center)
        return len(self.co) - 1

    def seam(self, *path):
        for a, b in zip(path, path[1:]):
            self.seams.add(frozenset((a, b)))

    def bridge(self, r0, r1, closed=True, skip=()):
        """Une dos anillos con quads; r1 está más lejos del origen del tubo."""
        n = len(r0)
        for i in range(n if closed else n - 1):
            if i in skip:
                continue
            j = (i + 1) % n
            self.faces.append((r0[i], r0[j], r1[j], r1[i]))


def lerp(a, b, t):
    return a + (b - a) * t


def mix(a, b, t):
    """Pesos: (1 - t) para el hueso a y t para el hueso b."""
    if t <= 0.0:
        return {a: 1.0}
    if t >= 1.0:
        return {b: 1.0}
    return {a: 1.0 - t, b: t}


def spow(v, e):
    return math.copysign(abs(v) ** e, v)


def build_torso_and_head(c, b):
    p = b.p
    sh, ch, wa, hi = p["shoulders"], p["chest"], p["waist"], p["hips"]
    nk, bust = p["neck"], p["bust"]

    def ring(z, w, front, back, weights, ex=0.85, dz=None, dx=None, dy=None):
        """Medio anillo de 9 puntos. w = semiancho; front/back = Y extremos."""
        ids = []
        cy, ry = (front + back) * 0.5, (back - front) * 0.5
        for i in range(9):
            t = math.pi * i / 8
            x, y = w * abs(math.sin(t)) ** ex, cy - ry * spow(math.cos(t), ex)
            x += dx[i] if dx else 0.0
            y += dy[i] if dy else 0.0
            ids.append(c.vert((x, y, z + (dz[i] if dz else 0.0)), weights,
                              center=i in (0, 8)))
        return ids

    # --- Torso, de abajo arriba -------------------------------------------
    sp = mix("spine", "chest", 0.5)
    rows = [
        # Ingle: el borde sube por el costado siguiendo la línea de la cadera.
        ring(0.868, 0.170 * hi, -0.094, 0.112 * hi, {"pelvis": 1},
             dz=[0, .010, .030, .047, .055, .046, .026, .006, -.004]),
        ring(0.965, 0.169 * lerp(hi, wa, .25), -0.098 * wa, 0.118 * hi, {"pelvis": 1},
             dz=[0, 0, .004, .008, .010, .008, .004, 0, 0]),
        ring(1.030, 0.150 * lerp(wa, hi, .5), -0.094 * wa, 0.093, mix("pelvis", "spine", .20)),
        ring(1.080, 0.138 * wa, -0.092 * wa, 0.078 * wa, mix("pelvis", "spine", .50)),
        ring(1.134, 0.145 * lerp(wa, ch, .35), -0.096 * wa, 0.080 * wa, mix("pelvis", "spine", .85)),
        ring(1.208, 0.172 * lerp(ch, wa, .15), -0.112 * ch, 0.102 * ch, sp),
        ring(1.281, 0.194 * ch, -0.134 * ch, 0.118 * ch, {"chest": 1},
             dy=[.010, -.018 * bust - .004, -.022 * bust - .004, 0, 0, 0, 0, 0, -.006]),
    ]
    arm_lo = rows[-1]
    # Filas a la altura del brazo. Entre las columnas 2 y 6 está el hueco del
    # hombro: esas columnas interiores no existen en la fila intermedia.
    arm_mid = ring(1.382, 0.196 * ch * sh, -0.122 * ch, 0.116 * ch, {"chest": 1},
                   dy=[.010, -.004 - .006 * bust, 0, 0, 0, 0, 0, 0, -.006])
    arm_hi = ring(1.467, 0.186 * sh, -0.092, 0.106, {"chest": 1}, ex=0.75,
                  dz=[-.010, -.006, .002, .016, .024, .018, .010, .004, .004])
    # Trapecio y cuello
    trap = ring(1.506, 0.110 * lerp(sh, nk, .5), -0.050, 0.090, {"chest": 1},
                dz=[-.020, -.014, -.002, .006, .008, .010, .010, .010, .010])
    neck0 = ring(1.527, 0.071 * nk, -0.046 * nk, 0.082, mix("chest", "neck", .5),
                 ex=1, dz=[-.014, -.012, -.006, 0, .004, .006, .008, .008, .008])
    c.neck_rows = [rows[-1], arm_mid, arm_hi, trap, neck0]

    for r0, r1 in zip(rows, rows[1:]):
        c.bridge(r0, r1, closed=False)
    c.bridge(arm_lo, arm_mid, closed=False, skip=(2, 3, 4, 5))
    c.bridge(arm_mid, arm_hi, closed=False, skip=(2, 3, 4, 5))
    c.bridge(arm_hi, trap, closed=False)
    c.bridge(trap, neck0, closed=False)

    # Vértices sobrantes del hueco (se eliminan al final por no tener caras).
    # Borde del hueco del hombro, 12 vértices: fila superior de delante a atrás,
    # columna trasera, fila inferior de atrás a delante y columna delantera.
    armhole = [arm_hi[i] for i in (2, 3, 4, 5, 6)] + [arm_mid[6]] + \
              [arm_lo[i] for i in (6, 5, 4, 3, 2)] + [arm_mid[2]]

    # --- Cabeza -----------------------------------------------------------
    # Perfil en fracciones de la altura de cabeza (0 = barbilla, 1 = coronilla).
    hh, hz = b.head_h * p["head"], REF_H - b.head_h * p["head"]
    hw = b.head_h * 0.338 * p["head"]
    hc = 0.004                                  # Centro en Y de la cabeza

    def head_ring(t, w, front, back, weights, ex=.92, dz=None, dy=None, dx=None):
        return ring(hz + hh * t, hw * w, hc - hh * front, hc + hh * back, weights, ex,
                    [hh * v for v in dz] if dz else None,
                    [hh * v for v in dx] if dx else None,
                    [hh * v for v in dy] if dy else None)

    H = {"head": 1}
    neck1 = ring(lerp(1.529, hz, .62), 0.065 * nk, -0.050 * nk, 0.074, mix("neck", "head", .25),
                 ex=1, dz=[-.006, -.005, -.002, 0, .004, .008, .012, .014, .014])
    head_rows = [
        neck0, neck1,
        # Papada: transición cuello -> mandíbula
        head_ring(.045, .78, .215, .300, mix("neck", "head", .75), 1,
                  dz=[-.030, -.020, .015, .060, .100, .115, .120, .120, .120]),
        # Barbilla / línea de la mandíbula
        head_ring(.045, .84, .400, .345, H, .92,
                  dz=[-.030, -.022, .010, .080, .150, .180, .190, .190, .190]),
        # Boca
        head_ring(.200, .930, .425, .410, H, .90,
                  dz=[0, 0, .010, .040, .080, .100, .110, .110, .110]),
        # Base de la nariz
        head_ring(.335, .985, .430, .450, H, .88, dy=[-.045, .008, 0, 0, 0, 0, 0, 0, 0],
                  dz=[0, 0, .005, .015, .030, .040, .045, .045, .045]),
        # Ojos: cuencas ligeramente hundidas
        head_ring(.480, 1.00, .430, .475, H, .88, dy=[-.008, .034, .016, 0, 0, 0, 0, 0, 0]),
        # Cejas
        head_ring(.590, 1.01, .447, .485, H, .88),
        # Frente
        head_ring(.735, .965, .425, .470, H, .95),
        head_ring(.880, .770, .330, .375, H, 1),
    ]
    for r0, r1 in zip(head_rows, head_rows[1:]):
        c.bridge(r0, r1, closed=False)
    # Coronilla: rejilla de 4x4 quads (2x4 en la mitad), sin polos ni n-gons.
    top = head_rows[-1]
    zt, yf, yb = hz + hh * .985, hc - hh * .165, hc + hh * .21
    g = {}
    for col, x in ((0, 0.0), (1, hw * .46)):
        for row in range(3):
            y = lerp(yf, yb, row / 2) if col == 0 else lerp(yf * .92, yb * .92, row / 2)
            z = zt + (hh * .012 if row == 1 else -hh * .014) - (hh * .024 if col else 0)
            g[col, row] = c.vert((x, y, z), H, center=col == 0)
    c.faces += [
        (top[0], top[1], g[1, 0], g[0, 0]), (top[1], top[2], top[3], g[1, 0]),
        (g[0, 0], g[1, 0], g[1, 1], g[0, 1]), (g[1, 0], top[3], top[4], g[1, 1]),
        (g[0, 1], g[1, 1], g[1, 2], g[0, 2]), (g[1, 1], top[4], top[5], g[1, 2]),
        (g[0, 2], g[1, 2], top[7], top[8]), (g[1, 2], top[5], top[6], top[7]),
    ]

    # --- Costuras UV ---
    c.seam(*neck0)                                               # Cuello
    c.seam(*[r[4] for r in rows])                                # Costado
    c.seam(arm_hi[4], trap[4], neck0[4])                         # Hombro
    c.seam(*head_rows[2])                                        # Bajo la mandíbula
    c.seam(*[r[8] for r in head_rows[:3]])                       # Cuello, por detrás
    # Cara y nuca en islas separadas, cortando por detrás de las orejas.
    c.seam(*[r[5] for r in head_rows[2:]], g[1, 2], g[0, 2])
    c.seam(*armhole, armhole[0])                                 # Sisa
    c.seam(*rows[0])                                             # Ingle
    return rows[0], armhole


def frame_ring(c, center, axis_a, axis_b, ra, rb, weights, table, ex=0.95):
    """Anillo sobre los ejes a/b. 'table' da el ángulo (grados) de cada vértice."""
    ids = []
    for deg in table:
        t = math.radians(deg)
        ids.append(c.vert(center + axis_a * (ra * spow(math.cos(t), ex))
                          + axis_b * (rb * spow(math.sin(t), ex)), weights))
    return ids


def build_arm(c, b, armhole):
    """Brazo y mano. Devuelve las articulaciones de los dedos."""
    p = b.p
    front, up = Vector((0, -1, 0)), b.arm_up
    # Índices del anillo (igual que la sisa): 0-4 dorso de delante a atrás,
    # 5 borde trasero, 6-10 palma de atrás a delante, 11 borde delantero.
    table = [40, 65, 90, 115, 140, 180, 220, 245, 270, 295, 320, 360]
    d1 = (b.elbow - b.shoulder).normalized()
    d2 = (b.wrist - b.elbow).normalized()
    L1, L2 = (b.elbow - b.shoulder).length, (b.wrist - b.elbow).length
    f1 = up.cross(d1).normalized()
    f1 = f1 if f1.dot(front) > 0 else -f1
    f2 = up.cross(d2).normalized()
    f2 = f2 if f2.dot(front) > 0 else -f2
    fe = (f1 + f2).normalized()                    # Plano bisector en el codo
    k, q = p["arms"], p["forearms"]                # Brazo y antebrazo

    # (centro, eje frontal, semiancho frontal, semigrosor, pesos)
    S, E = b.shoulder, b.elbow
    specs = [
        (S + d1 * .070 + up * .010, f1, .076 * lerp(1, k, .7), .067 * lerp(1, k, .7), mix("shoulder", "upper_arm", .80)),
        (S + d1 * .124 + up * .006, f1, .071 * k, .065 * k, {"upper_arm": 1}),
        (S + d1 * (L1 * .62), f1, .062 * k, .059 * k, {"upper_arm": 1}),
        (S + d1 * (L1 - .036), f1, .052 * k, .049 * k, mix("upper_arm", "lower_arm", .10)),
        (E, fe, .050 * lerp(k, q, .4), .048 * lerp(k, q, .4), mix("upper_arm", "lower_arm", .50)),
        (E + d2 * .036, f2, .054 * q, .051 * q, mix("upper_arm", "lower_arm", .90)),
        (E + d2 * (L2 * .38), f2, .056 * q, .052 * q, {"lower_arm": 1}),
        (E + d2 * (L2 * .72), f2, .047 * q, .042 * q, {"lower_arm": 1}),
        (b.wrist - d2 * .024, f2, .039 * q, .034 * q, mix("lower_arm", "hand", .12)),
    ]
    rings = [armhole] + [frame_ring(c, ce, fa, up, ra, rb, w, table)
                         for ce, fa, ra, rb, w in specs]
    # --- Mano ---
    hs, d = b.hand_scale, b.arm_dir
    hand_table = [32, 62, 90, 118, 148, 180, 212, 242, 270, 298, 328, 360]
    W = b.wrist
    rings.append(frame_ring(c, W, front, up, lerp(.038 * q, .032 * hs, .5),
                            lerp(.032 * q, .025 * hs, .5), mix("lower_arm", "hand", .5), table))
    rings.append(frame_ring(c, W + d * .022 * hs, front, up, .038 * hs, .024 * hs,
                            mix("lower_arm", "hand", .92), hand_table, .85))
    thumb0 = len(rings)
    rings.append(frame_ring(c, W + d * .052 * hs, front, up, .044 * hs, .022 * hs,
                            {"hand": 1}, hand_table, .75))
    # Nudillos: 4 columnas regulares (una por dedo) con arco natural.
    kn_y = [.0460, .0230, 0, -.0230, -.0450]
    arc = [-.006, .001, .003, -.003, -.013]
    kup, kdown = [.013, .017, .018, .016, .012], [-.013, -.014, -.014, -.014, -.013]
    base = W + d * b.palm_len

    def knuckle(i, h):
        # El borde de los dedos extremos se asigna solo a su dedo.
        w = {f"finger:{FINGERS[min(max(i - 1, 0), 3)]}:1": .5, "hand": .5} \
            if i in (0, 4) else \
            {f"finger:{FINGERS[i - 1]}:1": .25, f"finger:{FINGERS[i]}:1": .25, "hand": .5}
        if i == 0:
            w = {"finger:Index:1": .5, "hand": .5}
        bulge = (.004 if i == 0 else -.004 if i == 4 else 0) if h == 0 else 0
        return c.vert(base + front * ((kn_y[i] + bulge) * hs) + d * (arc[i] * hs)
                      + up * (h * hs), w)
    k_top = [knuckle(i, kup[i]) for i in range(5)]
    k_bot = [knuckle(i, kdown[i]) for i in range(5)]
    k_mid = [knuckle(i, 0) for i in range(5)]
    rings.append(k_top + [k_mid[4]] + k_bot[::-1] + [k_mid[0]])
    # El pulgar nace del borde delantero (segmentos 10 y 11) de la palma.
    for i, (r0, r1) in enumerate(zip(rings, rings[1:])):
        c.bridge(r0, r1, skip=(10, 11) if i == thumb0 - 1 else ())

    joints = {}

    def digit(name, ring0, origin, direction, wide, dorsal, length, radius):
        """Dedo: anillos de 6 (dorso x2, lado, palma x2, lado) y punta de 2 quads."""
        j = [0.0, .43, .73, 1.0]
        joints[name] = ([origin + direction * (length * t) for t in j], dorsal)
        f1_, f2_, f3_ = (f"finger:{name}:{i}" for i in (1, 2, 3))
        prof = [(.17, 1.00, {f1_: 1}), (.36, .96, mix(f1_, f2_, .12)),
                (.43, .97, mix(f1_, f2_, .5)), (.50, .94, mix(f1_, f2_, .88)),
                (.67, .89, mix(f2_, f3_, .12)), (.73, .89, mix(f2_, f3_, .5)),
                (.79, .86, mix(f2_, f3_, .88)), (.93, .72, {f3_: 1})]
        if not INCLUDE_FINGERS:                 # Sin huesos de dedos bastan 3 anillos
            prof = [prof[i] for i in (2, 5, 7)]
        elif name == "Thumb":
            prof = prof[1:]                     # Evita que roce la palma
        prev = ring0
        sides = [(ring0[2], ring0[5])]
        for t, s, w in prof:
            ce, r = origin + direction * (length * t), radius * s
            tip = r * .45 if t > .9 else 0.0     # Punta redondeada
            cur = [c.vert(ce + wide * (r * a) + dorsal * (r * h)
                          + direction * (0 if h else tip), w)
                   for a, h in ((.82, .88), (-.82, .88), (-1.12, 0), (-.82, -.88), (.82, -.88), (1.12, 0))]
            c.bridge(prev, cur)
            sides.append((cur[2], cur[5]))
            prev = cur
        # Tapa: los 6 vértices se cierran con dos quads que comparten la línea media.
        c.faces += [(prev[0], prev[1], prev[2], prev[5]), (prev[5], prev[2], prev[3], prev[4])]
        c.seam(*[s[0] for s in sides], *[s[1] for s in reversed(sides)])

    lengths, radii = (.074, .082, .076, .061), (.0098, .0101, .0097, .0090)
    fan = (.10, .03, -.04, -.12)               # Ligera apertura en abanico
    for i, name in enumerate(FINGERS):
        ring0 = [k_top[i], k_top[i + 1], k_mid[i + 1], k_bot[i + 1], k_bot[i], k_mid[i]]
        origin = sum((c.co[v] for v in ring0), Vector()) / 6
        direction = (d + front * fan[i] - up * .06).normalized()
        dorsal = (up - direction * up.dot(direction)).normalized()
        wide = front - direction * front.dot(direction)
        wide = (wide - dorsal * wide.dot(dorsal)).normalized()
        digit(name, ring0, origin, direction, wide, dorsal, lengths[i] * hs, radii[i] * hs)

    # Pulgar: sale hacia delante y hacia la punta de los dedos.
    ra, rb = rings[thumb0 - 1], rings[thumb0]
    direction = (d * .66 + front * .80 - up * .26).normalized()
    ring0 = [rb[0], ra[0], ra[11], ra[10], rb[10], rb[11]]
    dorsal = (up - direction * up.dot(direction)).normalized()
    wide = direction.cross(dorsal)
    wide = wide if wide.dot(d) > 0 else -wide
    origin = sum((c.co[v] for v in ring0), Vector()) / 6 - direction * (.004 * hs)
    c.soft.update(ring0)
    digit("Thumb", ring0, origin, direction, wide, dorsal, .074 * hs, .0118 * hs)

    c.soft.update(armhole[5:])                   # Pliegue de la axila

    # --- Costuras UV: manga por debajo, muñeca, y mano en dorso + palma ---
    wrist_i = 10
    c.seam(*[r[8] for r in rings[:wrist_i + 1]])
    c.seam(*rings[wrist_i], rings[wrist_i][0])
    for i in range(wrist_i, len(rings) - 1):
        c.seam(rings[i][5], rings[i + 1][5])
        if i != thumb0 - 1:
            c.seam(rings[i][11], rings[i + 1][11])
    return joints


def build_leg(c, b, half_ring):
    p = b.p
    k, X, F = p["legs"], Vector((1, 0, 0)), Vector((0, -1, 0))
    # Tira de la entrepierna: 3 vértices centrales entre pubis y glúteos.
    y0, y1 = c.co[half_ring[0]].y, c.co[half_ring[8]].y
    crotch = [c.vert((0, lerp(y1, y0, t), z), {"pelvis": 1}, center=True)
              for t, z in ((.27, .846), (.52, .838), (.76, .846))]
    # Anillo de 12: 0 = delante, 4 = exterior, 8 = detrás, 9-11 = interior.
    top = list(half_ring) + crotch
    table = [90, 67.5, 45, 22.5, 0, -22.5, -45, -67.5, -90, -135, -180, -225]
    hip, knee, ankle = b.hip, b.knee, b.ankle

    def leg_point(z):
        if z >= knee.z:
            return knee.lerp(hip, (z - knee.z) / (hip.z - knee.z))
        return ankle.lerp(knee, (z - ankle.z) / (knee.z - ankle.z))

    # (altura, semiancho, semifondo, desplazamiento atrás, peso)
    specs = [
        (.800, .094, .102, .006, mix("pelvis", "upper_leg", .90)),
        (.715, .089, .096, .000, {"upper_leg": 1}),
        (.635, .077, .083, -.002, {"upper_leg": 1}),
        (.563, .065, .069, .000, mix("upper_leg", "lower_leg", .10)),
        (.515, .061, .066, .000, mix("upper_leg", "lower_leg", .50)),
        (.467, .059, .063, .006, mix("upper_leg", "lower_leg", .90)),
        (.372, .064, .070, .016, {"lower_leg": 1}),
        (.240, .048, .053, .010, {"lower_leg": 1}),
        (.140, .036, .043, .003, mix("lower_leg", "foot", .10)),
    ]
    rings = [top]
    for z, w, dp, off, wt in specs:
        s = k if z > .48 else p["calves"] if z > .2 else lerp(p["calves"], 1, .3)
        ce = leg_point(z) + Vector((0, off, 0))
        # El interior del muslo nunca puede cruzar el plano central.
        rw = min(w * s, ce.x - .009)
        shift = w * s - rw                       # Lo que falta se añade por fuera
        rings.append(frame_ring(c, ce + X * shift * .5, X, F, rw + shift * .5, dp * s, wt, table))
    # Peso intermedio en la ingle exterior para que la cadera doble limpia.
    for i, t in enumerate((.35, .42, .50, .55, .55, .55, .50, .42, .35)):
        c.weights[half_ring[i]] = mix("pelvis", "upper_leg", t)
    c.weights[half_ring[0]] = c.weights[half_ring[8]] = {"pelvis": 1}

    # --- Pie: los anillos giran de horizontal (tobillo) a vertical (punta) ---
    fs, ax = b.foot_scale, ankle.x
    foot = [
        # y centro, z centro, giro, semiancho, semialto arriba, abajo, desv. X, pesos
        (.012, .094, 8, .036, .046, .045, 0, mix("lower_leg", "foot", .50)),
        (.004, .066, 34, .044, .064, .066, .001, mix("lower_leg", "foot", .92)),
        (-.030, .046, 68, .046, .050, .062, .003, {"foot": 1}),
        (-.075, .036, 88, .050, .036, .042, .006, {"foot": 1}),
        (-.118, .031, 90, .055, .028, .036, .010, {"foot": 1}),
        (-.156, .028, 90, .050, .024, .033, .012, {"foot": 1}),
        (-.184, .024, 90, .034, .015, .020, .012, {"foot": 1}),
    ]
    for n, (y, z, rot, w, hu, hd, ox, wt) in enumerate(foot):
        r = math.radians(rot)
        a_up = Vector((0, -math.cos(r), math.sin(r)))   # 0º = delante, 90º = arriba
        s = 1.0 if n == 0 else fs
        ce = Vector((ax + ox, y * s, z))
        ids = []
        for deg in table:
            t = math.radians(deg)
            v = spow(math.sin(t), .85 if n > 1 else 1)
            u = spow(math.cos(t), .85 if n > 1 else 1)
            ids.append(c.vert(ce + X * (w * (s * .9 if n else 1.0) * u) + a_up * ((hu if v > 0 else hd) * v), wt))
        rings.append(ids)
    for r0, r1 in zip(rings, rings[1:]):
        c.bridge(r0, r1)
    # Puntera: rejilla de 4x2 quads. Fila superior 10-11-0-1-2, inferior 8...
    t = rings[-1]
    row_top, row_bot = [t[11], t[0], t[1], t[2], t[3]], [t[9], t[8], t[7], t[6], t[5]]
    left, right = t[10], t[4]
    mid = [left]
    for i in (1, 2, 3):
        mid.append(c.vert((c.co[row_top[i]] + c.co[row_bot[i]]) * .5
                          + F * (.007 * fs), {"foot": 1}))
    mid.append(right)
    for i in range(4):
        c.faces += [(row_top[i], row_top[i + 1], mid[i + 1], mid[i]),
                    (mid[i], mid[i + 1], row_bot[i + 1], row_bot[i])]

    c.soft.update(crotch, half_ring[:3], half_ring[6:], rings[-1])
    c.soft.update(rings[len(specs) + 1][i] for i in (11, 0, 1))   # Empeine

    # --- Costuras UV: pernera por el interior, tobillo y suela ---
    ankle_i = 10
    c.seam(*[r[10] for r in rings[:ankle_i + 1]])
    c.seam(half_ring[8], *crotch, half_ring[0])
    c.seam(*rings[ankle_i], rings[ankle_i][0])
    sole = ankle_i + 1
    c.seam(rings[ankle_i][8], rings[sole][8])                    # Talón
    c.seam(rings[sole][9], rings[sole][8], rings[sole][7], rings[sole][6])
    c.seam(*[r[9] for r in rings[sole:]])
    c.seam(*[r[6] for r in rings[sole:]])
    c.seam(row_bot[0], row_bot[1], row_bot[2], row_bot[3])


def mirror_cage(c):
    """Duplica la mitad izquierda en -X con simetría exacta y suelda el centro."""
    used = sorted({v for f in c.faces for v in f})
    left = {v: i for i, v in enumerate(used)}
    co, wt, right = [c.co[v].copy() for v in used], [], {}
    wt = [{(k, 1): w for k, w in c.weights[v].items()} for v in used]
    for v in used:
        if c.center[v]:
            right[v] = left[v]
        else:
            right[v] = len(co)
            co.append(Vector((-c.co[v].x, c.co[v].y, c.co[v].z)))
            wt.append({(k, -1): w for k, w in c.weights[v].items()})
    faces = [tuple(left[v] for v in f) for f in c.faces]
    faces += [tuple(right[v] for v in reversed(f)) for f in c.faces]
    seams = set()
    for e in c.seams:
        a, b_ = tuple(e)
        if a in left and b_ in left:
            seams |= {frozenset((left[a], left[b_])), frozenset((right[a], right[b_]))}
    soft = {m[v] for v in c.soft if v in left for m in (left, right)}
    return co, wt, faces, seams, soft


def subdivide(co, wt, faces, seams):
    """Una iteración de Catmull-Clark. Los pesos se suavizan con la malla, así
    la suma por vértice sigue siendo 1 y las transiciones quedan limpias."""
    def wsum(items):
        out = {}
        for d, f in items:
            for k_, w in d.items():
                out[k_] = out.get(k_, 0.0) + w * f
        return out

    n = len(co)
    fp = [sum((co[v] for v in f), Vector()) / 4 for f in faces]
    fw = [wsum((wt[v], .25) for v in f) for f in faces]
    edges, vf = {}, [[] for _ in range(n)]
    for i, f in enumerate(faces):
        for j, v in enumerate(f):
            vf[v].append(i)
            edges.setdefault(frozenset((v, f[(j + 1) % 4])), []).append(i)
    ve = [[] for _ in range(n)]
    for e in edges:
        for v in e:
            ve[v].append(e)
    new_co, new_wt = [], []
    for v in range(n):
        k_ = len(vf[v])
        q = sum((fp[f] for f in vf[v]), Vector()) / k_
        r = sum((co[a] for e in ve[v] for a in e), Vector()) / (2 * k_)
        new_co.append((q + r * 2 + co[v] * (k_ - 3)) / k_)
        items = [(fw[f], 1 / k_ ** 2) for f in vf[v]] + [(wt[v], (k_ - 3) / k_)]
        items += [(wt[a], 1 / k_ ** 2) for e in ve[v] for a in e]
        new_wt.append(wsum(items))
    eid, new_seams = {}, set()
    for e, fs in edges.items():
        a, b_ = tuple(e)
        eid[e] = len(new_co)
        new_co.append((co[a] + co[b_] + fp[fs[0]] + fp[fs[1]]) / 4)
        new_wt.append(wsum(((wt[a], .25), (wt[b_], .25), (fw[fs[0]], .25), (fw[fs[1]], .25))))
        if e in seams:
            new_seams |= {frozenset((a, eid[e])), frozenset((eid[e], b_))}
    f0 = len(new_co)
    new_co += fp
    new_wt += fw
    new_faces = []
    for i, f in enumerate(faces):
        for j, v in enumerate(f):
            new_faces.append((v, eid[frozenset((v, f[(j + 1) % 4]))], f0 + i,
                              eid[frozenset((v, f[j - 1]))]))
    return new_co, new_wt, new_faces, new_seams


def compensate_shrink(co, faces, soft, steps=4):
    """Catmull-Clark encoge los volúmenes. Aquí se infla la jaula lo justo para
    que la superficie subdividida pase por las medidas definidas arriba."""
    n, target = len(co), [v.copy() for v in co]
    nb, vf = [set() for _ in range(n)], [[] for _ in range(n)]
    for i, f in enumerate(faces):
        for j, v in enumerate(f):
            nb[v] |= {f[j - 1], f[(j + 1) % 4]}
            vf[v].append(i)
    nb = [sorted(s) for s in nb]
    for _ in range(steps):
        fp = [(co[a] + co[b_] + co[c_] + co[d]) / 4 for a, b_, c_, d in faces]
        moved = []
        for v in range(n):
            if v in soft:
                moved.append(co[v])
                continue
            k = len(vf[v])
            q = sum((fp[f] for f in vf[v]), Vector()) / k
            r = (sum((co[a] for a in nb[v]), Vector()) / k + co[v]) / 2
            smooth = (q + r * 2 + co[v] * (k - 3)) / k
            moved.append(co[v] + (target[v] - smooth) * .8)
        co = moved
    return co


def resolve_weights(raw):
    """Claves internas -> huesos reales; máx. 4 influencias; suma exacta 1."""
    out = []
    for d in raw:
        acc = {}
        for (key, side), w in d.items():
            if key == "shoulder":               # Clavícula en CUSTOM, torso en R15
                key = "clavicle"
            name = bone_name(key, side)
            acc[name] = acc.get(name, 0.0) + w
        # El nombre desempata, para que ambos lados se recorten igual.
        best = sorted(acc.items(), key=lambda it: (-round(it[1], 6), it[0]))
        best = [(k_, w) for k_, w in best if w > 0.01][:MAX_INFLUENCES]
        total = sum(w for _, w in best)
        out.append({k_: w / total for k_, w in best})
    return out


def build_geometry(b):
    """Devuelve vértices, pesos, caras, costuras y articulaciones de los dedos."""
    c = Cage()
    half_ring, armhole = build_torso_and_head(c, b)
    joints = build_arm(c, b, armhole)
    build_leg(c, b, half_ring)
    if RIG_MODE == "CUSTOM":
        # Reparte la zona del hombro entre pecho y clavícula.
        for v, t in ([(v, .55) for v in armhole[0:5]] + [(armhole[5], .35), (armhole[11], .35)]):
            c.weights[v] = mix("chest", "shoulder", t)
        c.weights[c.neck_rows[3][3]] = c.weights[c.neck_rows[3][4]] = mix("chest", "shoulder", .3)
        c.weights[c.neck_rows[3][5]] = mix("chest", "shoulder", .3)
    # La sisa mezcla un poco de brazo para que la axila no se rompa.
    for i, t in enumerate((.18, .28, .34, .28, .18, .16, .10, .16, .20, .16, .10, .16)):
        w = {k_: v * (1 - t) for k_, v in c.weights[armhole[i]].items()}
        w["upper_arm"] = t
        c.weights[armhole[i]] = w

    co, wt, faces, seams, soft = mirror_cage(c)
    if SUBDIVISION_LEVEL:
        co = compensate_shrink(co, faces, soft)
    for _ in range(SUBDIVISION_LEVEL):
        co, wt, faces, seams = subdivide(co, wt, faces, seams)
    # La suavización encoge un poco la coronilla: se estira solo la cabeza
    # para recuperar la altura exacta sin mover ninguna articulación.
    top = max(v.z for v in co)
    z0 = b.chin_z + b.head_h * .45
    for v in co:
        if v.z > z0:
            v.z = z0 + (v.z - z0) * (REF_H - z0) / (top - z0)
        # Suela plana: todo lo que baja del suelo se apoya en Z = 0.
        v.z = max(v.z, 0.0)
    return co, resolve_weights(wt), faces, seams, joints


# =============================================================================
#  6. UTILIDADES DE ESCENA (sin depender de la vista 3D)
# =============================================================================

def set_mode(obj, mode):
    bpy.context.view_layer.objects.active = obj
    if obj.mode != mode:
        bpy.ops.object.mode_set(mode=mode)


def leave_edit_modes():
    obj = bpy.context.view_layer.objects.active
    if obj and obj.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")


def deselect_all():
    for o in bpy.context.view_layer.objects:
        o.select_set(False)


def find_layer_collection(root, name):
    if root.collection.name == name:
        return root
    for child in root.children:
        found = find_layer_collection(child, name)
        if found:
            return found
    return None


def get_collection(name):
    """Crea (o recupera) la colección, enlazada a la escena y visible."""
    col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    layer = find_layer_collection(bpy.context.view_layer.layer_collection, name)
    if layer is None:
        bpy.context.scene.collection.children.link(col)
        bpy.context.view_layer.update()
        layer = find_layer_collection(bpy.context.view_layer.layer_collection, name)
    layer.exclude = False
    layer.hide_viewport = False
    col.hide_viewport = False
    return col


def remove_object(obj):
    data = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    if data is not None and data.users == 0:
        bpy.data.batch_remove([data])


def prepare_scene():
    leave_edit_modes()
    skins = bpy.data.collections.get(COL_SKINS)
    if skins and len(skins.all_objects) and not ALLOW_REBUILD_WITH_SKINS:
        raise RuntimeError(
            f"'{COL_SKINS}' contiene objetos y reconstruir la base podría romperlos. "
            "No se ha tocado nada. Usa ACTION = \"VALIDATE\" o \"EXPORT\", o pon "
            "ALLOW_REBUILD_WITH_SKINS = True si de verdad quieres reconstruir.")
    # Solo se borran los objetos que crea este script; nada más de tu escena.
    for obj in list(bpy.data.objects):
        if obj.get("molde_base"):
            remove_object(obj)
    for name in (RIG_NAME, MESH_NAME):
        if name in bpy.data.objects:
            raise RuntimeError(f"Ya existe un objeto '{name}' que no creó este script. "
                               "Renómbralo antes de ejecutar.")
    units = bpy.context.scene.unit_settings
    units.system, units.scale_length = "METRIC", 1.0
    return [get_collection(n) for n in (COL_BASE, COL_REF, COL_SKINS)]


def tag(obj, collection):
    obj["molde_base"] = True
    collection.objects.link(obj)
    return obj


# =============================================================================
#  7. CREACIÓN DE Base_Rig
# =============================================================================

def create_rig(b, joints, collection):
    s = HEIGHT / REF_H
    arm = bpy.data.armatures.new(RIG_NAME)
    rig = tag(bpy.data.objects.new(RIG_NAME, arm), collection)
    bpy.context.view_layer.update()
    set_mode(rig, "EDIT")
    for name, parent, head, tail, z_axis in bone_definitions(b, joints):
        eb = arm.edit_bones.new(name)
        eb.head, eb.tail = head * s, tail * s
        eb.align_roll(z_axis)
        eb.use_deform = True
        if parent:
            eb.parent = arm.edit_bones[parent]
            eb.use_connect = False              # Sin conectar: evita sorpresas
    set_mode(rig, "OBJECT")
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"                # Cómodo para probar bisagras en X
    arm.display_type = "OCTAHEDRAL"
    rig.show_in_front = True
    return rig


# =============================================================================
#  8. CREACIÓN DE Base_Mesh (malla, pesos, UV, material)
# =============================================================================

def create_material():
    name = "M_Base_Checker" if ADD_CHECKER_MATERIAL else "M_Base"
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (0.55, 0.58, 0.63, 1)
    if bpy.app.version < (5, 0, 0):             # Desde 5.0 siempre usa nodos
        mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return mat
    bsdf.inputs["Base Color"].default_value = (0.55, 0.58, 0.63, 1)
    bsdf.inputs["Roughness"].default_value = 0.7
    if ADD_CHECKER_MATERIAL:
        uv, chk = nodes.new("ShaderNodeUVMap"), nodes.new("ShaderNodeTexChecker")
        uv.uv_map = "UVMap"
        uv.location, chk.location = (-600, 200), (-400, 200)
        chk.inputs["Scale"].default_value = 64
        links.new(uv.outputs["UV"], chk.inputs["Vector"])
        links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def create_mesh(rig, co, weights, faces, seams, collection):
    s = HEIGHT / REF_H
    me = bpy.data.meshes.new(MESH_NAME)
    me.from_pydata([v * s for v in co], [], faces)
    if me.validate(verbose=False):
        raise RuntimeError("La malla generada contenía geometría no válida.")
    for e in me.edges:
        e.use_seam = frozenset(e.vertices) in seams
    me.shade_smooth()                           # API moderna, sin use_auto_smooth
    obj = tag(bpy.data.objects.new(MESH_NAME, me), collection)
    me.materials.append(create_material())

    # Un grupo por hueso con influencia. La raíz no lleva grupo: Roblox exige
    # que el hueso raíz no tenga influencias.
    used = {name for d in weights for name in d}
    for bone in rig.data.bones:
        if bone.name in used:
            obj.vertex_groups.new(name=bone.name)
    for i, d in enumerate(weights):
        for name, w in d.items():
            obj.vertex_groups[name].add((i,), w, "REPLACE")

    # Normales hacia fuera + UV por costuras.
    bpy.context.view_layer.update()
    deselect_all()
    obj.select_set(True)
    set_mode(obj, "EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    if not me.uv_layers:
        set_mode(obj, "OBJECT")
        me.uv_layers.new(name="UVMap")
        set_mode(obj, "EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.004)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()          # Misma densidad en todo el cuerpo
    bpy.ops.uv.pack_islands(margin=0.004)
    bpy.ops.mesh.select_all(action="DESELECT")
    set_mode(obj, "OBJECT")

    # Vinculación al esqueleto
    obj.parent = rig
    obj.matrix_parent_inverse = Matrix.Identity(4)
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
    mod.use_vertex_groups, mod.use_bone_envelopes = True, False
    return obj


# =============================================================================
#  9. REFERENCIA DE ALTURA (01_Reference)
# =============================================================================
#  ESCALA EN ROBLOX: 1 stud = 0.28 m, así que 1.80 m son unos 6.43 studs. Es más
#  alto que el avatar clásico. Para dejarlo en 5 - 5.5 studs tienes dos caminos:
#    A) (recomendado) EXPORT_TARGET_STUDS = 5.25 y, en el importador de Studio,
#       Scale Unit = Studs. El FBX ya sale con esa altura.
#    B) Exportar con EXPORT_TARGET_STUDS = None e importar con Scale Unit = Meter;
#       después, en Studio, Model:ScaleTo(5.25 / 6.43), es decir, ~0.817.
#  No escales Base_Rig en Blender: rompería la compatibilidad entre skins.

def create_height_guide(collection):
    x, y = 0.62 * HEIGHT, 0.0
    w = 0.05 * HEIGHT
    verts, edges = [(x, y, 0), (x, y, HEIGHT)], [(0, 1)]

    def tick(z, length):
        n = len(verts)
        verts.extend(((x, y, z), (x + length, y, z)))
        edges.append((n, n + 1))
    for i in range(int(HEIGHT / 0.10 + 1e-6) + 1):
        tick(i * 0.10, w * (0.9 if i % 5 == 0 else 0.4))
    n = len(verts)                              # Líneas de suelo y altura total
    verts += [(-x, y, 0), (x + w * 2, y, 0), (-x, y, HEIGHT), (x + w * 2, y, HEIGHT)]
    edges += [(n, n + 1), (n + 2, n + 3)]
    me = bpy.data.meshes.new("Guia_Altura")
    me.from_pydata(verts, edges, [])
    objs = [bpy.data.objects.new("Guia_Altura", me)]

    studs = HEIGHT / METERS_PER_STUD
    labels = [("Guia_Texto_Total", f"{HEIGHT:.2f} m  =  {studs:.2f} studs", HEIGHT)]
    if EXPORT_TARGET_STUDS:
        labels.append(("Guia_Texto_Export", f"FBX: {EXPORT_TARGET_STUDS:.2f} studs", HEIGHT * .95))
    for name, body, z in labels:
        cu = bpy.data.curves.new(name, "FONT")
        cu.body, cu.size = body, 0.035 * HEIGHT
        t = bpy.data.objects.new(name, cu)
        t.location = (x + w * 1.2, y, z + 0.01 * HEIGHT)
        t.rotation_euler = (math.pi / 2, 0, 0)  # De frente a la cámara frontal
        objs.append(t)
    for o in objs:
        tag(o, collection)
        o.hide_render, o.hide_select = True, True


def protect_base(rig, mesh):
    """Evita mover la base sin querer. El rig sigue siendo seleccionable para
    poder entrar en Pose Mode; la malla se desbloquea en el Outliner."""
    for o in (rig, mesh):
        o.lock_location = o.lock_rotation = o.lock_scale = (True, True, True)
    mesh.hide_select = True


# =============================================================================
#  10. VALIDACIÓN
# =============================================================================

def transforms_applied(obj, eps=1e-6):
    m = obj.matrix_world
    return all(abs(m[i][j] - (1.0 if i == j else 0.0)) < eps
               for i in range(4) for j in range(4))


def validate(mesh_objects=None):
    """Imprime el informe en consola. Devuelve True si no hay errores."""
    rig = bpy.data.objects.get(RIG_NAME)
    if mesh_objects is None:
        mesh_objects = [o for o in (bpy.data.objects.get(MESH_NAME),) if o]
    print("\n" + "=" * 66)
    print(f" VALIDACIÓN DEL MOLDE BASE  |  Blender {bpy.app.version_string}")
    print("=" * 66)
    if rig is None or not mesh_objects:
        print(f" [ERROR] No encuentro '{RIG_NAME}' o la malla. Ejecuta ACTION = \"BUILD\".")
        return False
    ok_all = True

    def report(label, value, ok=True):
        nonlocal ok_all
        ok_all = ok_all and ok
        print(f" [{'OK' if ok else 'ERROR'}] {label}: {value}")

    bones = rig.data.bones
    deform = {bn.name for bn in bones if bn.use_deform}
    roots = [bn for bn in bones if bn.parent is None]
    report("Huesos", f"{len(bones)} ({len(deform)} de deformación)", len(deform) == len(bones))
    root_ok = len(roots) == 1 and max(
        abs(roots[0].matrix_local[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-5
    report("Raíz única en el origen y sin rotación", ", ".join(r.name for r in roots), root_ok)
    report(f"Transformaciones aplicadas en {rig.name}", transforms_applied(rig), transforms_applied(rig))

    for obj in mesh_objects:
        me = obj.data
        print(f" --- {obj.name} ---")
        zs = [(obj.matrix_world @ v.co).z for v in me.vertices]
        height = max(zs) - min(zs)
        if obj.name == MESH_NAME:
            report("Altura real medida", f"{height:.4f} m ({height / METERS_PER_STUD:.2f} studs)",
                   abs(height - HEIGHT) < 1e-3)
            report("Pies en Z = 0", f"{min(zs):.5f}", abs(min(zs)) < 1e-4)
        else:
            print(f" [INFO] Altura de la pieza: {height:.4f} m")
        groups = {g.index: g.name for g in obj.vertex_groups}
        unweighted = over = bad_sum = root_inf = 0
        for v in me.vertices:
            ws = [(groups.get(g.group), g.weight) for g in v.groups if g.weight > 0]
            ws = [(n, w) for n, w in ws if n in deform]
            unweighted += not ws
            over += len(ws) > MAX_INFLUENCES
            bad_sum += bool(ws) and abs(sum(w for _, w in ws) - 1) > 1e-3
            root_inf += any(roots and n == roots[0].name for n, _ in ws)
        report("Vértices sin peso", unweighted, unweighted == 0)
        report(f"Vértices con más de {MAX_INFLUENCES} influencias", over, over == 0)
        report("Vértices con pesos sin normalizar", bad_sum, bad_sum == 0)
        report("Vértices con peso en la raíz", root_inf, root_inf == 0)
        orphans = [n for n in groups.values() if n not in bones]
        report("Grupos sin hueso equivalente", orphans or 0, not orphans)
        report("Transformaciones aplicadas", transforms_applied(obj), transforms_applied(obj))
        mods = [m for m in obj.modifiers if m.type == "ARMATURE" and m.object == rig]
        report("Modificador Armature -> Base_Rig", len(mods), len(mods) == 1)

        count = {}
        for poly in me.polygons:
            for k_ in poly.edge_keys:
                count[k_] = count.get(k_, 0) + 1
        is_open = sum(n != 2 for n in count.values())
        volume = 0.0
        for poly in me.polygons:
            vs = [me.vertices[i].co for i in poly.vertices]
            volume += sum(vs[0].dot(vs[i].cross(vs[i + 1])) for i in range(1, len(vs) - 1)) / 6
        quads = sum(len(poly.vertices) == 4 for poly in me.polygons)
        tris = sum(len(poly.vertices) - 2 for poly in me.polygons)
        if obj.name == MESH_NAME:
            report("Malla cerrada (aristas abiertas)", is_open, is_open == 0)
            report("Normales hacia fuera (volumen > 0)", f"{volume:.4f} m3", volume > 0)
            report("Caras que son quads", f"{quads} / {len(me.polygons)}", quads == len(me.polygons))
        else:
            print(f" [INFO] Aristas abiertas o no-manifold: {is_open}")
        report("Triángulos (límite de Roblox por malla: 20000)", tris, tris <= 20000)
        report("Mapa UV", me.uv_layers.active.name if me.uv_layers else "no hay", bool(me.uv_layers))
    print("-" * 66)
    print(" RESULTADO:", "TODO CORRECTO" if ok_all else "HAY ERRORES, revisa las líneas [ERROR]")
    print("=" * 66 + "\n")
    return ok_all


# =============================================================================
#  11. EXPORTACIÓN A FBX PARA ROBLOX STUDIO
# =============================================================================

def export_fbx(path=EXPORT_PATH):
    """Exporta Base_Rig + malla(s) en pose de reposo y restaura la escena."""
    leave_edit_modes()
    rig = bpy.data.objects.get(RIG_NAME)
    if EXPORT_CONTENT == "SKINS":
        col = bpy.data.collections.get(COL_SKINS)
        meshes = [o for o in col.all_objects if o.type == "MESH"] if col else []
    else:
        meshes = [o for o in (bpy.data.objects.get(MESH_NAME),) if o]
    if rig is None or not meshes:
        raise RuntimeError(f"Nada que exportar: falta '{RIG_NAME}' o no hay mallas "
                           f"(EXPORT_CONTENT = {EXPORT_CONTENT!r}).")
    if path.startswith("//") and not bpy.data.filepath:
        raise RuntimeError("Guarda antes el archivo .blend, o escribe una ruta "
                           "completa en EXPORT_PATH.")
    if not validate(meshes):
        raise RuntimeError("Exportación cancelada: corrige los [ERROR] de la consola.")
    path = bpy.path.abspath(path)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if not hasattr(bpy.types, "EXPORT_SCENE_OT_fbx"):
        import addon_utils
        addon_utils.enable("io_scene_fbx")

    scale = EXPORT_TARGET_STUDS / HEIGHT if EXPORT_TARGET_STUDS else 1.0
    layer, scene_col = bpy.context.view_layer, bpy.context.scene.collection
    old_active, old_sel = layer.objects.active, [o for o in layer.objects if o.select_get()]
    old_pose, old_names, temps = rig.data.pose_position, [], []
    # Se exportan COPIAS temporales con la escala ya aplicada en la geometría:
    # así el FBX sale con escala (1, 1, 1) en todos los nodos, como pide Roblox,
    # y tus objetos originales no se tocan.
    try:
        rig.data.pose_position = "REST"         # Siempre en Pose A limpia
        layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        resize = Matrix.Scale(scale, 4)

        def add_temp(source, data):
            name = source.name
            old_names.append((source, name))
            source.name = name + "__original"
            copy = bpy.data.objects.new(name, data)
            temps.append(copy)
            scene_col.objects.link(copy)
            return copy

        rig_data = rig.data.copy()
        rig_data.transform(resize)
        temp_rig = add_temp(rig, rig_data)
        for o in meshes:
            if o.data.shape_keys:               # Conserva las expresiones faciales
                data = o.data.copy()
            else:                               # Aplica Mirror, Solidify, etc.
                data = bpy.data.meshes.new_from_object(
                    o.evaluated_get(graph), preserve_all_data_layers=True, depsgraph=graph)
            data.transform(resize, shape_keys=True)
            copy = add_temp(o, data)
            if not copy.vertex_groups:
                for group in o.vertex_groups:
                    copy.vertex_groups.new(name=group.name)
            copy.parent = temp_rig
            copy.modifiers.new("Armature", "ARMATURE").object = temp_rig
        deselect_all()
        for o in temps:
            o.select_set(True)
        layer.objects.active = temp_rig
        layer.update()
        bpy.ops.export_scene.fbx(
            filepath=path,
            use_selection=True,
            object_types={"ARMATURE", "MESH"},
            global_scale=1.0,                       # La escala ya va aplicada
            apply_unit_scale=True,
            apply_scale_options="FBX_SCALE_UNITS",  # Recomendado por Roblox
            axis_forward="-Z", axis_up="Y",         # Frente = +Z en el FBX
            use_space_transform=True,
            bake_space_transform=False,             # Inestable con esqueletos
            use_mesh_modifiers=True,
            mesh_smooth_type="FACE",
            use_armature_deform_only=True,
            add_leaf_bones=False,
            primary_bone_axis="Y", secondary_bone_axis="X",
            bake_anim=False,
            path_mode="COPY", embed_textures=True,
        )
    finally:
        for o in reversed(temps):
            remove_object(o)
        for o, name in old_names:
            o.name = name
        rig.data.pose_position = old_pose
        for o in old_sel:
            o.select_set(True)
        layer.objects.active = old_active
    print(f" FBX exportado: {path}")
    print(f" Altura en el archivo: {HEIGHT * scale:.2f} "
          + ("(importa en Studio con Scale Unit = Studs)" if EXPORT_TARGET_STUDS
             else "(importa en Studio con Scale Unit = Meter)"))
    return path


# =============================================================================
#  12. EJECUCIÓN
# =============================================================================

def build():
    base_col, ref_col, _skins_col = prepare_scene()
    body = Body()
    co, weights, faces, seams, joints = build_geometry(body)
    rig = create_rig(body, joints, base_col)
    mesh = create_mesh(rig, co, weights, faces, seams, base_col)
    if ADD_HEIGHT_GUIDE:
        create_height_guide(ref_col)
    if PROTECT_BASE:
        protect_base(rig, mesh)
    deselect_all()
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.context.view_layer.update()
    return validate()


def main():
    check_config()
    if ACTION == "BUILD":
        ok = build()
        if AUTO_EXPORT_FBX and ok:
            export_fbx()
    elif ACTION == "VALIDATE":
        validate()
    else:
        export_fbx()


if __name__ == "__main__":
    main()
