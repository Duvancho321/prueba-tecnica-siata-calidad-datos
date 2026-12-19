# 2.5 Auditoría del repositorio de datos de SIATA [15 pts]

### 1.9

*Ingrese al repositorio o portal de datos de SIATA y revise la forma en que se descubren, describen, descargan y documentan los datos. Entregue un informe breve (máximo dos páginas) que responda:*

*(a) ¿Qué cambiaría? Elementos existentes que deben modificarse.*

*(b) ¿Qué falta? Capacidades, metadatos, documentación o controles ausentes.*

*(c) ¿Qué sobra? Redundancias, información confusa o procesos que no agregan valor.*

*(d) ¿Cómo lo mejoraría? Plan priorizado en una matriz de impacto frente a esfuerzo, con horizonte de 30, 90 y 180 días.*

*Cada hallazgo debe incluir evidencia (captura, enlace o descripción reproducible) y el estándar o principio que respalda la recomendación.*

*Sobre la evaluación de esta pregunta: No existe una lista cerrada de respuestas correctas. Se valora la capacidad de observar el servicio desde la perspectiva de distintos usuarios (ciudadano, investigador, desarrollador), de priorizar con criterio y de proponer mejoras viables.*

**Respuesta**

El [repositorio de datos de SIATA](https://datos.siata.gov.co/) se revisó el 16 de diciembre de 2026 y sus cifras se verificaron con la API pública el 19 de diciembre. Corre sobre Dataverse y reporta 497 conjuntos, 44 151 archivos y 856 533 descargas. Se recorrió desde tres perspectivas: la de un ciudadano que busca la lluvia de su barrio, la de un investigador que necesita una serie larga y la de un desarrollador que quiere automatizar descargas.

**(a) Qué se debe cambiar**

- **Licencia:** los conjuntos usan "condiciones personalizadas" (el campo de licencia está vacío) y el documento de términos dice que está "en proceso de redacción y revisión legal" ([doi:10.83041/1CJGDM](https://doi.org/10.83041/1CJGDM), enlace en versión borrador). El PDF adjunto es un borrador (V1, abril de 2026) que exige autorización para el uso comercial. Se recomienda cambiar a una licencia estándar como CC BY 4.0. Respaldo: FAIR R1.1 y el anexo 4 de la Resolución MinTIC 1519 de 2020, que pide licencia abierta.
- **Descripción de cada conjunto:** la de la estación pluviométrica del ejemplo (826, Reserva Manzanillo) tiene una línea y su pestaña de metadatos sólo trae campos de citación ([doi:10.83041/AGMDUE](https://datos.siata.gov.co/dataset.xhtml?persistentId=doi:10.83041/AGMDUE)). Conviene ampliarla con variables, unidades, resolución, zona horaria y significado de las banderas. Respaldo: FAIR R1 e ISO 19115.
- **Paso de aceptación antes de la vista previa:** hay que aceptar condiciones para ver el contenido. Con una licencia estándar ese paso deja de ser necesario. Respaldo: Ley 1712 de 2014, artículo 3, divulgación proactiva.

**(b) Qué falta**

- **Metadatos de la estación junto al dato:** en los conjuntos que la tienen, la cobertura geográfica da la ubicación, pero no el sensor ni su modelo. Esos datos están en un conjunto aparte de la red ([doi:10.83041/JSGPWD](https://doi.org/10.83041/JSGPWD)) y los metadatos de la estación no lo enlazan. Respaldo: metadatos WIGOS, OMM n.º 1192.
- **Cobertura geográfica:** de 143 conjuntos que devuelve la búsqueda "pluvio", 15 no la tienen ([búsqueda](https://datos.siata.gov.co/dataverse/siata?q=pluvio&types=datasets)). Respaldo: FAIR F2 e ISO 19115.
- **Diccionario de banderas y método de control de calidad:** las guías «Generalidades» de cada red explican el significado de cada código, pero van como PDF dentro de un conjunto aparte, sin enlace desde cada estación, y no describen las reglas que asignan cada código. Respaldo: OMM n.º 8, que pide expresar la calidad como bandera o incertidumbre en los metadatos.
- **Estado del dato:** las guías indican que los datos se publican con unos dos meses de rezago por la evaluación de calidad, lo que sugiere que lo publicado está validado, pero ningún conjunto lo declara. No hay una etiqueta de preliminar o validado, como sí la usa el IDEAM.
- **Consolidados históricos y descarga automatizada:** no hay series completas por estación ni por red, y la API estándar de Dataverse responde sin autenticación, pero el portal no la documenta para usuarios. Se propone un repositorio público de código que arme esos consolidados, con tutoriales y descargas automatizadas. Respaldo: FAIR A1, acceso por protocolo estandarizado.
- **Datos de Ciudadanos Científicos:** hoy se entregan por solicitud. Respaldo: Ley 1712 de 2014, artículo 11, literal k.

**(c) Qué sobra**

- **Serie partida en archivos mensuales:** la estación del ejemplo tiene 13 archivos .tab. El investigador tiene que descargarlos uno a uno y unirlos. Sobra la fragmentación, no el detalle: un consolidado con particiones resolvería ambas cosas.
- **Secciones vacías o en borrador a la vista:** la pestaña de preguntas frecuentes no mostró contenido y la [guía de usuario](https://siata.gov.co/portalWeb/tutoriales/repositorio) se declara versión 1.0.0-alpha. Mientras no estén listas, confunden más de lo que ayudan.

**(d) Cómo mejorarlo**

| Acción | Impacto | Esfuerzo | Horizonte |
| :---- | :---- | :---- | :---- |
| Licencia estándar (CC BY 4.0) y quitar el paso de aceptación | Alto | Bajo (decisión jurídica) | 30 días |
| Enlazar los metadatos de la red desde cada estación y completar la cobertura geográfica faltante | Alto | Bajo | 30 días |
| Llenar o retirar la pestaña de preguntas frecuentes | Medio | Bajo | 30 días |
| Plantilla de descripción con variables, unidades, zona horaria y banderas; diccionario de banderas enlazado desde cada estación y con las reglas que asignan cada código | Alto | Medio | 90 días |
| Consolidados históricos por estación y por red, con estado preliminar o validado | Alto | Medio | 90 días |
| API documentada, descarga masiva y repositorio público de código con tutoriales | Alto | Alto | 180 días |
| Abrir los datos de Ciudadanos Científicos, protegiendo la ubicación exacta de los anfitriones | Medio | Alto | 180 días |
