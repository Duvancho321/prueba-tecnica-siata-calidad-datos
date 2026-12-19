# 2.6 Alerta temprana, referentes y vacíos [25 pts]

### 1.10

*Early Warnings for All (10 pts). SIATA es un sistema de alerta temprana. En el marco de la iniciativa Early Warnings for All (ONU y OMM), responda:*

*(a) Enuncie sus cuatro pilares y explique brevemente el objetivo de la iniciativa.*

*(b) Indique en cuáles pilares incide de forma directa la calidad de los datos de SIATA y por qué.*

*(c) Describa qué ocurre en la cadena de alerta cuando un dato crítico es erróneo, está ausente o llega tarde (falsa alarma, alerta omitida, pérdida de confianza) y dé un ejemplo con una de las variables de la Parte 2.*

*(d) Proponga dos indicadores de calidad ligados a la confiabilidad y oportunidad de las alertas, y explique cómo comunicaría al usuario la calidad o incertidumbre de un dato dentro de una alerta.*

**Respuesta**

(a) La iniciativa busca que todas las personas del planeta estén protegidas por sistemas de alerta temprana antes de que termine 2027 ([Naciones Unidas](https://www.un.org/en/node/207773); [plan de acción 2023–2027](https://wmo.int/resources/wmo-bulletin/wmo-bulletin-vol-72-1-2023/overview-of-early-warnings-all-executive-action-plan-2023-2027)). Sus cuatro pilares, cada uno liderado por una agencia, son: conocimiento del riesgo de desastres (UNDRR); detección, observación, monitoreo, análisis y pronóstico (OMM); difusión y comunicación de las alertas (UIT); y preparación y capacidad de respuesta (FICR).

(b) Incide de forma directa en el pilar de observación y pronóstico, porque las estaciones de SIATA son la observación. También en el de conocimiento del riesgo, porque los umbrales y mapas de amenaza se construyen con las series históricas: un acumulado inflado por pulsos falsos sesga esos umbrales. En el de difusión incide a través de la oportunidad: un dato que llega tarde retrasa todo el mensaje.

(c) Si el dato es erróneo, puede disparar una falsa alarma; si falta o llega tarde, la alerta se omite o llega cuando el evento ya pasó. Cada falsa alarma y cada omisión reduce la confianza de la gente, que la próxima vez tarda más en reaccionar. Un ejemplo con la Parte 2: el nivel de la estación 803 muestra saltos sin lluvia asociada y con código de calidad 151. Si un sistema de alerta usara ese dato crudo, uno de esos saltos podría leerse como una creciente y generar una falsa alarma.

(d) Se proponen dos indicadores:

- **Oportunidad en evento:** porcentaje de los datos de las estaciones que alimentan una alerta que llegan en 5 min o menos mientras hay un evento activo. Es la latencia de la pregunta 1.3, medida cuando más importa.
- **Confiabilidad de la alerta:** probabilidad de detección (POD = aciertos / (aciertos + omisiones)) y razón de falsas alarmas (FAR = falsas alarmas / (aciertos + falsas alarmas)), verificadas contra lo observado después del evento.

Para comunicar la incertidumbre dentro de la alerta conviene decir de dónde sale la confirmación y en qué estado está el dato. Por ejemplo: "Lluvia fuerte registrada en 3 de 4 estaciones de la zona y confirmada por radar; datos preliminares". Así el usuario ve cuánto respaldo tiene la alerta sin tener que entender las banderas.

### 1.11

*Referentes nacionales e internacionales (10 pts). Seleccione al menos dos sistemas de observación, datos abiertos o alerta temprana comparables a SIATA, uno nacional (Colombia) y uno internacional. Compare en una tabla, como mínimo: publicación y acceso a los datos, documentación y banderas de calidad, metadatos, comunicación de la incertidumbre, gobernanza y licencias. Concluya con tres prácticas que SIATA podría adoptar, indicando beneficio, esfuerzo y riesgos. Cite las fuentes consultadas.*

**Respuesta**

| Criterio | IDEAM (Colombia) | Oklahoma Mesonet (Estados Unidos) |
| :---- | :---- | :---- |
| Publicación y acceso | Plataforma DHIME con series diarias; catálogos de estaciones abiertos en datos.gov.co ([Catálogo Nacional de Estaciones](https://www.datos.gov.co/d/hp9r-jxuu), [SISAIRE](https://www.datos.gov.co/d/kekd-7v7h)). | Datos por web; acceso gratuito para usuarios de Oklahoma y con tarifa para los demás ([acceso y precios](https://www.mesonet.org/about/data-access-and-pricing)). |
| Documentación y banderas de calidad | Distingue datos preliminares de validados; los de estaciones automáticas son preliminares hasta su validación. | Banderas graduadas de 0 a 9 (por ejemplo 1 sospechoso, 2 advertencia, 3 falla) y -99999 para faltante ([documentación en ARM](https://www.arm.gov/capabilities/instruments/okm/xds)); proceso de aseguramiento descrito en línea. |
| Metadatos | Catálogo Nacional de Estaciones separado de los datos. | Calibración en laboratorio e intercomparación en campo documentadas ([aseguramiento de calidad](https://www.mesonet.org/more/quality-assurance)). |
| Comunicación de la incertidumbre | Por estado: preliminar o validado, con advertencia de que el uso es responsabilidad del usuario. | Por bandera en cada dato; marcan hacia atrás desde el inicio real de un problema; informes mensuales de calidad. |
| Gobernanza | Entidad nacional; responde solicitudes formales ([respuesta oficial, 2025](https://ideam.gov.co/sites/default/files/transparencia/planeacion/respuesta_radicado_no_20259050164704_gsc.pdf)). | Comité directivo. |
| Licencias | Uso bajo responsabilidad del usuario; prohibida su comercialización o aprovechamiento económico ([respuesta oficial, 2025](https://ideam.gov.co/sites/default/files/transparencia/planeacion/respuesta_radicado_no_20259050164704_gsc.pdf)). | Derechos reservados; prohíbe redistribuir. |

Para ubicar a SIATA en el panorama nacional se usó el [mapa de redes de GECAL](https://gecal26.github.io/mapa/), del que el autor es coautor. Reúne 4 892 estaciones de 93 redes en Colombia; 1 257 publican en tiempo real y 3 497 sólo tienen histórico. Las 155 estaciones convencionales de EPM, la serie pluviométrica más larga del Valle de Aburrá, sólo aparecen como histórico a través del catálogo del IDEAM. La CAR Cundinamarca, con 39 estaciones automáticas en tiempo real, sería un segundo referente nacional.

Tres prácticas que SIATA podría adoptar:

1. **Estado preliminar o validado en cada dato (IDEAM).** Beneficio: el usuario sabe qué tan revisado está lo que descarga. Esfuerzo: bajo, es un campo más. Riesgo: que el usuario lo ignore si no se explica.
2. **Banderas graduadas y marcado hacia atrás desde el inicio del problema (Mesonet).** Beneficio: limpia también los datos que la prueba automática no alcanzó a detectar. Esfuerzo: medio, requiere revisión del analista. Riesgo: cambiar datos ya publicados confunde si no hay versiones.
3. **Informes periódicos de calidad y bitácora pública de fallas (Mesonet).** Beneficio: confianza y trazabilidad. Esfuerzo: medio, necesita tiempo del equipo. Riesgo: exponer fallas puede leerse como debilidad si no se acompaña de las acciones tomadas.

De la Mesonet no conviene copiar la licencia restrictiva: en una entidad pública colombiana la Ley 1712 de 2014 apunta a datos abiertos.

### 1.12

*Vacíos y aspectos no considerados (5 pts). Esta prueba no puede cubrir todo lo que importa para la calidad del dato de una red como SIATA. Identifique al menos cuatro vacíos, riesgos o aspectos que a su juicio faltan en la gestión de calidad (por ejemplo, en cobertura de la red, mantenimiento y calibración, trazabilidad, gobernanza, ética, equidad o retroalimentación de los usuarios), y que no hayan sido preguntados aquí. Priorícelos y proponga una acción para cada uno.*

**Respuesta**

| Prioridad | Vacío o riesgo | Acción |
| :---- | :---- | :---- |
| 1 | Trazabilidad del mantenimiento y la calibración: si no se sabe cuándo se calibró o cambió un sensor, no se puede explicar un salto en la serie. | Bitácora digital de visitas enlazada a los metadatos de la estación, con visita mensual en las redes densas. |
| 2 | Hora y zona horaria: en la Parte 2 el archivo del piranómetro no declara que está en UTC (sí lo hace la guía de su red) y los demás archivos tampoco declaran su zona horaria. Un desfase de cinco horas desplaza el ciclo diurno y cualquier comparación entre estaciones. | Sincronizar los relojes de los dataloggers con un servidor de hora y declarar la zona horaria en los metadatos de cada serie. |
| 3 | Carga de revisión manual: en una red grande, la revisión manual de los datos marcados compite con el tiempo disponible para el análisis. | Automatizar los flujos repetitivos y evaluar modelos de lenguaje que corran en infraestructura propia, para procesos con datos que no deben salir de la institución. |
| 4 | Retroalimentación de los usuarios: no hay un canal para que alguien reporte un dato que no coincide con lo que vio. | Formulario de reporte enlazado desde cada estación, con respuesta del analista y registro de lo que cambió. |
| 5 | Equidad en la cobertura: la densidad de estaciones no necesariamente sigue a la población expuesta, por ejemplo en barrios de ladera. | Cruzar la red con los mapas de amenaza y población para priorizar dónde instalar nuevas estaciones. |
| 6 | Sensores de bajo costo: necesitan corrección contra equipos de referencia y su ubicación es un dato personal del anfitrión. | Corrección por coubicación periódica y publicación con la ubicación generalizada. |
