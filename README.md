# MediaMind

Apache Spark-based Big Data Analytics and Classification System for Media Success Prediction.

This repository currently contains only the verified development environment. The
application itself has not been implemented yet.

## Location

Everything (source, virtual environment, datasets, models, Spark temp files,
Jupyter runtime, logs) lives on the Media Storage partition:

```
/media/omkar/Storage/MediaMind
```

## Stack

| Component | Version |
|---|---|
| Python | 3.11.18 |
| Java (JDK 21) | 21.0.12.1 |
| PySpark / Apache Spark | 4.0.5 |
| pandas | 2.2.3 |
| NumPy | 1.26.4 |
| scikit-learn | 1.5.2 |
| PyArrow | 17.0.0 |
| Streamlit | 1.40.2 |
| Jupyter / Notebook | 1.1.1 / 7.2.2 |

Full transitive lock: `requirements-lock.txt`.

## Activate

```bash
source /media/omkar/Storage/MediaMind/.venv/bin/activate
```

The venv activation automatically sources `env.sh`, which configures `JAVA_HOME`,
`TMPDIR`, `SPARK_LOCAL_DIRS`, pip cache, and Jupyter directories on Media Storage.

## Jupyter

```bash
cd /media/omkar/Storage/MediaMind
jupyter notebook --ip=127.0.0.1 --port=8888
```

## Streamlit

```bash
cd /media/omkar/Storage/MediaMind
streamlit run dashboard/app.py
```

## Verify the environment

```bash
source /media/omkar/Storage/MediaMind/.venv/bin/activate
python tests/test_environment.py
```

## Directory layout

```
data/raw/          raw datasets
data/processed/    cleaned/feature datasets
notebooks/         Jupyter notebooks
src/ingestion/     data ingestion code
src/preprocessing/ cleaning and feature engineering
src/analysis/      Spark analytics
src/models/        model training
src/prediction/    inference code
dashboard/         Streamlit app
models/            trained models/checkpoints
reports/           generated reports/figures
tests/             tests
docs/              documentation
logs/              application + Spark logs
temp/              Spark local dirs, caches, scratch files
```
