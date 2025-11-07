# Buscador de Jurisprudencia - FNE Market Wizards

Este proyecto provee dos asistentes complementarios para trabajar con informes de la Fiscalía Nacional Económica (FNE) de Chile:

1. **Extractor pesado (`extract`)**: recorre informes PDF/TXT procesados por OCR y solicita a un modelo de lenguaje robusto que construya un JSON con todas las definiciones de mercado relevante.
2. **Asistente liviano (`answer`)**: utiliza los JSON generados para responder consultas regulatorias de forma coherente y amigable, enumerando todos los casos pertinentes.

## Requisitos

- Python 3.10 o superior.
- Dependencias listadas en `requirements.txt` (instalación sugerida: `pip install -r requirements.txt`).
- Una clave válida para la API de OpenAI (variable de entorno `OPENAI_API_KEY`).

## Instalación

```bash
pip install -r requirements.txt
```

## Uso

### 1. Extracción de mercados relevantes

Procesa un archivo o carpeta con informes y genera un JSON por documento:

```bash
PYTHONPATH=src python -m fne_wizards extract ./informes --output-dir ./outputs --model gpt-4.1
```

Argumentos principales:

- `input_path`: archivo PDF/TXT individual o carpeta con informes.
- `--output-dir`: directorio donde se guardarán los JSON (por defecto `./outputs`).
- `--model`: modelo a utilizar (por defecto `gpt-4.1`).
- `--overwrite`: sobrescribe JSON existentes si se vuelve a ejecutar.

### 2. Respuesta a consultas

Carga los JSON generados y usa un modelo liviano para contestar preguntas:

```bash
PYTHONPATH=src python -m fne_wizards answer "¿Cuáles son los ámbitos geográficos analizados en banca minorista?" --data-dir ./outputs --model gpt-4o-mini
```

El asistente siempre listará todos los casos relevantes. Si no encuentra información, recomendará revisar la biblioteca oficial de la FNE.

## Desarrollo

- El código fuente vive en `src/fne_wizards/`.
- Los prompts principales se encuentran en `prompts.py` e `instructions.py`.
- El orquestador CLI está en `cli.py`.

## Licencia

Distribuido bajo los términos provistos por la FNE o el propietario del repositorio.
