# -*- coding: utf-8 -*-
from . import certificado_pdf, models, sindical, tecnico_medio
from .certificado_pdf import (
    generar_certificados,
    generar_certificados_csv,
    generar_pdf,
)
from .egreso_carrera import egreso_carrera
from .models import (
    CampoTexto,
    PatronSalida,
    PosicionTexto,
    Registro,
    ValorTexto,
)
from .sindical import sindical_2026
from .tecnico_medio import tecnico_medio_2024

__all__ = [
    'certificado_pdf',
    'models',
    'sindical',
    'tecnico_medio',
    'CampoTexto',
    'PatronSalida',
    'PosicionTexto',
    'Registro',
    'ValorTexto',
    'generar_certificados',
    'generar_certificados_csv',
    'generar_pdf',
    'egreso_carrera',
    'sindical_2026',
    'tecnico_medio_2024',
]
