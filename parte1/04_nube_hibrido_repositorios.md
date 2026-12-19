# 2.4 Computación en la nube, modelos híbridos y repositorios [15 pts]

### 1.7

*(arquitectura en la nube e híbrida). SIATA recibe datos por minuto desde cientos de estaciones y sus alertas son críticas para la ciudad. Diseñe una arquitectura de datos para ingesta, validación, almacenamiento y publicación, sobre la nube de su preferencia (AWS, Google Cloud o Azure) o sobre un modelo híbrido (infraestructura propia on-premise más nube). Entregue un diagrama (puede ser una imagen o un esquema Mermaid incluido en el Markdown) y una justificación que cubra:*

*(a) Conceptos base: modelos de servicio (IaaS, PaaS, SaaS) y de despliegue (pública, privada, híbrida), y cuál elegiría para SIATA y por qué.*

*(b) Capas de almacenamiento (crudo, validado, producto) y formatos (por ejemplo Parquet, particionamiento).*

*(c) Orquestación, cómputo y estrategia de reprocesamiento (idempotencia).*

*(d) Modelo híbrido: qué componentes mantendría on-premise y cuáles llevaría a la nube (ver tabla), cómo sincroniza ambos entornos y cómo garantiza la continuidad operativa si se cae el enlace o el proveedor.*

*(e) Repositorio de calidad en la nube: cómo dispondría el catálogo de datos, el diccionario de variables y banderas, las reglas de validación versionadas, el linaje, los indicadores de calidad y las salidas para el usuario (API y datos abiertos), con control de acceso por rol, retención, respaldo y recuperación ante desastres (metas RPO y RTO).*

*(f) Seguridad y cumplimiento: gestión de identidades, cifrado, principio de mínimo privilegio y normativa aplicable en Colombia (por ejemplo, protección de datos personales).*

*(g) Observabilidad: monitoreo de la calidad y alertas ante falla de estaciones.*

*(h) Costos: estimación cualitativa (incluidos los costos de salida de datos) y tres decisiones para controlarlos.*

*(i) Infraestructura como código y despliegue continuo.*

*Complete esta tabla para el ítem (d):*

**Respuesta**

Diagrama:

```mermaid
flowchart LR
  subgraph ONPREM["On-premise"]
    E["Estaciones y dataloggers"] --> I["Ingesta"]
    I --> RAW1[("Crudo local")]
    I --> QCRT["Control de calidad en tiempo real"]
    QCRT --> AL["Modelos y alertas"]
  end
  subgraph NUBE["Nube"]
    RAW2[("Crudo: archivo")] --> QCD["Control diferido y reprocesos"]
    QCD --> VAL[("Validado")]
    VAL --> PROD[("Productos")]
    PROD --> API["API y datos abiertos"]
    REPO["Repositorio de calidad"]
  end
  RAW1 -- "sincronización" --> RAW2
  QCRT -- "banderas" --> VAL
  REPO -. "reglas versionadas" .-> QCRT
  REPO -. "reglas versionadas" .-> QCD
```

(a) En IaaS el proveedor entrega máquinas, red y almacenamiento y el equipo administra todo lo demás; en PaaS entrega además el entorno de ejecución y los servicios administrados (bases de datos, colas); en SaaS entrega la aplicación terminada. La nube pública es compartida, la privada es exclusiva de una organización y la híbrida combina infraestructura propia con nube pública ([NIST SP 800-145](https://csrc.nist.gov/pubs/sp/800/145/final)). Para SIATA se elige un modelo híbrido: la adquisición y las alertas se quedan en infraestructura propia, para que no dependan del enlace a internet, y el histórico, la publicación y el repositorio de calidad van a nube pública con servicios PaaS. Un modelo híbrido permite conservar en infraestructura propia lo que no puede depender de internet y llevar a la nube lo que gana con su elasticidad, sin reemplazar lo existente de una vez. Como proveedor se propone Google Cloud, con almacenamiento de objetos compatible con S3 para no atarse al proveedor.

(b) Tres capas en almacenamiento de objetos. Crudo: inmutable, tal como llegó, nunca se edita. Validado: los mismos datos con bandera, versión de reglas y metadatos. Producto: agregados horarios y diarios, indicadores y archivos para descarga. Se usa Parquet, que es columnar y comprimido, particionado por red, variable, año y mes, para que una consulta lea sólo las particiones que necesita.

(c) Un cron con scripts de Python no maneja dependencias ni reintentos. Se propone un orquestador que ejecute los flujos como grafos con reintentos, alertas y registro de cada corrida, y cómputo en contenedores. El reprocesamiento es idempotente: cada corrida reescribe completa la partición que le corresponde (por ejemplo, una estación y un día) con una versión de reglas dada, así que repetirla da el mismo resultado. Esto permite reprocesar cuando llegan datos que la estación guardó durante una caída o cuando cambian las reglas.

(d) Componentes on-premise y en nube:

| Componente | On-premise | Nube | Justificación |
| :---- | :---- | :---- | :---- |
| Adquisición y buffer local en estación o centro de datos | Sí | No | Los dataloggers guardan localmente y reenvían cuando vuelve el enlace; la adquisición no puede depender de internet. |
| Datos crudos históricos | Copia de trabajo reciente | Archivo completo | El archivo en almacenamiento frío es barato y sirve de respaldo y de fuente para reprocesos. |
| Validación y control de calidad | Tiempo real | Diferida y reprocesos | Las alertas necesitan la validación de tiempo real cerca del dato; los reprocesos masivos aprovechan el cómputo elástico. |
| Repositorio de calidad (catálogo, banderas, reglas) | Copia sincronizada de las reglas | Sí | Una sola fuente de verdad en nube; la copia local permite validar aunque se caiga el enlace. |
| Publicación para usuarios (API, datos abiertos) | Página mínima de respaldo | Sí | La nube escala durante los eventos, cuando más gente consulta, y separa el tráfico público de la red operativa. |
| Modelos y alertas de operación crítica | Sí | Réplica en espera | La alerta no puede depender de un proveedor externo; la réplica cubre una falla del centro de datos propio. |

La sincronización va de on-premise a nube: cada partición nueva se sube con verificación de suma de control y una cola con reintentos. Si cae el enlace, la operación y las alertas siguen en local y los datos se acumulan; al volver, la cola los sube y el control diferido los procesa. Si cae el proveedor, la publicación pasa a la página de respaldo local y los respaldos se guardan en una segunda región.

(e) El repositorio de calidad tiene seis piezas: un catálogo con los metadatos de cada conjunto (estación, variable, cobertura, licencia), un diccionario de variables y banderas, las reglas de validación en Git con versión semántica, el linaje (cada dato validado guarda la versión de reglas y la corrida que lo produjo), un tablero con los indicadores de la pregunta 1.3, y las salidas para el usuario por API y en archivos de datos abiertos. Acceso por rol: el público lee productos; los analistas escriben banderas; sólo los flujos automáticos escriben en crudo; pocos administradores cambian permisos. Retención: crudo y validado sin fecha de borrado, en almacenamiento frío después de un año; registros de corridas por un tiempo definido. Metas propuestas: para datos operativos, RPO de 15 min y RTO de 1 h; para publicación, RTO de 4 h; para el histórico, RPO de 24 h.

(f) Identidades centralizadas con autenticación de dos factores para personas y cuentas de servicio para los flujos, cada una con el mínimo permiso que necesita. Cifrado en tránsito (TLS) y en reposo. Los secretos van en un gestor de secretos, nunca en el código. En Colombia aplican la Ley 1581 de 2012 de protección de datos personales, que importa por ejemplo para la ubicación de los sensores instalados en casas de ciudadanos, la [Ley 1712 de 2014](https://funcionpublica.gov.co/eva/gestornormativo/norma.php?i=56882) de transparencia y la [Resolución MinTIC 1519 de 2020](https://normograma.dian.gov.co/dian/compilacion/docs/resolucion_mintic_1519_2020.htm) sobre publicación de datos abiertos.

(g) Los indicadores de la pregunta 1.3 se calculan en continuo y alimentan un tablero. Una estación sin datos durante 30 min, o que entra en crítico, genera una alerta al equipo de operación. Los flujos reportan métricas y registros, de modo que una falla del sistema se distingue de una falla de la estación.

(h) El almacenamiento cuesta poco por gigabyte y el cómputo de reprocesos es esporádico. El costo que más puede crecer es la salida de datos, porque cada descarga pública se cobra. Tres decisiones para controlarlo: mover a almacenamiento frío los datos con más de un año; servir las descargas desde caché y publicar agregados y Parquet en lugar de miles de archivos pequeños; y fijar presupuestos con alertas de gasto, con cómputo bajo demanda para los reprocesos.

(i) Toda la infraestructura de nube se declara como código (por ejemplo con Terraform) y vive en Git. Cada cambio pasa por revisión y por pruebas automáticas y se despliega primero en un entorno de prueba y después en producción.

### 1.8

*(repositorios). Describa el flujo de trabajo con Git que implementaría para un equipo de cinco personas que mantiene código de validación de datos. Incluya estrategia de ramas, convención de commits, revisión de código, pruebas automáticas (CI), gestión de versiones del algoritmo de calidad, manejo de datos grandes y de secretos, y qué debe contener un buen README.*

**Respuesta**

- **Ramas:** una rama principal protegida y ramas cortas por tarea que se integran por solicitud de cambio. Para cinco personas esto es más simple que mantener ramas de desarrollo y de entrega separadas.
- **Commits:** la convención Conventional Commits (feat, fix, docs, test), que deja un historial legible y permite generar el registro de cambios. Este repositorio, mantenido por una sola persona, usa mensajes descriptivos por tarea; en un equipo de cinco se adoptaría Conventional Commits.
- **Revisión:** toda solicitud de cambio necesita una aprobación; si cambia una regla de calidad, dos, y una de ellas de quien conoce la red.
- **Pruebas automáticas:** en cada solicitud corren el linter y las pruebas unitarias, más una prueba de regresión que aplica las reglas a un conjunto de referencia con banderas conocidas y falla si alguna bandera cambia sin explicación.
- **Versiones del algoritmo:** versión semántica con etiquetas en Git. Cambia la versión mayor si cambia el significado de una bandera, la menor si se agrega una regla y el parche si se corrige un error. Cada dato validado guarda la versión que lo marcó.
- **Datos grandes:** no se suben al repositorio. Viven en el almacenamiento de objetos; en el repositorio sólo quedan muestras pequeñas para las pruebas.
- **Secretos:** nunca en el código. Variables de entorno, un archivo local ignorado por Git y un gestor de secretos en producción, más un escáner de secretos antes de cada commit.
- **README:** para qué sirve, cómo instalar y ejecutar, estructura del repositorio, cómo correr las pruebas, qué versión de reglas está vigente, cómo contribuir, licencia y contacto.

La experiencia con repositorios separados por red y commits trazables muestra que permiten recuperar el código ante la pérdida de un equipo.
