\# Reglas permanentes del proyecto: Catálogo de liquidación (`catalogo-de-5-productos`)



\## 1. Contexto comercial y objetivo

\- \*\*Rubro:\*\* Artículos para el hogar y ferretería en liquidación.

\- \*\*Propuesta de valor:\*\* Precios muy por debajo del valor de mercado con urgencia real de venta.

\- \*\*Objetivo principal:\*\* Llevar al comprador mayorista, revendedor o cliente a tomar acción inmediata (apartar stock, pedir por docena/caja o contactar directamente al canal de cierre definido).



\## 2. Ubicación de archivos y estructura

\- \*\*Carpeta raíz:\*\* `catalogo-de-5-productos` (dentro de `Documentos`).

\- \*\*Archivo Excel:\*\* Fuente de datos con el nombre de cada artículo (coincidente con el nombre base de las fotos), precio por docena y precio por caja.

\- \*\*Carpeta de fotos:\*\* Contiene las imágenes de los artículos. Si un artículo tiene varias fotos, siguen el patrón `nombre-1`, `nombre-2`, etc. (por ejemplo: `taza-1`, `taza-2`).

\- \*\*Imágenes procesadas y entregables:\*\* Guardar las copias ajustadas y los entregables finales en la ruta definida dentro de `catalogo-de-5-productos` sin mezclarlos con los originales.



\## 3. Reglas de datos y títulos de producto

\- \*\*Alcance y escalabilidad:\*\* Catálogo que inicia con \*\*5 productos\*\* en liquidación y admite incorporaciones incrementales de nuevos productos en actualizaciones futuras.

\- \*\*Título visible obligatorio por producto:\*\*

&#x20; - \*\*Nombre del artículo\*\*

&#x20; - \*\*Precio por docena\*\*

&#x20; - \*\*Precio por caja\*\* (únicamente cuando corresponda según el Excel; si la celda de `Precio caja` está vacía/en `0` o la celda de `Unidades por caja` está vacía/en `0`, significa que la venta por caja no está disponible y debe omitirse por completo el bloque de precio por caja).

\- \*\*Redondeo de precios en `Catalogo-Minorista`:\*\* Todos los precios minoristas se redondean siempre a la décima más cercana (1 decimal, terminando el último decimal en `0`; por ejemplo, `3.88` → `3.90`, `2.34` → `2.30`), aplicando en Excel la fórmula `=REDONDEAR(PrecioDocena*(1+Porcentaje);1)` (`ROUND(...,1)` en OpenXML) con formato de visualización a 2 decimales (`0.00`).



\## 4. Procesamiento de imágenes

\- \*\*No tocar originales:\*\* Nunca borrar, renombrar ni sobrescribir las fotografías originales.

\- \*\*Ajustes permitidos:\*\* Corregir exposición/brillo, balance de blancos, nitidez, encuadre y limpieza básica para lograr uniformidad y calidad comercial sin alterar la apariencia real del producto.

\- \*\*Agrupación:\*\* Vincular todas las imágenes `nombre-1`, `nombre-2`, etc., con su respectivo artículo del Excel.



\## 5. Estética y diseño

\- \*\*Estilo:\*\* Corte minimalista, limpio, con buen espacio negativo y jerarquía tipográfica clara.

\- \*\*Paleta:\*\* Colores mate sobrios solo cuando aporten valor visual, contraste o jerarquía. Evitar saturaciones excesivas o adornos innecesarios.



\## 6. Regla de no-alteración en actualizaciones

\- \*\*Cambios incrementales estrictos:\*\* Al agregar uno o más productos nuevos (en Excel y en la carpeta de fotos), \*\*no modificar, rediseñar, reordenar ni alterar lo ya construido o aprobado\*\*, salvo que sea estrictamente necesario para incorporar los nuevos ítems o que se solicite de forma explícita.



\## 7. Entregable obligatorio (Catálogo Web Interactivo HTML)

\- \*\*Entregable único vigente:\*\* Catálogo web interactivo HTML autocontenido (`entregables/catalogo-liquidacion-armunsa.html`), optimizado para visualización y toma de acción inmediata desde teléfono móvil (con galería táctil, selector de docenas/cajas cuando aplique y botón directo a WhatsApp).



\## 8. Flujo de trabajo con comandos

\- \*\*Refinamiento previo (`/grill-me`):\*\* Antes de editar fotos, modificar archivos o generar entregables, inspeccionar la carpeta y hacer preguntas puntuales si hay ambigüedades, esperando confirmación.

\- \*\*Ejecución coordinada (`/teamwork`):\*\* Tras la confirmación, dividir el trabajo entre roles especializados (datos/cruce, retoque fotográfico, diseño minimalista/conversión, producción y QA) y auditar el resultado final.

