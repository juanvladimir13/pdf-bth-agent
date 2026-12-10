# -*- coding: utf-8 -*-
from . import certificado_pdf, egreso, generator, models
from .certificado_pdf import (
    generar_certificados,
    generar_certificados_csv,
    generar_pdf,
)
from .egreso import certicado_carrera
from .generator import (
    certicado_carrera_2025,
    certicado_sindical_2025,
    certicado_sindical_2026,
    certificado_2024,
)
from .models import (
    CampoTexto,
    PatronSalida,
    PosicionTexto,
    Registro,
    ValorTexto,
)

__all__ = [
    'certificado_pdf',
    'egreso',
    'generator',
    'models',
    'CampoTexto',
    'PatronSalida',
    'PosicionTexto',
    'Registro',
    'ValorTexto',
    'generar_certificados',
    'generar_certificados_csv',
    'generar_pdf',
    'certicado_carrera',
    'certificado_2024',
    'certicado_sindical_2025',
    'certicado_sindical_2026',
    'certicado_carrera_2025',
]

