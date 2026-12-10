# -*- coding: utf-8 -*-
import csv
import fitz

from .models import CampoTexto, PatronSalida, Registro
from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import Any
from pathlib import Path


def __normalizar_campo(campo: CampoTexto | Mapping[str, Any]) -> CampoTexto:
    if isinstance(campo, CampoTexto):
        return campo
    if isinstance(campo, Mapping):
        datos = dict(campo)
        if isinstance(datos.get('posicion'), list):
            datos['posicion'] = tuple(datos['posicion'])
        if isinstance(datos.get('color'), list):
            datos['color'] = tuple(datos['color'])
        return CampoTexto(**datos)
    raise TypeError(
        'Cada campo debe ser una instancia de CampoTexto o un diccionario.'
    )


def __sanitizar_segmento(valor: Any) -> str:
    texto = str(valor).strip()
    for separador in ('/', '\\'):
        texto = texto.replace(separador, '-')
    return texto


def __resolver_ruta_salida(
    directorio_salida: str | Path,
    patron_salida: PatronSalida,
    datos: Registro,
    numero_registro: int = 1,
) -> Path:
    if callable(patron_salida):
        # Rutas absolutas solo si el callable las devuelve explicitamente.
        ruta = Path(patron_salida(datos))
        if ruta.is_absolute():
            return ruta
        return Path(directorio_salida) / ruta

    segmentos: list[str] = []
    for plantilla_segmento in patron_salida.replace('\\', '/').split('/'):
        if not plantilla_segmento:
            continue
        segmento = __sanitizar_segmento(
            plantilla_segmento.format_map(datos)
        )
        if not segmento or segmento.startswith('.'):
            raise ValueError(
                f'Registro {numero_registro}: segmento de ruta invalido '
                f'{segmento!r} generado por {plantilla_segmento!r}.'
            )
        segmentos.append(segmento)

    if not segmentos:
        raise ValueError('patron_salida no genero ninguna ruta.')
    return Path(directorio_salida).joinpath(*segmentos)


def __ruta_sin_duplicar(ruta: Path, usadas: set[Path]) -> Path:
    candidata = ruta
    contador = 2
    while candidata in usadas:
        candidata = ruta.with_name(f'{ruta.stem} ({contador}){ruta.suffix}')
        contador += 1
    usadas.add(candidata)
    return candidata


def __leer_csv(
    ruta_csv: str | Path,
    columnas: Sequence[str] | None = None,
    tiene_encabezado: bool = False,
    delimitador: str = ',',
    codificacion: str = 'utf-8-sig',
) -> list[dict[str, str]]:
    if not tiene_encabezado and not columnas:
        raise ValueError(
            "Debe indicar 'columnas' cuando 'tiene_encabezado' es False."
        )

    registros: list[dict[str, str]] = []
    nombres_columnas: list[str] | None = (
        list(columnas) if columnas is not None else None
    )

    with open(
        ruta_csv,
        mode='r',
        encoding=codificacion,
        newline='',
    ) as archivo:
        lector_csv = csv.reader(archivo, delimiter=delimitador)
        encabezado_leido = not tiene_encabezado

        for numero_linea, fila in enumerate(lector_csv, start=1):
            if not fila or all(not celda.strip() for celda in fila):
                continue

            if not encabezado_leido:
                if nombres_columnas is None:
                    nombres_columnas = [celda.strip() for celda in fila]
                encabezado_leido = True
                continue

            assert nombres_columnas is not None
            if len(fila) != len(nombres_columnas):
                raise ValueError(
                    f'Linea {numero_linea}: se esperaban '
                    f'{len(nombres_columnas)} columnas y se encontraron '
                    f'{len(fila)}.'
                )

            registros.append({
                clave: valor.strip()
                for clave, valor in zip(nombres_columnas, fila)
            })

    return registros


def generar_pdf(
    plantilla: str | Path,
    ruta_salida: str | Path,
    campos: Sequence[CampoTexto | Mapping[str, Any]],
    datos: Registro | None = None,
    numero_pagina: int = 0,
) -> Path:
    """Genera un PDF estampando los campos definidos sobre una plantilla."""
    datos_registro: Registro = {} if datos is None else datos
    campos_normalizados = [__normalizar_campo(campo) for campo in campos]
    ruta_destino = Path(ruta_salida)

    with fitz.open(str(plantilla)) as pdf:
        for campo in campos_normalizados:
            texto = (
                str(campo.valor(datos_registro))
                if callable(campo.valor)
                else campo.valor.format_map(datos_registro)
            )
            posicion = (
                campo.posicion(datos_registro, texto)
                if callable(campo.posicion)
                else campo.posicion
            )
            indice_pagina = (
                numero_pagina if campo.pagina is None else campo.pagina
            )
            pagina = pdf[indice_pagina]
            opciones: dict[str, Any] = {
                'fontsize': campo.tamano_fuente,
                'color': campo.color,
            }
            if campo.fuente is not None:
                opciones['fontname'] = campo.fuente
            pagina.insert_text(posicion, texto, **opciones)

        ruta_destino.parent.mkdir(parents=True, exist_ok=True)
        pdf.save(str(ruta_destino))

    return ruta_destino


def generar_certificados(
    plantilla: str | Path,
    registros: Iterable[Registro],
    campos: Sequence[CampoTexto | Mapping[str, Any]],
    patron_salida: PatronSalida,
    directorio_salida: str | Path = './',
    numero_pagina: int = 0,
    transformar_registro: (
        Callable[[dict[str, Any]], dict[str, Any]] | None
    ) = None,
) -> list[Path]:
    """Genera multiples PDFs a partir de cualquier iterable de registros."""
    campos_normalizados = [__normalizar_campo(campo) for campo in campos]

    # Se resuelven todas las rutas antes de generar para no dejar lotes a
    # medias ante un registro invalido y para renombrar duplicados.
    preparados: list[tuple[dict[str, Any], Path]] = []
    usadas: set[Path] = set()
    for numero_registro, registro in enumerate(registros, start=1):
        datos = dict(registro)
        if transformar_registro is not None:
            datos = transformar_registro(datos)
        ruta_destino = __resolver_ruta_salida(
            directorio_salida=directorio_salida,
            patron_salida=patron_salida,
            datos=datos,
            numero_registro=numero_registro,
        )
        preparados.append((datos, __ruta_sin_duplicar(ruta_destino, usadas)))

    return [
        generar_pdf(
            plantilla=plantilla,
            ruta_salida=ruta_destino,
            campos=campos_normalizados,
            datos=datos,
            numero_pagina=numero_pagina,
        )
        for datos, ruta_destino in preparados
    ]


def generar_certificados_csv(
    ruta_csv: str | Path,
    plantilla: str | Path,
    campos: Sequence[CampoTexto | Mapping[str, Any]],
    patron_salida: PatronSalida,
    columnas: Sequence[str] | None = None,
    directorio_salida: str | Path = './',
    tiene_encabezado: bool = False,
    delimitador: str = ',',
    codificacion: str = 'utf-8-sig',
    numero_pagina: int = 0,
    transformar_registro: (
        Callable[[dict[str, Any]], dict[str, Any]] | None
    ) = None,
) -> list[Path]:
    """Lee registros desde un CSV y genera los PDFs correspondientes."""
    registros = __leer_csv(
        ruta_csv=ruta_csv,
        columnas=columnas,
        tiene_encabezado=tiene_encabezado,
        delimitador=delimitador,
        codificacion=codificacion,
    )
    return generar_certificados(
        plantilla=plantilla,
        registros=registros,
        campos=campos,
        patron_salida=patron_salida,
        directorio_salida=directorio_salida,
        numero_pagina=numero_pagina,
        transformar_registro=transformar_registro,
    )
