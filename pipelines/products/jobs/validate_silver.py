from pyspark.sql import SparkSession
from pyspark.sql import functions as F

SILVER_TABLE = "lakehouse.silver.products"

spark = (
    SparkSession.builder
    .appName("ucv-validate-silver")
    .config(
        "spark.sql.extensions",
        "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions"
    )
    .config(
        "spark.sql.catalog.lakehouse",
        "org.apache.iceberg.spark.SparkCatalog"
    )
    .config("spark.sql.catalog.lakehouse.type", "hadoop")
    .config(
        "spark.sql.catalog.lakehouse.warehouse",
        "s3a://ucv-data-platform/products"
    )
    .config("spark.hadoop.fs.s3a.endpoint", "http://floci:4566")
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
    .config("spark.hadoop.fs.s3a.access.key", "test")
    .config("spark.hadoop.fs.s3a.secret.key", "test")
    .config(
        "spark.hadoop.fs.s3a.aws.credentials.provider",
        "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider"
    )
    .getOrCreate()
)

df = spark.table(SILVER_TABLE)

total = df.count()
null_ids = df.filter(F.col("product_id").isNull()).count()
bad_price = df.filter(F.col("price").isNull() | (F.col("price") <= 0)).count()
distinct_ids = df.select("product_id").distinct().count()
dup_ids = df.groupBy("product_id").count().filter(F.col("count") > 1).count()

print("VALIDACION Silver - total filas:", total)
print("VALIDACION Silver - product_id nulos:", null_ids)
print("VALIDACION Silver - price nulo o <= 0:", bad_price)
print("VALIDACION Silver - product_id distintos:", distinct_ids)
print("VALIDACION Silver - product_id repetidos:", dup_ids)

spark.stop()
