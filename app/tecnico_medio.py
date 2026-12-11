# -*- coding: utf-8 -*-
from pathlib import Path

from .certificado_pdf import generar_certificados_csv
from .models import CampoTexto

INPUT_DATA = './data.csv'
TEMPLATE_NAME = './templates/certificado-2024.pdf'
OUTPUT_PATH = './outputs'


def tecnico_medio_2024() -> list[Path]:
    """Genera certificados 2024 de Tecnico Medio desde data.csv."""
    campos = [
        CampoTexto(
            valor='{nombres}',
            posicion=(85, 295),
            tamano_fuente=22,
        ),
        CampoTexto(
            valor='{especialidad}',
            posicion=(110, 493),
            tamano_fuente=22,
        ),
        CampoTexto(
            valor='TECNICO MEDIO',
            posicion=(130, 530),
            tamano_fuente=22,
        ),
        CampoTexto(
            valor='16',
            posicion=(420, 570),
            tamano_fuente=22,
        ),
    ]
    return generar_certificados_csv(
        ruta_csv=INPUT_DATA,
        plantilla=TEMPLATE_NAME,
        campos=campos,
        patron_salida='{nombres}.pdf',
        columnas=('nombres', 'horas', 'especialidad'),
        directorio_salida=OUTPUT_PATH,
    )
