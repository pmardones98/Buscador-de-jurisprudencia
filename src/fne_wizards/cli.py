"""Command line interface for the FNE extraction and answering workflows."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer

from .heavy import extract_markets
from .light import KnowledgeBase, answer_query

app = typer.Typer(add_completion=False, help="Herramientas para extraer y consultar definiciones de mercados relevantes de la FNE.")


@app.command("extract")
def extract_reports(
    input_path: Path = typer.Argument(..., exists=True, readable=True, help="Ruta al archivo PDF/TXT o carpeta con informes."),
    output_dir: Path = typer.Option(Path("outputs"), help="Directorio donde guardar los JSON generados."),
    model: str = typer.Option("gpt-4.1", help="Modelo para el extractor pesado."),
    api_key: Optional[str] = typer.Option(None, envvar="OPENAI_API_KEY", help="Clave API para el modelo."),
    temperature: float = typer.Option(0.0, min=0.0, max=1.0, help="Temperatura del modelo."),
    max_output_tokens: int = typer.Option(2000, help="Límite de tokens de salida."),
    max_chunk_chars: int = typer.Option(12000, help="Tamaño máximo de cada fragmento de texto."),
    overwrite: bool = typer.Option(False, help="Sobrescribir archivos JSON existentes."),
) -> None:
    """Procesa uno o varios informes y genera un JSON por archivo."""
    output_dir.mkdir(parents=True, exist_ok=True)

    def process_file(file_path: Path) -> None:
        typer.echo(f"Procesando {file_path.name}...")
        result = extract_markets(
            file_path,
            model=model,
            api_key=api_key,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
            max_chunk_chars=max_chunk_chars,
        )
        output_path = output_dir / (file_path.stem + ".json")
        if output_path.exists() and not overwrite:
            raise typer.BadParameter(f"El archivo {output_path} ya existe. Usa --overwrite para reemplazarlo.")
        output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        typer.echo(f"JSON guardado en {output_path}")

    if input_path.is_dir():
        files = sorted(p for p in input_path.iterdir() if p.suffix.lower() in {".pdf", ".txt", ".md"})
        if not files:
            raise typer.BadParameter("La carpeta no contiene archivos PDF/TXT compatibles.")
        for file_path in files:
            process_file(file_path)
    else:
        process_file(input_path)


@app.command("answer")
def answer(
    query: str = typer.Argument(..., help="Pregunta del usuario sobre mercados relevantes."),
    data_dir: Path = typer.Option(Path("outputs"), exists=True, readable=True, help="Directorio con los JSON generados."),
    model: str = typer.Option("gpt-4o-mini", help="Modelo ligero para responder consultas."),
    api_key: Optional[str] = typer.Option(None, envvar="OPENAI_API_KEY", help="Clave API para el modelo."),
    temperature: float = typer.Option(0.2, min=0.0, max=1.0, help="Temperatura del modelo."),
    max_output_tokens: int = typer.Option(1000, help="Límite de tokens de salida."),
) -> None:
    """Genera una respuesta basada en los JSON disponibles."""
    json_files = sorted(data_dir.glob("*.json"))
    if not json_files:
        raise typer.BadParameter("No se encontraron archivos JSON en el directorio especificado.")
    kb = KnowledgeBase.from_paths(json_files)
    answer_text = answer_query(
        query=query,
        knowledge_base=kb,
        model=model,
        api_key=api_key,
        temperature=temperature,
        max_output_tokens=max_output_tokens,
    )
    typer.echo(answer_text)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
