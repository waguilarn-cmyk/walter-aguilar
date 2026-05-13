"""
========================================================================
  APLICACIÓN WEB — LCC + ANÁLISIS DE CONFIABILIDAD WEIBULL
  Costo del Ciclo de Vida de Equipos Mineros
  Camión de Acarreo CAT 793F
------------------------------------------------------------------------
  Universidad Nacional del Altiplano — Puno
  Facultad de Ingeniería de Minas
  SME Student Chapter — UNA Puno
  Autor : Aguilar Nuñez Walter Fernando
  Curso : Introducción a las Aplicaciones Digitales en Minería
  Docente: Apaza Chino Julian
  Año   : 2026
========================================================================
"""

import math
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

# ────────────────────────────────────────────────────────────────────────
#  CONFIGURACIÓN DE PÁGINA
# ────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LCC + Weibull — CAT 793F",
    page_icon="⛏️",
    layout="wide",
)

# ────────────────────────────────────────────────────────────────────────
#  ENCABEZADO
# ────────────────────────────────────────────────────────────────────────
st.title("⛏️ Memoria de Cálculo — LCC + Weibull")
st.markdown(
    """
    **Camión de Acarreo CAT 793F** · Universidad Nacional del Altiplano — Puno  
    *Facultad de Ingeniería de Minas · SME Student Chapter · Curso: Aplicaciones Digitales en Minería*
    """
)
st.divider()

# ────────────────────────────────────────────────────────────────────────
#  PANEL LATERAL — PARÁMETROS DE ENTRADA
# ────────────────────────────────────────────────────────────────────────
st.sidebar.header("⚙️ Parámetros de Entrada")

st.sidebar.subheader("💰 LCC General")
Ca  = st.sidebar.number_input("Costo de adquisición Ca (USD)", value=1_200_000, step=10_000)
Vs  = st.sidebar.number_input("Valor de salvamento Vs (USD)", value=120_000, step=5_000)
r   = st.sidebar.number_input("Tasa de descuento r (decimal)", value=0.12, step=0.01, format="%.2f")
n   = st.sidebar.number_input("Horizonte de análisis n (años)", value=10, step=1, min_value=1, max_value=30)

st.sidebar.subheader("🔧 Operación")
H   = st.sidebar.number_input("Horas operación anuales H (h/año)", value=6_000, step=100)
Cf  = st.sidebar.number_input("Consumo combustible Cf (gal/h)", value=18.0, step=0.5, format="%.1f")
Pc  = st.sidebar.number_input("Precio combustible Pc (USD/gal)", value=5.20, step=0.10, format="%.2f")
Cmo = st.sidebar.number_input("Costo mano de obra operador Cmo (USD/h)", value=8.50, step=0.50, format="%.2f")

st.sidebar.subheader("🛠️ Mantenimiento")
Cp  = st.sidebar.number_input("Costo por PM Cp (USD)", value=4_200, step=100)
Tp  = st.sidebar.number_input("Intervalo PM Tp (horas)", value=500, step=50)
Cc  = st.sidebar.number_input("Costo por falla CM Cc (USD)", value=18_500, step=500)

st.sidebar.subheader("📊 Weibull")
beta = st.sidebar.number_input("Parámetro de forma β", value=2.35, step=0.05, format="%.2f")
eta  = st.sidebar.number_input("Parámetro de escala η (horas)", value=8_500, step=100)

st.sidebar.subheader("✅ Disponibilidad")
DA_objetivo = st.sidebar.number_input("DA objetivo (%)", value=85.0, step=1.0, format="%.1f") / 100
Cmo_mec     = st.sidebar.number_input("Costo horario mecánico Cmo_mec (USD/h)", value=25.0, step=1.0, format="%.1f")

n = int(n)
H = int(H)

# ────────────────────────────────────────────────────────────────────────
#  FUNCIONES DE CONFIABILIDAD WEIBULL
# ────────────────────────────────────────────────────────────────────────

def R(t):
    return math.exp(-((t / eta) ** beta))

def F(t):
    return 1 - R(t)

def f(t):
    return (beta / eta) * ((t / eta) ** (beta - 1)) * math.exp(-((t / eta) ** beta))

def h(t):
    return (beta / eta) * ((t / eta) ** (beta - 1))

def gamma_aprox(x):
    g = 7
    c = [
        0.99999999999980993, 676.5203681218851, -1259.1392167224028,
        771.32342877765313, -176.61502916214059, 12.507343278686905,
        -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7,
    ]
    if x < 0.5:
        return math.pi / (math.sin(math.pi * x) * gamma_aprox(1 - x))
    x -= 1
    a = c[0]
    t_g = x + g + 0.5
    for i in range(1, g + 2):
        a += c[i] / (x + i)
    return math.sqrt(2 * math.pi) * (t_g ** (x + 0.5)) * math.exp(-t_g) * a

def MTTF():
    return eta * gamma_aprox(1 + 1 / beta)

def costo_operacion_anual():
    return H * (Cf * Pc + Cmo)

def costo_mantenimiento_anual(t_medio):
    N_PM  = H / Tp
    N_CM  = h(t_medio) * H
    return N_PM * Cp + N_CM * Cc, N_PM, N_CM

def valor_presente(flujo, anio):
    return flujo / ((1 + r) ** anio)

def factor_recuperacion_capital(r_tasa, anios):
    return (r_tasa * (1 + r_tasa) ** anios) / ((1 + r_tasa) ** anios - 1)

def disponibilidad_mecanica(t_eval):
    MTBF = 1 / h(t_eval)
    MTTR = Cc / (Cmo_mec * 24)
    DA   = MTBF / (MTBF + MTTR)
    return DA, MTBF, MTTR

# ────────────────────────────────────────────────────────────────────────
#  CÁLCULOS PRINCIPALES
# ────────────────────────────────────────────────────────────────────────

Co   = costo_operacion_anual()
mttf = MTTF()
t_eval = H  # evaluado a las horas del primer año como referencia base

# Weibull a t = H (primer año de operación — referencia)
Rt   = R(t_eval)
Ft   = F(t_eval)
ft   = f(t_eval)
ht   = h(t_eval)

# Mantenimiento a t = H
Cm, N_PM, N_CM = costo_mantenimiento_anual(t_eval)

# Flujos anuales
resultados_anio = []
suma_VP = 0
for anio in range(1, n + 1):
    t_medio     = anio * H
    Cm_t, _, _  = costo_mantenimiento_anual(t_medio)
    total_t     = Co + Cm_t
    VP_t        = valor_presente(total_t, anio)
    DA_t, _, _  = disponibilidad_mecanica(t_medio)
    suma_VP    += VP_t
    resultados_anio.append({
        "Año": anio, "Co (USD)": Co, "Cm (USD)": Cm_t,
        "Total (USD)": total_t, "VP (USD)": VP_t, "DA (%)": DA_t * 100,
        "t_med": t_medio
    })

VP_Vs      = valor_presente(Vs, n)
LCC_neto   = Ca + suma_VP - VP_Vs

# CAE por año
cae_min     = float("inf")
anio_optimo = None
lcc_acum_vp = Ca
cae_rows = []
for d in resultados_anio:
    anio = d["Año"]
    lcc_acum_vp  += d["VP (USD)"]
    vp_vs_parcial = valor_presente(Vs, anio)
    lcc_neto_p    = lcc_acum_vp - vp_vs_parcial
    crf  = factor_recuperacion_capital(r, anio)
    cae  = lcc_neto_p * crf
    cae_hora = cae / H
    if cae < cae_min:
        cae_min     = cae
        anio_optimo = anio
    cae_rows.append({
        "Año": anio, "LCC VP acum. (USD)": lcc_neto_p,
        "CRF": crf, "CAE/año (USD)": cae, "CAE/hora (USD)": cae_hora
    })

# Disponibilidad a t = anio_optimo * H
DA_calc, MTBF_calc, MTTR_calc = disponibilidad_mecanica(anio_optimo * H)

# ────────────────────────────────────────────────────────────────────────
#  SECCIÓN 1 — RESUMEN EJECUTIVO (KPIs)
# ────────────────────────────────────────────────────────────────────────
st.header("📋 Resumen Ejecutivo")

col1, col2, col3, col4 = st.columns(4)
col1.metric("LCC Total (VP neto)", f"${LCC_neto:,.0f}")
col2.metric("CAE mínimo / año", f"${cae_min:,.0f}")
col3.metric("Edad óptima de reemplazo", f"Año {anio_optimo} ({anio_optimo*H:,} h)")
col4.metric("Disponibilidad mecánica DA", f"{DA_calc*100:.1f}%",
            delta=f"{'✓ Cumple' if DA_calc >= DA_objetivo else '✗ No cumple'} ≥ {DA_objetivo*100:.0f}%",
            delta_color="normal" if DA_calc >= DA_objetivo else "inverse")

col5, col6, col7, col8 = st.columns(4)
col5.metric("MTTF", f"{mttf:,.0f} h")
col6.metric("β (forma Weibull)", f"{beta}")
col7.metric("η (vida característica)", f"{eta:,} h")
col8.metric("CAE / hora operativa", f"${cae_min/H:.2f}")

st.divider()

# ────────────────────────────────────────────────────────────────────────
#  SECCIÓN 2 — PASO 1: COSTO DE OPERACIÓN ANUAL
# ────────────────────────────────────────────────────────────────────────
st.header("🔢 Paso 1 — Costo de Operación Anual")
with st.expander("Ver desarrollo del cálculo", expanded=True):
    st.latex(r"C_o = H \times (C_f \times P_c + C_{mo})")
    st.latex(
        rf"C_o = {H:,} \times ({Cf} \times {Pc} + {Cmo})"
        rf" = {H:,} \times {Cf*Pc + Cmo:.2f} = \${Co:,.2f}"
    )
    st.success(f"**Costo de Operación Anual Co = USD {Co:,.2f} / año**")

st.divider()

# ────────────────────────────────────────────────────────────────────────
#  SECCIÓN 3 — PASO 2: REGRESIÓN MRR WEIBULL
# ────────────────────────────────────────────────────────────────────────
st.header("📐 Paso 2 — Parámetros Weibull (Regresión MRR)")

tiempos_falla = [1420, 2180, 2890, 3540, 4110,
                 4680, 5200, 5750, 6100, 6480, 6820, 7150]
n_fallas = len(tiempos_falla)

xs, ys = [], []
mrr_rows = []
for i, ti in enumerate(tiempos_falla, start=1):
    Fti = (i - 0.3) / (n_fallas + 0.4)
    X   = math.log(ti)
    Y   = math.log(math.log(1 / (1 - Fti)))
    xs.append(X)
    ys.append(Y)
    mrr_rows.append({"i": i, "ti (h)": ti, "F(ti)": round(Fti, 4),
                     "X = ln(t)": round(X, 4), "Y = ln(ln(1/R))": round(Y, 4)})

n_pts = len(xs)
xm = sum(xs) / n_pts
ym = sum(ys) / n_pts
Sxy = sum((xs[k]-xm)*(ys[k]-ym) for k in range(n_pts))
Sxx = sum((xs[k]-xm)**2 for k in range(n_pts))
beta_calc  = Sxy / Sxx
intercept  = ym - beta_calc * xm
eta_calc   = math.exp(-intercept / beta_calc)
SSres = sum((ys[k] - (beta_calc*xs[k] + intercept))**2 for k in range(n_pts))
SStot = sum((ys[k] - ym)**2 for k in range(n_pts))
R2    = 1 - SSres / SStot

with st.expander("Ver tabla de rangos medianos de Bernard", expanded=False):
    df_mrr = pd.DataFrame(mrr_rows)
    st.dataframe(df_mrr, use_container_width=True)

col_a, col_b = st.columns(2)
with col_a:
    st.latex(r"F(t_i) \approx \frac{i - 0.3}{n + 0.4}")
    st.latex(r"\beta_{calc} = \frac{S_{xy}}{S_{xx}}")
    st.write(f"**β calculado** = `{beta_calc:.4f}` → usando valor ejemplo: **β = {beta}**")
    st.write(f"**η calculado** = `{eta_calc:.0f} h` → usando valor ejemplo: **η = {eta:,} h**")
    st.write(f"**R²** = `{R2:.4f}` (bondad de ajuste)")

with col_b:
    fig_mrr, ax = plt.subplots(figsize=(5, 3.5))
    ax.scatter(xs, ys, color="#1f77b4", zorder=5, label="Datos")
    x_line = np.linspace(min(xs)-0.1, max(xs)+0.1, 100)
    y_line = beta_calc * x_line + intercept
    ax.plot(x_line, y_line, color="#d62728", linewidth=1.5, label=f"Regresión R²={R2:.4f}")
    ax.set_xlabel("X = ln(t)")
    ax.set_ylabel("Y = ln(ln(1/R))")
    ax.set_title("Papel de probabilidad de Weibull (MRR)")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    st.pyplot(fig_mrr, use_container_width=True)

st.divider()

# ────────────────────────────────────────────────────────────────────────
#  SECCIÓN 4 — PASO 3: FUNCIONES WEIBULL
# ────────────────────────────────────────────────────────────────────────
st.header("📊 Paso 3 — Funciones de Confiabilidad Weibull")

tiempos_tabla = list(range(500, int(eta) + 1000, 500))
weibull_rows = []
for t_i in tiempos_tabla:
    weibull_rows.append({
        "t (h)": t_i,
        "R(t)":  round(R(t_i), 4),
        "F(t)":  round(F(t_i), 4),
        "f(t) [fallas/h]": f"{f(t_i):.3e}",
        "h(t) [fallas/h]": f"{h(t_i):.3e}",
    })

col_w1, col_w2 = st.columns([1, 2])
with col_w1:
    st.latex(r"R(t) = e^{-(t/\eta)^\beta}")
    st.latex(r"F(t) = 1 - R(t)")
    st.latex(r"h(t) = \frac{\beta}{\eta}\left(\frac{t}{\eta}\right)^{\beta-1}")
    st.latex(r"MTTF = \eta \cdot \Gamma\!\left(1 + \frac{1}{\beta}\right)")
    st.info(f"**MTTF = {mttf:,.0f} h**")
    with st.expander("Ver tabla Weibull completa"):
        df_w = pd.DataFrame(weibull_rows)
        st.dataframe(df_w, use_container_width=True)

with col_w2:
    t_arr = np.linspace(100, eta * 1.3, 400)
    R_arr = [R(t) for t in t_arr]
    F_arr = [F(t) for t in t_arr]
    h_arr = [h(t) for t in t_arr]

    fig_w, axes = plt.subplots(1, 3, figsize=(11, 3.5))

    axes[0].plot(t_arr, R_arr, color="#2196F3", linewidth=2)
    axes[0].axvline(mttf, color="#FF5722", linestyle="--", linewidth=1, label=f"MTTF={mttf:,.0f}h")
    axes[0].set_title("R(t) — Confiabilidad")
    axes[0].set_xlabel("t (h)")
    axes[0].set_ylabel("R(t)")
    axes[0].legend(fontsize=7)
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(t_arr, F_arr, color="#E91E63", linewidth=2)
    axes[1].set_title("F(t) — Prob. de Falla")
    axes[1].set_xlabel("t (h)")
    axes[1].set_ylabel("F(t)")
    axes[1].grid(True, alpha=0.3)

    axes[2].plot(t_arr, h_arr, color="#4CAF50", linewidth=2)
    axes[2].set_title("h(t) — Tasa de Falla")
    axes[2].set_xlabel("t (h)")
    axes[2].set_ylabel("h(t) [fallas/h]")
    axes[2].yaxis.set_major_formatter(mticker.ScalarFormatter(useMathText=True))
    axes[2].ticklabel_format(style="sci", axis="y", scilimits=(0, 0))
    axes[2].grid(True, alpha=0.3)

    plt.tight_layout()
    st.pyplot(fig_w, use_container_width=True)

st.divider()

# ────────────────────────────────────────────────────────────────────────
#  SECCIÓN 5 — PASO 4: COSTO DE MANTENIMIENTO ANUAL
# ────────────────────────────────────────────────────────────────────────
st.header("🛠️ Paso 4 — Costo de Mantenimiento Anual")
with st.expander("Ver desarrollo", expanded=True):
    st.latex(r"C_m = \left(\frac{H}{T_p} \times C_p\right) + \left(h(t) \times H \times C_c\right)")
    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("N° PM / año", f"{N_PM:.0f}")
    col_m2.metric("Fallas esperadas / año (N_CM)", f"{N_CM:.2f}")
    col_m3.metric("Costo Mantenimiento Anual Cm", f"${Cm:,.0f}")

st.divider()

# ────────────────────────────────────────────────────────────────────────
#  SECCIÓN 6 — PASO 5: FLUJO LCC ANUAL
# ────────────────────────────────────────────────────────────────────────
st.header("💵 Paso 5 — Flujo de Costos y LCC en Valor Presente")

df_flujo = pd.DataFrame(resultados_anio).drop(columns=["t_med"])
df_flujo["Co (USD)"]    = df_flujo["Co (USD)"].map("${:,.0f}".format)
df_flujo["Cm (USD)"]    = df_flujo["Cm (USD)"].map("${:,.0f}".format)
df_flujo["Total (USD)"] = df_flujo["Total (USD)"].map("${:,.0f}".format)
df_flujo["VP (USD)"]    = df_flujo["VP (USD)"].map("${:,.0f}".format)
df_flujo["DA (%)"]      = df_flujo["DA (%)"].map("{:.1f}%".format)

st.dataframe(df_flujo, use_container_width=True)

col_lcc1, col_lcc2, col_lcc3 = st.columns(3)
col_lcc1.metric("Ca (adquisición)", f"${Ca:,.0f}")
col_lcc2.metric("Σ VP costos operación+mantenimiento", f"${suma_VP:,.0f}")
col_lcc3.metric("VP(Vs) valor salvamento", f"${VP_Vs:,.0f}")
st.success(f"### LCC Total (VP neto) = **USD {LCC_neto:,.0f}**")

# Gráfico de barras apiladas
fig_lcc, ax_lcc = plt.subplots(figsize=(10, 4))
años  = [d["Año"] for d in resultados_anio]
cos   = [d["Co (USD)"] for d in resultados_anio]  # original antes de format
# Re-compute raw values
co_raw  = [H * (Cf * Pc + Cmo)] * n
cm_raw  = [costo_mantenimiento_anual(a * H)[0] for a in range(1, n+1)]
ax_lcc.bar(años, co_raw, label="Costo Operación", color="#2196F3")
ax_lcc.bar(años, cm_raw, bottom=co_raw, label="Costo Mantenimiento", color="#FF9800")
ax_lcc.set_xlabel("Año")
ax_lcc.set_ylabel("USD / año")
ax_lcc.set_title("Composición de Costos Anuales")
ax_lcc.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
ax_lcc.legend()
ax_lcc.grid(True, alpha=0.3, axis="y")
st.pyplot(fig_lcc, use_container_width=True)

st.divider()

# ────────────────────────────────────────────────────────────────────────
#  SECCIÓN 7 — PASO 6: TABLA WEIBULL POR PERÍODO
# ────────────────────────────────────────────────────────────────────────
st.header("📋 Paso 6 — Tabla de Funciones Weibull por Período")
tiempos_p6 = [1000, 2000, 3000, 4000, 5000, 6000, 7000, int(eta)]
rows_p6 = []
for t_i in tiempos_p6:
    rows_p6.append({
        "t (h)": f"{t_i:,}",
        "R(t)":  f"{R(t_i):.4f}",
        "F(t)":  f"{F(t_i):.4f}",
        "f(t)":  f"{f(t_i):.3e}",
        "h(t)":  f"{h(t_i):.3e}",
        "Nota":  "← η (vida caract.)" if t_i == int(eta) else "",
    })
st.dataframe(pd.DataFrame(rows_p6), use_container_width=True)

st.divider()

# ────────────────────────────────────────────────────────────────────────
#  SECCIÓN 8 — PASO 7: EDAD ÓPTIMA DE REEMPLAZO (CAE)
# ────────────────────────────────────────────────────────────────────────
st.header("🔄 Paso 7 — Edad Óptima de Reemplazo")
st.latex(r"CAE(n) = LCC(n) \times CRF(r,n)")
st.latex(r"CRF(r,n) = \frac{r(1+r)^n}{(1+r)^n - 1}")

df_cae = pd.DataFrame(cae_rows)
df_cae["Óptimo"] = df_cae["Año"].apply(lambda a: "✅ MÍNIMO" if a == anio_optimo else "")
df_cae_fmt = df_cae.copy()
df_cae_fmt["LCC VP acum. (USD)"] = df_cae_fmt["LCC VP acum. (USD)"].map("${:,.0f}".format)
df_cae_fmt["CRF"]                = df_cae_fmt["CRF"].map("{:.4f}".format)
df_cae_fmt["CAE/año (USD)"]      = df_cae_fmt["CAE/año (USD)"].map("${:,.0f}".format)
df_cae_fmt["CAE/hora (USD)"]     = df_cae_fmt["CAE/hora (USD)"].map("${:.2f}".format)
st.dataframe(df_cae_fmt, use_container_width=True)

# Gráfico CAE
fig_cae, ax_cae = plt.subplots(figsize=(9, 3.5))
ax_cae.plot(df_cae["Año"], df_cae["CAE/año (USD)"], marker="o", color="#9C27B0", linewidth=2)
ax_cae.axvline(anio_optimo, color="#F44336", linestyle="--", linewidth=1.5,
               label=f"Óptimo: Año {anio_optimo}")
ax_cae.set_xlabel("Año de vida del equipo")
ax_cae.set_ylabel("CAE (USD/año)")
ax_cae.set_title("Costo Anual Equivalente — Edad Óptima de Reemplazo")
ax_cae.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
ax_cae.legend()
ax_cae.grid(True, alpha=0.3)
st.pyplot(fig_cae, use_container_width=True)

st.info(
    f"**→ Edad Óptima de Reemplazo: Año {anio_optimo}**  "
    f"({anio_optimo * H:,} horas acumuladas)  "
    f"| CAE mínimo: USD {cae_min:,.0f}/año  "
    f"| CAE/hora: USD {cae_min/H:.2f}"
)

st.divider()

# ────────────────────────────────────────────────────────────────────────
#  SECCIÓN 9 — PASO 8: DISPONIBILIDAD MECÁNICA
# ────────────────────────────────────────────────────────────────────────
st.header("✅ Paso 8 — Verificación de Disponibilidad Mecánica")

with st.expander("Ver desarrollo del cálculo", expanded=True):
    st.latex(r"MTTR = \frac{C_c}{C_{mo\_mec} \times 24}")
    st.latex(r"MTBF = \frac{1}{h(t)}")
    st.latex(r"DA = \frac{MTBF}{MTBF + MTTR}")

    col_d1, col_d2, col_d3, col_d4 = st.columns(4)
    col_d1.metric("MTTR", f"{MTTR_calc:.1f} h/falla")
    col_d2.metric("MTBF", f"{MTBF_calc:,.0f} h")
    col_d3.metric("DA calculada", f"{DA_calc*100:.1f}%")
    col_d4.metric("DA objetivo", f"{DA_objetivo*100:.0f}%")

    if DA_calc >= DA_objetivo:
        st.success(
            f"✅ DA = {DA_calc*100:.1f}% ≥ DA objetivo = {DA_objetivo*100:.0f}% "
            f"→ **Se CUMPLE el criterio de disponibilidad mecánica.**"
        )
    else:
        st.error(
            f"❌ DA = {DA_calc*100:.1f}% < DA objetivo = {DA_objetivo*100:.0f}% "
            f"→ **NO se cumple. Revisar estrategia de mantenimiento.**"
        )

# Gráfico DA por año
da_vals = [d["DA (%)"] for d in resultados_anio]
da_raw  = [costo_mantenimiento_anual(a*H) for a in range(1, n+1)]
da_pct  = [disponibilidad_mecanica(a*H)[0]*100 for a in range(1, n+1)]

fig_da, ax_da = plt.subplots(figsize=(9, 3))
ax_da.plot(range(1, n+1), da_pct, marker="s", color="#009688", linewidth=2, label="DA (%)")
ax_da.axhline(DA_objetivo * 100, color="#F44336", linestyle="--",
              linewidth=1.5, label=f"Objetivo {DA_objetivo*100:.0f}%")
ax_da.set_xlabel("Año")
ax_da.set_ylabel("Disponibilidad Mecánica (%)")
ax_da.set_title("Evolución de la Disponibilidad Mecánica")
ax_da.legend()
ax_da.grid(True, alpha=0.3)
ax_da.set_ylim(80, 100)
st.pyplot(fig_da, use_container_width=True)

st.divider()

# ────────────────────────────────────────────────────────────────────────
#  SECCIÓN 10 — RESUMEN FINAL
# ────────────────────────────────────────────────────────────────────────
st.header("📌 Resumen de Resultados")

resumen = {
    "Indicador": [
        "Parámetro de forma β",
        "Parámetro de escala η",
        "MTTF (tiempo medio a falla)",
        "Confiabilidad a t = η h",
        f"Tasa de falla h(t) a t = η h",
        "Costo operación anual Co",
        "Costo mantenimiento anual Cm (año 1)",
        "LCC total (VP neto, horizonte completo)",
        "CAE mínimo (edad óptima)",
        "CAE por hora operativa",
        "Edad óptima de reemplazo",
        "Disponibilidad mecánica DA",
    ],
    "Valor": [
        f"{beta}",
        f"{eta:,} h",
        f"{mttf:,.0f} h",
        f"{R(eta)*100:.1f}%",
        f"{h(eta):.4e} fallas/h",
        f"USD {Co:,.0f} / año",
        f"USD {Cm:,.0f} / año",
        f"USD {LCC_neto:,.0f}",
        f"USD {cae_min:,.0f} / año",
        f"USD {cae_min/H:.2f} / h",
        f"Año {anio_optimo} ({anio_optimo*H:,} h)",
        f"{DA_calc*100:.1f}%",
    ],
}
st.dataframe(pd.DataFrame(resumen), use_container_width=True, hide_index=True)

st.divider()

# ────────────────────────────────────────────────────────────────────────
#  CONCLUSIÓN TÉCNICA
# ────────────────────────────────────────────────────────────────────────
st.header("📝 Conclusión Técnica")
st.markdown(f"""
> El **Camión CAT 793F** debe reemplazarse al cumplir **{anio_optimo} años** de servicio
> (≈ **{anio_optimo*H:,} horas acumuladas**), momento en que el Costo Anual Equivalente
> alcanza su mínimo de **USD {cae_min/H:.2f}/hora operativa**.
>
> El parámetro de forma **β = {beta}** confirma fallas por **desgaste progresivo**,
> justificando el intervalo de mantenimiento preventivo cada **{Tp} horas**.
>
> La disponibilidad mecánica de **{DA_calc*100:.1f}%** {"✅ cumple" if DA_calc >= DA_objetivo else "❌ no cumple"} el objetivo ≥ **{DA_objetivo*100:.0f}%**.
""")

st.caption(
    "Universidad Nacional del Altiplano — Puno | Facultad de Ingeniería de Minas | "
    "SME Student Chapter UNA Puno | Aguilar Nuñez Walter Fernando | 2026"
)
