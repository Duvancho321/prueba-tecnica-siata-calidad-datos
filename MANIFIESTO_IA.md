# Manifiesto de uso de inteligencia artificial

## Qué se hizo con la IA

Se usaron modelos Claude, de Anthropic, de dos formas: sesiones de colaboración en chat, para planear la solución y redactar y revisar textos, y Claude Code, un agente de programación, para escribir, ejecutar y probar el código del repositorio. Se usó Claude Sonnet en todas las sesiones (Sonnet 5.5 en la etapa final del 19 de diciembre de 2026). La ampliación final de la Tarea B se hizo con Claude Opus 5.5. Los commits del historial llevan a Claude como autor porque el código lo escribió el agente. Se usó además un asistente de IA con guías de estilo propias del autor, para el estilo del código y de la redacción.

Con la IA se hicieron:

- El código de las Tareas A a F: carga y perfilamiento, reglas de control de calidad, métodos estadísticos, pronóstico, relaciones entre variables y tablero en Dash, con las pruebas automáticas y el pipeline de un comando.
- Las figuras, las tablas derivadas, el resumen ejecutivo del README y la propuesta de nube.
- La redacción y edición de los textos (Parte 1, resumen ejecutivo y README), a partir del conocimiento, la experiencia y las decisiones del autor, quien revisó y corrigió cada respuesta pregunta por pregunta. El contenido técnico, los ejemplos de experiencia y el criterio de qué afirmar son del autor.
- La consulta de fuentes públicas: el portal y las guías de datos de SIATA, documentos de la OMM, normas, el IDEAM y la Mesonet de Oklahoma.

## Cómo se apoyó el trabajo en ella

El trabajo avanzó por iteraciones cortas. El autor revisó las figuras una por una en una página con cajas de comentario, los textos en documentos con sugerencias y el código en el chat, y la IA aplicó los cambios y volvió a presentar. Entre las correcciones y decisiones del autor:

- Se renombró el modelo de cuantiles de «bosque» a «boosting», porque es boosting de gradiente y no un bosque aleatorio, y se cambió «ciclo diario» por «ciclo diurno» en todo el repositorio.
- Se corrigió la lectura de la lluvia de la estación 367: es una estación meteorológica y no un pluviómetro, por lo que la diferencia con la 35 no se atribuye a calibración. El hallazgo del resumen ejecutivo se reescribió.
- Se pidió confirmar las estaciones con fuentes públicas. Eso llevó a las guías publicadas de los códigos de calidad y a corregir la interpretación del código 2, que se había leído como dato dudoso.
- El autor propuso ampliar la Tarea B con SARIMA, bosque aleatorio y elastic net, y la estrategia de pronosticar las anomalías respecto al ciclo diurno medio y luego sumarle el ciclo. Esa estrategia resultó la mejor en temperatura y radiación, y es la que se recomienda en esas dos series.
- El autor cuestionó la cantidad de minutos sospechosos del nivel. Se encontró que el residuo de STL con MAD marcaba oscilaciones normales de una serie de pocos centímetros; se exigió que coincidiera con Isolation Forest y se agregó una regla física de nivel alto sin lluvia en 24 h, que recupera el episodio del 14 al 17 de marzo.
- Se retiraron de los textos las afirmaciones sobre el funcionamiento interno de SIATA, para que el repositorio use solo información pública.
- Las decisiones sobre las banderas en los promedios horarios del nivel, el ajuste conformal del intervalo, el eje del nivel en el tablero y los cortes de correlación se aplicaron siguiendo la recomendación de la IA, mientras el autor no estaba disponible, y el autor las revisó después. Quedan declaradas en el README y se revierten con cambios pequeños.

## Por qué se delegó (y qué no)

Se delegó el trabajo repetitivo y de volumen: escribir y probar código, generar figuras, dar formato y buscar y leer fuentes. No se delegó el criterio de dominio: qué es físicamente plausible, cómo opera cada sensor, qué se declara como supuesto y qué se afirma en cada texto. Tampoco se delegaron la revisión de cada texto y figura ni el envío de la entrega.

## Qué se verificó

- **Reproducibilidad.** Un solo comando regenera las tablas y las figuras. Las 16 pruebas automáticas pasan. Los CSV se comprueban con su suma SHA-256 y no se publican.
- **Cifras.** Las del resumen ejecutivo y la Parte 1 se contrastaron con las tablas que genera el código o con la API pública del portal: conteo de conjuntos, archivos y descargas, y cobertura geográfica de los 143 conjuntos de la búsqueda «pluvio».
- **Citas.** Se contrastaron con la fuente original las de OSCAR 442, Durre et al. (2010), la tabla de WDQMS, el Protocolo de calidad del aire, la respuesta del IDEAM y las guías de SIATA. No se leyó el texto de pago de ISO 8000-8 ni de ISO/IEC 25012: se citan resúmenes y la vista previa de ISO 8000-8.
- **Errores de la IA encontrados y corregidos.** El modelo llamado «bosque» siendo boosting. El código 2 de calidad contado como dudoso, cuando es un dato confiable recuperado fuera de tiempo real. La frase «sin lluvia» para el código 1502 del nivel, más fuerte que la evidencia. El hallazgo que trataba a la 367 como un pluviómetro. Enlaces a copias de terceros de documentos de la OMM. Las coordenadas aproximadas del piranómetro.
- **Sin verificar.** La pestaña de preguntas frecuentes y la guía de usuario del portal, que cargan con JavaScript, y las cifras del mapa de redes de GECAL de la pregunta 1.11.
