"""Clinical Trial Data Explorer — Flask web app for SAS Consulting repository.

Provides a web interface to browse ADaM and SDTM clinical trial datasets,
view dataset metadata, and compare base vs. modified datasets.
"""

import os
import glob
import json

import pandas as pd
import pyreadstat
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(REPO_ROOT, "data")
LIBRARIES = {
    "adam": os.path.join(DATA_DIR, "adam"),
    "adam_mod": os.path.join(DATA_DIR, "adam", "mod_01"),
    "sdtm": os.path.join(DATA_DIR, "sdtm"),
}


def _get_datasets(library_path):
    files = sorted(glob.glob(os.path.join(library_path, "*.sas7bdat")))
    datasets = []
    for f in files:
        name = os.path.splitext(os.path.basename(f))[0]
        try:
            try:
                _, meta = pyreadstat.read_sas7bdat(f, metadataonly=True)
            except UnicodeDecodeError:
                _, meta = pyreadstat.read_sas7bdat(f, metadataonly=True, encoding="latin1")
            datasets.append({
                "name": name,
                "num_vars": meta.number_columns,
                "num_obs": meta.number_rows,
                "file": os.path.basename(f),
            })
        except Exception as e:
            datasets.append({
                "name": name,
                "num_vars": 0,
                "num_obs": 0,
                "file": os.path.basename(f),
                "error": str(e),
            })
    return datasets


def _read_dataset(library_path, dataset_name, max_rows=200):
    filepath = os.path.join(library_path, f"{dataset_name}.sas7bdat")
    if not os.path.exists(filepath):
        return None, None
    try:
        df, meta = pyreadstat.read_sas7bdat(filepath)
    except UnicodeDecodeError:
        df, meta = pyreadstat.read_sas7bdat(filepath, encoding="latin1")
    return df.head(max_rows), meta


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/libraries")
def api_libraries():
    result = {}
    for lib_name, lib_path in LIBRARIES.items():
        if os.path.isdir(lib_path):
            result[lib_name] = _get_datasets(lib_path)
    return jsonify(result)


@app.route("/api/dataset/<library>/<dataset>")
def api_dataset(library, dataset):
    lib_path = LIBRARIES.get(library)
    if not lib_path:
        return jsonify({"error": f"Unknown library: {library}"}), 404

    max_rows = request.args.get("limit", 200, type=int)
    df, meta = _read_dataset(lib_path, dataset, max_rows)
    if df is None:
        return jsonify({"error": f"Dataset not found: {dataset}"}), 404

    columns = []
    for i, col in enumerate(df.columns):
        col_info = {
            "name": col,
            "type": str(df[col].dtype),
        }
        if meta.column_labels and i < len(meta.column_labels):
            col_info["label"] = meta.column_labels[i]
        columns.append(col_info)

    for col in df.select_dtypes(include=["datetime64"]).columns:
        df[col] = df[col].astype(str)

    return jsonify({
        "library": library,
        "dataset": dataset,
        "num_obs": meta.number_rows,
        "num_vars": meta.number_columns,
        "columns": columns,
        "data": df.fillna("").values.tolist(),
        "showing": len(df),
    })


@app.route("/api/compare/<dataset>")
def api_compare(dataset):
    adam_path = LIBRARIES["adam"]
    mod_path = LIBRARIES["adam_mod"]

    base_df, _ = _read_dataset(adam_path, dataset)
    mod_df, _ = _read_dataset(mod_path, dataset)

    if base_df is None:
        return jsonify({"error": f"Base dataset not found: {dataset}"}), 404
    if mod_df is None:
        return jsonify({"error": f"Modified dataset not found: {dataset}"}), 404

    base_vars = set(base_df.columns)
    mod_vars = set(mod_df.columns)

    return jsonify({
        "dataset": dataset,
        "base_obs": len(base_df),
        "mod_obs": len(mod_df),
        "base_vars": len(base_vars),
        "mod_vars": len(mod_vars),
        "vars_only_in_base": sorted(base_vars - mod_vars),
        "vars_only_in_mod": sorted(mod_vars - base_vars),
        "vars_in_both": sorted(base_vars & mod_vars),
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
