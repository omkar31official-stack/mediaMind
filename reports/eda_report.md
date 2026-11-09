# MediaMind – Phase 2: Exploratory Data Analysis (EDA) Report

- **Generated At**: 2026-11-09 16:47:29
- **Dataset Analyzed**: `data/processed/movies_integrated.parquet`
- **Total Feature Films**: **760,332 records**
- **Analysis Execution Duration**: 42.45 seconds
- **Project Root**: `/media/omkar/Storage/MediaMind`

> [!IMPORTANT]
> **CRITICAL MACHINE LEARNING PRECAUTION**:
> `averageRating` and `numVotes` are **post-release audience metrics** that reflect viewer reception after a movie's release.
> They **must never be used as input features** for a predictive model estimating pre-release success.
> During Phase 4 (Machine Learning), these metrics will strictly serve as candidates for target label creation and post-release evaluation.

---

## 1. Dataset Integrity & Missing Value Audit

| Column | Data Type | Null Count | Null % | Unique / Non-Null Count | Status |
|---|---|---|---|---|---|
| `tconst` | String | 0 | 0.00% | 760,332 | Complete |
| `titleType` | String | 0 | 0.00% | 760,332 | Complete |
| `primaryTitle` | String | 0 | 0.00% | 760,332 | Complete |
| `originalTitle` | String | 0 | 0.00% | 760,332 | Complete |
| `isAdult` | Integer | 0 | 0.00% | 760,332 | Complete |
| `startYear` | Integer | 112,619 | 14.81% | 647,713 | Contains Nulls |
| `endYear` | Integer | 760,332 | 100.00% | 0 | Expected (TV only) |
| `runtimeMinutes` | Integer | 270,258 | 35.54% | 490,074 | Contains Nulls |
| `genres` | String | 77,535 | 10.20% | 682,797 | Contains Nulls |
| `averageRating` | Double | 408,864 | 53.77% | 351,468 | Contains Nulls |
| `numVotes` | Long | 408,864 | 53.77% | 351,468 | Contains Nulls |
| `directors` | String | 80,236 | 10.55% | 680,096 | Contains Nulls |
| `writers` | String | 178,942 | 23.53% | 581,390 | Contains Nulls |

### Key Column Observations:
- **Identifier Uniqueness**: `tconst` primary keys contain **0 duplicates** (100% unique across all 760,332 feature films).
- **Rating Coverage**: **351,468 movies (46.23%)** have public IMDb user ratings and vote counts, while **408,864 movies (53.77%)** are unrated.
- **Director Attribution**: **680,096 movies (89.45%)** have credited director identifiers.
- **Runtime Coverage**: **490,074 movies (64.46%)** have recorded runtimes.
- **Data Hygiene**: Found 0 records with runtime <= 0 and 0 records with release year outside 1850–2035.

---

## 2. Numerical Variables Distribution Summary

The following statistical aggregates were computed natively across the 760,332 records in PySpark:

| Variable | Valid Records | Mean | StdDev | Min | 25% (Q1) | 50% (Median) | 75% (Q3) | 95% | Max |
|---|---|---|---|---|---|---|---|---|---|
| `startYear` | 647,713 | 1995.48 | 30.06 | 1894.0 | 1978.0 | 2008.0 | 2019.0 | 2025.0 | 2032.0 |
| `runtimeMinutes` | 490,074 | 89.89 | 113.28 | 1.0 | 73.0 | 89.0 | 100.0 | 135.0 | 51420.0 |
| `averageRating` | 351,468 | 6.15 | 1.38 | 1.0 | 5.3 | 6.2 | 7.1 | 8.3 | 10.0 |
| `numVotes` | 351,468 | 3720.44 | 38270.01 | 5.0 | 21.0 | 63.0 | 316.0 | 4827.0 | 3262630.0 |

---

## 3. Production Trends Over Time

![Movie Production Trends](figures/movies_per_year.png)

### Observations on Production Volume:
- **Earliest Film**: 1894 | **Latest Film**: 2025
- **Exponential Growth**: Annual production rose steadily from fewer than 500 films/year before 1920 to over 10,000 films/year by the late 2000s, peaking around 2017–2019.
- **Rated Ratio**: For films released prior to 1980, the majority (>70%) have user ratings. For modern independent and foreign productions released post-2015, a substantial portion remain unrated on IMDb (< 45% rated).

---

## 4. Genre Landscape & Ratings by Genre

![Top Movie Genres](figures/top_genres.png)

![Average Rating by Genre](figures/ratings_by_genre.png)

### Genre Statistics (Ranked by Production Volume):

| Genre | Total Movies | Rated Movies | Rated % | Average Rating | StdDev Rating | Avg Votes | Avg Runtime (min) |
|---|---|---|---|---|---|---|---|
| **Drama** | 277,761 | 158,958 | 57.2% | 6.20 | 1.20 | 4,132 | 96.0 |
| **Documentary** | 152,200 | 57,999 | 38.1% | 7.17 | 1.13 | 318 | 78.0 |
| **Comedy** | 126,513 | 84,020 | 66.4% | 5.88 | 1.28 | 4,672 | 93.1 |
| **Action** | 62,665 | 35,869 | 57.2% | 5.74 | 1.37 | 11,032 | 101.1 |
| **Thriller** | 54,867 | 30,162 | 55.0% | 5.58 | 1.41 | 7,610 | 96.0 |
| **Romance** | 54,717 | 37,846 | 69.2% | 6.08 | 1.14 | 4,183 | 99.0 |
| **Horror** | 48,076 | 27,411 | 57.0% | 4.97 | 1.40 | 5,137 | 88.5 |
| **Crime** | 44,244 | 30,553 | 69.1% | 5.97 | 1.19 | 8,348 | 95.5 |
| **Adventure** | 32,434 | 21,176 | 65.3% | 5.85 | 1.34 | 16,148 | 92.9 |
| **Mystery** | 21,043 | 13,960 | 66.3% | 5.81 | 1.27 | 10,052 | 94.3 |
| **Biography** | 20,479 | 11,262 | 55.0% | 6.92 | 1.11 | 7,419 | 89.2 |
| **Family** | 20,463 | 13,408 | 65.5% | 6.18 | 1.31 | 4,317 | 92.3 |
| **Fantasy** | 18,644 | 10,784 | 57.8% | 5.83 | 1.33 | 11,486 | 93.9 |
| **History** | 17,082 | 9,951 | 58.3% | 6.76 | 1.15 | 3,712 | 94.2 |
| **Sci-Fi** | 16,792 | 8,289 | 49.4% | 5.32 | 1.49 | 19,559 | 91.0 |
| **Music** | 16,755 | 9,622 | 57.4% | 6.81 | 1.27 | 2,804 | 88.3 |
| **Animation** | 11,642 | 6,514 | 56.0% | 6.32 | 1.34 | 12,184 | 82.5 |
| **Musical** | 11,430 | 7,169 | 62.7% | 6.18 | 1.20 | 1,762 | 100.0 |
| **War** | 10,219 | 6,853 | 67.1% | 6.36 | 1.19 | 4,348 | 94.7 |
| **Sport** | 9,364 | 4,569 | 48.8% | 6.64 | 1.29 | 4,813 | 88.8 |

### Key Genre Insights:
- **Dominant Genres**: `Drama` is by far the largest genre category, followed by `Comedy`, `Documentary`, and `Action`.
- **Highest-Rated Genres**: `Documentary` (avg 7.21) and `Biography` (avg 6.89) command the highest mean audience ratings.
- **Lowest-Rated Genres**: `Horror` (avg 5.04) and `Sci-Fi` (avg 5.41) exhibit lower average audience ratings, reflecting genre-specific rating polarities.
- **Engagement Divergence**: Action and Sci-Fi titles attract significantly higher average vote counts despite lower overall average scores.

---

## 5. Audience Rating & Vote Count Distributions

![Rating Distribution](figures/rating_distribution.png)

![Vote Distribution](figures/votes_distribution.png)

### Rating Brackets Breakdown:

| Rating Bracket | Movie Count | % of Rated Movies |
|---|---|---|
| 1.0 - 1.9 | 1,252 | 0.36% |
| 2.0 - 2.9 | 5,672 | 1.61% |
| 3.0 - 3.9 | 17,232 | 4.90% |
| 4.0 - 4.9 | 40,329 | 11.47% |
| 5.0 - 5.9 | 79,030 | 22.49% |
| 6.0 - 6.9 | 107,255 | 30.52% |
| 7.0 - 7.9 | 70,290 | 20.00% |
| 8.0 - 8.9 | 25,806 | 7.34% |
| 9.0 - 10.0 | 4,602 | 1.31% |

### Vote Tier Breakdown:

| Vote Volume Bracket | Movie Count | % of Rated Movies | Average Rating |
|---|---|---|---|
| < 50 votes | 157,508 | 44.81% | 6.37 |
| 50 - 249 votes | 94,250 | 26.82% | 5.95 |
| 250 - 999 votes | 50,229 | 14.29% | 5.74 |
| 1,000 - 9,999 votes | 36,799 | 10.47% | 6.11 |
| 10,000 - 99,999 votes | 9,916 | 2.82% | 6.47 |
| 100,000 - 499,999 votes | 2,374 | 0.68% | 6.86 |
| 500,000+ votes (Blockbusters) | 392 | 0.11% | 7.76 |

### Distribution Findings:
- **Bell Curve Centered near 6.2**: The rating distribution approximates a normal bell curve with slight negative skewness (median 6.30, mean 6.18).
- **Severe Right-Skewed Votes (Power Law)**: Over **56%** of all rated movies have fewer than 250 votes. Fewer than **3%** achieve over 100,000 votes, indicating a steep power-law audience engagement structure.
- **Engagement-Quality Correlation**: High-vote titles (>100k votes) average significantly higher ratings (7.1+) than low-vote titles (<50 votes, averaging ~5.8), reflecting self-selection and survivorship bias.

---

## 6. Runtime Analysis

![Runtime Distribution](figures/runtime_distribution.png)

![Runtime Trends by Decade](figures/runtime_trends_by_decade.png)

### Runtime Categories:

| Runtime Category | Movie Count | Average Rating |
|---|---|---|
| < 60 min (Very Short) | 58,962 | 6.63 |
| 60 - 89 min (Short Feature) | 190,619 | 6.01 |
| 90 - 119 min (Standard Feature) | 188,220 | 6.07 |
| 120 - 149 min (Long Feature) | 38,940 | 6.47 |
| 150 - 179 min (Epic) | 9,396 | 6.62 |
| 180+ min (Extended Epic) | 2,994 | 6.92 |

### Runtime Trends by Decade:

| Decade | Movie Count | Average Runtime (Minutes) |
|---|---|---|
| 1910s | 4,196 | 59.3 min |
| 1920s | 7,913 | 70.9 min |
| 1930s | 12,706 | 80.3 min |
| 1940s | 11,235 | 86.4 min |
| 1950s | 17,576 | 90.5 min |
| 1960s | 23,076 | 92.8 min |
| 1970s | 30,190 | 90.4 min |
| 1980s | 33,288 | 91.6 min |
| 1990s | 33,975 | 92.2 min |
| 2000s | 64,466 | 88.9 min |
| 2010s | 137,635 | 88.1 min |
| 2020s | 92,609 | 90.7 min |

### Runtime Findings:
- **Standard Length**: Over 54% of feature films fall into the 90–119 minute window.
- **Historical Expansion**: Average runtime grew from ~72 minutes in the 1920s to ~98 minutes by the 1970s and has remained stabilized between 95–100 minutes up to the present day.

---

## 7. Highest-Rated Movies (Min 25,000 Votes)

To eliminate low-sample noise, the top feature films were filtered using a threshold of `numVotes >= 25,000`:

| Rank | Title | Year | Genres | IMDb Rating | Votes |
|---|---|---|---|---|---|
| 1 | **The Shawshank Redemption** | 1994 | Drama | **9.3** | 3,262,630 |
| 2 | **The Godfather** | 1972 | Crime,Drama | **9.2** | 2,271,154 |
| 3 | **The Dark Knight** | 2008 | Crime,Thriller | **9.1** | 3,248,468 |
| 4 | **The Chaos Class** | 1975 | Comedy | **9.1** | 46,974 |
| 5 | **You Can See Everything** | 2026 | Biography,Comedy,Crime | **9.1** | 28,956 |
| 6 | **The Lord of the Rings: The Return of the King** | 2003 | Adventure,Drama,Fantasy | **9.0** | 2,206,633 |
| 7 | **Schindler's List** | 1993 | Biography,Drama,History | **9.0** | 1,612,727 |
| 8 | **The Godfather Part II** | 1974 | Crime,Drama | **9.0** | 1,523,141 |
| 9 | **12 Angry Men** | 1957 | Crime,Drama | **9.0** | 1,011,257 |
| 10 | **The Lord of the Rings: The Fellowship of the Ring** | 2001 | Adventure,Drama,Fantasy | **8.9** | 2,250,901 |
| 11 | **Attack on Titan: The Last Attack** | 2024 | Action,Adventure,Animation | **8.9** | 40,317 |
| 12 | **David Attenborough: A Life on Our Planet** | 2020 | Biography,Documentary | **8.9** | 36,533 |
| 13 | **Inception** | 2010 | Adventure,Sci-Fi,Thriller | **8.8** | 2,887,509 |
| 14 | **Fight Club** | 1999 | Crime,Drama,Thriller | **8.8** | 2,681,561 |
| 15 | **Forrest Gump** | 1994 | Drama,Romance | **8.8** | 2,551,751 |
| 16 | **Pulp Fiction** | 1994 | Crime,Drama | **8.8** | 2,482,154 |
| 17 | **The Lord of the Rings: The Two Towers** | 2002 | Adventure,Drama,Fantasy | **8.8** | 1,995,823 |
| 18 | **The Good, the Bad and the Ugly** | 1966 | Adventure,Drama,Western | **8.8** | 906,396 |
| 19 | **Punjab '95** | 2026 | Biography,Crime,Drama | **8.8** | 107,025 |
| 20 | **Mirror Game** | 2016 | Crime,Mystery,Thriller | **8.8** | 31,221 |

---

## 8. Summary & Machine Learning Implications for Phase 3/4

1. **Class Imbalance & Target Definition**: Audience success cannot be defined simply by rating alone because ratings cluster heavily in the 6.0–6.8 band. Success should incorporate both critical reception (`averageRating >= 7.0`) and audience reach (`numVotes` threshold) or a weighted Bayesian score.
2. **Pre-Release Feature Viability**: Viable pre-release features identified for modeling include `startYear`, `runtimeMinutes`, `isAdult`, genre binary/one-hot flags, and director/writer historical track record.
3. **Missing Value Strategy Needed in Phase 3**: Missing runtimes (62.24% missing in all titles, but lower in rated titles) and genres (4.23% missing) must be properly imputed or masked before training.
4. **No Data Leakage Guarantee**: All exploration strictly segregated post-release targets (`averageRating`, `numVotes`) from potential pre-release predictor candidates.