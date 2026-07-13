"""
Datos base del proyecto: Sistema de Agua Potable - San Matías
Estos son los datos "duros" del proyecto (censos, topología de la red,
elevaciones, longitudes de tramos). Los parámetros de diseño (dotación,
coeficientes, etc.) son ajustables desde la interfaz y viven en app.py.
"""

# ---------------------------------------------------------------------------
# 1. POBLACIÓN - datos censales
# ---------------------------------------------------------------------------
P0_CENSO = 14470          # Población censo 2012
PF_CENSO = 15378          # Población censo 2024
T_INTERCENSAL = 12        # años entre censos (2024-2012)
ANIO_CENSO = 2024
ANIO_BASE = 2026          # año base del proyecto

# ---------------------------------------------------------------------------
# 3. TOPOLOGÍA DE LA RED (18 nodos, 28 tramos, 10 circuitos)
# ---------------------------------------------------------------------------
HAZEN_WILLIAMS_C = 150
ELEV_TANQUE = 150  # msnm

# Nodo: elevación (msnm)
NODOS_ELEVACION = {
    "A": 120, "B": 120, "C": 119, "D": 118, "E": 119, "F": 119,
    "G": 118, "H": 118, "I": 117, "J": 117, "K": 118, "L": 118,
    "M": 117, "N": 118, "O": 117, "P": 118, "Q": 119, "R": 118,
}

# Tramo 1 = línea de aducción (Tanque -> A), no se reparte caudal en ella.
# Tramos 2-28 = red de distribución (18 nodos, 27 tramos).
# (id, nodo_inicio, nodo_fin, longitud_m)
TRAMOS = [
    (1, "TANQUE", "A", 91.39),
    (2, "F", "A", 115.47),
    (3, "G", "F", 113.71),
    (4, "L", "G", 117.66),
    (5, "M", "L", 121.16),
    (6, "R", "M", 120.65),
    (7, "R", "Q", 104.34),
    (8, "Q", "P", 113.93),
    (9, "P", "O", 112.40),
    (10, "O", "J", 119.41),
    (11, "J", "I", 123.61),
    (12, "I", "D", 113.82),
    (13, "D", "C", 115.24),
    (14, "E", "B", 117.34),
    (15, "H", "E", 114.74),
    (16, "K", "H", 118.31),
    (17, "N", "K", 120.19),
    (18, "Q", "N", 115.09),
    (19, "M", "N", 109.69),
    (20, "L", "K", 112.66),
    (21, "G", "H", 112.22),
    (22, "F", "E", 113.32),
    (23, "A", "B", 112.54),
    (24, "B", "C", 113.36),
    (25, "E", "D", 114.45),
    (26, "H", "I", 114.85),
    (27, "K", "J", 114.06),
    (28, "N", "O", 111.39),
]

# ---------------------------------------------------------------------------
# Diámetros finales ADOPTADOS Y VALIDADOS por simulación hidráulica real
# (ver hoja "8.Verificacion_Hidraulica" del Excel / pestaña de verificación
# de esta app). Criterio: tramo troncal (cerca del tanque) más grande,
# tramos periféricos más chicos según el caudal que realmente transportan.
# ---------------------------------------------------------------------------
DIAMETROS_FINALES_MM = {
    1: 101.6, 2: 101.6, 3: 101.6, 4: 76.2, 5: 76.2, 6: 38.1, 7: 25.4,
    8: 25.4, 9: 25.4, 10: 25.4, 11: 25.4, 12: 25.4, 13: 25.4, 14: 76.2,
    15: 76.2, 16: 50.8, 17: 76.2, 18: 50.8, 19: 38.1, 20: 50.8, 21: 25.4,
    22: 76.2, 23: 76.2, 24: 25.4, 25: 50.8, 26: 50.8, 27: 50.8, 28: 38.1,
}

# Tabla de diámetros comerciales PVC (pulgada -> mm)
DIAMETROS_COMERCIALES = [
    ('1/2"', 12.7), ('3/4"', 19.05), ('1"', 25.4), ('1 1/2"', 38.1),
    ('2"', 50.8), ('3"', 76.2), ('4"', 101.6), ('6"', 152.4),
    ('8"', 203.2), ('10"', 254.0), ('12"', 304.8),
]
