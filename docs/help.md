doubletdetection 4.3.0.post1-r1

TAFFISH wrapper for DoubletDetection 4.3.0.post1, the Python package for
identifying single-cell RNA-seq doublets from raw count matrices.

TAFFISH wrapper usage:
  taf-doubletdetection --help
  taf-doubletdetection --version
  taf-doubletdetection -- --help
  taf-doubletdetection doubletdetection-run --help
  taf-doubletdetection python analysis.py

Default command:
  doubletdetection-run

Examples:
  taf-doubletdetection -- --help

  taf-doubletdetection python -m pip show doubletdetection

  taf-doubletdetection -- \
    --h5ad sample.raw.h5ad \
    --layer counts \
    --outdir doubletdetection-out \
    --prefix sample1 \
    --clustering-algorithm leiden \
    --n-iters 10 \
    --n-jobs 4

  taf-doubletdetection doubletdetection-run \
    --h5ad sample.raw.h5ad \
    --outdir doubletdetection-out \
    --prefix sample1

Included runtime:
  DoubletDetection 4.3.0.post1
  Python 3.12
  AnnData, Scanpy, NumPy, SciPy, pandas, scikit-learn, matplotlib,
  PhenoGraph, tqdm, and the inherited taf-scrnaseq-python runtime.
  The helper supports the leiden and phenograph clustering backends.

Helper inputs:
  --h5ad FILE
    AnnData input. By default doubletdetection-run uses adata.X.

  --h5ad FILE --layer NAME
    Use a named AnnData layer, commonly a raw counts layer.

  --h5ad FILE --use-raw
    Use adata.raw.X.

  --matrix-tsv FILE
    Dense TSV matrix with cells as rows, genes as columns, and cell IDs in the
    first column.

Helper outputs:
  <prefix>.doublet_scores.tsv
    cell_id, doubletdetection_score, predicted_doublet,
    doubletdetection_label, and voting_average when available.

  <prefix>.annotated.h5ad
    Input AnnData annotated with DoubletDetection columns in obs, unless
    --no-h5ad is used.

  <prefix>.convergence.png
    Convergence plot, unless --no-plot is used.

  <prefix>.threshold.png
    Threshold grid plot, unless --no-plot is used.

  versions.tsv
    Key package versions.

  run.manifest.json
    Input source, dimensions, and key parameters.

Input boundary:
  DoubletDetection expects raw, unnormalized UMI counts. Do not feed
  log-normalized expression values unless you intentionally take responsibility
  for that deviation. For multi-sample data, run doublet detection per sample
  when possible.

Upstream boundary:
  The upstream project is JonathanShor/DoubletDetection. This app follows
  GitHub tag v4.3.0.post1 and PyPI doubletdetection==4.3.0.post1. The .post1
  suffix is part of the official hotfix release and is intentionally retained.
  The upstream louvain backend is not exposed by the r1 helper because the
  current louvain PyPI package does not have a Python 3.12 wheel and would
  conflict with the shared Scanpy/Leiden igraph stack.

Command-mode notes:
  taf-doubletdetection --help shows this TAFFISH help.
  taf-doubletdetection -- --help passes --help to the default
  doubletdetection-run helper.
  taf-doubletdetection doubletdetection-run --help runs the helper explicitly.
  taf-doubletdetection python script.py runs custom Python code in the same
  pinned DoubletDetection runtime.

Not included in r1:
  a full doublet-review workflow
  automatic per-sample splitting
  barcode whitelist handling
  downstream cell filtering decisions

Smoke:
  Smoke is offline and self-contained. It checks DoubletDetection
  version/imports/help, then generates a tiny local h5ad, runs
  doubletdetection-run, and checks score TSV, annotated h5ad, convergence plot,
  threshold plot, versions TSV, and manifest outputs.
