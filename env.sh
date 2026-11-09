#!/usr/bin/env bash
# MediaMind project-local environment. Source this after activating .venv:
#   source /media/omkar/Storage/MediaMind/.venv/bin/activate
# (the venv activate script sources this file automatically)

if [ -n "${BASH_SOURCE[0]:-}" ]; then
  MEDIAMIND_HOME="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
else
  MEDIAMIND_HOME="/media/omkar/Storage/MediaMind"
fi
export MEDIAMIND_HOME
export PYTHONPATH="$MEDIAMIND_HOME:${PYTHONPATH:-}"

# Java 21 detection: prefer Storage tools if present, otherwise fall back to system Java 21 / default-java
if [ -d "/media/omkar/Storage/tools/jdk-21" ]; then
  export JAVA_HOME="/media/omkar/Storage/tools/jdk-21"
elif [ -d "/usr/lib/jvm/java-21-openjdk-amd64" ]; then
  export JAVA_HOME="/usr/lib/jvm/java-21-openjdk-amd64"
elif [ -d "/usr/lib/jvm/default-java" ]; then
  export JAVA_HOME="/usr/lib/jvm/default-java"
fi

export SPARK_HOME="$MEDIAMIND_HOME/.venv/lib/python3.11/site-packages/pyspark"
if [ -n "${JAVA_HOME:-}" ]; then
  export PATH="$JAVA_HOME/bin:$SPARK_HOME/bin:$MEDIAMIND_HOME/.venv/bin:$PATH"
else
  export PATH="$SPARK_HOME/bin:$MEDIAMIND_HOME/.venv/bin:$PATH"
fi

# Ensure Spark driver/executors bind locally to loopback (avoids UnknownHostException on unresolvable hostnames)
export SPARK_LOCAL_IP="127.0.0.1"

# Keep every temporary/cache file on Media Storage, never on the root partition
export TMPDIR="$MEDIAMIND_HOME/temp"
export TEMP="$TMPDIR"
export TMP="$TMPDIR"
export XDG_CACHE_HOME="$MEDIAMIND_HOME/temp/cache"
export PIP_CACHE_DIR="$MEDIAMIND_HOME/temp/pip-cache"
export MPLCONFIGDIR="$MEDIAMIND_HOME/temp/cache/matplotlib"

# Spark local mode: driver/JVM files stay inside the project
export SPARK_LOCAL_DIRS="$MEDIAMIND_HOME/temp/spark-local"
export SPARK_WORKER_DIR="$MEDIAMIND_HOME/temp/spark-worker"
export SPARK_LOG_DIR="$MEDIAMIND_HOME/logs/spark"
export PYSPARK_PYTHON="$MEDIAMIND_HOME/.venv/bin/python"
export PYSPARK_DRIVER_PYTHON="$MEDIAMIND_HOME/.venv/bin/python"

# Jupyter / IPython stay project-local
export JUPYTER_CONFIG_DIR="$MEDIAMIND_HOME/.jupyter"
export JUPYTER_DATA_DIR="$MEDIAMIND_HOME/.local/share/jupyter"
export JUPYTER_RUNTIME_DIR="$MEDIAMIND_HOME/temp/jupyter-runtime"
export IPYTHONDIR="$MEDIAMIND_HOME/.ipython"

mkdir -p "$TMPDIR" "$SPARK_LOCAL_DIRS" "$SPARK_WORKER_DIR" "$SPARK_LOG_DIR" \
         "$PIP_CACHE_DIR" "$XDG_CACHE_HOME" "$JUPYTER_RUNTIME_DIR" "$MPLCONFIGDIR"

cd "$MEDIAMIND_HOME" 2>/dev/null || true
