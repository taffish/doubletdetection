#!/usr/bin/env python3
"""Small TAFFISH command-line helper for DoubletDetection.

DoubletDetection is primarily a Python API package. This helper provides a
stable file-in/file-out path for TAFFISH flows while leaving the full upstream
API available through `taf-doubletdetection python ...`.
"""

from __future__ import annotations

import argparse
import importlib.metadata as md
import json
from pathlib import Path

import anndata as ad
import matplotlib

matplotlib.use("Agg")

import numpy as np
import pandas as pd
import scanpy as sc
import scipy.sparse as sp

import doubletdetection
import doubletdetection.plot


def version_of(package: str) -> str:
    try:
        return md.version(package)
    except md.PackageNotFoundError:
        return "NA"


def existing_file(value: str) -> Path:
    path = Path(value)
    if not path.exists():
        raise argparse.ArgumentTypeError(f"file does not exist: {value}")
    return path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run DoubletDetection doublet detection on an h5ad file or a cell-by-gene TSV matrix."
    )
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument("--h5ad", type=existing_file, help="Input AnnData h5ad file.")
    input_group.add_argument(
        "--matrix-tsv",
        type=existing_file,
        help="Input dense TSV matrix with cells as rows, genes as columns, and cell IDs in the first column.",
    )
    parser.add_argument("--layer", help="AnnData layer to use instead of X.")
    parser.add_argument("--use-raw", action="store_true", help="Use adata.raw.X for h5ad input.")
    parser.add_argument("--outdir", required=True, help="Output directory.")
    parser.add_argument("--prefix", default="doubletdetection", help="Output filename prefix.")
    parser.add_argument("--boost-rate", type=float, default=0.25)
    parser.add_argument("--n-components", type=int, default=30)
    parser.add_argument("--n-top-var-genes", type=int, default=10000)
    parser.add_argument("--replace", action="store_true")
    parser.add_argument(
        "--clustering-algorithm",
        choices=["phenograph", "leiden"],
        default="leiden",
        help="Clustering backend for BoostClassifier. The helper default follows the Scanpy-backed v4.x tutorial.",
    )
    parser.add_argument("--n-iters", type=int, default=10)
    parser.add_argument("--pseudocount", type=float, default=0.1)
    parser.add_argument("--random-state", type=int, default=0)
    parser.add_argument("--standard-scaling", action="store_true")
    parser.add_argument("--n-jobs", type=int, default=1)
    parser.add_argument("--p-thresh", type=float, default=1e-16)
    parser.add_argument("--voter-thresh", type=float, default=0.5)
    parser.add_argument("--no-plot", action="store_true", help="Do not write convergence and threshold PNG plots.")
    parser.add_argument("--no-h5ad", action="store_true", help="Do not write the annotated h5ad output.")
    parser.add_argument("--quiet", action="store_true", help="Reduce DoubletDetection progress output.")
    return parser


def load_input(args: argparse.Namespace) -> tuple[ad.AnnData, object, str]:
    if args.h5ad is not None:
        adata = sc.read_h5ad(args.h5ad)
        if args.use_raw:
            if adata.raw is None:
                raise SystemExit("--use-raw was requested, but the h5ad file has no adata.raw")
            counts = adata.raw.X
            source = "h5ad.raw"
        elif args.layer:
            if args.layer not in adata.layers:
                raise SystemExit(f"layer not found in h5ad: {args.layer}")
            counts = adata.layers[args.layer]
            source = f"h5ad.layer:{args.layer}"
        else:
            counts = adata.X
            source = "h5ad.X"
        return adata, counts, source

    matrix = pd.read_csv(args.matrix_tsv, sep="\t", index_col=0)
    if matrix.empty:
        raise SystemExit("matrix-tsv input is empty")
    adata = ad.AnnData(
        X=matrix.to_numpy(dtype=np.float32),
        obs=pd.DataFrame(index=matrix.index.astype(str)),
        var=pd.DataFrame(index=matrix.columns.astype(str)),
    )
    return adata, adata.X, "matrix-tsv"


def validate_counts(counts: object) -> object:
    if sp.issparse(counts):
        matrix = counts.tocsr()
        if matrix.shape[0] == 0 or matrix.shape[1] == 0:
            raise SystemExit("counts matrix has zero cells or zero genes")
        if matrix.data.size and np.nanmin(matrix.data) < 0:
            raise SystemExit("counts matrix contains negative values")
        return matrix

    matrix = np.asarray(counts)
    if matrix.ndim != 2 or matrix.shape[0] == 0 or matrix.shape[1] == 0:
        raise SystemExit("counts matrix must be two-dimensional with at least one cell and one gene")
    if np.nanmin(matrix) < 0:
        raise SystemExit("counts matrix contains negative values")
    return matrix.astype(np.float32, copy=False)


def write_tsv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, sep="\t", index=False)


def optional_vector(value: object, expected_len: int) -> np.ndarray | None:
    if value is None:
        return None
    arr = np.asarray(value)
    if arr.ndim == 1 and arr.shape[0] == expected_len:
        return arr
    return None


def run(args: argparse.Namespace) -> int:
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    adata, counts_raw, input_source = load_input(args)
    counts = validate_counts(counts_raw)

    clf = doubletdetection.BoostClassifier(
        boost_rate=args.boost_rate,
        n_components=args.n_components,
        n_top_var_genes=args.n_top_var_genes,
        replace=args.replace,
        clustering_algorithm=args.clustering_algorithm,
        n_iters=args.n_iters,
        pseudocount=args.pseudocount,
        random_state=args.random_state,
        verbose=not args.quiet,
        standard_scaling=args.standard_scaling,
        n_jobs=args.n_jobs,
    )
    labels = clf.fit(counts).predict(p_thresh=args.p_thresh, voter_thresh=args.voter_thresh)
    scores = clf.doublet_score()

    score_table = pd.DataFrame(
        {
            "cell_id": adata.obs_names.astype(str),
            "doubletdetection_score": np.asarray(scores, dtype=float),
            "predicted_doublet": np.asarray(labels, dtype=int).astype(bool),
            "doubletdetection_label": np.asarray(labels, dtype=int),
        }
    )
    voting_average = optional_vector(getattr(clf, "voting_average_", None), adata.n_obs)
    if voting_average is not None:
        score_table["voting_average"] = voting_average.astype(float)
    suggested_cutoff = getattr(clf, "suggested_score_cutoff_", None)
    if suggested_cutoff is not None:
        score_table["suggested_score_cutoff"] = float(suggested_cutoff)
    write_tsv(score_table, outdir / f"{args.prefix}.doublet_scores.tsv")

    adata.obs["doubletdetection_score"] = score_table["doubletdetection_score"].to_numpy()
    adata.obs["doubletdetection_predicted_doublet"] = score_table["predicted_doublet"].to_numpy()
    adata.obs["doubletdetection_label"] = score_table["doubletdetection_label"].to_numpy()
    if "voting_average" in score_table.columns:
        adata.obs["doubletdetection_voting_average"] = score_table["voting_average"].to_numpy()
    if not args.no_h5ad:
        adata.write_h5ad(outdir / f"{args.prefix}.annotated.h5ad")

    if not args.no_plot:
        doubletdetection.plot.convergence(
            clf,
            show=False,
            save=str(outdir / f"{args.prefix}.convergence.png"),
            p_thresh=args.p_thresh,
            voter_thresh=args.voter_thresh,
        )
        doubletdetection.plot.threshold(
            clf,
            show=False,
            save=str(outdir / f"{args.prefix}.threshold.png"),
            p_step=10,
        )

    versions = pd.DataFrame(
        [
            ("doubletdetection", version_of("doubletdetection")),
            ("anndata", version_of("anndata")),
            ("matplotlib", version_of("matplotlib")),
            ("numpy", version_of("numpy")),
            ("pandas", version_of("pandas")),
            ("phenograph", version_of("PhenoGraph")),
            ("scanpy", version_of("scanpy")),
            ("scikit-learn", version_of("scikit-learn")),
            ("scipy", version_of("scipy")),
            ("tqdm", version_of("tqdm")),
        ],
        columns=["component", "version"],
    )
    write_tsv(versions, outdir / "versions.tsv")

    manifest = {
        "app": "doubletdetection",
        "doubletdetection_version": version_of("doubletdetection"),
        "input_source": input_source,
        "cells": int(adata.n_obs),
        "genes": int(adata.n_vars),
        "prefix": args.prefix,
        "boost_rate": args.boost_rate,
        "n_components": args.n_components,
        "n_top_var_genes": args.n_top_var_genes,
        "replace": args.replace,
        "clustering_algorithm": args.clustering_algorithm,
        "n_iters": args.n_iters,
        "pseudocount": args.pseudocount,
        "random_state": args.random_state,
        "standard_scaling": args.standard_scaling,
        "n_jobs": args.n_jobs,
        "p_thresh": args.p_thresh,
        "voter_thresh": args.voter_thresh,
    }
    (outdir / "run.manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return 0


def main() -> None:
    args = build_parser().parse_args()
    raise SystemExit(run(args))


if __name__ == "__main__":
    main()
