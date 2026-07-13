import streamlit as st
import pandas as pd
import numpy as np

import data
import calculos

st.set_page_config(
    page_title="Proyecto San Matías - Agua Potable",
    page_icon="💧",
    layout="wide",
)

st.title("💧 Proyecto de Agua Potable - San Matías")
st.caption(
    "Diseño de red de distribución según NB 689 (Reglamento Técnico de Diseño "
    "de Sistemas de Agua Potable - Bolivia). Población, caudales, reparto de "
    "caudales, diámetros y verificación hidráulica real con EPANET."
)

tabs = st.tabs([
    "1️⃣ Población",
    "2️⃣ Caudales de diseño",
    "3️⃣ Topología de la red",
    "4️⃣ Reparto de caudales",
    "5️⃣ Diámetros",
    "6️⃣ Datos EPANET",
    "7️⃣ Verificación hidráulica",
])

# ===========================================================================
# TAB 1 - POBLACIÓN
# ===========================================================================
with tabs[0]:
    st.header("1. Población de diseño")

    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("Datos censales")
        st.metric("Población censo 2012 (P0)", f"{data.P0_CENSO:,} hab")
        st.metric("Población censo 2024 (Pf)", f"{data.PF_CENSO:,} hab")
        st.write(f"Periodo intercensal: **{data.T_INTERCENSAL} años**")

        t_diseno = st.slider("Periodo de diseño (años)", 10, 30, 20)

    pob = calculos.calcular_poblacion(t_diseno)

    with col2:
        st.subheader("Índices de crecimiento")
        c1, c2, c3 = st.columns(3)
        c1.metric("iA (aritmético)", f"{pob['iA']:.3f} %")
        c2.metric("iG (geométrico)", f"{pob['iG']:.3f} %")
        c3.metric("i (promedio adoptado)", f"{pob['i']:.3f} %")

        st.subheader("Proyección")
        c1, c2 = st.columns(2)
        c1.metric(f"Población año base ({data.ANIO_BASE})", f"{pob['P_base']:,.0f} hab")
        c2.metric(f"Población de diseño ({pob['anio_final']})",
                   f"{pob['Pf_diseno']:,.0f} hab")

    st.line_chart(pob["serie"].set_index("Año")["Población"])
    with st.expander("Ver tabla año a año"):
        st.dataframe(pob["serie"], use_container_width=True, hide_index=True)

    st.session_state["Pf_diseno"] = pob["Pf_diseno"]
    st.session_state["t_diseno"] = t_diseno


# ===========================================================================
# TAB 2 - CAUDALES DE DISEÑO
# ===========================================================================
with tabs[1]:
    st.header("2. Caudales de diseño (NB 689)")
    Pf = st.session_state.get("Pf_diseno", 17220.46)
    t_diseno = st.session_state.get("t_diseno", 20)

    st.info(
        f"Población de diseño tomada de la pestaña anterior: **{Pf:,.0f} hab** "
        f"(periodo de diseño: {t_diseno} años)."
    )

    st.subheader("Parámetros ajustables (rango NB 689)")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.caption("Dotación inicial (Tabla 3, zona Llanos, 5 001-20 000 hab): 120-180 l/hab·día")
        Do_min, Do_max = st.slider("Rango dotación inicial (l/hab·día)", 80, 250, (120, 180))
        Do = (Do_min + Do_max) / 2
        st.metric("Do adoptado", f"{Do:.1f} l/hab·día")
    with c2:
        st.caption("Incremento anual dotación (Sección 3.3.2): 0.50%-2.00%")
        d_min, d_max = st.slider("Rango incremento anual (%)", 0.0, 5.0, (0.5, 2.0), step=0.05)
        d = (d_min + d_max) / 2
        st.metric("d adoptado", f"{d:.2f} %")
    with c3:
        pct_proyecto = st.number_input("Cobertura del proyecto (%)", 1.0, 100.0, 16.0)

    c1, c2 = st.columns(2)
    with c1:
        k1_min, k1_max = st.slider("Rango K1 (caudal máx. diario)", 1.0, 2.0, (1.20, 1.50), step=0.05)
        k1 = (k1_min + k1_max) / 2
        st.metric("K1 adoptado", f"{k1:.2f}")
    with c2:
        k2_min, k2_max = st.slider("Rango K2 (caudal máx. horario)", 1.0, 2.5, (1.50, 1.80), step=0.05)
        k2 = (k2_min + k2_max) / 2
        st.metric("K2 adoptado", f"{k2:.2f}")

    res = calculos.calcular_caudales(Pf, Do, d, t_diseno, k1, k2, pct_proyecto)

    st.subheader("Resultados")
    c1, c2, c3 = st.columns(3)
    c1.metric("Dotación futura (Df)", f"{res['Df']:.2f} l/hab·día")
    c2.metric("Caudal medio diario (Qmd)", f"{res['Qmd']:.2f} l/s")
    c3.metric("Caudal máx. diario", f"{res['Qmax_d']:.2f} l/s")

    c1, c2, c3 = st.columns(3)
    c1.metric("Caudal máx. horario (100% San Matías)", f"{res['Qmax_h']:.2f} l/s")
    c2.metric(f"Caudal de diseño del proyecto ({pct_proyecto:.0f}%)", f"{res['Qproy']:.2f} l/s")
    c3.metric("Periodo de diseño", f"{t_diseno} años")

    st.session_state["Qproy"] = res["Qproy"]


# ===========================================================================
# TAB 3 - TOPOLOGÍA DE LA RED
# ===========================================================================
with tabs[2]:
    st.header("3. Topología de la red (18 nodos · 28 tramos)")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Nodos y elevaciones")
        df_nodos = pd.DataFrame({
            "Nodo": data.NODOS_ELEVACION.keys(),
            "Elevación (msnm)": data.NODOS_ELEVACION.values(),
        })
        st.dataframe(df_nodos, use_container_width=True, hide_index=True)
        st.metric("Elevación del tanque", f"{data.ELEV_TANQUE} msnm")
        st.metric("Coeficiente Hazen-Williams (C)", data.HAZEN_WILLIAMS_C)

    with c2:
        st.subheader("Tramos (tuberías)")
        df_tramos = pd.DataFrame(data.TRAMOS, columns=["Tramo", "Nodo 1", "Nodo 2", "Longitud (m)"])
        st.dataframe(df_tramos, use_container_width=True, hide_index=True)
        st.metric("Longitud total de la red", f"{df_tramos['Longitud (m)'].sum():,.2f} m")


# ===========================================================================
# TAB 4 - REPARTO DE CAUDALES
# ===========================================================================
with tabs[3]:
    st.header("4. Reparto de caudales por nodo")
    Qproy = st.session_state.get("Qproy", 13.66)

    st.write(
        "El caudal de diseño del proyecto se reparte proporcionalmente a la "
        "**longitud tributaria** de cada nodo (semisuma de las longitudes de "
        "los tramos de distribución que llegan a él). La línea de aducción "
        "(Tanque→A) no se reparte: transporta el 100% de Qproy."
    )

    df_reparto, demandas, long_total, qu = calculos.reparto_caudales(Qproy)

    c1, c2, c3 = st.columns(3)
    c1.metric("Qproy", f"{Qproy:.2f} l/s")
    c2.metric("Longitud total distribución", f"{long_total:,.2f} m")
    c3.metric("Caudal unitario (qu)", f"{qu:.5f} l/s·m")

    st.dataframe(df_reparto, use_container_width=True, hide_index=True)

    total_demanda = df_reparto["Demanda base (l/s)"].sum()
    check = "✅ OK" if round(total_demanda, 2) == round(Qproy, 2) else "⚠️ REVISAR"
    st.write(f"**Verificación (suma demandas = Qproy):** {total_demanda:.2f} l/s — {check}")

    st.session_state["demandas"] = demandas


# ===========================================================================
# TAB 5 - DIÁMETROS
# ===========================================================================
with tabs[4]:
    st.header("5. Diámetros teóricos y comerciales")
    demandas = st.session_state.get("demandas")
    Qproy = st.session_state.get("Qproy", 13.66)

    if demandas is None:
        st.warning("Ve primero a la pestaña 'Reparto de caudales'.")
    else:
        v_diseno = st.slider("Velocidad de diseño (m/s)", 0.3, 3.0, 1.0, step=0.05)

        st.subheader("Tabla de diámetros comerciales (editable)")
        df_comercial = pd.DataFrame(data.DIAMETROS_COMERCIALES, columns=["Pulgada", "mm"])
        df_comercial_edit = st.data_editor(df_comercial, use_container_width=True,
                                             num_rows="dynamic", hide_index=True)
        tabla_comercial = list(df_comercial_edit.itertuples(index=False, name=None))

        st.subheader("Diámetro teórico por nodo (criterio de continuidad)")
        df_diam = calculos.diametros_teoricos(demandas, v_diseno, tabla_comercial)
        st.dataframe(df_diam, use_container_width=True, hide_index=True)

        st.subheader("Diámetro de la línea de aducción")
        d_mm, label, mm_com = calculos.diametro_aduccion(Qproy, v_diseno, tabla_comercial)
        c1, c2, c3 = st.columns(3)
        c1.metric("Caudal (Qproy)", f"{Qproy:.2f} l/s")
        c2.metric("Diámetro teórico", f"{d_mm:.2f} mm")
        c3.metric("Diámetro comercial", f"{label} ({mm_com} mm)")

        st.warning(
            "⚠️ Nota de ingeniería: en una red **cerrada / con circuitos**, el "
            "diámetro de cada tramo NO puede fijarse solo con la demanda de un "
            "nodo — el tramo troncal cercano al tanque transporta el caudal "
            "acumulado de toda la red aguas abajo. Este cálculo por nodo es un "
            "punto de partida; el diseño final (pestaña 7) se valida corriendo "
            "la simulación hidráulica completa."
        )


# ===========================================================================
# TAB 6 - DATOS PARA EPANET
# ===========================================================================
with tabs[5]:
    st.header("6. Datos para EPANET")
    demandas = st.session_state.get("demandas")

    if demandas is None:
        st.warning("Ve primero a la pestaña 'Reparto de caudales'.")
    else:
        st.subheader("Reservorio")
        st.dataframe(pd.DataFrame([{"ID": "TANQUE", "Elevación (msnm)": data.ELEV_TANQUE}]),
                     hide_index=True)

        st.subheader("Nodos (uniones)")
        df_junctions = pd.DataFrame({
            "ID": data.NODOS_ELEVACION.keys(),
            "Elevación (msnm)": data.NODOS_ELEVACION.values(),
            "Demanda base (l/s)": [round(demandas[n], 4) for n in data.NODOS_ELEVACION],
        })
        st.dataframe(df_junctions, use_container_width=True, hide_index=True)

        st.subheader("Tuberías (diámetro final adoptado y validado)")
        df_pipes = pd.DataFrame(data.TRAMOS, columns=["Tramo", "Nodo 1", "Nodo 2", "Longitud (m)"])
        df_pipes["Diámetro (mm)"] = df_pipes["Tramo"].map(data.DIAMETROS_FINALES_MM)
        df_pipes["Rugosidad (C)"] = data.HAZEN_WILLIAMS_C
        st.dataframe(df_pipes, use_container_width=True, hide_index=True)

        # Generar archivo .inp listo para abrir en EPANET
        inp_text = calculos_inp = None
        try:
            import wntr
            wn = wntr.network.WaterNetworkModel()
            wn.options.hydraulic.headloss = "H-W"
            wn.add_reservoir("TANQUE", base_head=data.ELEV_TANQUE)
            for n, elev in data.NODOS_ELEVACION.items():
                wn.add_junction(n, base_demand=demandas[n] / 1000.0, elevation=elev)
            for _id, n1, n2, L in data.TRAMOS:
                wn.add_pipe(f"P{_id}", n1, n2, length=L,
                            diameter=data.DIAMETROS_FINALES_MM[_id] / 1000.0,
                            roughness=data.HAZEN_WILLIAMS_C, minor_loss=0.0)
            wntr.network.io.write_inpfile(wn, "/tmp/san_matias.inp", units="LPS")
            with open("/tmp/san_matias.inp") as f:
                inp_text = f.read()
        except Exception as e:
            st.error(f"No se pudo generar el .inp: {e}")

        if inp_text:
            st.download_button(
                "⬇️ Descargar archivo .inp para EPANET",
                data=inp_text,
                file_name="san_matias.inp",
                mime="text/plain",
            )
            st.caption("Ábrelo directamente en EPANET: File → Open → san_matias.inp → Run.")


# ===========================================================================
# TAB 7 - VERIFICACIÓN HIDRÁULICA (WNTR / EPANET real)
# ===========================================================================
with tabs[6]:
    st.header("7. Verificación hidráulica (simulación real con EPANET)")
    demandas = st.session_state.get("demandas")

    if demandas is None:
        st.warning("Ve primero a la pestaña 'Reparto de caudales'.")
    else:
        st.write(
            "Se corre la red completa (topología, elevaciones, demandas y "
            "diámetros) en el motor de cálculo real de EPANET (vía la librería "
            "WNTR), para comprobar que los diámetros adoptados cumplen "
            "velocidad y presión admisibles."
        )

        usar_finales = st.checkbox("Usar diámetros finales adoptados (recomendado)", value=True)

        if not usar_finales:
            st.info("Editando diámetro por tramo (mm):")
            df_edit = pd.DataFrame(data.TRAMOS, columns=["Tramo", "Nodo 1", "Nodo 2", "Longitud (m)"])
            df_edit["Diámetro (mm)"] = df_edit["Tramo"].map(data.DIAMETROS_FINALES_MM)
            df_edit = st.data_editor(df_edit, use_container_width=True, hide_index=True)
            diametros = dict(zip(df_edit["Tramo"], df_edit["Diámetro (mm)"]))
        else:
            diametros = data.DIAMETROS_FINALES_MM

        if st.button("▶️ Correr simulación hidráulica"):
            with st.spinner("Resolviendo la red (continuidad + Hazen-Williams)..."):
                try:
                    df_sim, presiones = calculos.simular_red(demandas, diametros)
                    st.session_state["df_sim"] = df_sim
                    st.session_state["presiones"] = presiones
                except Exception as e:
                    st.error(f"Error en la simulación: {e}")

        if "df_sim" in st.session_state:
            df_sim = st.session_state["df_sim"]
            presiones = st.session_state["presiones"]

            st.subheader("Resultados por tramo")
            st.dataframe(df_sim, use_container_width=True, hide_index=True)

            n_revisar = (df_sim["Velocidad OK (0.3-2.5 m/s)"] == "REVISAR").sum()
            if n_revisar == 0:
                st.success("✅ Todos los tramos cumplen la velocidad admisible (0.3-2.5 m/s).")
            else:
                st.error(f"⚠️ {n_revisar} tramo(s) fuera del rango admisible de velocidad.")

            st.subheader("Presión en los nodos")
            c1, c2 = st.columns([1, 2])
            with c1:
                st.metric("Presión mínima", f"{presiones.min():.2f} m")
                st.metric("Presión máxima", f"{presiones.max():.2f} m")
                st.caption("Criterio NB 689 usual: presión mínima de servicio 10-15 m.")
            with c2:
                st.bar_chart(presiones)
