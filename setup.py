# -*- coding: utf-8 -*-
import csv

from src.generate_pdf import GeneratorPDF

TEMPLATE_NAME = './template/certificado.pdf'
INPUT_DATA = './docs/data.csv'
OUTPUT_PATH = './results'

with open(INPUT_DATA, mode='r') as archivo:
    lector_csv = csv.reader(archivo)
    gpdf = GeneratorPDF(TEMPLATE_NAME, OUTPUT_PATH)
    for [nombres, horas, especialidad] in lector_csv:
        gpdf.generar_certificado(nombres, horas, especialidad)
