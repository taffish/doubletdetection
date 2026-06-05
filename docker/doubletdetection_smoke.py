#!/usr/bin/env python3
"""Offline smoke fixture for the TAFFISH DoubletDetection runtime."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd


def make_counts() -> ad.AnnData:
    rng = np.random.default_rng(23)
    genes = [f"Gene{i:02d}" for i in range(60)]
    lam_a = np.concatenate([np.full(18, 6.0), np.full(18, 0.5), np.full(24, 1.1)])
    lam_b = np.concatenate([np.full(18, 0.5), np.full(18, 6.0), np.full(24, 1.1)])
    cells_a = rng.poisson(lam_a, size=(48, len(genes))).astype(np.float32)
    cells_b = rng.poisson(lam_b, size=(48, len(genes))).astype(np.float32)
    doublets = cells_a[:12] + cells_b[:12]
    counts = np.vstack([cells_a, cells_b, doublets]).astype(np.float32)
    obs = pd.DataFrame(index=[f"cell_{i:03d}" for i in range(counts.shape[0])])
    var = pd.DataFrame(index=genes)
    return ad.AnnData(X=counts, obs=obs, var=var)


def main() -> None:
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/taf-doubletdetection-smoke")
    outdir.mkdir(parents=True, exist_ok=True)
    input_h5ad = outdir / "smoke_input.h5ad"
    make_counts().write_h5ad(input_h5ad)

    subprocess.run(
        [
            "doubletdetection-run",
            "--h5ad",
            str(input_h5ad),
            "--outdir",
            str(outdir),
            "--prefix",
            "doubletdetection",
            "--clustering-algorithm",
            "leiden",
            "--n-iters",
            "2",
            "--n-components",
            "5",
            "--n-top-var-genes",
            "0",
            "--standard-scaling",
            "--p-thresh",
            "1e-16",
            "--voter-thresh",
            "0.5",
            "--random-state",
            "7",
            "--n-jobs",
            "1",
            "--quiet",
        ],
        check=True,
    )

    scores = pd.read_csv(outdir / "doubletdetection.doublet_scores.tsv", sep="\t")
    assert {"cell_id", "doubletdetection_score", "predicted_doublet"}.issubset(scores.columns)
    assert len(scores) == 108
    assert np.isfinite(scores["doubletdetection_score"]).all()
    assert (outdir / "doubletdetection.annotated.h5ad").stat().st_size > 0
    assert (outdir / "doubletdetection.convergence.png").stat().st_size > 0
    assert (outdir / "doubletdetection.threshold.png").stat().st_size > 0
    assert "doubletdetection" in (outdir / "versions.tsv").read_text()
    assert "doubletdetection_version" in (outdir / "run.manifest.json").read_text()
    print("doubletdetection smoke ok")


if __name__ == "__main__":
    main()
