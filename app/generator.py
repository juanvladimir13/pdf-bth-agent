# -*- coding: utf-8 -*-
import csv

import fitz

OUTPUT_PATH = './outputs'


def __crear_certificado_2024(template_path: str, nombres: str, horas: int,
                             especialidad: str):
    pdf = fitz.open(template_path)
    pagina = pdf[0]
    pagina.insert_text((85, 295),
                       nombres,
                       fontsize=22,
                       color=(0, 0, 0))
    pagina.insert_text((110, 493),
                       especialidad,
                       fontsize=22,
                       color=(0, 0, 0))
    pagina.insert_text((130, 530),
                       "TECNICO MEDIO",
                       fontsize=22,
                       color=(0, 0, 0))
    pagina.insert_text((420, 570),
                       "16",
                       fontsize=22,
                       color=(0, 0, 0))

    pdf.save(f"{OUTPUT_PATH}/{nombres}.pdf")


def certificado_2024():
    INPUT_DATA = './data.csv'
    TEMPLATE_NAME = './templates/certificado-2024.pdf'

    with open(INPUT_DATA, mode='r', encoding='utf-8') as archivo:
        lector_csv = csv.reader(archivo)
        for [nombres, horas, especialidad] in lector_csv:
            __crear_certificado_2024(TEMPLATE_NAME, nombres, horas,
                                     especialidad)


def __crear_reconocimiento_sindical_2025(template_path: str, docente: str):
    pdf = fitz.open(template_path)
    pagina = pdf[0]
    pagina.insert_text((85, 310),
                       docente,
                       fontsize=26,
                       color=(0, 0, 0))

    pdf.save(f"{OUTPUT_PATH}/{docente}.pdf")


def certicado_sindical_2025():
    INPUT_DATA = './data.csv'
    TEMPLATE_NAME = './templates/federacion-sindicato.pdf'

    with open(INPUT_DATA, mode='r', encoding='utf-8') as archivo:
        lector_csv = csv.reader(archivo)
        for [grado, docente] in lector_csv:
            nombres = grado + ' ' + docente
            __crear_reconocimiento_sindical_2025(TEMPLATE_NAME, nombres)
            
def __crear_reconocimiento_sindical_2026(template_path: str, docente: str):
    pdf = fitz.open(template_path)
    pagina = pdf[0]
    pagina.insert_text((190, 290),
                       docente,
                       fontsize=20,
                       color=(0, 0, 0))

    pdf.save(f"{OUTPUT_PATH}/{docente}.pdf")


def certicado_sindical_2026():
    INPUT_DATA = './data.csv'
    TEMPLATE_NAME = './templates/federacion-sindicato.pdf'

    with open(INPUT_DATA, mode='r', encoding='utf-8') as archivo:
        lector_csv = csv.reader(archivo)
        for [docente] in lector_csv:
            nombres = docente
            __crear_reconocimiento_sindical_2026(TEMPLATE_NAME, nombres)

def __crear_certificado_carrera_2025(template_path: str, carrera: str,
                                     cursoId: int,
                                     carnet: str,
                                     estudiante: str,
                                     especialidad: str):
    pdf = fitz.open(template_path)
    pagina = pdf[0]
    pagina.insert_text((73, 416),
                       estudiante,
                       fontsize=24,
                       fontname='notosbo',
                       color=(0, 0, 0))
    pagina.insert_text((475, 244),
                       carnet,
                       fontsize=12,
                       color=(0, 0, 0))
    # sistemas 160 mecanica 180 gastronomia 230
    pagina.insert_text((175, 483),
                       especialidad,
                       fontsize=22,
                       fontname='spacemit',
                       color=(0, 0, 0))

    pdf.save(f"{OUTPUT_PATH}/{carrera}/{cursoId}-{estudiante}.pdf")


def certicado_carrera_2025(file_name: str):
    INPUT_DATA = f'./data/{file_name}.csv'
    TEMPLATE_NAME = './templates/certificado-2025.pdf'

    with open(INPUT_DATA, mode='r', encoding='utf-8') as archivo:
        lector_csv = csv.reader(archivo)
        for [cursoId, _, nombres, apellidos, carnet,
             especialidad] in lector_csv:
            nombres = nombres.strip() + ' ' + apellidos.strip()
            __crear_certificado_carrera_2025(TEMPLATE_NAME, file_name, cursoId,
                                             carnet, nombres,
                                             especialidad)
