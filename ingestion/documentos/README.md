# Ingestão: documentos (PDF e DOCX)

Extrai texto de documentos e campos principais (nº do processo, valores, datas).

| Situação do arquivo | Ferramenta |
|---|---|
| PDF com texto | `pdfplumber` |
| PDF escaneado | `pytesseract` (Tesseract OCR, roda localmente) |
| DOCX | `python-docx` |

> Todo o processamento roda na infraestrutura do escritório. Nenhum documento é enviado a serviços externos.
