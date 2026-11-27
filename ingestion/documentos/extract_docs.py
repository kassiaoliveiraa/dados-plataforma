"""Extração de texto e campos de documentos PDF e DOCX."""

from __future__ import annotations

import re
from pathlib import Path

PADRAO_PROCESSO = re.compile(r"\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}")
PADRAO_VALOR = re.compile(r"R\$\s?[\d\.]+,\d{2}")


def extrair_texto(caminho: Path) -> str:
    """Extrai o texto de um PDF (com OCR se necessário) ou DOCX."""
    if caminho.suffix.lower() == ".docx":
        import docx

        return "\n".join(p.text for p in docx.Document(caminho).paragraphs)
    import pdfplumber

    with pdfplumber.open(caminho) as pdf:
        texto = "\n".join(page.extract_text() or "" for page in pdf.pages)
    if texto.strip():
        return texto
    import pytesseract

    with pdfplumber.open(caminho) as pdf:
        return "\n".join(
            pytesseract.image_to_string(page.to_image(resolution=300).original, lang="por")
            for page in pdf.pages
        )


def extrair_campos(texto: str) -> dict:
    """Extrai número de processo (padrão CNJ) e valores em reais do texto."""
    return {
        "numeros_processo": PADRAO_PROCESSO.findall(texto),
        "valores": PADRAO_VALOR.findall(texto),
    }
