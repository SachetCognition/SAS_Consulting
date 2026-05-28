"""XPT/SAS data ingestion - replaces %drive macro and LIBNAME XPORT."""
import pyreadstat
from pathlib import Path
from pyspark.sql import SparkSession, DataFrame
import logging

logger = logging.getLogger(__name__)


class XPTIngestionPipeline:
    """Replaces the %drive(dir, ext, out) macro for bulk XPT ingestion."""

    def __init__(self, spark: SparkSession, target_path: str) -> None:
        self.spark = spark
        self.target_path = target_path
        Path(target_path).mkdir(parents=True, exist_ok=True)

    def read_xpt(self, file_path: str) -> DataFrame:
        """Read a single XPT file into a Spark DataFrame."""
        df_pandas, meta = pyreadstat.read_xport(file_path)
        logger.info(f"Read {file_path}: {len(df_pandas)} rows, {len(df_pandas.columns)} cols")
        return self.spark.createDataFrame(df_pandas)

    def read_sas7bdat(self, file_path: str) -> DataFrame:
        """Read a SAS7BDAT file into a Spark DataFrame."""
        df_pandas, meta = pyreadstat.read_sas7bdat(file_path)
        logger.info(f"Read {file_path}: {len(df_pandas)} rows, {len(df_pandas.columns)} cols")
        return self.spark.createDataFrame(df_pandas)

    def ingest_directory(
        self, source_dir: str, extension: str = "xpt"
    ) -> dict[str, DataFrame]:
        """
        Ingest all files with given extension from directory.
        Replaces: %drive(/path/to/adam, xpt, /path/to/output)
        """
        results: dict[str, DataFrame] = {}
        source_path = Path(source_dir)

        if not source_path.exists():
            raise FileNotFoundError(f"Source directory not found: {source_dir}")

        files = list(source_path.glob(f"*.{extension}"))
        logger.info(f"Found {len(files)} .{extension} files in {source_dir}")

        for file in files:
            table_name = file.stem.lower()
            try:
                if extension.lower() == "xpt":
                    df = self.read_xpt(str(file))
                elif extension.lower() in ("sas7bdat", "sas"):
                    df = self.read_sas7bdat(str(file))
                else:
                    raise ValueError(f"Unsupported extension: {extension}")

                output_file = Path(self.target_path) / table_name
                df.write.mode("overwrite").parquet(str(output_file))
                results[table_name] = df
                logger.info(f"  Ingested {table_name}: {df.count()} rows")
            except Exception as e:
                logger.error(f"  Failed to ingest {file.name}: {e}")

        return results
