# -*- coding: utf-8 -*-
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

from app import certificado_pdf as certificado  # noqa: E402
from app.certificado_pdf import (  # noqa: E402
    generar_certificados,
    generar_certificados_csv,
    generar_pdf,
)
from app.models import CampoTexto  # noqa: E402


class _PaginaFalsa:
    def __init__(self) -> None:
        self.inserciones: list[tuple[tuple[float, float], str, dict]] = []

    def insert_text(self, posicion, texto, **kwargs) -> None:
        self.inserciones.append((posicion, texto, kwargs))


class _DocumentoFalso:
    def __init__(self, num_paginas: int = 2) -> None:
        self.paginas = [_PaginaFalsa() for _ in range(num_paginas)]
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


class TestCertificadoGenerico(unittest.TestCase):
    def test_generar_pdf_campos_estaticos_dinamicos_y_dict(self) -> None:
        doc_falso = _DocumentoFalso(num_paginas=2)
        with tempfile.TemporaryDirectory() as tmpdir:
            salida = Path(tmpdir) / 'sub' / 'carpeta' / 'salida.pdf'
            campos = [
                CampoTexto(
                    valor='{nombre} {apellido}',
                    posicion=(73, 416),
                    tamano_fuente=24,
                    fuente='notosbo',
                ),
                CampoTexto(
                    valor='TECNICO MEDIO',
                    posicion=(130, 530),
                    tamano_fuente=20,
                ),
                CampoTexto(
                    valor=lambda d: d['codigo'].upper(),
                    posicion=lambda d, txt: (100 + len(txt), 250),
                    tamano_fuente=14,
                    color=(0.1, 0.2, 0.3),
                    pagina=1,
                ),
                {
                    'valor': '{nota}',
                    'posicion': [200, 300],
                    'tamano_fuente': 16,
                    'color': [0, 0, 0],
                },
            ]
            datos = {
                'nombre': 'Ana',
                'apellido': 'Perez',
                'codigo': 'abc12',
                'nota': '95',
            }

            with mock.patch.object(
                certificado.fitz, 'open', return_value=doc_falso
            ) as mock_open:
                resultado = generar_pdf(
                    plantilla='./templates/base.pdf',
                    ruta_salida=salida,
                    campos=campos,
                    datos=datos,
                )

            mock_open.assert_called_once_with('./templates/base.pdf')
            self.assertEqual(resultado, salida)
            self.assertTrue(salida.parent.is_dir())
            self.assertTrue(doc_falso.cerrado)
            self.assertEqual(doc_falso.rutas_guardadas, [str(salida)])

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
                        (130, 530),
                        'TECNICO MEDIO',
                        {'fontsize': 20, 'color': (0, 0, 0)},
                    ),
                    (
                        (200, 300),
                        '95',
                        {'fontsize': 16, 'color': (0, 0, 0)},
                    ),
                ],
            )
            self.assertEqual(
                doc_falso.paginas[1].inserciones,
                [
                    (
                        (105, 250),
                        'ABC12',
                        {'fontsize': 14, 'color': (0.1, 0.2, 0.3)},
                    ),
                ],
            )

    def test_generar_pdf_campo_invalido_lanza_type_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(TypeError):
                generar_pdf(
                    plantilla='./templates/base.pdf',
                    ruta_salida=Path(tmpdir) / 'out.pdf',
                    campos=['invalido'],  # type: ignore[list-item]
                )

    def test_generar_certificados_transformacion_y_sanitizacion(self) -> None:
        documentos: list[_DocumentoFalso] = []

        def crear_doc(_plantilla: str) -> _DocumentoFalso:
            doc = _DocumentoFalso()
            documentos.append(doc)
            return doc

        registros = (
            item
            for item in [
                {'docente': 'Luis / Gomez', 'area': 'Sistemas\\Redes'},
                {'docente': 'Maria Diaz', 'area': 'Mecanica'},
            ]
        )

        def transformar(reg: dict) -> dict:
            reg['titulo'] = f"Prof. {reg['docente']}"
            return reg

        with tempfile.TemporaryDirectory() as tmpdir:
            with mock.patch.object(
                certificado.fitz, 'open', side_effect=crear_doc
            ):
                rutas = generar_certificados(
                    plantilla='./templates/sindical.pdf',
                    registros=registros,
                    campos=[
                        CampoTexto(
                            valor='{titulo}',
                            posicion=(190, 290),
                            tamano_fuente=20,
                        )
                    ],
                    patron_salida='{area}/{docente}.pdf',
                    directorio_salida=tmpdir,
                    transformar_registro=transformar,
                )

            esperadas = [
                Path(tmpdir) / 'Sistemas-Redes' / 'Luis - Gomez.pdf',
                Path(tmpdir) / 'Mecanica' / 'Maria Diaz.pdf',
            ]
            self.assertEqual(rutas, esperadas)
            self.assertEqual(len(documentos), 2)
            self.assertEqual(
                documentos[0].paginas[0].inserciones[0][1],
                'Prof. Luis / Gomez',
            )
            self.assertTrue(all(doc.cerrado for doc in documentos))

    def test_generar_certificados_patron_salida_callable(self) -> None:
        doc_falso = _DocumentoFalso()
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta_abs = Path(tmpdir) / 'custom.pdf'
            with mock.patch.object(
                certificado.fitz, 'open', return_value=doc_falso
            ):
                rutas = generar_certificados(
                    plantilla='./templates/base.pdf',
                    registros=[{'id': 7, 'nombre': 'Carlos'}],
                    campos=[CampoTexto(valor='{nombre}', posicion=(10, 20))],
                    patron_salida=lambda d: ruta_abs,
                )
            self.assertEqual(rutas, [ruta_abs])

    def test_generar_certificados_csv_con_encabezado_y_delimitador(
        self,
    ) -> None:
        documentos: list[_DocumentoFalso] = []

        def crear_doc(_plantilla: str) -> _DocumentoFalso:
            doc = _DocumentoFalso()
            documentos.append(doc)
            return doc

        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / 'eventos.csv'
            csv_path.write_text(
                'nombre; horas ; tema\n'
                '\n'
                ' Ana Perez ; 20 ; Python \n'
                '   ;   ;   \n'
                'Juan Lopez; 16; Datos\n',
                encoding='utf-8',
            )
            out_dir = Path(tmpdir) / 'out'

            with mock.patch.object(
                certificado.fitz, 'open', side_effect=crear_doc
            ):
                rutas = generar_certificados_csv(
                    ruta_csv=csv_path,
                    plantilla='./templates/base.pdf',
                    campos=[
                        CampoTexto(valor='{nombre}', posicion=(50, 100)),
                        CampoTexto(
                            valor='{tema} ({horas}h)',
                            posicion=(50, 140),
                        ),
                    ],
                    patron_salida='{tema}/{nombre}.pdf',
                    directorio_salida=out_dir,
                    tiene_encabezado=True,
                    delimitador=';',
                )

            self.assertEqual(
                rutas,
                [
                    out_dir / 'Python' / 'Ana Perez.pdf',
                    out_dir / 'Datos' / 'Juan Lopez.pdf',
                ],
            )
            self.assertEqual(
                documentos[0].paginas[0].inserciones[1][1],
                'Python (20h)',
            )

    def test_generar_certificados_csv_errores_validacion(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / 'invalido.csv'
            csv_path.write_text(
                'uno,dos\ntres\n',
                encoding='utf-8',
            )

            with self.assertRaises(ValueError):
                generar_certificados_csv(
                    ruta_csv=csv_path,
                    plantilla='./templates/base.pdf',
                    campos=[],
                    patron_salida='{a}.pdf',
                    tiene_encabezado=False,
                    columnas=None,
                )

            with self.assertRaisesRegex(ValueError, 'Linea 2'):
                generar_certificados_csv(
                    ruta_csv=csv_path,
                    plantilla='./templates/base.pdf',
                    campos=[],
                    patron_salida='{a}.pdf',
                    tiene_encabezado=False,
                    columnas=('a', 'b'),
                )

    def test_generar_pdf_sin_datos_campos_estaticos(self) -> None:
        doc_falso = _DocumentoFalso(num_paginas=1)
        with tempfile.TemporaryDirectory() as tmpdir:
            salida = Path(tmpdir) / 'estatico.pdf'
            campos = [
                CampoTexto(
                    valor='CONSTANCIA',
                    posicion=(100, 200),
                    tamano_fuente=18,
                ),
            ]
            with mock.patch.object(
                certificado.fitz, 'open', return_value=doc_falso
            ):
                resultado = generar_pdf(
                    plantilla='./templates/base.pdf',
                    ruta_salida=salida,
                    campos=campos,
                )

            self.assertEqual(resultado, salida)
            self.assertEqual(
                doc_falso.paginas[0].inserciones,
                [
                    (
                        (100, 200),
                        'CONSTANCIA',
                        {'fontsize': 18, 'color': (0, 0, 0)},
                    ),
                ],
            )

    def test_generar_certificados_csv_encabezado_con_columnas_override(
        self,
    ) -> None:
        documentos: list[_DocumentoFalso] = []

        def crear_doc(_plantilla: str) -> _DocumentoFalso:
            doc = _DocumentoFalso()
            documentos.append(doc)
            return doc

        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / 'override.csv'
            csv_path.write_text(
                'COL_A,COL_B\nAna Perez,Sistemas\n',
                encoding='utf-8',
            )
            out_dir = Path(tmpdir) / 'out'
            with mock.patch.object(
                certificado.fitz, 'open', side_effect=crear_doc
            ):
                rutas = generar_certificados_csv(
                    ruta_csv=csv_path,
                    plantilla='./templates/base.pdf',
                    campos=[
                        CampoTexto(valor='{nombre}', posicion=(20, 40)),
                        CampoTexto(valor='{area}', posicion=(20, 80)),
                    ],
                    patron_salida='{area}/{nombre}.pdf',
                    columnas=('nombre', 'area'),
                    directorio_salida=out_dir,
                    tiene_encabezado=True,
                )

            self.assertEqual(rutas, [out_dir / 'Sistemas' / 'Ana Perez.pdf'])
            self.assertEqual(len(documentos), 1)
            self.assertEqual(
                documentos[0].paginas[0].inserciones[0][1], 'Ana Perez'
            )


class TestRegresionBugs(unittest.TestCase):
    def _generar(self, registros, patron, directorio):
        with mock.patch.object(
            certificado.fitz, 'open', side_effect=lambda _p: _DocumentoFalso()
        ) as mock_open:
            rutas = generar_certificados(
                plantilla='./templates/base.pdf',
                registros=registros,
                campos=[CampoTexto(valor='{n}', posicion=(10, 20))],
                patron_salida=patron,
                directorio_salida=directorio,
            )
        return rutas, mock_open

    def test_segmento_vacio_no_genera_ruta_absoluta(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaisesRegex(ValueError, 'Registro 2'):
                self._generar(
                    [
                        {'esp': 'Sis', 'n': 'Ana'},
                        {'esp': '  ', 'n': 'Luis'},
                    ],
                    '{esp}/{n}.pdf',
                    tmpdir,
                )

    def test_registro_invalido_no_genera_ningun_pdf(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            with mock.patch.object(certificado.fitz, 'open') as mock_open:
                with self.assertRaises(ValueError):
                    generar_certificados(
                        plantilla='./templates/base.pdf',
                        registros=[{'n': 'Ana'}, {'n': ''}],
                        campos=[],
                        patron_salida='{n}.pdf',
                        directorio_salida=tmpdir,
                    )
            mock_open.assert_not_called()

    def test_segmento_traversal_y_oculto_rechazados(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            for valor in ('..', '.', '.oculto'):
                with self.assertRaises(ValueError):
                    self._generar(
                        [{'esp': valor, 'n': 'Ana'}], '{esp}/{n}.pdf', tmpdir
                    )
            with self.assertRaises(ValueError):
                self._generar([{'n': '   '}], '{n}.pdf', tmpdir)

    def test_patron_con_format_spec(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            rutas, _ = self._generar(
                [{'id': 7, 'n': 'Ana/Perez'}], '{id:03d}-{n}.pdf', tmpdir
            )
            self.assertEqual(rutas, [Path(tmpdir) / '007-Ana-Perez.pdf'])

    def test_rutas_duplicadas_se_renombran(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            rutas, mock_open = self._generar(
                [
                    {'c': '6A', 'n': 'Ana Perez'},
                    {'c': '6A', 'n': 'Ana Perez'},
                    {'c': '6B', 'n': 'Ana Perez'},
                    {'c': '6A', 'n': 'Ana Perez'},
                    {'c': '6A', 'n': 'Ana Perez (2)'},
                ],
                '{c}/{n}.pdf',
                tmpdir,
            )
            base = Path(tmpdir)
            self.assertEqual(
                rutas,
                [
                    base / '6A' / 'Ana Perez.pdf',
                    base / '6A' / 'Ana Perez (2).pdf',
                    base / '6B' / 'Ana Perez.pdf',
                    base / '6A' / 'Ana Perez (3).pdf',
                    base / '6A' / 'Ana Perez (2) (2).pdf',
                ],
            )
            self.assertEqual(mock_open.call_count, 5)

    def test_csv_con_bom(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / 'bom.csv'
            out_dir = Path(tmpdir) / 'out'
            csv_path.write_bytes('\ufeffn,c\nAna,6A\n'.encode('utf-8'))
            with mock.patch.object(
                certificado.fitz,
                'open',
                side_effect=lambda _p: _DocumentoFalso(),
            ):
                rutas = generar_certificados_csv(
                    ruta_csv=csv_path,
                    plantilla='./templates/base.pdf',
                    campos=[],
                    patron_salida='{c}/{n}.pdf',
                    directorio_salida=out_dir,
                    tiene_encabezado=True,
                )
                self.assertEqual(rutas, [out_dir / '6A' / 'Ana.pdf'])

                csv_path.write_bytes('\ufeff6A,Ana\n'.encode('utf-8'))
                rutas = generar_certificados_csv(
                    ruta_csv=csv_path,
                    plantilla='./templates/base.pdf',
                    campos=[],
                    patron_salida='{c}/{n}.pdf',
                    columnas=('c', 'n'),
                    directorio_salida=out_dir,
                )
                self.assertEqual(rutas, [out_dir / '6A' / 'Ana.pdf'])

    def test_plantilla_inexistente_no_crea_directorios(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            salida = Path(tmpdir) / 'nueva' / 'out.pdf'
            with mock.patch.object(
                certificado.fitz, 'open', side_effect=FileNotFoundError
            ):
                with self.assertRaises(FileNotFoundError):
                    generar_pdf('./no-existe.pdf', salida, [])
            self.assertFalse(salida.parent.exists())


if __name__ == '__main__':
    unittest.main()
