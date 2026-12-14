from pyspark.sql import SparkSession
from delta import configure_spark_with_delta_pip

KAFKA_PKG = "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3"
PG_PKG = "org.postgresql:postgresql:42.7.4"


def get_spark(app_name: str) -> SparkSession:
    builder = (
        SparkSession.builder.appName(app_name)
        .master("local[*]")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.sql.session.timeZone", "UTC")
    )
    return configure_spark_with_delta_pip(builder, extra_packages=[KAFKA_PKG, PG_PKG]).getOrCreate()