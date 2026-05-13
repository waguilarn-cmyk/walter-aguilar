# ⛏️ LCC + Análisis de Confiabilidad Weibull — CAT 793F

**Memoria de Cálculo Web — Aplicación Streamlit**

> Universidad Nacional del Altiplano — Puno  
> Facultad de Ingeniería de Minas  
> SME Student Chapter UNA Puno  
> Autor: Aguilar Nuñez Walter Fernando  
> Curso: Introducción a las Aplicaciones Digitales en Minería  
> Docente: Apaza Chino Julian | Año: 2026

---

## 📋 Descripción

Aplicación web interactiva que implementa el análisis completo de **Costo del Ciclo de Vida (LCC)** combinado con **Confiabilidad Weibull** para equipos mineros pesados. El caso de estudio es el Camión de Acarreo **CAT 793F**.

La app convierte el script de cálculo original (`CODIGO_DE_CALCULO.py`) en una interfaz visual con:

- Panel lateral de parámetros ajustables en tiempo real
- KPIs ejecutivos con métricas clave
- Desarrollo paso a paso con fórmulas LaTeX
- Gráficos interactivos (funciones Weibull, flujos LCC, CAE, disponibilidad)
- Tablas descargables
- Conclusión técnica automática

---

## 📂 Estructura del Proyecto

```
├── app.py              # Aplicación principal Streamlit
├── requirements.txt    # Librerías necesarias
└── README.md           # Este archivo
```

---

## 🚀 Instalación y Ejecución

### 1. Clonar o descargar el repositorio

```bash
git clone https://github.com/<tu-usuario>/<nombre-repo>.git
cd <nombre-repo>
```

### 2. (Opcional) Crear un entorno virtual

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux / macOS:
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Ejecutar la aplicación

```bash
streamlit run app.py
```

La app se abrirá automáticamente en el navegador en `http://localhost:8501`

---

## ⚙️ Parámetros Configurables (Panel Lateral)

| Grupo | Parámetro | Valor por defecto |
|---|---|---|
| LCC General | Costo de adquisición Ca | USD 1,200,000 |
| LCC General | Valor de salvamento Vs | USD 120,000 |
| LCC General | Tasa de descuento r | 12% |
| LCC General | Horizonte de análisis n | 10 años |
| Operación | Horas anuales H | 6,000 h/año |
| Operación | Consumo combustible Cf | 18 gal/h |
| Operación | Precio combustible Pc | USD 5.20/gal |
| Operación | Costo mano de obra Cmo | USD 8.50/h |
| Mantenimiento | Costo por PM Cp | USD 4,200 |
| Mantenimiento | Intervalo PM Tp | 500 horas |
| Mantenimiento | Costo por falla CM Cc | USD 18,500 |
| Weibull | Parámetro de forma β | 2.35 |
| Weibull | Vida característica η | 8,500 h |
| Disponibilidad | DA objetivo | 85% |
| Disponibilidad | Costo mecánico Cmo_mec | USD 25/h |

---

## 📊 Módulos de Cálculo

1. **Paso 1** — Costo de Operación Anual (Co)
2. **Paso 2** — Estimación de parámetros Weibull por Regresión MRR
3. **Paso 3** — Funciones de Confiabilidad Weibull: R(t), F(t), f(t), h(t), MTTF
4. **Paso 4** — Costo de Mantenimiento Anual (Cm)
5. **Paso 5** — Flujo de Costos Anuales y LCC en Valor Presente
6. **Paso 6** — Tabla de Funciones Weibull por Período
7. **Paso 7** — Determinación de la Edad Óptima de Reemplazo (CAE)
8. **Paso 8** — Verificación de Disponibilidad Mecánica

---

## 📚 Referencias

- Weibull W. (1951). *Journal of Applied Mechanics*, 18: 293-297.
- Abernethy R.B. (2006). *The New Weibull Handbook*. 5th Ed.
- Campbell & Reyes-Picknell (2006). *Uptime*. Productivity Press.
- Blanchard & Fabrycky (1991). *Systems Engineering and Analysis*.
- Asiedu & Gu (1998). *Int. J. Production Research*, 36(4): 883-908.
- Hartman J.C. (2004). *European J. Operational Research*, 159(1).
- ISO 15663-1:2000. Life Cycle Costing. ISO.

---

## 🛠️ Tecnologías

- **Python 3.10+**
- **Streamlit** — Framework web
- **Pandas** — Tablas y DataFrames
- **Matplotlib / NumPy** — Gráficos y cálculo numérico

---

*SME Student Chapter — UNA Puno · 2026*
