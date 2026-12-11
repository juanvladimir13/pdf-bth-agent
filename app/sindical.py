# -*- coding: utf-8 -*-
from pathlib import Path

from .certificado_pdf import generar_certificados_csv
from .models import CampoTexto

INPUT_DATA = './data.csv'
TEMPLATE_NAME = './templates/federacion-sindicato.pdf'
OUTPUT_PATH = './outputs'


def sindical_2026() -> list[Path]:
    """Genera reconocimientos sindicales 2026 desde data.csv."""
    campos = [
        CampoTexto(
            valor='{docente}',
            posicion=(190, 290),
            tamano_fuente=20,
        ),
    ]
    return generar_certificados_csv(
        ruta_csv=INPUT_DATA,
        plantilla=TEMPLATE_NAME,
        campos=campos,
        patron_salida='{docente}.pdf',
        columnas=('docente',),
        directorio_salida=OUTPUT_PATH,
    )
