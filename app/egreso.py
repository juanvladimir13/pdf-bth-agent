# -*- coding: utf-8 -*-

INPUT_DATA = './data/certificado-2026.csv'
TEMPLATE_NAME = './templates/certificado-2026.pdf'
OUTPUT_PATH = './outputs'

from .models import CampoTexto
from .certificado_pdf import generar_certificados_csv
from pathlib import Path

def certicado_carrera() -> list[Path]:
    """Genera certificados 2025/2026 usando la configuracion por defecto."""
    campos = [
        CampoTexto(
            valor='{nombres} {apellidos}',
            posicion=(73, 416),
            tamano_fuente=24,
            fuente='notosbo',
        ),
        CampoTexto(
            valor='{carnet}',
            posicion=(475, 244),
            tamano_fuente=12,
        ),
        # sistemas 160 mecanica 180 gastronomia 230
        CampoTexto(
            valor='{especialidad}',
            posicion=(175, 483),
            tamano_fuente=22,
            fuente='spacemit',
        ),
    ]
    return generar_certificados_csv(
        ruta_csv=INPUT_DATA,
        plantilla=TEMPLATE_NAME,
        campos=campos,
        patron_salida='{especialidad}/{curso}/{nombres} {apellidos}.pdf',
        columnas=(
            'curso',
            '_ignorar',
            'nombres',
            'apellidos',
            'carnet',
            'especialidad',
        ),
        directorio_salida=OUTPUT_PATH,
    )
