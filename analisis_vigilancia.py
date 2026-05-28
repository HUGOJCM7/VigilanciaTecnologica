import os
import re
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from collections import Counter

# ==============================================================================
# CONFIGURACIÓN DE ESTILO PREMIUM (MODO OSCURO PARA MATPLOTLIB FALLBACK)
# ==============================================================================
plt.style.use('dark_background')
COLOR_ARTICULOS = '#00E5FF'  # Cyan
COLOR_PATENTES = '#FF6D00'   # Naranja
COLOR_OPEN_SOURCE = '#00E676' # Verde

def cargar_y_analizar():
    csv_file = "resultado_vigilancia_tecnologica.csv"
    if not os.path.exists(csv_file):
        print(f"Error: No se encontró el archivo '{csv_file}'. Ejecuta primero 'vigilancia_pipeline.py'.")
        return

    print("=" * 80)
    print(" COMPILANDO SUITE ANALÍTICA INTERACTIVA EN HTML5 (CHART.JS & GLASSMORPHISM)")
    print("=" * 80)

    # Cargar CSV
    df = pd.read_csv(csv_file, delimiter=";")
    total_docs = len(df)
    
    # Separar por Tipo de Registro
    papers = df[df["TIPO_REGISTRO"] == "Articulo"]
    patents = df[df["TIPO_REGISTRO"] == "Patente"]
    repos = df[df["TIPO_REGISTRO"] == "Proyecto Open-Source"]
    
    print(f"-> Base de Datos Consolidada: {total_docs} registros únicos.")
    print(f"   * Artículos Científicos: {len(papers)}")
    print(f"   * Patentes Industriales: {len(patents)}")
    print(f"   * Proyectos Open-Source: {len(repos)}")

    # ==============================================================================
    # 1. RENDERIZACIÓN DE GRÁFICOS MATPLOTLIB DE SEGURIDAD (RESPALDO ESTÁTICO)
    # ==============================================================================
    # Guardamos los gráficos tradicionales de respaldo por si el usuario desea imprimirlos o enviarlos en PDFs estáticos.
    print("\n-> Generando copias estáticas de seguridad en PNG...")
    
    # YoY
    yoy = df.groupby(["ANIO", "TIPO_REGISTRO"]).size().unstack(fill_value=0)
    for t in ["Articulo", "Patente", "Proyecto Open-Source"]:
        if t not in yoy:
            yoy[t] = 0
    yoy = yoy.sort_index()
    fig, ax = plt.subplots(figsize=(10, 5), dpi=100)
    yoy.plot(kind='bar', color=[COLOR_ARTICULOS, COLOR_PATENTES, COLOR_OPEN_SOURCE], ax=ax, width=0.6, alpha=0.8)
    ax.set_title("Evolución Científico-Tecnológica YoY", fontsize=11, fontweight='bold')
    plt.tight_layout()
    plt.savefig("evolucion_temporal.png", facecolor='#0D1B2A')
    plt.close()

    # Pie Chart
    fig, ax = plt.subplots(figsize=(5, 5), dpi=100)
    ax.pie([len(papers), len(patents), len(repos)], labels=["Artículos", "Patentes", "Código"], colors=[COLOR_ARTICULOS, COLOR_PATENTES, COLOR_OPEN_SOURCE], autopct='%1.1f%%', startangle=140)
    plt.tight_layout()
    plt.savefig("distribucion_tipo.png", facecolor='#0D1B2A')
    plt.close()

    # Geo
    paises_raw = df["PAIS"].dropna().tolist()
    paises_clean = [p.strip().upper() for p in paises_raw if p.strip().upper() not in ["N/A", "UNKNOWN"]]
    top_paises = Counter(paises_clean).most_common(10)
    if top_paises:
        pnames, pcounts = zip(*top_paises)
        fig, ax = plt.subplots(figsize=(10, 5), dpi=100)
        ax.barh(pnames, pcounts, color=COLOR_ARTICULOS)
        ax.invert_yaxis()
        plt.tight_layout()
        plt.savefig("distribucion_geografica.png", facecolor='#0D1B2A')
        plt.close()
    
    print("   [Éxito] Gráficos estáticos de respaldo generados.")

    # ==============================================================================
    # 2. CONVERTIR DATA DATASET A JSON DIRECTO PARA INJECTAR EN HTML5
    # ==============================================================================
    # Rellenamos nulos para evitar romper el formateador de JSON
    df_filled = df.fillna({
        "AUTORES_O_CESIONARIOS": "N/A",
        "AFILIACIONES": "N/A",
        "PAIS": "N/A",
        "CODIGOS_SECUNDARIOS_CPC": "N/A",
        "RESUMEN_TECNICO": "Sin resumen disponible.",
        "TITULO_TRADUCIDO": ""
    })
    
    def corregir_traduccion_tecnica(texto):
        if not isinstance(texto, str):
            return texto
        reemplazos = [
            (r"(?i)\bsistemas? de energ[íi]a el[ée]ctrica\b", "sistemas eléctricos de potencia"),
            (r"(?i)\bsistemas? de energ[íi]a distribuidos?\b", "sistemas de potencia distribuidos"),
            (r"(?i)\bsistemas? de energ[íi]a\b", "sistemas de potencia"),
            (r"(?i)\bsistema de energ[íi]a el[ée]ctrica\b", "sistema eléctrico de potencia"),
            (r"(?i)\bsistema de energ[íi]a distribuido\b", "sistema de potencia distribuido"),
            (r"(?i)\bsistema de energ[íi]a\b", "sistema de potencia"),
            (r"(?i)\btransici[oó]n de energ[íi]a\b", "transición energética"),
            (r"(?i)\btransiciones de energ[íi]a\b", "transición energética"),
            (r"(?i)\belectr[oó]nica de energ[íi]a\b", "electrónica de potencia"),
            (r"(?i)\bflujos? de energ[íi]a\b", "flujos de potencia"),
            (r"(?i)\bflujo de energ[íi]a\b", "flujo de potencia"),
            (r"(?i)\bredes? de energ[íi]a\b", "redes eléctricas"),
            (r"(?i)\bred de energ[íi]a\b", "red eléctrica"),
            (r"(?i)\brecursos? de energ[íi]a distribuida\b", "recursos energéticos distribuidos (DER)"),
            (r"(?i)\brecurso de energ[íi]a distribuido\b", "recurso energético distribuido"),
            (r"(?i)\binyecci[oó]n de energ[íi]a\b", "inyección de potencia"),
            (r"(?i)\binyecciones de energ[íi]a\b", "inyecciones de potencia"),
            (r"(?i)\bsimulaciones? de sistemas? de potencia\b", "simulaciones de sistemas eléctricos de potencia"),
            (r"(?i)\bsimulaci[oó]n de sistemas? de potencia\b", "simulación de sistemas eléctricos de potencia"),
            (r"(?i)\bsimulaci[oó]n de sistemas? de energ[íi]a\b", "simulación de sistemas eléctricos de potencia"),
            (r"(?i)\bsimulaciones? de sistemas? de energ[íi]a\b", "simulaciones de sistemas eléctricos de potencia"),
        ]
        res = texto
        for pattern, replacement in reemplazos:
            res = re.sub(pattern, replacement, res)
        return res

    df_filled["TITULO_TRADUCIDO"] = df_filled["TITULO_TRADUCIDO"].apply(corregir_traduccion_tecnica)

    # Generar JSON de registros
    records_json = df_filled.to_json(orient="records", force_ascii=False)

    # ==============================================================================
    # 3. GENERACIÓN DEL PANEL DE CONTROL INTERACTIVO PREMIUM EN HTML5 + CHART.JS
    # ==============================================================================
    html_filename = "index.html"
    print(f"\n-> Generando Dashboard Interactivo y Autoejecutable en: '{html_filename}'...")
    
    html_content = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Surveillance Engineering Triaxial Dashboard</title>
    <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>⚡</text></svg>">
    <!-- Google Fonts & Chart.js -->
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {{
            --bg-color: #080D1A;
            --card-bg: rgba(255, 255, 255, 0.025);
            --border-color: rgba(255, 255, 255, 0.07);
            --cyan: #00E5FF;
            --orange: #FF6D00;
            --green: #00E676;
            --purple: #D500F9;
            --yellow: #FFD600;
            --text: #CFD8DC;
            --text-light: #ECEFF1;
        }}
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Outfit', sans-serif;
        }}
        body {{
            background-color: var(--bg-color);
            color: var(--text);
            padding: 2.5rem;
            background-image: radial-gradient(circle at 10% 20%, rgba(0, 229, 255, 0.04) 0%, transparent 40%),
                              radial-gradient(circle at 90% 80%, rgba(255, 109, 0, 0.03) 0%, transparent 45%);
            background-attachment: fixed;
        }}
        header {{
            margin-bottom: 2.5rem;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 1.5rem;
        }}
        h1 {{
            font-size: 2.4rem;
            color: #FFF;
            font-weight: 700;
            letter-spacing: -0.5px;
            background: linear-gradient(135deg, #FFF 60%, var(--cyan) 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        header p {{
            color: #90A4AE;
            margin-top: 0.5rem;
            font-size: 1.05rem;
        }}
        .grid-stats {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 1.5rem;
            margin-bottom: 2.5rem;
        }}
        .stat-card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 14px;
            padding: 1.5rem;
            backdrop-filter: blur(12px);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }}
        .stat-card:hover {{
            transform: translateY(-4px);
            border-color: rgba(255, 255, 255, 0.15);
            box-shadow: 0 10px 25px rgba(0,0,0,0.3);
        }}
        .stat-card h3 {{
            font-size: 0.85rem;
            color: #90A4AE;
            text-transform: uppercase;
            margin-bottom: 0.5rem;
            font-weight: 600;
            letter-spacing: 0.5px;
        }}
        .stat-card .value {{
            font-size: 2.3rem;
            font-weight: 700;
            color: #FFF;
        }}
        .stat-card.cyan .value {{ color: var(--cyan); text-shadow: 0 0 15px rgba(0, 229, 255, 0.3); }}
        .stat-card.orange .value {{ color: var(--orange); text-shadow: 0 0 15px rgba(255, 109, 0, 0.3); }}
        .stat-card.green .value {{ color: var(--green); text-shadow: 0 0 15px rgba(0, 230, 118, 0.3); }}
        
        .grid-charts {{
            display: grid;
            grid-template-columns: 1.5fr 1fr;
            gap: 1.5rem;
            margin-bottom: 2.5rem;
        }}
        .chart-card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 18px;
            padding: 1.5rem;
            backdrop-filter: blur(12px);
            display: flex;
            flex-direction: column;
        }}
        .chart-card h2 {{
            font-size: 1.15rem;
            color: #FFF;
            margin-bottom: 1.5rem;
            border-left: 4px solid var(--cyan);
            padding-left: 0.8rem;
            font-weight: 600;
        }}
        .chart-container {{
            position: relative;
            width: 100%;
            height: 300px;
        }}
        
        .database-section {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 18px;
            padding: 1.5rem;
            backdrop-filter: blur(12px);
        }}
        .database-section h2 {{
            font-size: 1.25rem;
            color: #FFF;
            margin-bottom: 1.5rem;
            border-left: 4px solid var(--orange);
            padding-left: 0.8rem;
        }}
        .search-container {{
            display: flex;
            gap: 1rem;
            margin-bottom: 1.5rem;
        }}
        .search-box {{
            flex-grow: 1;
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid var(--border-color);
            border-radius: 10px;
            padding: 0.9rem 1.3rem;
            color: #FFF;
            font-size: 1rem;
            outline: none;
            transition: all 0.3s ease;
        }}
        .search-box:focus {{
            border-color: var(--cyan);
            background: rgba(255, 255, 255, 0.07);
            box-shadow: 0 0 15px rgba(0, 229, 255, 0.15);
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.85rem;
        }}
        th, td {{
            padding: 0.9rem;
            text-align: left;
            border-bottom: 1px solid var(--border-color);
        }}
        th {{
            color: #90A4AE;
            font-weight: 600;
            text-transform: uppercase;
            font-size: 0.75rem;
            letter-spacing: 0.5px;
            cursor: pointer;
            user-select: none;
            transition: background 0.2s, color 0.2s;
        }}
        th:hover {{
            color: #FFF;
            background: rgba(255, 255, 255, 0.05);
        }}
        tr:hover td {{
            background: rgba(255, 255, 255, 0.015);
        }}
        .badge {{
            padding: 0.3rem 0.6rem;
            border-radius: 5px;
            font-size: 0.7rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.3px;
        }}
        .badge.articulo {{ background: rgba(0, 229, 255, 0.12); color: var(--cyan); border: 1px solid rgba(0, 229, 255, 0.2); }}
        .badge.patente {{ background: rgba(255, 109, 0, 0.12); color: var(--orange); border: 1px solid rgba(255, 109, 0, 0.2); }}
        .badge.proyecto-open-source {{ background: rgba(0, 230, 118, 0.12); color: var(--green); border: 1px solid rgba(0, 230, 118, 0.2); }}
        
        .doc-title {{
            font-weight: 600;
            color: #FFF;
        }}
        
        /* Tooltip personalizado en ChartJS */
        .chartjs-tooltip {{
            background: rgba(8, 13, 26, 0.95) !important;
            border: 1px solid var(--border-color) !important;
            border-radius: 8px !important;
            color: var(--text) !important;
            padding: 10px !important;
        }}
        
        select option {{
            background-color: #080D1A !important;
            color: #ECEFF1 !important;
        }}
        
        .country-pill {{
            padding: 0.4rem 0.7rem;
            border-radius: 6px;
            font-size: 0.8rem;
            cursor: pointer;
            border: 1px solid rgba(0, 229, 255, 0.15);
            background: rgba(255, 255, 255, 0.03);
            color: #CFD8DC;
            transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
            user-select: none;
        }}
        .country-pill:hover {{
            background: rgba(0, 229, 255, 0.15);
            border-color: var(--cyan);
            color: #FFF;
            box-shadow: 0 0 10px rgba(0, 229, 255, 0.25);
        }}
        .country-pill.active {{
            background: var(--cyan) !important;
            color: #080D1A !important;
            font-weight: 600;
            border-color: var(--cyan) !important;
            box-shadow: 0 0 12px rgba(0, 229, 255, 0.5) !important;
        }}
        
        .cluster-card {{
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 1rem;
            cursor: pointer;
            transition: all 0.3s ease;
        }}
        .cluster-card:hover {{
            background: rgba(255, 255, 255, 0.05);
            transform: translateY(-2px);
        }}
        .cluster-card.active {{
            background: rgba(255, 255, 255, 0.07);
        }}
        .cluster-card.active.A {{ border-color: var(--cyan); box-shadow: 0 0 15px rgba(0, 229, 255, 0.25); }}
        .cluster-card.active.B {{ border-color: var(--orange); box-shadow: 0 0 15px rgba(255, 109, 0, 0.25); }}
        .cluster-card.active.C {{ border-color: var(--green); box-shadow: 0 0 15px rgba(0, 230, 118, 0.25); }}
    </style>
</head>
<body>

    <header>
        <h1>⚡ INTELI-GRID DYNAMIC | Ecosistema Cienciométrico Interactivo</h1>
        <p>Análisis de Software de Ingeniería Eléctrica y Transición Energética • Academia, Industria (SerpApi Patents) y Código Libre</p>
    </header>

    <!-- METRICAS DE CABECERA -->
    <section class="grid-stats">
        <div class="stat-card cyan">
            <h3>Artículos de Investigación</h3>
            <div id="stat-papers" class="value">0</div>
        </div>
        <div class="stat-card orange">
            <h3>Patentes Totales</h3>
            <div id="stat-patents" class="value">0</div>
        </div>
        <div class="stat-card green">
            <h3>Repositorios GitHub</h3>
            <div id="stat-repos" class="value">0</div>
        </div>
        <div class="stat-card">
            <h3>Impacto Acumulado</h3>
            <div id="stat-impact" class="value" style="color: #FFF; text-shadow: 0 0 15px rgba(255,255,255,0.25);">0</div>
        </div>
    </section>

    <!-- FILA DE GRÁFICOS 1 -->
    <section class="grid-charts">
        <div class="chart-card">
            <h2>📈 Evolución Científico-Tecnológica YoY & Hitos Históricos (Interactivo)</h2>
            <div class="chart-container">
                <canvas id="yoyChart"></canvas>
            </div>
        </div>
        <div class="chart-card">
            <h2>📊 Distribución de Tipología Documental</h2>
            <div class="chart-container">
                <canvas id="pieChart"></canvas>
            </div>
        </div>
    </section>

    <!-- FILA DE GRÁFICOS 2: GEOGRAFÍA E INNOVADORES -->
    <section class="grid-charts" style="grid-template-columns: 1fr 1fr;">
        <div class="chart-card">
            <h2>🗺️ Top 10 Países Líderes en Desarrollo</h2>
            <div class="chart-container">
                <canvas id="geoChart"></canvas>
            </div>
        </div>
        <div class="chart-card">
            <h2>🏆 Top 10 Autores y Organizaciones Líderes</h2>
            <div class="chart-container">
                <canvas id="authorsChart"></canvas>
            </div>
        </div>
    </section>

    <!-- FILA DE GRÁFICOS 2B: INFLUENCIA Y CITAS (MAPA GLOBAL) -->
    <section class="grid-charts" style="grid-template-columns: 1fr;">
        <div class="chart-card">
            <h2>🛰️ Mapa Global de Líderes Tecnológicos e Influencia (Citas vs Año de Publicación - Hover para ver Detalle)</h2>
            <div class="chart-container" style="height: 420px;">
                <canvas id="scatterChart"></canvas>
            </div>
        </div>
    </section>

    <!-- FILA DE GRÁFICOS 3: EXPLORADOR DE TENDENCIAS INTERACTIVO (NUEVO) -->
    <section class="grid-charts" style="grid-template-columns: 1fr 1.5fr;">
        <div class="chart-card">
            <h2>🔍 Explorador de Conceptos por País</h2>
            <p style="font-size: 0.85rem; color: #90A4AE; margin-bottom: 1rem;">
                Selecciona un país para ver las tendencias temporales de sus términos más recurrentes.
            </p>
            <div style="margin-bottom: 1.5rem;">
                <label for="countrySelector" style="font-size: 0.85rem; color: #FFF; display:block; margin-bottom: 0.5rem; font-weight: 600;">Filtrar por País (Usa el select o pasa el cursor por las píldoras):</label>
                <select id="countrySelector" onchange="updateCountryTrend(this.value)" style="width: 100%; padding: 0.8rem; background: rgba(255,255,255,0.05); border: 1px solid var(--border-color); border-radius: 8px; color: #FFF; font-family: inherit; font-size: 0.95rem; outline: none; cursor: pointer;">
                    <option value="GLOBAL">🌎 Global (Todos los países)</option>
                </select>
            </div>
            
            <!-- Píldoras de Países de Navegación Rápida (Hover y Click) -->
            <div id="countryPills" style="display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 1.5rem; max-height: 100px; overflow-y: auto; padding-right: 0.3rem;">
                <!-- Se poblará dinámicamente -->
            </div>
            
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.8rem;">
                <h3 style="font-size: 0.9rem; color: #FFF; font-weight: 600;">Comparar Conceptos (Haz clic para activar/desactivar):</h3>
                <div style="display: flex; gap: 0.5rem;">
                    <button onclick="selectTopFive()" style="padding: 0.3rem 0.6rem; background: rgba(0, 229, 255, 0.1); border: 1px solid rgba(0, 229, 255, 0.3); border-radius: 6px; color: var(--cyan); font-size: 0.75rem; cursor: pointer; font-weight: 600; transition: all 0.2s;">Top 5</button>
                    <button onclick="clearSelectedWords()" style="padding: 0.3rem 0.6rem; background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(255,255,255,0.1); border-radius: 6px; color: #CFD8DC; font-size: 0.75rem; cursor: pointer; transition: all 0.2s;">Limpiar</button>
                </div>
            </div>
            <div id="conceptChips" style="display: flex; flex-wrap: wrap; gap: 0.4rem; max-height: 220px; overflow-y: auto; padding-right: 0.5rem;">
                <!-- Se llenará dinámicamente con chips interactivas -->
            </div>
        </div>
        
        <div class="chart-card">
            <h2 id="trendChartTitle">📈 Línea de Tendencia Histórica (2000 - 2026)</h2>
            <div class="chart-container">
                <canvas id="trendChart"></canvas>
            </div>
        </div>
    </section>

    <!-- FILA DE GRÁFICOS 4: ANÁLISIS DE VELOCIDAD & CLUSTERING (NUEVO) -->
    <section class="grid-charts" style="grid-template-columns: 1.3fr 1fr;">
        <div class="chart-card">
            <h2>📊 Portafolio Temporal de Ciclo de Vida Tecnológico (Madurez vs Aceleración)</h2>
            <p style="font-size: 0.82rem; color: #90A4AE; margin-bottom: 1rem;">
                Mapeo cienciométrico: El eje X muestra el Año Promedio de Aparición (Madurez Temporal), el eje Y la Tasa de Aceleración Reciente (%) y el tamaño de la burbuja representa el volumen absoluto de menciones.
            </p>
            <div class="chart-container">
                <canvas id="conceptVelocityChart"></canvas>
            </div>
        </div>
        
        <div class="chart-card">
            <h2>📂 Módulo de Clustering Tecnológico Activo (Click para Filtrar)</h2>
            <p style="font-size: 0.82rem; color: #90A4AE; margin-bottom: 1.2rem;">
                Clasificación automática por minería de términos. Haz clic en cualquiera de las tarjetas de clúster para aislar instantáneamente esos activos en la base de datos de abajo.
            </p>
            
            <div style="display: flex; flex-direction: column; gap: 0.8rem;">
                <div id="clusterCardA" onclick="toggleClusterFilter('A')" class="cluster-card" style="border-left: 5px solid var(--cyan);">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <h4 style="color: var(--cyan); margin-bottom: 0.2rem; font-weight:600;">Clúster A: Sistemas Grid-Forming & Ensayos en Tiempo Real (HIL/RTDS)</h4>
                        <span id="clusterCountA" class="badge articulo" style="font-size: 0.75rem;">0 activos</span>
                    </div>
                    <p style="color: #90A4AE; font-size: 0.8rem; line-height: 1.4;">Dinámica de sistemas de potencia con penetración renovable masiva, inversores inteligentes con soporte de red (Grid-Forming), estabilidad de frecuencia/tensión y validación experimental HIL de alta fidelidad (Opal-RT, RTDS).</p>
                </div>
                
                <div id="clusterCardB" onclick="toggleClusterFilter('B')" class="cluster-card" style="border-left: 5px solid var(--orange);">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <h4 style="color: var(--orange); margin-bottom: 0.2rem; font-weight:600;">Clúster B: Co-Simulación Multiescala & Computación Abierta (HELICS/pandapower)</h4>
                        <span id="clusterCountB" class="badge patente" style="font-size: 0.75rem;">0 activos</span>
                    </div>
                    <p style="color: #90A4AE; font-size: 0.8rem; line-height: 1.4;">Orquestación interoperable mediante plataformas de co-simulación distribuida (HELICS, mosaik) y computación de alto rendimiento basada en librerías libres para flujos de potencia probabilísticos multiescala (pandapower, OpenDSS, PyPSA).</p>
                </div>
                
                <div id="clusterCardC" onclick="toggleClusterFilter('C')" class="cluster-card" style="border-left: 5px solid var(--green);">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <h4 style="color: var(--green); margin-bottom: 0.2rem; font-weight:600;">Clúster C: Inteligencia Artificial Explicable, GNNs & Control Predictivo</h4>
                        <span id="clusterCountC" class="badge proyecto-open-source" style="font-size: 0.75rem;">0 activos</span>
                    </div>
                    <p style="color: #90A4AE; font-size: 0.8rem; line-height: 1.4;">Estimación ultra rápida de estados y transitorios mediante Deep Learning (PINNs), Redes Neuronales de Grafos (GNN) que mapean topologías físicas, optimización distribuida por aprendizaje por refuerzo (RL) y ciberseguridad ante inyecciones falsas de datos.</p>
                </div>
            </div>
            
            <div id="clusterFilterIndicator" style="margin-top: 1rem; font-size: 0.85rem; display: none; align-items: center; justify-content: space-between; background: rgba(0, 229, 255, 0.05); padding: 0.6rem 1rem; border: 1px dashed var(--cyan); border-radius: 8px;">
                <span style="color: var(--cyan); font-weight: 600;">Filtro de clúster activo: <span id="activeClusterName">Ninguno</span></span>
                <button onclick="clearClusterFilter()" style="padding: 0.25rem 0.5rem; background: rgba(255, 255, 255, 0.1); border: 1px solid rgba(255,255,255,0.2); border-radius: 4px; color: #FFF; font-size: 0.75rem; cursor: pointer; transition: all 0.2s;">Desactivar Filtro</button>
            </div>
        </div>
    </section>

    <!-- FILA DE GRÁFICOS 5: CIENCIOMETRÍA ESTRATÉGICA (TRL & HHI) (NUEVO) -->
    <section class="grid-charts" style="grid-template-columns: 1.5fr 1fr; margin-bottom: 2.5rem;">
        <div class="chart-card">
            <h2>🔬 Índice de Madurez Tecnológica (TRL) por Concepto Clave</h2>
            <p style="font-size: 0.82rem; color: #90A4AE; margin-bottom: 1rem;">
                Clasificación estimada: Artículos (TRL 1-3: Investigación Básica), Código GitHub (TRL 4-6: Desarrollo Abierto) y Patentes (TRL 7-9: Madurez Comercial/Industrial).
            </p>
            <div class="chart-container">
                <canvas id="trlChart"></canvas>
            </div>
        </div>
        
        <div class="chart-card">
            <h2>⚖️ Concentración de Patentes e Innovación (Índice HHI)</h2>
            <p style="font-size: 0.82rem; color: #90A4AE; margin-bottom: 1.5rem;">
                El Índice de Herfindahl-Hirschman (HHI) mide la competitividad del ecosistema en el país/región seleccionado. Valores bajo 1500 indican alta descentralización; sobre 2500 indican fuerte concentración (monopolio o liderazgo dominante).
            </p>
            
            <div style="background: rgba(255, 255, 255, 0.02); border: 1px solid var(--border-color); border-radius: 14px; padding: 1.5rem; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; flex-grow: 1; min-height: 250px;">
                <div id="hhiScore" style="font-size: 3rem; font-weight: 700; color: var(--green); margin-bottom: 0.5rem; text-shadow: 0 0 20px rgba(0, 230, 118, 0.3);">0</div>
                <div id="hhiBadge" class="badge" style="background: rgba(0, 230, 118, 0.12); color: var(--green); font-size: 0.8rem; padding: 0.4rem 0.8rem; border-radius: 6px; margin-bottom: 1rem; border: 1px solid rgba(0, 230, 118, 0.2);">Altamente Descentralizado</div>
                
                <div style="width: 100%; background: rgba(255,255,255,0.05); height: 8px; border-radius: 4px; overflow: hidden; margin-bottom: 1.2rem;">
                    <div id="hhiProgress" style="width: 15%; height: 100%; background: var(--green); transition: all 0.5s ease-in-out;"></div>
                </div>
                
                <p id="hhiAnalysis" style="font-size: 0.85rem; color: #90A4AE; line-height: 1.5; max-width: 320px;">
                    El ecosistema muestra una distribución saludable y libre, sin barreras de entrada por monopolio de patentes.
                </p>
            </div>
        </div>
    </section>

    <!-- TABLA DE BASE DE DATOS -->
    <section class="database-section">
        <h2>📂 Base de Datos Unificada de Vigilancia Tecnológica (Resultados deduplicados)</h2>
        <div class="search-container">
            <input type="text" id="searchInput" class="search-box" placeholder="Filtrar por título, autor, país, CPC, lenguaje, organización o palabra clave..." onkeyup="filterAndRecalculate()">
        </div>
        
        <table id="docTable">
            <thead>
                <tr>
                    <th onclick="sortTable('TIPO_REGISTRO')">Tipo<span id="sort-TIPO_REGISTRO"></span></th>
                    <th onclick="sortTable('TITULO_TRADUCIDO')">Título / Nombre Repositorio<span id="sort-TITULO_TRADUCIDO"></span></th>
                    <th onclick="sortTable('AUTORES_O_CESIONARIOS')">Autores / Cesionarios<span id="sort-AUTORES_O_CESIONARIOS"></span></th>
                    <th onclick="sortTable('AFILIACIONES')">Organización / Afiliación<span id="sort-AFILIACIONES"></span></th>
                    <th onclick="sortTable('PAIS')">País<span id="sort-PAIS"></span></th>
                    <th onclick="sortTable('ANIO')">Año<span id="sort-ANIO"></span></th>
                    <th onclick="sortTable('CITAS')">Impacto (Citas/Stars)<span id="sort-CITAS"></span></th>
                    <th onclick="sortTable('QUERY_ORIGEN')">Query / Canal de Origen<span id="sort-QUERY_ORIGEN"></span></th>
                </tr>
            </thead>
            <tbody id="tableBody">
                <!-- Se poblará dinámicamente mediante JS -->
            </tbody>
        </table>
    </section>

    <!-- MOTOR ANALÍTICO DIRECTO EN JAVASCRIPT -->
    <script>
        // Inyección directa del Dataset Triaxial
        const rawDataset = {records_json};
        
        const COUNTRY_MAP = {{
            "CN": "🇨🇳 China (CN)",
            "US": "🇺🇸 Estados Unidos (US)",
            "CH": "🇨🇭 Suiza (CH)",
            "FR": "🇫🇷 Francia (FR)",
            "CA": "🇨🇦 Canadá (CA)",
            "DE": "🇩🇪 Alemania (DE)",
            "DK": "🇩🇰 Dinamarca (DK)",
            "JP": "🇯🇵 Japón (JP)",
            "GB": "🇬🇧 Reino Unido (GB)",
            "ES": "🇪🇸 España (ES)",
            "SE": "🇸🇪 Suecia (SE)",
            "NL": "🇳🇱 Países Bajos (NL)",
            "IT": "🇮🇹 Italia (IT)",
            "KR": "🇰🇷 Corea del Sur (KR)",
            "IN": "🇮🇳 India (IN)",
            "AU": "🇦🇺 Australia (AU)",
            "BR": "🇧🇷 Brasil (BR)",
            "GITHUB": "💻 GitHub (Global)"
        }};

        function getCountryName(code) {{
            if (!code || code === "N/A" || code === "UNKNOWN") return "N/A";
            const cleanCode = code.trim().toUpperCase();
            return COUNTRY_MAP[cleanCode] || cleanCode;
        }}
        
        // Referencias globales de gráficos
        let yoyChartInst = null;
        let pieChartInst = null;
        let geoChartInst = null;
        let authorsChartInst = null;
        let scatterChartInst = null;
        let conceptChartInst = null;
        let trlChartInst = null;
        
        // Explorador de tendencias e índices
        let trendDataStore = null;
        let selectedWords = new Set();
        
        // Estado global de filtrado, ordenación y clústeres
        let currentFilteredData = [];
        let sortDirections = {{}};
        let currentSortColumn = '';
        let activeClusterFilter = null;

        window.addEventListener('DOMContentLoaded', () => {{
            currentFilteredData = [...rawDataset];
            rebuildDashboard(currentFilteredData);
        }});

        function getRecordCluster(r) {{
            const title = (r.TITULO || "").toLowerCase();
            const transTitle = (r.TITULO_TRADUCIDO || "").toLowerCase();
            const abstract = (r.RESUMEN_TECNICO || "").toLowerCase();
            const txt = `${{title}} ${{transTitle}} ${{abstract}}`;
            
            if (txt.includes("hil") || txt.includes("loop") || txt.includes("tiempo real") || txt.includes("real-time") || txt.includes("transient") || txt.includes("transitorio") || txt.includes("dynamic") || txt.includes("dinamic") || txt.includes("stability") || txt.includes("estabilidad")) {{
                return "A"; // Simulación Dinámica y HIL
            }}
            if (txt.includes("open-source") || txt.includes("abierto") || txt.includes("co-simul") || txt.includes("pandapower") || txt.includes("opendss") || txt.includes("python") || txt.includes("helics") || txt.includes("mosaik") || txt.includes("distribu")) {{
                return "B"; // Co-Simulación y Open-Source
            }}
            return "C"; // IA, Optimización y Control
        }}

        function toggleClusterFilter(clusterCode) {{
            // Quitar clases activas
            document.getElementById("clusterCardA").classList.remove("active", "A");
            document.getElementById("clusterCardB").classList.remove("active", "B");
            document.getElementById("clusterCardC").classList.remove("active", "C");
            
            if (activeClusterFilter === clusterCode) {{
                activeClusterFilter = null;
                document.getElementById("clusterFilterIndicator").style.display = "none";
            }} else {{
                activeClusterFilter = clusterCode;
                document.getElementById("clusterCard" + clusterCode).classList.add("active", clusterCode);
                
                let clusterName = "";
                if (clusterCode === "A") clusterName = "Sistemas Grid-Forming & Ensayos en Tiempo Real (HIL/RTDS)";
                else if (clusterCode === "B") clusterName = "Co-Simulación Multiescala & Computación Abierta (HELICS/pandapower)";
                else if (clusterCode === "C") clusterName = "Inteligencia Artificial Explicable, GNNs & Control Predictivo";
                
                document.getElementById("activeClusterName").innerText = clusterName;
                document.getElementById("clusterFilterIndicator").style.display = "flex";
            }}
            
            filterAndRecalculate();
        }}

        function clearClusterFilter() {{
            if (activeClusterFilter) {{
                toggleClusterFilter(activeClusterFilter);
            }}
        }}
        
        function filterAndRecalculate() {{
            const filter = document.getElementById("searchInput").value.toLowerCase();
            
            // Filtrar dataset localmente considerando filtro de texto y clúster activo
            currentFilteredData = rawDataset.filter(r => {{
                const matchesSearch = (r.TITULO && r.TITULO.toLowerCase().includes(filter)) ||
                       (r.TITULO_TRADUCIDO && r.TITULO_TRADUCIDO.toLowerCase().includes(filter)) ||
                       (r.AUTORES_O_CESIONARIOS && r.AUTORES_O_CESIONARIOS.toLowerCase().includes(filter)) ||
                       (r.AFILIACIONES && r.AFILIACIONES.toLowerCase().includes(filter)) ||
                       (r.PAIS && r.PAIS.toLowerCase().includes(filter)) ||
                       (r.CODIGOS_SECUNDARIOS_CPC && r.CODIGOS_SECUNDARIOS_CPC.toLowerCase().includes(filter)) ||
                       (r.RESUMEN_TECNICO && r.RESUMEN_TECNICO.toLowerCase().includes(filter));
                       
                if (!activeClusterFilter) return matchesSearch;
                return matchesSearch && (getRecordCluster(r) === activeClusterFilter);
            }});
            
            // Re-aplicar el ordenamiento actual si existe
            if (currentSortColumn) {{
                const dir = sortDirections[currentSortColumn];
                sortData(currentSortColumn, dir);
            }} else {{
                rebuildDashboard(currentFilteredData);
            }}
        }}
        
        function sortData(key, dir) {{
            currentFilteredData.sort((a, b) => {{
                let valA = a[key];
                let valB = b[key];
                
                if (typeof valA === 'number' && typeof valB === 'number') {{
                    return dir === 'asc' ? valA - valB : valB - valA;
                }}
                
                valA = (valA || '').toString().toLowerCase();
                valB = (valB || '').toString().toLowerCase();
                
                if (valA < valB) return dir === 'asc' ? -1 : 1;
                if (valA > valB) return dir === 'asc' ? 1 : -1;
                return 0;
            }});
            rebuildDashboard(currentFilteredData);
            updateSortIndicators(key, dir);
        }}

        function sortTable(key) {{
            // Alternar dirección
            sortDirections[key] = sortDirections[key] === 'asc' ? 'desc' : 'asc';
            currentSortColumn = key;
            sortData(key, sortDirections[key]);
        }}

        function updateSortIndicators(activeKey, dir) {{
            const keys = ['TIPO_REGISTRO', 'TITULO_TRADUCIDO', 'AUTORES_O_CESIONARIOS', 'AFILIACIONES', 'PAIS', 'ANIO', 'CITAS', 'QUERY_ORIGEN'];
            keys.forEach(k => {{
                const el = document.getElementById('sort-' + k);
                if (el) {{
                    if (k === activeKey) {{
                        el.innerHTML = dir === 'asc' ? ' ▲' : ' ▼';
                        el.style.color = 'var(--cyan)';
                    }} else {{
                        el.innerHTML = '';
                    }}
                }}
            }});
        }}
        
        function rebuildDashboard(data) {{
            // 1. Calcular Métricas de Cabecera
            const papers = data.filter(r => r.TIPO_REGISTRO === "Articulo");
            const patents = data.filter(r => r.TIPO_REGISTRO === "Patente");
            const repos = data.filter(r => r.TIPO_REGISTRO === "Proyecto Open-Source");
            
            let totalCitations = 0;
            data.forEach(r => totalCitations += (r.CITAS || 0));
            
            document.getElementById("stat-papers").innerText = papers.length;
            document.getElementById("stat-patents").innerText = patents.length;
            document.getElementById("stat-repos").innerText = repos.length;
            document.getElementById("stat-impact").innerText = totalCitations.toLocaleString();
            
            // 2. Poblar Tabla HTML
            const tableBody = document.getElementById("tableBody");
            tableBody.innerHTML = "";
            
            data.forEach(r => {{
                const badgeClass = r.TIPO_REGISTRO.toLowerCase().replace(/ /g, "-");
                let displayTitle = r.TITULO;
                let originalTitleSpan = "";
                
                if (r.TITULO_TRADUCIDO && r.TITULO_TRADUCIDO.trim() !== "" && r.TITULO.toLowerCase() !== r.TITULO_TRADUCIDO.toLowerCase()) {{
                    displayTitle = r.TITULO_TRADUCIDO;
                    originalTitleSpan = `<br><span style="color: #90A4AE; font-size: 0.75rem; font-style: italic; font-weight: normal;">Original: ${{r.TITULO}}</span>`;
                }}
                
                const row = document.createElement("tr");
                row.innerHTML = `
                    <td><span class="badge ${{badgeClass}}">${{r.TIPO_REGISTRO}}</span></td>
                    <td class="doc-title">${{displayTitle}}${{originalTitleSpan}}</td>
                    <td>${{r.AUTORES_O_CESIONARIOS}}</td>
                    <td>${{r.AFILIACIONES}}</td>
                    <td><strong>${{getCountryName(r.PAIS)}}</strong></td>
                    <td>${{r.ANIO}}</td>
                    <td><strong>${{r.CITAS}}</strong></td>
                    <td><small>${{r.QUERY_ORIGEN}}</small></td>
                `;
                tableBody.appendChild(row);
            }});
            
            // Calcular conteos de clústeres activos
            let countA = 0, countB = 0, countC = 0;
            data.forEach(r => {{
                const c = getRecordCluster(r);
                if (c === "A") countA++;
                else if (c === "B") countB++;
                else if (c === "C") countC++;
            }});
            
            document.getElementById("clusterCountA").innerText = `${{countA}} activos`;
            document.getElementById("clusterCountB").innerText = `${{countB}} activos`;
            document.getElementById("clusterCountC").innerText = `${{countC}} activos`;
            
            // 3. Renderizar Gráfico 1: YoY
            renderYoYChart(data);
            
            // 4. Renderizar Gráfico 2: Pie
            renderPieChart(papers.length, patents.length, repos.length);
            
            // 5. Renderizar Gráfico 3: Países (Geo)
            renderGeoChart(data);
            
            // 5.5. Renderizar Gráfico 3.5: Autores (NUEVO)
            renderAuthorsChart(data);
            
            // 6. Renderizar Gráfico 4: Scatter Plot (Líderes)
            renderScatterChart(data);
            
            // 7. Renderizar Gráfico 5: Conceptos & Velocidad
            renderConceptVelocityChart(data);
            
            // 7.5. Renderizar Gráfico 6: Madurez TRL & Competitividad HHI (NUEVO)
            renderTrlMaturityChart(data);
            calculateAndRenderHhi(data);

            // 8. Inicializar/Actualizar el Explorador de Tendencias Dinámicas
            initTrendExplorer(data);
        }}
        
        // --- CONSTRUCTORES DE GRÁFICOS CHART.JS CONTROLLER ---
        
        function renderYoYChart(data) {{
            if (yoyChartInst) yoyChartInst.destroy();
            
            // Agrupar años y calcular series
            const yearsMap = {{}};
            data.forEach(r => {{
                const yr = r.ANIO;
                if (!yearsMap[yr]) yearsMap[yr] = {{ papers: 0, patents: 0, repos: 0 }};
                if (r.TIPO_REGISTRO === "Articulo") yearsMap[yr].papers++;
                else if (r.TIPO_REGISTRO === "Patente") yearsMap[yr].patents++;
                else if (r.TIPO_REGISTRO === "Proyecto Open-Source") yearsMap[yr].repos++;
            }});
            
            const sortedYears = Object.keys(yearsMap).sort((a, b) => a - b);
            const papersSeries = sortedYears.map(yr => yearsMap[yr].papers);
            const patentsSeries = sortedYears.map(yr => yearsMap[yr].patents);
            const reposSeries = sortedYears.map(yr => yearsMap[yr].repos);
            
            const ctx = document.getElementById('yoyChart').getContext('2d');
            
            const milestonePlugin = {{
                id: 'historicalMilestones',
                afterDraw: function(chart) {{
                    const ctx = chart.ctx;
                    const xAxis = chart.scales.x;
                    const yAxis = chart.scales.y;
                    
                    const milestones = {{
                        "2015": {{ text: "2015: Acuerdo de París (Transición Energética)", color: "rgba(0, 230, 118, 0.4)" }},
                        "2016": {{ text: "2016: Boom de Deep Learning (IA en Redes)", color: "rgba(0, 229, 255, 0.4)" }},
                        "2020": {{ text: "2020: Pandemia COVID-19 (Hito Digital Global)", color: "rgba(255, 109, 0, 0.4)" }},
                        "2021": {{ text: "2021: Pacto Verde Europeo & COP26", color: "rgba(0, 230, 118, 0.4)" }},
                        "2022": {{ text: "2022: Crisis Energética Global & Boom de GenAI", color: "rgba(255, 109, 0, 0.45)" }},
                        "2023": {{ text: "2023: COP28 (Triplicar Capacidad de Renovables)", color: "rgba(0, 230, 118, 0.4)" }},
                        "2024": {{ text: "2024: Aceleración de Grid-Forming & HIL", color: "rgba(0, 229, 255, 0.4)" }},
                        "2026": {{ text: "2026: Aranceles de Clean-Tech & Agentes de IA en Redes", color: "rgba(0, 229, 255, 0.45)" }}
                    }};
                    
                    chart.data.labels.forEach((label, index) => {{
                        const milestone = milestones[label];
                        if (milestone) {{
                            const x = xAxis.getPixelForTick(index);
                            // Alineamiento subpixel (Math.round + 0.5) para eliminar líneas borrosas
                            const crispX = Math.round(x) + 0.5;
                            
                            // Dibuja línea punteada vertical ultra-nítida
                            ctx.save();
                            ctx.beginPath();
                            ctx.setLineDash([4, 4]);
                            ctx.moveTo(crispX, yAxis.top);
                            ctx.lineTo(crispX, yAxis.bottom);
                            ctx.strokeStyle = milestone.color;
                            ctx.lineWidth = 1.5;
                            ctx.stroke();
                            
                            // Dibuja la etiqueta del hito con tipografía premium y suavizado
                            ctx.fillStyle = '#CFD8DC';
                            ctx.font = "600 10px 'Outfit', 'Inter', system-ui, sans-serif";
                            ctx.textAlign = 'right';
                            ctx.translate(crispX - 5, yAxis.top + 8);
                            ctx.rotate(-Math.PI / 2);
                            ctx.fillText(milestone.text, 0, 0);
                            ctx.restore();
                        }}
                    }});
                }}
            }};
            
            yoyChartInst = new Chart(ctx, {{
                type: 'bar',
                data: {{
                    labels: sortedYears,
                    datasets: [
                        {{ label: '📄 Artículos', data: papersSeries, backgroundColor: '#00E5FF', stack: 'Stack 0' }},
                        {{ label: '⚡ Patentes', data: patentsSeries, backgroundColor: '#FF6D00', stack: 'Stack 0' }},
                        {{ label: '💻 Open-Source', data: reposSeries, backgroundColor: '#00E676', stack: 'Stack 0' }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    devicePixelRatio: window.devicePixelRatio || 1, // Renderizado nativo en Retina/High-DPI
                    scales: {{
                        x: {{ stacked: true, grid: {{ color: '#1B263B' }}, ticks: {{ color: '#90A4AE' }} }},
                        y: {{ stacked: true, grid: {{ color: '#1B263B' }}, ticks: {{ color: '#90A4AE' }} }}
                    }},
                    plugins: {{
                        legend: {{ labels: {{ color: '#ECEFF1' }} }},
                        tooltip: {{
                            backgroundColor: 'rgba(13, 27, 42, 0.95)',
                            titleColor: '#FFF',
                            bodyColor: '#CFD8DC',
                            borderColor: 'rgba(0, 229, 255, 0.25)',
                            borderWidth: 1,
                            padding: 10,
                            callbacks: {{
                                footer: function(tooltipItems) {{
                                    const year = tooltipItems[0].label;
                                    const milestones = {{
                                        "2015": "📅 Hito: Acuerdo de París (Transición Energética)",
                                        "2016": "📅 Hito: Boom de Deep Learning (IA en Redes)",
                                        "2020": "📅 Hito: Pandemia COVID-19 (Hito Digital Global)",
                                        "2021": "📅 Hito: Pacto Verde Europeo & COP26",
                                        "2022": "📅 Hito: Crisis Energética Global & Boom de GenAI",
                                        "2023": "📅 Hito: COP28 (Triplicar Capacidad de Renovables)",
                                        "2024": "📅 Hito: Aceleración de Grid-Forming & HIL",
                                        "2026": "📅 Hito: Aranceles de Clean-Tech & Agentes de IA en Redes"
                                    }};
                                    return milestones[year] || '';
                                }}
                            }}
                        }}
                    }}
                }},
                plugins: [milestonePlugin]
            }});
        }}
        
        function renderPieChart(p, pat, r) {{
            if (pieChartInst) pieChartInst.destroy();
            const ctx = document.getElementById('pieChart').getContext('2d');
            pieChartInst = new Chart(ctx, {{
                type: 'doughnut',
                data: {{
                    labels: ['📄 Artículos', '⚡ Patentes', '💻 Open-Source'],
                    datasets: [{{
                        data: [p, pat, r],
                        backgroundColor: ['#00E5FF', '#FF6D00', '#00E676'],
                        borderColor: '#080D1A',
                        borderWidth: 3
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{ position: 'bottom', labels: {{ color: '#ECEFF1' }} }}
                    }}
                }}
            }});
        }}
        
        function renderGeoChart(data) {{
            if (geoChartInst) geoChartInst.destroy();
            
            const countries = {{}};
            data.forEach(r => {{
                const p = r.PAIS;
                if (p && p !== "N/A" && p !== "UNKNOWN") {{
                    countries[p] = (countries[p] || 0) + 1;
                }}
            }});
            
            const sortedCountries = Object.entries(countries).sort((a, b) => b[1] - a[1]).slice(0, 10);
            const labels = sortedCountries.map(c => getCountryName(c[0]));
            const counts = sortedCountries.map(c => c[1]);
            
            const ctx = document.getElementById('geoChart').getContext('2d');
            geoChartInst = new Chart(ctx, {{
                type: 'bar',
                data: {{
                    labels: labels,
                    datasets: [{{
                        label: 'Volumen por País',
                        data: counts,
                        backgroundColor: '#00E5FF',
                        borderColor: '#00E5FF',
                        borderWidth: 1
                    }}]
                }},
                options: {{
                    indexAxis: 'y',
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        x: {{ grid: {{ color: '#1B263B' }}, ticks: {{ color: '#90A4AE' }} }},
                        y: {{ grid: {{ display: false }}, ticks: {{ color: '#90A4AE' }} }}
                    }},
                    plugins: {{
                        legend: {{ display: false }}
                    }}
                }}
            }});
        }}
        
        function renderAuthorsChart(data) {{
            if (authorsChartInst) authorsChartInst.destroy();
            
            const authorsMap = {{}};
            data.forEach(r => {{
                const rawAuths = r.AUTORES_O_CESIONARIOS;
                if (rawAuths && rawAuths !== "N/A" && rawAuths !== "UNKNOWN") {{
                    // Dividir por delimitador de punto y coma o coma
                    const splitAuths = rawAuths.split(/[;]/);
                    splitAuths.forEach(a => {{
                        const cleanA = a.trim();
                        if (cleanA.length > 2 && !cleanA.toLowerCase().includes("anonymous") && cleanA.toUpperCase() !== "N/A") {{
                            authorsMap[cleanA] = (authorsMap[cleanA] || 0) + 1;
                        }}
                    }});
                }}
            }});
            
            const sortedAuthors = Object.entries(authorsMap).sort((a, b) => b[1] - a[1]).slice(0, 10);
            const labels = sortedAuthors.map(a => a[0]);
            const counts = sortedAuthors.map(a => a[1]);
            
            const ctx = document.getElementById('authorsChart').getContext('2d');
            authorsChartInst = new Chart(ctx, {{
                type: 'bar',
                data: {{
                    labels: labels,
                    datasets: [{{
                        label: 'Activos',
                        data: counts,
                        backgroundColor: '#00E676',
                        borderColor: '#00E676',
                        borderWidth: 1
                    }}]
                }},
                options: {{
                    indexAxis: 'y',
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        x: {{ grid: {{ color: '#1B263B' }}, ticks: {{ color: '#90A4AE', stepSize: 1 }} }},
                        y: {{ grid: {{ display: false }}, ticks: {{ color: '#90A4AE', font: {{ size: 9 }} }} }}
                    }},
                    plugins: {{
                        legend: {{ display: false }}
                    }}
                }}
            }});
        }}
        
        function renderScatterChart(data) {{
            if (scatterChartInst) scatterChartInst.destroy();
            
            // Filtrar los 30 elementos con mayor citas para el gráfico de líderes
            const topLideres = [...data].sort((a, b) => b.CITAS - a.CITAS).slice(0, 30);
            
            const scatterPoints = topLideres.map(r => {{
                let color = '#00E5FF';
                if (r.TIPO_REGISTRO === "Patente") color = '#FF6D00';
                else if (r.TIPO_REGISTRO === "Proyecto Open-Source") color = '#00E676';
                
                return {{
                    x: r.ANIO,
                    y: r.CITAS,
                    title: r.TITULO_TRADUCIDO || r.TITULO,
                    author: r.AUTORES_O_CESIONARIOS,
                    c: color
                }};
            }});
            
            const ctx = document.getElementById('scatterChart').getContext('2d');
            scatterChartInst = new Chart(ctx, {{
                type: 'scatter',
                data: {{
                    datasets: [{{
                        label: 'Activos de Frontera',
                        data: scatterPoints,
                        pointBackgroundColor: scatterPoints.map(p => p.c),
                        pointRadius: scatterPoints.map(p => Math.min(Math.max(p.y / 250, 6), 25)),
                        pointHoverRadius: 28
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        x: {{ title: {{ display: true, text: 'Año de Lanzamiento', color: '#ECEFF1' }}, grid: {{ color: '#1B263B' }}, ticks: {{ color: '#90A4AE' }} }},
                        y: {{ title: {{ display: true, text: 'Citas / Estrellas GitHub', color: '#ECEFF1' }}, grid: {{ color: '#1B263B' }}, ticks: {{ color: '#90A4AE' }} }}
                    }},
                    plugins: {{
                        legend: {{ display: false }},
                        tooltip: {{
                            callbacks: {{
                                label: function(context) {{
                                    const point = context.raw;
                                    return [
                                        `Título: ${{point.title.substring(0, 50)}}...`,
                                        `Autor: ${{point.author}}`,
                                        `Año: ${{point.x}}`,
                                        `Impacto: ${{point.y}} citas/stars`
                                    ];
                                }}
                            }}
                        }}
                    }}
                }}
            }});
        }}
        
        function renderConceptVelocityChart(data) {{
            if (conceptChartInst) conceptChartInst.destroy();
            
            const wordStats = {{}}; // word -> {{ total: 0, recent: 0, sumYears: 0 }}
            
            data.forEach(r => {{
                const year = r.ANIO || 2020;
                const concepts = getRecordConcepts(r);
                
                concepts.forEach(w => {{
                    if (!wordStats[w]) wordStats[w] = {{ total: 0, recent: 0, sumYears: 0 }};
                    wordStats[w].total++;
                    wordStats[w].sumYears += year;
                    if (year >= 2024) {{
                        wordStats[w].recent++;
                    }}
                }});
            }});
            
            // Tomamos los 20 conceptos más frecuentes para el mapeo cienciométrico
            const sortedWords = Object.entries(wordStats)
                .sort((a, b) => b[1].total - a[1].total)
                .slice(0, 20);
                
            const bubbleData = sortedWords.map(([word, stats]) => {{
                const avgYear = stats.total > 0 ? stats.sumYears / stats.total : 2020;
                const acceleration = stats.total > 0 ? (stats.recent / stats.total) * 100 : 0;
                
                // Colores dinámicos (Cian = Consolidado, Verde = En Crecimiento, Naranja = Caliente/Emergente)
                let color = "rgba(0, 229, 255, 0.6)"; 
                let borderColor = "#00E5FF";
                if (acceleration > 50) {{
                    color = "rgba(255, 109, 0, 0.65)"; 
                    borderColor = "#FF6D00";
                }} else if (acceleration > 25) {{
                    color = "rgba(0, 230, 118, 0.6)"; 
                    borderColor = "#00E676";
                }}
                
                return {{
                    x: Math.round(avgYear * 10) / 10,
                    y: Math.round(acceleration),
                    r: Math.min(20, Math.max(6, Math.sqrt(stats.total) * 2.8)),
                    word: word.toUpperCase(),
                    volume: stats.total,
                    backgroundColor: color,
                    borderColor: borderColor
                }};
            }});
            
            const ctx = document.getElementById('conceptVelocityChart').getContext('2d');
            conceptChartInst = new Chart(ctx, {{
                type: 'bubble',
                data: {{
                    datasets: [{{
                        label: 'Conceptos Clave',
                        data: bubbleData,
                        backgroundColor: bubbleData.map(d => d.backgroundColor),
                        borderColor: bubbleData.map(d => d.borderColor),
                        borderWidth: 2,
                        hoverBorderWidth: 3
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        x: {{
                            grid: {{ color: '#1B263B' }},
                            ticks: {{ color: '#90A4AE', stepSize: 1 }},
                            title: {{ display: true, text: 'Madurez Temporal (Año Promedio de Aparición)', color: '#ECEFF1' }}
                        }},
                        y: {{
                            grid: {{ color: '#1B263B' }},
                            ticks: {{ color: '#90A4AE', callback: function(value) {{ return value + '%'; }} }},
                            min: 0,
                            max: 100,
                            title: {{ display: true, text: 'Tasa de Aceleración Reciente (%)', color: '#ECEFF1' }}
                        }}
                    }},
                    plugins: {{
                        legend: {{ display: false }},
                        tooltip: {{
                            callbacks: {{
                                label: function(context) {{
                                    const d = context.raw;
                                    return ` Concepto: ${{d.word}} | Año Promedio: ${{d.x}} | Aceleración: ${{d.y}}% | Volumen: ${{d.volume}} activos`;
                                }}
                            }}
                        }}
                    }}
                }}
            }});
        }}
        
        function renderTrlMaturityChart(data) {{
            if (trlChartInst) trlChartInst.destroy();
            
            const conceptTrl = {{}}; // word -> {{ papers: 0, repos: 0, patents: 0 }}
            
            data.forEach(r => {{
                const type = r.TIPO_REGISTRO;
                const concepts = getRecordConcepts(r);
                
                concepts.forEach(w => {{
                    if (!conceptTrl[w]) {{
                        conceptTrl[w] = {{ papers: 0, repos: 0, patents: 0, total: 0 }};
                    }}
                    conceptTrl[w].total++;
                    if (type === "Articulo") conceptTrl[w].papers++;
                    else if (type === "Proyecto Open-Source") conceptTrl[w].repos++;
                    else if (type === "Patente") conceptTrl[w].patents++;
                }});
            }});
            
            const sortedConcepts = Object.entries(conceptTrl)
                .sort((a, b) => b[1].total - a[1].total)
                .slice(0, 10);
                
            const labels = sortedConcepts.map(c => c[0].toUpperCase());
            const papersData = sortedConcepts.map(c => c[1].papers);
            const reposData = sortedConcepts.map(c => c[1].repos);
            const patentsData = sortedConcepts.map(c => c[1].patents);
            
            const ctx = document.getElementById('trlChart').getContext('2d');
            trlChartInst = new Chart(ctx, {{
                type: 'bar',
                data: {{
                    labels: labels,
                    datasets: [
                        {{ label: 'TRL 1-3: Investigación / Academia (Artículos)', data: papersData, backgroundColor: '#00E5FF', stack: 'Stack 0' }},
                        {{ label: 'TRL 4-6: Desarrollo / Validación (GitHub)', data: reposData, backgroundColor: '#00E676', stack: 'Stack 0' }},
                        {{ label: 'TRL 7-9: Madurez / Comercial (Patentes)', data: patentsData, backgroundColor: '#FF6D00', stack: 'Stack 0' }}
                    ]
                }},
                options: {{
                    indexAxis: 'y',
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        x: {{ stacked: true, grid: {{ color: '#1B263B' }}, ticks: {{ color: '#90A4AE' }} }},
                        y: {{ stacked: true, grid: {{ display: false }}, ticks: {{ color: '#90A4AE' }} }}
                    }},
                    plugins: {{
                        legend: {{ position: 'bottom', labels: {{ color: '#ECEFF1' }} }}
                    }}
                }}
            }});
        }}
        
        function calculateAndRenderHhi(data) {{
            const orgCounts = {{}};
            let total = 0;
            
            data.forEach(r => {{
                let org = r.AFILIACIONES || "";
                if (!org || org === "N/A" || org.toUpperCase() === "UNKNOWN" || org.trim() === "") {{
                    org = r.AUTORES_O_CESIONARIOS || "";
                }}
                
                if (org && org !== "N/A" && org.toUpperCase() !== "UNKNOWN" && org.trim() !== "") {{
                    const orgs = org.split(/[;,]/);
                    orgs.forEach(o => {{
                        const clean = o.trim();
                        if (clean.length > 2 && clean.toUpperCase() !== "N/A" && clean.toUpperCase() !== "UNKNOWN") {{
                            orgCounts[clean] = (orgCounts[clean] || 0) + 1;
                            total++;
                        }}
                    }});
                }}
            }});
            
            let hhi = 0;
            if (total > 0) {{
                Object.values(orgCounts).forEach(count => {{
                    const share = (count / total) * 100;
                    hhi += share * share;
                }});
                hhi = Math.round(hhi);
            }}
            
            if (hhi > 10000) hhi = 10000;
            
            const hhiScoreEl = document.getElementById("hhiScore");
            const hhiBadgeEl = document.getElementById("hhiBadge");
            const hhiProgressEl = document.getElementById("hhiProgress");
            const hhiAnalysisEl = document.getElementById("hhiAnalysis");
            
            hhiScoreEl.innerText = hhi.toLocaleString();
            
            let badgeText = "Altamente Descentralizado";
            let color = "var(--green)";
            let badgeBg = "rgba(0, 230, 118, 0.12)";
            let badgeBorder = "rgba(0, 230, 118, 0.2)";
            let analysisText = "El ecosistema muestra una distribución saludable y libre, sin barreras de entrada por monopolio de patentes.";
            let progressPercent = (hhi / 10000) * 100;
            
            if (hhi >= 1500 && hhi <= 2500) {{
                badgeText = "Concentración Moderada";
                color = "var(--cyan)";
                badgeBg = "rgba(0, 229, 255, 0.12)";
                badgeBorder = "rgba(0, 229, 255, 0.2)";
                analysisText = "El ecosistema muestra un nivel de concentración moderado. Existen algunos actores con liderazgo claro pero sin dominio absoluto.";
            }} else if (hhi > 2500) {{
                badgeText = "Altamente Concentrado";
                color = "var(--orange)";
                badgeBg = "rgba(255, 109, 0, 0.12)";
                badgeBorder = "rgba(255, 109, 0, 0.2)";
                analysisText = "El ecosistema está altamente concentrado y dominado por pocos líderes tecnológicos. Barreras de entrada significativas.";
            }}
            
            hhiScoreEl.style.color = color;
            hhiScoreEl.style.textShadow = `0 0 20px ${{color}}4d`;
            
            hhiBadgeEl.innerText = badgeText;
            hhiBadgeEl.style.color = color;
            hhiBadgeEl.style.background = badgeBg;
            hhiBadgeEl.style.borderColor = badgeBorder;
            
            hhiProgressEl.style.width = `${{progressPercent}}%`;
            hhiProgressEl.style.background = color;
            
            hhiAnalysisEl.innerText = analysisText;
        }}
        
        function getRecordConcepts(r) {{
            const text = (r.TITULO_TRADUCIDO || r.TITULO || "").toLowerCase();
            const foundPhrases = [];
            
            // Conceptos técnicos clave de 2 y 3 palabras
            const conceptMappings = [
                {{ keys: ["tiempo real", "real time", "real-time"], value: "tiempo real" }},
                {{ keys: ["sistemas de potencia", "power systems", "power system", "sistemas de energia"], value: "sistemas de potencia" }},
                {{ keys: ["estabilidad transitoria", "transient stability"], value: "estabilidad transitoria" }},
                {{ keys: ["estimacion de estados", "state estimation"], value: "estimación de estados" }},
                {{ keys: ["inversores inteligentes", "smart inverters", "smart inverter"], value: "inversores inteligentes" }},
                {{ keys: ["grid forming", "grid-forming"], value: "grid-forming" }},
                {{ keys: ["hardware in the loop", "hardware-in-the-loop", "hil", "hardware en el bucle"], value: "hardware-in-the-loop (hil)" }},
                {{ keys: ["flujo de carga", "load flow", "power flow", "flujo de potencia"], value: "flujo de carga" }},
                {{ keys: ["energias renovables", "renewable energy", "energia de fuentes", "generacion renovable"], value: "energías renovables" }},
                {{ keys: ["redes electricas", "electrical grids", "power grids", "red electrica"], value: "redes eléctricas" }},
                {{ keys: ["inteligencia artificial", "artificial intelligence"], value: "inteligencia artificial" }},
                {{ keys: ["redes de distribucion", "distribution grids", "red de distribucion"], value: "redes de distribución" }},
                {{ keys: ["co simulacion", "co-simulation", "cosimulacion"], value: "co-simulación" }},
                {{ keys: ["open source", "codigo abierto", "fuente abierta"], value: "open source" }},
                {{ keys: ["deep learning", "aprendizaje profundo"], value: "deep learning" }},
                {{ keys: ["machine learning", "aprendizaje automatico"], value: "machine learning" }},
                {{ keys: ["micro redes", "microgrids", "microgrid", "micro-redes"], value: "micro-redes" }},
                {{ keys: ["transicion energetica", "energy transition"], value: "transición energética" }},
                {{ keys: ["redes inteligentes", "smart grids", "smart grid"], value: "redes inteligentes" }}
            ];
            
            conceptMappings.forEach(mapping => {{
                let matched = false;
                mapping.keys.forEach(k => {{
                    if (text.includes(k)) matched = true;
                }});
                if (matched) {{
                    foundPhrases.push(mapping.value);
                }}
            }});
            
            // Si no se encontró ningún concepto mapeado, extraemos bigramas limpios dinámicos
            if (foundPhrases.length === 0) {{
                const stopWords = new Set([
                    "para", "como", "esta", "este", "estos", "estas", "entre", "sobre", "desde", "hasta",
                    "hacia", "pero", "sino", "solo", "tanto", "donde", "cuando", "quien", "cual", "cuales",
                    "sistemas", "sistema", "analisis", "ingenieria", "electrica", "potencia", "transicion",
                    "energetica", "software", "herramientas", "herramienta", "redes", "electrico", "electricos",
                    "energia", "desarrollo", "aplicacion", "metodo", "modelo", "modelos", "simulacion",
                    "control", "operacion", "basado", "resultados", "estudio", "propuesto", "mediante",
                    "usando", "articulo", "patente", "proyecto", "codigo", "fuente", "abierto", "tiempo", "real",
                    "distribuida", "red", "electricas", "para", "con", "por", "del", "al", "los", "las",
                    "una", "unas", "unos", "todo", "toda", "todos", "todas", "otro", "otra", "otros", "otras", "cada",
                    "algun", "alguna", "algunos", "algunas", "ningun", "ninguna", "muy", "mas", "menos", "bien", "si", "no",
                    "tambien", "tampoco", "pues", "entonces", "luego", "asi", "flow", "load", "estimation", "power", "grid",
                    "electrical", "engineering", "simulation", "transition", "energy", "system", "systems", "software",
                    "analysis", "stability", "real", "time"
                ]);
                
                const cleanText = text.replace(/[^a-zA-ZáéíóúüñÁÉÍÓÚÜÑ\\s]/g, " ");
                const wordsList = cleanText.split(/\\s+/).filter(w => w.length >= 3);
                
                for (let i = 0; i < wordsList.length - 1; i++) {{
                    const w1 = wordsList[i];
                    const w2 = wordsList[i+1];
                    if (!stopWords.has(w1) && !stopWords.has(w2) && w1.length > 3 && w2.length > 3) {{
                        foundPhrases.push(w1 + " " + w2);
                    }}
                }}
            }}
            
            return foundPhrases;
        }}

        let trendChartInst = null;

        function calculateTrends(data) {{
            const globalWordMap = {{}};
            const wordYearMap = {{}};
            const countryYearMap = {{}};
            const countryList = new Set();

            data.forEach(r => {{
                const year = r.ANIO;
                const country = r.PAIS || 'N/A';
                if (country && country !== 'N/A' && country !== 'UNKNOWN') {{
                    countryList.add(country);
                }}
                
                const concepts = getRecordConcepts(r);
                
                concepts.forEach(w => {{
                    globalWordMap[w] = (globalWordMap[w] || 0) + 1;
                    
                    if (!wordYearMap[w]) wordYearMap[w] = {{}};
                    wordYearMap[w][year] = (wordYearMap[w][year] || 0) + 1;
                    
                    if (country && country !== 'N/A' && country !== 'UNKNOWN') {{
                        if (!countryYearMap[country]) countryYearMap[country] = {{}};
                        if (!countryYearMap[country][w]) countryYearMap[country][w] = {{}};
                        countryYearMap[country][w][year] = (countryYearMap[country][w][year] || 0) + 1;
                    }}
                }});
            }});

            return {{ globalWordMap, wordYearMap, countryYearMap, countryList: Array.from(countryList) }};
        }}

        function initTrendExplorer(data) {{
            trendDataStore = calculateTrends(data);
            
            // Populate Country Selector
            const selector = document.getElementById("countrySelector");
            const currentVal = selector.value || "GLOBAL";
            
            selector.innerHTML = '<option value="GLOBAL">🌎 Global (Todos los países)</option>';
            
            const countryCounts = {{}};
            data.forEach(r => {{
                const p = r.PAIS;
                if (p && p !== 'N/A' && p !== 'UNKNOWN') {{
                    countryCounts[p] = (countryCounts[p] || 0) + 1;
                }}
            }});
            const sortedCountries = Object.entries(countryCounts).sort((a,b) => b[1] - a[1]);
            
            sortedCountries.forEach(([code, count]) => {{
                const opt = document.createElement("option");
                 opt.value = code;
                 opt.innerText = `${{getCountryName(code)}} (${{count}} activos)`;
                 if (code === currentVal) opt.selected = true;
                selector.appendChild(opt);
            }});
            
            // Populate Country Pills for quick hover/click
            const pillsContainer = document.getElementById("countryPills");
            pillsContainer.innerHTML = "";
            
            // GLOBAL Pill
            const globalPill = document.createElement("div");
            globalPill.className = "country-pill" + (currentVal === "GLOBAL" ? " active" : "");
            globalPill.innerHTML = `🌎 Global`;
            
            const selectAction = (code) => {{
                selector.value = code;
                const pills = document.querySelectorAll(".country-pill");
                pills.forEach(p => {{
                    if (p.innerText.includes(code) || (code === "GLOBAL" && p.innerText.includes("Global"))) {{
                        p.classList.add("active");
                    }} else {{
                        p.classList.remove("active");
                    }}
                }});
                resetToDefaultWords(code);
            }};
            
            globalPill.addEventListener("click", () => selectAction("GLOBAL"));
            globalPill.addEventListener("mouseenter", () => selectAction("GLOBAL"));
            pillsContainer.appendChild(globalPill);
            
            sortedCountries.forEach(([code, count]) => {{
                const pill = document.createElement("div");
                pill.className = "country-pill" + (currentVal === code ? " active" : "");
                
                // Extraer emoji bandera
                const flagEmoji = getCountryName(code).split(" ")[0];
                pill.innerHTML = `${{flagEmoji}} ${{code}}`;
                
                pill.addEventListener("click", () => selectAction(code));
                pill.addEventListener("mouseenter", () => selectAction(code));
                pillsContainer.appendChild(pill);
            }});
            
            resetToDefaultWords(currentVal);
        }}

        function resetToDefaultWords(countryCode) {{
            selectedWords.clear();
            let wordSource = trendDataStore.globalWordMap;
            if (countryCode !== "GLOBAL" && trendDataStore.countryYearMap[countryCode]) {{
                wordSource = {{}};
                const countryWords = trendDataStore.countryYearMap[countryCode];
                Object.entries(countryWords).forEach(([word, yearMap]) => {{
                    let sum = 0;
                    Object.values(yearMap).forEach(v => sum += v);
                    wordSource[word] = sum;
                }});
            }}
            const sortedWords = Object.entries(wordSource).sort((a, b) => b[1] - a[1]).slice(0, 5);
            sortedWords.forEach(([w]) => selectedWords.add(w));
            
            updateConceptChips(countryCode);
            drawMultiWordTrend(Array.from(selectedWords), countryCode);
        }}

        function updateConceptChips(countryCode) {{
            const chipsContainer = document.getElementById("conceptChips");
            chipsContainer.innerHTML = "";
            
            let wordSource = trendDataStore.globalWordMap;
            if (countryCode !== "GLOBAL" && trendDataStore.countryYearMap[countryCode]) {{
                wordSource = {{}};
                const countryWords = trendDataStore.countryYearMap[countryCode];
                Object.entries(countryWords).forEach(([word, yearMap]) => {{
                    let sum = 0;
                    Object.values(yearMap).forEach(v => sum += v);
                    wordSource[word] = sum;
                }});
            }}
            
            const sortedWords = Object.entries(wordSource).sort((a, b) => b[1] - a[1]).slice(0, 24);
            
            sortedWords.forEach(([word, count]) => {{
                const chip = document.createElement("span");
                chip.className = "badge";
                chip.style.cursor = "pointer";
                chip.style.margin = "3px";
                chip.style.display = "inline-block";
                chip.style.transition = "all 0.2s";
                
                const isSelected = selectedWords.has(word);
                if (isSelected) {{
                    chip.style.background = "var(--cyan)";
                    chip.style.color = "#000";
                    chip.style.borderColor = "var(--cyan)";
                    chip.style.boxShadow = "0 0 8px rgba(0, 229, 255, 0.4)";
                }} else {{
                    chip.style.background = "rgba(255, 255, 255, 0.03)";
                    chip.style.color = "#CFD8DC";
                    chip.style.borderColor = "rgba(0, 229, 255, 0.15)";
                    chip.style.boxShadow = "none";
                }}
                
                chip.style.border = "1px solid";
                chip.innerText = `${{word.toUpperCase()}} (${{count}})`;
                
                chip.addEventListener("click", () => {{
                    if (selectedWords.has(word)) {{
                        selectedWords.delete(word);
                    }} else {{
                        if (selectedWords.size >= 10) {{
                            alert("Puedes comparar un máximo de 10 conceptos simultáneamente.");
                            return;
                        }}
                        selectedWords.add(word);
                    }}
                    updateConceptChips(countryCode);
                    drawMultiWordTrend(Array.from(selectedWords), countryCode);
                }});
                
                chipsContainer.appendChild(chip);
            }});
        }}

        function selectTopFive() {{
            const country = document.getElementById("countrySelector").value;
            resetToDefaultWords(country);
        }}

        function clearSelectedWords() {{
            const country = document.getElementById("countrySelector").value;
            selectedWords.clear();
            updateConceptChips(country);
            drawMultiWordTrend([], country);
        }}

        function updateCountryTrend(code) {{
            const country = code || document.getElementById("countrySelector").value;
            resetToDefaultWords(country);
        }}

        function drawMultiWordTrend(words, countryCode) {{
            if (words.length === 0) {{
                document.getElementById("trendChartTitle").innerText = `📈 Comparador: Selecciona algún concepto clave a la izquierda`;
                if (trendChartInst) trendChartInst.destroy();
                return;
            }}
            
            if (words.length === 1) {{
                document.getElementById("trendChartTitle").innerText = `📈 Tendencia del concepto: "${{words[0].toUpperCase()}}" (${{countryCode === 'GLOBAL' ? 'Global' : getCountryName(countryCode)}})`;
            }} else {{
                document.getElementById("trendChartTitle").innerText = `📈 Comparativa Multi-Concepto (${{words.length}} activos) en ${{countryCode === 'GLOBAL' ? 'Global' : getCountryName(countryCode)}}`;
            }}

            const startYear = 2000;
            const endYear = 2026;
            const years = [];
            for (let y = startYear; y <= endYear; y++) {{
                years.push(y);
            }}

            const colors = ['#00E5FF', '#FF6D00', '#00E676', '#D500F9', '#FFD600', '#FF1744', '#00B0FF', '#1DE9B6', '#C6FF00', '#FFEA00'];

            const datasets = words.map((word, index) => {{
                const dataPoints = years.map(y => {{
                    if (countryCode === "GLOBAL") {{
                        return (trendDataStore.wordYearMap[word] && trendDataStore.wordYearMap[word][y]) || 0;
                    }} else {{
                        const countryData = trendDataStore.countryYearMap[countryCode];
                        return (countryData && countryData[word] && countryData[word][y]) || 0;
                    }}
                }});

                return {{
                    label: word.toUpperCase(),
                    data: dataPoints,
                    borderColor: colors[index % colors.length],
                    backgroundColor: words.length === 1 ? 'rgba(0, 229, 255, 0.05)' : 'transparent',
                    tension: 0.3,
                    borderWidth: 3,
                    fill: words.length === 1
                }};
            }});

            renderTrendLineChart(datasets, years);
        }}

        function renderTrendLineChart(datasets, labels) {{
            if (trendChartInst) trendChartInst.destroy();
            
            const ctx = document.getElementById('trendChart').getContext('2d');
            trendChartInst = new Chart(ctx, {{
                type: 'line',
                data: {{
                    labels: labels,
                    datasets: datasets
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        x: {{ 
                            grid: {{ color: '#1B263B' }}, 
                            ticks: {{ color: '#90A4AE' }},
                            title: {{ display: true, text: 'Año', color: '#ECEFF1' }}
                        }},
                        y: {{ 
                            grid: {{ color: '#1B263B' }}, 
                            ticks: {{ color: '#90A4AE', stepSize: 1 }},
                            title: {{ display: true, text: 'Frecuencia de Aparición', color: '#ECEFF1' }}
                        }}
                    }},
                    plugins: {{
                        legend: {{
                            labels: {{ color: '#ECEFF1' }}
                        }}
                    }}
                }}
            }});
        }}
    </script>
</body>
</html>
    """
    
    try:
        with open(html_filename, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"   [Éxito] Dashboard interactivo animado escrito en: '{os.path.abspath(html_filename)}'")
    except Exception as e:
        print(f"   [Error] Falló la escritura del Dashboard HTML: {e}")

    print("\n" + "=" * 80)
    print(" SUITE ANALÍTICA INTERACTIVA FINALIZADA Y GENERADA CON ÉXITO")
    print(" Abre 'index.html' para disfrutar los gráficos animados interactivos.")
    print("=" * 80)

if __name__ == "__main__":
    cargar_y_analizar()
