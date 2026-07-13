"""
Cálculos del proyecto: proyección de población, caudales de diseño (NB 689),
reparto de caudales, diámetros teóricos y verificación hidráulica (WNTR/EPANET).
"""
import math
import pandas as pd
import data


# ---------------------------------------------------------------------------
# 1. POBLACIÓN
# ---------------------------------------------------------------------------
def calcular_poblacion(t_diseno=20):
    """Índices de crecimiento (aritmético/geométrico) y proyección de Pf."""
    P0, Pf_censo, t_int = data.P0_CENSO, data.PF_CENSO, data.T_INTERCENSAL

    iA = ((Pf_censo / P0) - 1) * (100 / t_int)
    iG = (((Pf_censo / P0) ** (1 / t_int)) - 1) * 100
    i = (iA + iG) / 2

    t1 = data.ANIO_BASE - data.ANIO_CENSO
    P_base = Pf_censo * (1 + i / 100) ** t1
    anio_final = data.ANIO_BASE + t_diseno
    Pf_diseno = P_base * (1 + i / 100) ** t_diseno

    serie = pd.DataFrame({
        "t": range(0, t_diseno + 1),
        "Año": [data.ANIO_BASE + k for k in range(0, t_diseno + 1)],
        "Población": [P_base * (1 + i / 100) ** k for k in range(0, t_diseno + 1)],
    })

    return {
        "iA": iA, "iG": iG, "i": i,
        "t1": t1, "P_base": P_base,
        "anio_final": anio_final, "Pf_diseno": Pf_diseno,
        "serie": serie,
    }


# ---------------------------------------------------------------------------
# 2. CAUDALES DE DISEÑO (NB 689)
# ---------------------------------------------------------------------------
def calcular_caudales(Pf, Do, d, t, k1, k2, pct_proyecto):
    """
    Do: dotación inicial (l/hab.dia)
    d : incremento anual dotación (%)
    t : periodo de diseño (años)
    k1: coef. caudal máximo diario
    k2: coef. caudal máximo horario
    pct_proyecto: % de San Matías que cubre este proyecto (10 manzanas)
    """
    Df = Do * (1 + d / 100) ** t
    Qmd = (Pf * Df) / 86400
    Qmax_d = k1 * Qmd
    Qmax_h = k2 * Qmax_d
    Qproy = Qmax_h * pct_proyecto / 100
    return {
        "Df": Df, "Qmd": Qmd, "Qmax_d": Qmax_d,
        "Qmax_h": Qmax_h, "Qproy": Qproy,
    }


# ---------------------------------------------------------------------------
# 4. REPARTO DE CAUDALES (método de longitudes tributarias)
# ---------------------------------------------------------------------------
def reparto_caudales(Qproy):
    """
    Reparte Qproy (l/s) entre los nodos según longitud tributaria
    (semisuma de las longitudes de los tramos de distribución que llegan
    a cada nodo). El tramo 1 (aducción) NO se reparte.
    """
    tramos_dist = [t for t in data.TRAMOS if t[0] != 1]
    long_total = sum(t[3] for t in tramos_dist)

    trib = {n: 0.0 for n in data.NODOS_ELEVACION}
    for _id, n1, n2, L in tramos_dist:
        trib[n1] += L / 2
        trib[n2] += L / 2

    qu = Qproy / long_total
    demandas = {n: trib[n] * qu for n in trib}

    df = pd.DataFrame({
        "Nodo": list(trib.keys()),
        "Longitud tributaria (m)": list(trib.values()),
        "Demanda base (l/s)": [demandas[n] for n in trib],
    })
    return df, demandas, long_total, qu


# ---------------------------------------------------------------------------
# 5. DIÁMETROS TEÓRICOS (criterio de continuidad) + redondeo comercial
# ---------------------------------------------------------------------------
def diametro_comercial(theo_mm, tabla=None):
    """Redondea hacia arriba al diámetro comercial inmediato superior."""
    tabla = tabla or data.DIAMETROS_COMERCIALES
    for label, mm in tabla:
        if theo_mm <= mm:
            return label, mm
    return "FUERA DE RANGO", None


def diametros_teoricos(demandas, v_diseno=1.0, tabla_comercial=None):
    filas = []
    for nodo, q_ls in demandas.items():
        q_m3s = q_ls / 1000
        d_m = math.sqrt((4 * q_m3s) / (math.pi * v_diseno))
        d_mm = d_m * 1000
        label, mm_com = diametro_comercial(d_mm, tabla_comercial)
        filas.append({
            "Nodo": nodo, "Q (l/s)": q_ls, "D teórico (mm)": d_mm,
            "D comercial (pulg)": label, "D comercial (mm)": mm_com,
        })
    return pd.DataFrame(filas)


def diametro_aduccion(Qproy, v_diseno=1.0, tabla_comercial=None):
    q_m3s = Qproy / 1000
    d_m = math.sqrt((4 * q_m3s) / (math.pi * v_diseno))
    d_mm = d_m * 1000
    label, mm_com = diametro_comercial(d_mm, tabla_comercial)
    return d_mm, label, mm_com


# ---------------------------------------------------------------------------
# 8. VERIFICACIÓN HIDRÁULICA (simulación real con WNTR / motor EPANET)
# ---------------------------------------------------------------------------
def simular_red(demandas_ls, diametros_mm):
    """
    demandas_ls  : dict {nodo: demanda l/s}
    diametros_mm : dict {tramo_id: diametro mm}  (incluye tramo 1, aducción)
    Devuelve DataFrame de tramos (Q, V, hl) y Serie de presiones por nodo.
    """
    import wntr

    wn = wntr.network.WaterNetworkModel()
    wn.options.hydraulic.headloss = "H-W"
    wn.add_reservoir("TANQUE", base_head=data.ELEV_TANQUE)

    for nodo, elev in data.NODOS_ELEVACION.items():
        wn.add_junction(nodo, base_demand=demandas_ls.get(nodo, 0.0) / 1000.0,
                         elevation=elev)

    for _id, n1, n2, L in data.TRAMOS:
        d_m = diametros_mm[_id] / 1000.0
        wn.add_pipe(f"P{_id}", n1, n2, length=L, diameter=d_m,
                    roughness=data.HAZEN_WILLIAMS_C, minor_loss=0.0)

    sim = wntr.sim.EpanetSimulator(wn)
    results = sim.run_sim()

    flow = results.link["flowrate"].iloc[0]
    vel = results.link["velocity"].iloc[0]
    hl = results.link["headloss"].iloc[0]   # gradiente m/m -> *1000 = m/km
    pres = results.node["pressure"].iloc[0]

    filas = []
    for _id, n1, n2, L in data.TRAMOS:
        lname = f"P{_id}"
        v = float(vel[lname])
        filas.append({
            "Tramo": _id, "Nodo 1": n1, "Nodo 2": n2, "Longitud (m)": L,
            "Diámetro (mm)": diametros_mm[_id],
            "Caudal (l/s)": abs(float(flow[lname]) * 1000),
            "Velocidad (m/s)": abs(v),
            "Pérdida unit. (m/km)": abs(float(hl[lname]) * 1000),
            "Velocidad OK (0.3-2.5 m/s)": "SI" if 0.3 <= abs(v) <= 2.5 else "REVISAR",
        })
    df_tramos = pd.DataFrame(filas)

    presiones = pd.Series({n: float(pres[n]) for n in data.NODOS_ELEVACION}, name="Presión (m)")
    return df_tramos, presiones
