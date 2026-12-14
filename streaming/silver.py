from pyspark.sql import functions as F, types as T

from streaming.spark_session import get_spark

spark = get_spark("silver_telemetry")
spark.sparkContext.setLogLevel("WARN")

SENSORS = ["s2", "s3", "s4", "s7", "s8", "s11", "s12", "s13", "s15", "s17", "s20", "s21"]

payload_schema = T.StructType([
    T.StructField("message_id", T.StringType()),
    T.StructField("engine_id", T.StringType()),
    T.StructField("cycle", T.IntegerType()),
    T.StructField("event_time", T.StringType()),
    T.StructField("ingested_at", T.StringType()),
    T.StructField("op_settings", T.ArrayType(T.DoubleType())),
    T.StructField("sensors", T.StructType([T.StructField(s, T.DoubleType()) for s in SENSORS])),
])

bronze = spark.readStream.format("delta").load("lakehouse/bronze/telemetry")

parsed = (
    bronze
    .select(F.from_json("value", payload_schema).alias("p"), "kafka_timestamp", "ingestion_time")
    .select(

        F.col("p.engine_id").alias("engine_id"),
        F.col("p.cycle").alias("cycle"),

        F.to_timestamp("p.event_time").alias("event_time"),

        F.col("p.op_settings")[0].alias("op_setting_1"),
        F.col("p.op_settings")[1].alias("op_setting_2"),
        F.col("p.op_settings")[2].alias("op_setting_3"),

        *[F.col(f"p.sensors.{sensor}").alias(sensor) for sensor in SENSORS],

        F.col("kafka_timestamp")
    )
)

silver = (
    parsed
    .withWatermark("event_time", "2 minutes")
    # TODO 7 : dédoublonner sur (engine_id, cycle) en respectant le watermark
    .dropDuplicatesWithinWatermark(["engine_id", "cycle"])
)

query = (
    silver.writeStream.format("delta")
    .outputMode("append")
    .option("checkpointLocation", "lakehouse/_checkpoints/silver_telemetry")
    .trigger(processingTime="10 seconds")
    .start("lakehouse/silver/telemetry")
)
query.awaitTermination()