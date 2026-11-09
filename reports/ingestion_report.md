# MediaMind – Data Ingestion & Validation Report

- **Execution Timestamp**: 2026-11-09 15:41:15
- **Pipeline Status**: **SUCCESS**
- **Total Duration**: 1491.14 seconds (24.85 minutes)
- **Project Root**: `/media/omkar/Storage/MediaMind`

---

## 1. Raw Dataset Validation Summary

| Dataset | File | Compressed Size | Records | Duplicates | Duplicate % | Schema Check |
|---|---|---|---|---|---|---|
| `title.basics` | `title.basics.tsv.gz` | 219.4 MB | 12,948,225 | 0 | 0.0% |  PASS  |
| `title.ratings` | `title.ratings.tsv.gz` | 8.3 MB | 1,730,309 | 0 | 0.0% |  PASS  |
| `title.crew` | `title.crew.tsv.gz` | 80.1 MB | 12,948,225 | 0 | 0.0% |  PASS  |
| `name.basics` | `name.basics.tsv.gz` | 298.1 MB | 15,798,723 | 0 | 0.0% |  PASS  |
| `title.akas` | `title.akas.tsv.gz` | 498.0 MB | 60,307,782 | 0 | 0.0% |  PASS  |
| `title.principals` | `title.principals.tsv.gz` | 753.3 MB | 102,629,356 | 0 | 0.0% |  PASS  |

### Detailed Null Value Statistics

#### `title.basics` (12,948,225 total records)

| Column | Null Count | Null % |
|---|---|---|
| `tconst` | 0 | 0.00% |
| `titleType` | 0 | 0.00% |
| `primaryTitle` | 0 | 0.00% |
| `originalTitle` | 0 | 0.00% |
| `isAdult` | 0 | 0.00% |
| `startYear` | 1,487,757 | 11.49% |
| `endYear` | 12,783,984 | 98.73% |
| `runtimeMinutes` | 8,059,033 | 62.24% |
| `genres` | 547,288 | 4.23% |

**Domain Anomalies Detected (preserved, not deleted):**
- `unrealistic_startYear`: 1 records
- `non_positive_runtime`: 4 records

#### `title.ratings` (1,730,309 total records)

| Column | Null Count | Null % |
|---|---|---|
| `tconst` | 0 | 0.00% |
| `averageRating` | 0 | 0.00% |
| `numVotes` | 0 | 0.00% |

#### `title.crew` (12,948,225 total records)

| Column | Null Count | Null % |
|---|---|---|
| `tconst` | 0 | 0.00% |
| `directors` | 5,783,777 | 44.67% |
| `writers` | 6,424,710 | 49.62% |

#### `name.basics` (15,798,723 total records)

| Column | Null Count | Null % |
|---|---|---|
| `nconst` | 0 | 0.00% |
| `primaryName` | 89 | 0.00% |
| `birthYear` | 15,113,277 | 95.66% |
| `deathYear` | 15,533,462 | 98.32% |
| `primaryProfession` | 3,215,293 | 20.35% |
| `knownForTitles` | 1,915,021 | 12.12% |

#### `title.akas` (60,307,782 total records)

| Column | Null Count | Null % |
|---|---|---|
| `titleId` | 0 | 0.00% |
| `ordering` | 0 | 0.00% |
| `title` | 0 | 0.00% |
| `region` | 12,989,222 | 21.54% |
| `language` | 19,634,437 | 32.56% |
| `types` | 40,336,246 | 66.88% |
| `attributes` | 59,990,660 | 99.47% |
| `isOriginalTitle` | 0 | 0.00% |

#### `title.principals` (102,629,356 total records)

| Column | Null Count | Null % |
|---|---|---|
| `tconst` | 0 | 0.00% |
| `ordering` | 0 | 0.00% |
| `nconst` | 0 | 0.00% |
| `category` | 0 | 0.00% |
| `job` | 82,777,959 | 80.66% |
| `characters` | 52,638,875 | 51.29% |

---

## 2. Dataset Integration Statistics

The primary feature film dataset was constructed by left-joining `title.basics` with `title.ratings` and `title.crew` on `tconst`.

| Metric | Count | Percentage |
|---|---|---|
| Total Titles in `title.basics` | 12,948,225 | 100.0% |
| Feature Films (`titleType = 'movie'`) | 760,332 | 5.87% |
| Movies with IMDb Ratings | 351,468 | 46.23% |
| Unrated Movies | 408,864 | 53.77% |
| Movies with Director Information | 680,096 | 89.45% |
| Movies with Writer Information | 581,390 | 76.47% |
| **Final Integrated Movie Records** | **760,332** | **100.0%** |

> [!IMPORTANT]
> **Pre-Release vs Post-Release Distinction**:
> `averageRating` and `numVotes` are audience post-release evaluation metrics.
> They are included for performance analysis and target creation, but MUST NOT be used as input features in pre-release predictive models.

---

## 3. Output Processed Parquet Datasets

| Dataset Name | Destination Path | Size on Disk | Partitioning |
|---|---|---|---|
| `movies_integrated.parquet` | `data/processed/movies_integrated.parquet` | 45.16 MB | Coalesced (4 files) |
| `title_basics.parquet` | `data/processed/title_basics.parquet` | 446.99 MB | Coalesced (8 files) |
| `title_ratings.parquet` | `data/processed/title_ratings.parquet` | 12.76 MB | Coalesced (2 files) |
| `title_crew.parquet` | `data/processed/title_crew.parquet` | 152.19 MB | Coalesced (4 files) |

---

## 4. Pipeline Execution Summary

- Original raw `.tsv.gz` archives in `data/raw/` were completely preserved.
- No records were silently deleted.
- Output Parquet files are stored on the Media Storage partition.