# -*- coding: utf-8 -*-
import fitz


class GeneratorPDF:
    def __init__(self, path_template_pdf, output_path):
        self.path_template_pdf = path_template_pdf
        self.output_path = output_path

    def generar_certificado(self, nombres, horas, especialidad):
        pdf = fitz.open(self.path_template_pdf)
        pagina = pdf[0]
        pagina.insert_text((85, 295), nombres, fontsize=22, color=(0, 0, 0))
        pos_x = 91 if len(horas) == 4 else 93
        pagina.insert_text((pos_x, 355), horas, fontsize=22, color=(0, 0, 0))
        pagina.insert_text((110, 493), especialidad, fontsize=22,
                           color=(0, 0, 0))
        pagina.insert_text((130, 530), "TECNICO MEDIO", fontsize=22,
                           color=(0, 0, 0))
        pagina.insert_text((420, 570), "16", fontsize=22, color=(0, 0, 0))
        pdf.save(f"{self.output_path}/{nombres}.pdf")
