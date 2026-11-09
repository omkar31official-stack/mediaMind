"""MediaMind - Explicit PySpark schemas for IMDb datasets."""

from __future__ import annotations

from pyspark.sql.types import (
    DoubleType,
    IntegerType,
    LongType,
    StringType,
    StructField,
    StructType,
)

# 1. title.basics: Core title metadata
# Identifiers such as tconst must be strings.
TITLE_BASICS_SCHEMA = StructType(
    [
        StructField("tconst", StringType(), nullable=False),
        StructField("titleType", StringType(), nullable=True),
        StructField("primaryTitle", StringType(), nullable=True),
        StructField("originalTitle", StringType(), nullable=True),
        StructField("isAdult", IntegerType(), nullable=True),
        StructField("startYear", IntegerType(), nullable=True),
        StructField("endYear", IntegerType(), nullable=True),
        StructField("runtimeMinutes", IntegerType(), nullable=True),
        StructField("genres", StringType(), nullable=True),
    ]
)

# 2. title.ratings: Post-release audience ratings and vote counts
# NOTE: Post-release data. Must not be used as pre-release ML features.
TITLE_RATINGS_SCHEMA = StructType(
    [
        StructField("tconst", StringType(), nullable=False),
        StructField("averageRating", DoubleType(), nullable=True),
        StructField("numVotes", LongType(), nullable=True),
    ]
)

# 3. title.crew: Directors and writers for each title
TITLE_CREW_SCHEMA = StructType(
    [
        StructField("tconst", StringType(), nullable=False),
        StructField("directors", StringType(), nullable=True),
        StructField("writers", StringType(), nullable=True),
    ]
)

# 4. title.principals: Principal cast and crew for titles
TITLE_PRINCIPALS_SCHEMA = StructType(
    [
        StructField("tconst", StringType(), nullable=False),
        StructField("ordering", IntegerType(), nullable=False),
        StructField("nconst", StringType(), nullable=False),
        StructField("category", StringType(), nullable=True),
        StructField("job", StringType(), nullable=True),
        StructField("characters", StringType(), nullable=True),
    ]
)

# 5. name.basics: People metadata
NAME_BASICS_SCHEMA = StructType(
    [
        StructField("nconst", StringType(), nullable=False),
        StructField("primaryName", StringType(), nullable=True),
        StructField("birthYear", IntegerType(), nullable=True),
        StructField("deathYear", IntegerType(), nullable=True),
        StructField("primaryProfession", StringType(), nullable=True),
        StructField("knownForTitles", StringType(), nullable=True),
    ]
)

# 6. title.akas: Alternative / localized titles
TITLE_AKAS_SCHEMA = StructType(
    [
        StructField("titleId", StringType(), nullable=False),
        StructField("ordering", IntegerType(), nullable=False),
        StructField("title", StringType(), nullable=True),
        StructField("region", StringType(), nullable=True),
        StructField("language", StringType(), nullable=True),
        StructField("types", StringType(), nullable=True),
        StructField("attributes", StringType(), nullable=True),
        StructField("isOriginalTitle", IntegerType(), nullable=True),
    ]
)

SCHEMAS_MAP = {
    "title.basics": TITLE_BASICS_SCHEMA,
    "title.ratings": TITLE_RATINGS_SCHEMA,
    "title.crew": TITLE_CREW_SCHEMA,
    "title.principals": TITLE_PRINCIPALS_SCHEMA,
    "name.basics": NAME_BASICS_SCHEMA,
    "title.akas": TITLE_AKAS_SCHEMA,
}

