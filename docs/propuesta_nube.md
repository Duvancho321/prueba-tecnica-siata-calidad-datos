# De este repositorio a producción en la nube

Hoy el pipeline corre por lotes sobre cinco meses de archivos. En producción tendría que correr cada pocos minutos
sobre los datos que van llegando, sin dejar de funcionar si se cae el enlace. La propuesta sigue el modelo híbrido de
la pregunta 1.7: la ingesta y el control en tiempo real se quedan en la infraestructura de SIATA, y el histórico, el
reproceso y la publicación van a Google Cloud.

1. **Empaquetado.** El paquete `siata_qc` y los scripts van en una imagen de contenedor, construida y probada en cada
   cambio con GitHub Actions. Las pruebas de `tests/` deciden si una versión pasa a producción.
2. **Datos.** Los crudos llegan sin modificar a almacenamiento de objetos, particionados por estación y fecha. Las
   banderas y las series validadas se escriben en Parquet en otra capa, como ya separan `data/raw/` y
   `data/processed/`.
3. **Ejecución.** Un orquestador corre el control de calidad cada 10 minutos y reentrena los modelos una vez por
   semana. Cada corrida reemplaza una partición completa, así que repetirla da el mismo resultado.
4. **Reglas versionadas.** Los umbrales, los semáforos y el diccionario de códigos salen del código a un archivo de
   configuración bajo Git, y cada bandera guarda la versión de reglas que la produjo.
5. **Monitoreo y publicación.** Los tres indicadores del tablero se calculan en cada corrida, con una alerta cuando una
   estación pasa a Crítico o deja de enviar. Para medir la oportunidad, la ingesta debe guardar la hora de llegada de
   cada dato. El tablero corre como servicio con autenticación para uso interno, y los datos validados salen por una
   API de solo lectura.
