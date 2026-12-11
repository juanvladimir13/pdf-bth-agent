# -*- coding: utf-8 -*-
import importlib
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest import mock

try:
    import fitz  # noqa: F401
except ModuleNotFoundError:
    _fitz_stub = types.ModuleType('fitz')
    _fitz_stub.open = mock.MagicMock()
    sys.modules['fitz'] = _fitz_stub

import app  # noqa: E402
from app import certificado_pdf, sindical, tecnico_medio  # noqa: E402

egreso_carrera_mod = importlib.import_module('app.egreso_carrera')


class _PaginaFalsa:
    def __init__(self) -> None:
        self.inserciones: list[tuple[tuple[float, float], str, dict]] = []

    def insert_text(self, posicion, texto, **kwargs) -> None:
        self.inserciones.append((posicion, texto, kwargs))


class _DocumentoFalso:
    def __init__(self) -> None:
        self.paginas = [_PaginaFalsa()]
        self.rutas_guardadas: list[str] = []
        self.cerrado = False

    def __enter__(self) -> '_DocumentoFalso':
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.cerrado = True

    def __getitem__(self, indice: int) -> _PaginaFalsa:
        return self.paginas[indice]

    def save(self, ruta: str) -> None:
        self.rutas_guardadas.append(ruta)


class TestFlujos(unittest.TestCase):
    def test_egreso_carrera(self) -> None:
        doc_falso = _DocumentoFalso()
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / 'certificado-2026.csv'
            csv_path.write_text(
                '6A,IGNORAR, Ana , Perez ,1234567,Sistemas\n',
                encoding='utf-8',
            )
            out_dir = Path(tmpdir) / 'outputs'
            tpl_path = './templates/certificado-2026.pdf'

            with (
                mock.patch.object(
                    egreso_carrera_mod, 'INPUT_DATA', str(csv_path)
                ),
                mock.patch.object(
                    egreso_carrera_mod, 'OUTPUT_PATH', str(out_dir)
                ),
                mock.patch.object(
                    certificado_pdf.fitz, 'open', return_value=doc_falso
                ) as mock_open,
            ):
                rutas = egreso_carrera_mod.egreso_carrera()

            esperada = out_dir / 'Sistemas' / '6A' / 'Ana Perez.pdf'
            mock_open.assert_called_once_with(tpl_path)
            self.assertEqual(rutas, [esperada])
            self.assertTrue(esperada.parent.is_dir())
            self.assertTrue(doc_falso.cerrado)
            self.assertEqual(
                doc_falso.paginas[0].inserciones,
                [
                    (
                        (73, 416),
                        'Ana Perez',
                        {
                            'fontsize': 24,
                            'color': (0, 0, 0),
                            'fontname': 'notosbo',
                        },
                    ),
                    (
                        (475, 244),
                        '1234567',
                        {'fontsize': 12, 'color': (0, 0, 0)},
                    ),
                    (
                        (175, 483),
                        'Sistemas',
                        {
                            'fontsize': 22,
                            'color': (0, 0, 0),
                            'fontname': 'spacemit',
                        },
                    ),
                ],
            )

    def test_sindical_2026(self) -> None:
        doc_falso = _DocumentoFalso()
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / 'data.csv'
            csv_path.write_text('Ana Perez\n', encoding='utf-8')
            out_dir = Path(tmpdir) / 'outputs'
            tpl_path = './templates/federacion-sindicato.pdf'

            with (
                mock.patch.object(sindical, 'INPUT_DATA', str(csv_path)),
                mock.patch.object(sindical, 'OUTPUT_PATH', str(out_dir)),
                mock.patch.object(
                    certificado_pdf.fitz, 'open', return_value=doc_falso
                ) as mock_open,
            ):
                rutas = sindical.sindical_2026()

            mock_open.assert_called_once_with(tpl_path)
            self.assertEqual(rutas, [out_dir / 'Ana Perez.pdf'])
            self.assertTrue(doc_falso.cerrado)
            self.assertEqual(
                doc_falso.paginas[0].inserciones,
                [
                    (
                        (190, 290),
                        'Ana Perez',
                        {'fontsize': 20, 'color': (0, 0, 0)},
                    ),
                ],
            )

    def test_tecnico_medio_2024(self) -> None:
        doc_falso = _DocumentoFalso()
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / 'data.csv'
            csv_path.write_text(
                'Ana Perez,16,Sistemas\n',
                encoding='utf-8',
            )
            out_dir = Path(tmpdir) / 'outputs'
            tpl_path = './templates/certificado-2024.pdf'

            with (
                mock.patch.object(tecnico_medio, 'INPUT_DATA', str(csv_path)),
                mock.patch.object(tecnico_medio, 'OUTPUT_PATH', str(out_dir)),
                mock.patch.object(
                    certificado_pdf.fitz, 'open', return_value=doc_falso
                ) as mock_open,
            ):
                rutas = tecnico_medio.tecnico_medio_2024()

            mock_open.assert_called_once_with(tpl_path)
            self.assertEqual(rutas, [out_dir / 'Ana Perez.pdf'])
            self.assertTrue(doc_falso.cerrado)
            self.assertEqual(
                doc_falso.paginas[0].inserciones,
                [
                    (
                        (85, 295),
                        'Ana Perez',
                        {'fontsize': 22, 'color': (0, 0, 0)},
                    ),
                    (
                        (110, 493),
                        'Sistemas',
                        {'fontsize': 22, 'color': (0, 0, 0)},
                    ),
                    (
                        (130, 530),
                        'TECNICO MEDIO',
                        {'fontsize': 22, 'color': (0, 0, 0)},
                    ),
                    (
                        (420, 570),
                        '16',
                        {'fontsize': 22, 'color': (0, 0, 0)},
                    ),
                ],
            )

    def test_exportaciones_paquete_app(self) -> None:
        esperados = {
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
        }
        self.assertEqual(set(app.__all__), esperados)
        for nombre in esperados:
            self.assertTrue(hasattr(app, nombre), f'Falta {nombre} en app')
        self.assertTrue(callable(app.egreso_carrera))
        self.assertTrue(callable(app.sindical_2026))
        self.assertTrue(callable(app.tecnico_medio_2024))
        self.assertFalse(hasattr(app, 'generator'))


if __name__ == '__main__':
    unittest.main()
