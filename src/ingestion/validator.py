"""MediaMind - Dataset validation and quality assessment routines."""

from __future__ import annotations

import logging
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from src.ingestion.config import ALL_DATASET_SPECS

logger = logging.getLogger(__name__)


@dataclass
class DatasetValidationResult:
    dataset_name: str
    record_count: int
    schema_matched: bool
    columns: List[str]
    null_counts: Dict[str, int]
    null_percentages: Dict[str, float]
    duplicate_count: int
    duplicate_rate: float
    invalid_record_counts: Dict[str, int] = field(default_factory=dict)
    notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def validate_dataset(
    df: DataFrame,
    dataset_key: str,
    compute_domain_checks: bool = True,
) -> DatasetValidationResult:
    """Perform validation checks on an ingested Spark DataFrame.
    
    Checks:
    - Total record count
    - Column null counts and null percentages
    - Duplicate keys count
    - Domain anomaly counts (invalid years, negative runtimes, rating ranges)
    
    NOTE: Records are never silently dropped. All anomalies are measured and reported.
    """
    logger.info("Validating dataset '%s'...", dataset_key)
    spec = ALL_DATASET_SPECS.get(dataset_key, {})
    primary_keys = spec.get("primary_key", [df.columns[0]])

    # 1. Single aggregation pass for total count and column null counts
    agg_exprs = [F.count(F.lit(1)).alias("__total_records__")] + [
        F.count(F.when(F.col(c).isNull(), c)).alias(c) for c in df.columns
    ]
    agg_row = df.select(agg_exprs).collect()[0]
    total_records = int(agg_row["__total_records__"])

    if total_records == 0:
        logger.warning("Dataset '%s' is empty (0 records).", dataset_key)
        return DatasetValidationResult(
            dataset_name=dataset_key,
            record_count=0,
            schema_matched=True,
            columns=df.columns,
            null_counts={c: 0 for c in df.columns},
            null_percentages={c: 0.0 for c in df.columns},
            duplicate_count=0,
            duplicate_rate=0.0,
            invalid_record_counts={},
            notes=["Dataset contains 0 records."],
        )

    null_counts = {c: int(agg_row[c]) for c in df.columns}
    null_percentages = {
        c: round((null_counts[c] / total_records) * 100.0, 2) for c in df.columns
    }

    # 2. Duplicate detection on primary keys
    distinct_keys_count = df.select(*primary_keys).distinct().count()
    duplicate_count = max(0, total_records - distinct_keys_count)
    duplicate_rate = round((duplicate_count / total_records) * 100.0, 4)

    invalid_record_counts: Dict[str, int] = {}
    notes: List[str] = []

    # 3. Domain sanity checks (specific to dataset semantics)
    if compute_domain_checks:
        if dataset_key == "title.basics":
            # Check for non-standard tconst format
            bad_tconst = df.filter(~F.col("tconst").rlike(r"^tt\d{7,10}$")).count()
            if bad_tconst > 0:
                invalid_record_counts["invalid_tconst_format"] = bad_tconst

            # Check for out-of-bounds startYear (excluding NULLs)
            bad_year = df.filter(
                F.col("startYear").isNotNull()
                & ((F.col("startYear") < 1850) | (F.col("startYear") > 2035))
            ).count()
            if bad_year > 0:
                invalid_record_counts["unrealistic_startYear"] = bad_year

            # Check for invalid runtime (zero or negative)
            bad_runtime = df.filter(
                F.col("runtimeMinutes").isNotNull() & (F.col("runtimeMinutes") <= 0)
            ).count()
            if bad_runtime > 0:
                invalid_record_counts["non_positive_runtime"] = bad_runtime

        elif dataset_key == "title.ratings":
            # Rating bounds check [1.0, 10.0]
            bad_rating = df.filter(
                F.col("averageRating").isNotNull()
                & ((F.col("averageRating") < 1.0) | (F.col("averageRating") > 10.0))
            ).count()
            if bad_rating > 0:
                invalid_record_counts["rating_out_of_bounds"] = bad_rating

            # Votes check (< 0)
            bad_votes = df.filter(
                F.col("numVotes").isNotNull() & (F.col("numVotes") < 0)
            ).count()
            if bad_votes > 0:
                invalid_record_counts["negative_votes"] = bad_votes

        elif dataset_key == "name.basics":
            # Check for invalid nconst
            bad_nconst = df.filter(~F.col("nconst").rlike(r"^nm\d{7,10}$")).count()
            if bad_nconst > 0:
                invalid_record_counts["invalid_nconst_format"] = bad_nconst

            # Death year before birth year anomaly
            bad_lifespan = df.filter(
                F.col("birthYear").isNotNull()
                & F.col("deathYear").isNotNull()
                & (F.col("deathYear") < F.col("birthYear"))
            ).count()
            if bad_lifespan > 0:
                invalid_record_counts["death_before_birth"] = bad_lifespan

    if duplicate_count > 0:
        notes.append(
            f"Found {duplicate_count} duplicate records on key(s): {', '.join(primary_keys)}."
        )
    else:
        notes.append(f"Primary key(s) {', '.join(primary_keys)} are 100% unique.")

    return DatasetValidationResult(
        dataset_name=dataset_key,
        record_count=total_records,
        schema_matched=True,
        columns=df.columns,
        null_counts=null_counts,
        null_percentages=null_percentages,
        duplicate_count=duplicate_count,
        duplicate_rate=duplicate_rate,
        invalid_record_counts=invalid_record_counts,
        notes=notes,
    )
