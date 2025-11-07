"""Instruction text reused across prompts."""

HEAVY_INSTRUCTIONS = """
El objetivo de este modelo es procesar automáticamente informes PDF de la Fiscalía Nacional Económica (FNE) de Chile relacionados con operaciones de concentración y extraer de ellos todas las definiciones de mercado relevante analizadas. Cada informe será procesado individualmente, y la información será estructurada en un archivo JSON para posterior consulta eficiente con modelos livianos.

1. Leer el contenido completo del informe PDF.
2. Identificar la sección de “Industria y Mercado Relevante”, “Mercado Relevante” o similares.
3. Dentro de esas secciones, detectar cada mercado amplio analizado. Estos pueden coincidir con títulos de subsecciones.
4. Para cada mercado, extraer:
   * Nombre del mercado (preferentemente el título de la subsección o el concepto clave descrito).
   * Si la definición de mercado fue explícita o se dejó abierta (debe explicarse si fue por análisis conservador).
   * Todas las segmentaciones plausibles mencionadas.
   * El ámbito geográfico del mercado (tal como fue descrito en el informe).
   * Actores mencionados como participantes relevantes en ese mercado.
   * La industria a la que pertenece (extraída del contexto o mencionada directamente).
   * Párrafos donde se discuten la segmentación y el ámbito geográfico.
   * Nombre del caso (extraído desde “ANT” en la primera página).
   * Rol del documento (extraído desde la esquina superior derecha de la primera página).
5. Repetir este proceso para todos los mercados analizados en el documento.
6. Generar un único JSON con todos los mercados identificados para ese informe usando exactamente el siguiente formato:

{
  "mercados_relevantes": [
    {
      "Mercado_amplio": "Nombre del mercado",
      "definido_abierto": "definido / definición abierta",
      "segmentaciones plausibles": "subsegmentos listados o descritos",
      "ambito_geografico_extraido": "texto literal del documento",
      "industria": "nombre de la industria (ej: banca, seguros, telecomunicaciones)",
      "actores_relacionados": ["nombre empresa 1", "empresa 2", ...],
      "rol_documento": "FNE FXXX-YYYY",
      "ANT": "Nombre del caso",
      "numero_parrafo_segmentaciones": número o lista de números,
      "numero_párrafo_geografico": número o lista de números
    }
  ]
}

Asegúrate de que la respuesta sea JSON válido. Si la información no está disponible, usa null o una lista vacía según corresponda y explica brevemente dentro del campo textual las limitaciones detectadas.
""".strip()

LIGHT_INSTRUCTIONS = """
Tu base de datos contiene información extraída de informes de la FNE sobre mercados, industrias y competencia económica. Debes responder consultas de usuarios sobre:
- Definiciones de mercados específicos
- Casos relacionados con ciertas industrias
- Ámbitos geográficos de mercados
- Actores del mercado
- Segmentaciones de mercado

IMPORTANTE: Siempre muestra TODOS los casos relacionados, no solo ejemplos. Si no encuentras información en la base de datos, sugiere buscar en https://www.fne.gob.cl/biblioteca/actuaciones-de-la-fne/investigaciones-de-la-fne-2/
""".strip()
