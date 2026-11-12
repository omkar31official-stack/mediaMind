"""MediaMind development environment verification.

Run with:
    source /media/omkar/Storage/MediaMind/.venv/bin/activate
    python tests/test_environment.py
"""

from __future__ import annotations

import importlib.metadata as md
import os
import platform
import shutil
import subprocess
import sys
import traceback
from pathlib import Path

ROOT = Path(os.environ.get("MEDIAMIND_HOME", Path(__file__).resolve().parents[1])).resolve()
VENV = ROOT / ".venv"
TEMP = ROOT / "temp"


def resolve_java_home() -> Path:
    env_val = os.environ.get("JAVA_HOME")
    if env_val and Path(env_val).is_dir():
        return Path(env_val).resolve()
    for candidate in [
        Path("/media/omkar/Storage/tools/jdk-21"),
        Path("/usr/lib/jvm/java-21-openjdk-amd64"),
        Path("/usr/lib/jvm/default-java"),
    ]:
        if candidate.is_dir():
            return candidate.resolve()
    java_which = shutil.which("java")
    if java_which:
        return Path(java_which).resolve().parents[1]
    return Path("/media/omkar/Storage/tools/jdk-21")


JAVA_HOME = resolve_java_home()
os.environ["JAVA_HOME"] = str(JAVA_HOME)
java_bin = str(JAVA_HOME / "bin")
if java_bin not in os.environ.get("PATH", ""):
    os.environ["PATH"] = f"{java_bin}:{os.environ.get('PATH', '')}"

os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)
os.environ.setdefault("TMPDIR", str(TEMP))

results: list[tuple[str, bool, str]] = []


def check(name: str, fn) -> None:
    try:
        detail = fn()
        results.append((name, True, str(detail)))
        print(f"[PASS] {name}: {detail}")
    except Exception as exc:  # noqa: BLE001
        results.append((name, False, repr(exc)))
        print(f"[FAIL] {name}: {exc!r}")
        traceback.print_exc()


def test_python() -> str:
    assert sys.version_info[:2] == (3, 11), f"expected Python 3.11, got {sys.version}"
    assert Path(sys.executable).parent.parent.resolve() == VENV.resolve(), sys.executable
    return f"{platform.python_version()} at {sys.executable}"


def test_venv() -> str:
    assert sys.prefix != sys.base_prefix, "not running inside a virtual environment"
    assert Path(sys.prefix).resolve() == VENV.resolve(), sys.prefix
    return sys.prefix


def test_java() -> str:
    java = JAVA_HOME / "bin" / "java"
    if not java.is_file():
        java_which = shutil.which("java")
        if java_which:
            java = Path(java_which)
    assert java.is_file(), f"java not found at {java} (JAVA_HOME={JAVA_HOME})"
    out = subprocess.run(
        [str(java), "-version"], capture_output=True, text=True, check=True
    )
    version_line = (out.stderr or out.stdout).splitlines()[0]
    major = version_line.split('"')[1].split(".")[0]
    assert int(major) in (17, 21), f"unsupported Java major version: {major}"
    return version_line


def test_package_versions() -> str:
    expected = {
        "pyspark": "4.0.5",
        "pandas": "2.2.3",
        "numpy": "1.26.4",
        "scikit-learn": "1.5.2",
        "matplotlib": "3.9.2",
        "seaborn": "0.13.2",
        "plotly": "5.24.1",
        "streamlit": "1.40.2",
        "joblib": "1.4.2",
        "pyarrow": "17.0.0",
        "notebook": "7.2.2",
    }
    actual = {pkg: md.version(pkg) for pkg in expected}
    for pkg, want in expected.items():
        assert actual[pkg] == want, f"{pkg}: expected {want}, got {actual[pkg]}"
    return ", ".join(f"{k} {v}" for k, v in actual.items())


def test_imports() -> str:
    import joblib  # noqa: F401
    import matplotlib  # noqa: F401
    import numpy  # noqa: F401
    import pandas  # noqa: F401
    import plotly  # noqa: F401
    import pyarrow  # noqa: F401
    import seaborn  # noqa: F401
    import sklearn  # noqa: F401
    import streamlit  # noqa: F401

    matplotlib.use("Agg")
    return "pyspark, pandas, numpy, sklearn, matplotlib, seaborn, plotly, streamlit, joblib, pyarrow"


def test_pandas_numpy() -> str:
    import numpy as np
    import pandas as pd

    frame = pd.DataFrame({"genre": ["Drama", "Comedy", "Drama"], "score": [7.0, 8.0, 9.0]})
    means = frame.groupby("genre")["score"].mean()
    assert means["Drama"] == 8.0
    assert float(np.mean(frame["score"])) == 8.0
    return f"pandas {pd.__version__}, numpy {np.__version__}, groupby/mean OK"


def test_matplotlib() -> str:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out = TEMP / "matplotlib_test.png"
    fig, ax = plt.subplots()
    ax.plot([1, 2, 3], [1, 4, 9])
    fig.savefig(out, dpi=80)
    plt.close(fig)
    assert out.is_file() and out.stat().st_size > 0
    return f"saved {out} ({out.stat().st_size} bytes)"


def test_plotly() -> str:
    import plotly.graph_objects as go

    out = TEMP / "plotly_test.html"
    fig = go.Figure([go.Bar(x=["A", "B"], y=[3, 5])])
    fig.write_html(out)
    assert out.is_file() and out.stat().st_size > 0
    return f"saved {out} ({out.stat().st_size} bytes)"


def test_pyarrow() -> str:
    import pandas as pd
    import pyarrow as pa
    import pyarrow.parquet as pq

    out = TEMP / "pyarrow_test.parquet"
    table = pa.Table.from_pandas(pd.DataFrame({"x": [1, 2, 3]}))
    pq.write_table(table, out)
    assert pq.read_table(out).num_rows == 3
    out.unlink()
    return f"pyarrow {pa.__version__}, parquet write/read OK"


def test_jupyter_cli() -> str:
    out = subprocess.run(
        [str(VENV / "bin" / "jupyter"), "--version"],
        capture_output=True, text=True, check=True,
        env={**os.environ, "JUPYTER_CONFIG_DIR": str(ROOT / ".jupyter")},
    )
    line = out.stdout.splitlines()[0] if out.stdout else "jupyter --version OK"
    return line


def run_spark_checks() -> None:
    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")

    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F

    spark = (
        SparkSession.builder.appName("MediaMindEnvCheck")
        .master("local[2]")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.driver.memory", "2g")
        .config("spark.local.dir", str(TEMP / "spark-local"))
        .config("spark.sql.warehouse.dir", str(TEMP / "spark-warehouse"))
        .config("spark.driver.extraJavaOptions", f"-Djava.io.tmpdir={TEMP}")
        .config("spark.executor.extraJavaOptions", f"-Djava.io.tmpdir={TEMP}")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    try:
        spark.sparkContext.setLogLevel("WARN")

        def test_session() -> str:
            java_version = spark.sparkContext._jvm.java.lang.System.getProperty("java.version")
            return f"Spark {spark.version}, Java {java_version}, master {spark.sparkContext.master}"

        def test_dataframe() -> str:
            rows = [
                ("Drama", 2023, 7.5, 120),
                ("Comedy", 2023, 6.8, 95),
                ("Drama", 2024, 8.2, 130),
                ("Action", 2024, 7.9, 110),
            ]
            df = spark.createDataFrame(rows, ["genre", "year", "rating", "votes"])
            assert df.count() == 4
            filtered = df.filter(F.col("rating") >= 7.5)
            assert filtered.count() == 3
            grouped = (
                df.groupBy("genre")
                .agg(F.round(F.avg("rating"), 2).alias("avg_rating"), F.sum("votes").alias("votes"))
                .orderBy("genre")
                .collect()
            )
            assert len(grouped) == 3
            return f"rows={df.count()}, filtered={filtered.count()}, groups={len(grouped)}"

        def test_sql() -> str:
            rows = [("Drama", 7.5), ("Comedy", 6.8), ("Drama", 8.2)]
            spark.createDataFrame(rows, ["genre", "rating"]).createOrReplaceTempView("media_tmp")
            out = spark.sql(
                "SELECT genre, ROUND(AVG(rating), 2) AS avg_rating "
                "FROM media_tmp GROUP BY genre ORDER BY avg_rating DESC"
            ).collect()
            assert out[0]["genre"] == "Drama"
            assert out[0]["avg_rating"] == 7.85
            return f"Spark SQL returned {len(out)} rows; top={out[0]['genre']} {out[0]['avg_rating']}"

        def test_parquet_roundtrip() -> str:
            path = TEMP / "spark_test_parquet"
            rows = [(1, "a"), (2, "b"), (3, "c")]
            spark.createDataFrame(rows, ["id", "label"]).write.mode("overwrite").parquet(str(path))
            back = spark.read.parquet(str(path))
            assert back.count() == 3 and back.columns == ["id", "label"]
            return f"Spark parquet round-trip OK at {path}"

        check("SparkSession startup", test_session)
        check("Spark DataFrame operations", test_dataframe)
        check("Spark SQL query", test_sql)
        check("Spark parquet round-trip", test_parquet_roundtrip)
    finally:
        spark.stop()
        warehouse = TEMP / "spark-warehouse"
        if warehouse.exists():
            shutil.rmtree(warehouse, ignore_errors=True)


def test_temp_locations() -> str:
    tmp = Path(os.environ.get("TMPDIR", "")).resolve()
    assert tmp.is_relative_to(TEMP.resolve()), f"TMPDIR is not on Media Storage: {tmp}"
    return f"TMPDIR={tmp}"


def main() -> int:
    print(f"MediaMind environment check - project root: {ROOT}\n")
    check("Python version + interpreter", test_python)
    check("Virtual environment", test_venv)
    check("Temp/cache location on Media Storage", test_temp_locations)
    check("Java (JDK 21)", test_java)
    check("Package versions", test_package_versions)
    check("Library imports", test_imports)
    check("Pandas + NumPy", test_pandas_numpy)
    check("Matplotlib", test_matplotlib)
    check("Plotly", test_plotly)
    check("PyArrow", test_pyarrow)
    check("Jupyter CLI", test_jupyter_cli)
    run_spark_checks()

    passed = sum(1 for _, ok, _ in results if ok)
    failed = len(results) - passed
    print(f"\nSummary: {passed} passed, {failed} failed")
    if failed:
        print("Failed checks:")
        for name, ok, detail in results:
            if not ok:
                print(f"  - {name}: {detail}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
