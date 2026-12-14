from pyspark.sql import functions as F

from streaming.spark_session import get_spark

spark = get_spark("bronze_telemetry")
spark.sparkContext.setLogLevel("WARN")

raw = (
    spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "engine.telemetry.raw")
    .option("startingOffsets", "earliest")
    .option("maxOffsetsPerTrigger", 5000)
    .load()
)

bronze = raw.select(

    F.col("key").cast("string").alias("key"),
    F.col("value").cast("string").alias("value"),
    "topic",
    "partition",
    "offset",
    F.col("timestamp").alias("kafka_timestamp"),
    F.current_timestamp().alias("ingestion_time"),
    F.to_date(F.current_timestamp()).alias("ingestion_date")

)

query = (
    bronze.writeStream.format("delta")
    .outputMode("append")
    .option("checkpointLocation", "lakehouse/_checkpoints/bronze_telemetry")
    .partitionBy("ingestion_date")
    .trigger(processingTime="10 seconds")
    .start("lakehouse/bronze/telemetry")
)
query.awaitTermination()