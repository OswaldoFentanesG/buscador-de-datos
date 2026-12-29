# Buscador de Datos

Buscador en español de datos verificables por país. Cada cifra muestra su fuente original, su fecha y un enlace para comprobarla.

## Cómo funciona

- `temas.txt`: los temas incluidos, con el formato `gráfica|título|sinónimos`. Las líneas con `#` son categorías.
- `traer.py`: descarga los datos de Our World in Data. Si un tema falla, conserva la última copia buena.
- `construir.py`: une los datos con `plantilla.html` y crea `sitio/index.html`.
- `mapa.json`: contornos de Natural Earth (dominio público, vía `world-atlas`), ya proyectados, y las regiones del mundo.
- `vista.png`: imagen que aparece al compartir el enlace.
- `control.json`: unidad y columna esperadas de cada tema. Si la fuente las cambia, el tema queda fuera hasta revisarlo.
- `.github/workflows/actualizar.yml`: repite todo cada día y publica en GitHub Pages.

Además, la página consulta en vivo Our World in Data, DBnomics y OpenAlex.

## Enlaces

La dirección guarda la vista: `#t=life-expectancy&p=MX,JP&v=mapa&a=2020`. Con `&embed=1` muestra solo el resultado, para insertarlo en otra página. Si cambia el dominio, actualiza `SITIO` y las etiquetas `og:` en `plantilla.html`.

## Agregar un tema

1. Añade la línea en `temas.txt`.
2. Ejecuta `python traer.py` y `python construir.py --nuevos`.
3. Revisa que la unidad y las cifras sean correctas antes de subir los cambios.

GitHub apaga las tareas programadas de un repositorio público tras 60 días sin actividad. Si pasa, se reactivan en la pestaña Actions.

## Licencias

Los datos procesados por Our World in Data son CC BY 4.0. Cada fuente original conserva su propia licencia.
