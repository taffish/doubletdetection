# doubletdetection

TAFFISH wrapper for DoubletDetection 4.3.0.post1, the Python package for
identifying likely doublets in single-cell RNA-seq count matrices.

## Package Identity

- name: `doubletdetection`
- command: `taf-doubletdetection`
- kind: `tool`
- TAFFISH version: `4.3.0.post1-r1`
- container image: `ghcr.io/taffish/doubletdetection:4.3.0.post1-r1`
- upstream package: PyPI `doubletdetection==4.3.0.post1`
- upstream source repository: `JonathanShor/DoubletDetection`
- upstream release tag: `v4.3.0.post1`
- runtime: Python 3.12 with DoubletDetection 4.3.0.post1
- base runtime: `ghcr.io/taffish/scrnaseq-python:0.1.0-r1`
- app license: Apache-2.0
- upstream license: MIT

## Why There Is A Helper Command

DoubletDetection is primarily a Python API package rather than a multi-command
upstream CLI. The upstream usage pattern is:

```python
import doubletdetection
clf = doubletdetection.BoostClassifier()
labels = clf.fit(raw_counts).predict()
scores = clf.doublet_score()
```

This app keeps the full Python API available through command mode, and adds one
small TAFFISH helper command, `doubletdetection-run`, for common file-in/file-out
use in flows. The helper does not replace the upstream API; it provides a stable
h5ad or TSV input path, score table output, optional annotated h5ad output,
plots, version table, and manifest.

## Usage

Show TAFFISH package help:

```sh
taf-doubletdetection --help
```

Show the helper help:

```sh
taf-doubletdetection -- --help
taf-doubletdetection doubletdetection-run --help
```

Check the packaged upstream version:

```sh
taf-doubletdetection python -m pip show doubletdetection
```

Run DoubletDetection on an AnnData file. Use raw count data in `.X`, `.raw`, or
a named layer; DoubletDetection is not intended for log-normalized expression
values.

```sh
taf-doubletdetection -- \
  --h5ad sample.raw.h5ad \
  --layer counts \
  --outdir doubletdetection-out \
  --prefix sample1 \
  --clustering-algorithm leiden \
  --n-iters 10 \
  --n-jobs 4
```

Run the same helper explicitly through command mode:

```sh
taf-doubletdetection doubletdetection-run \
  --h5ad sample.raw.h5ad \
  --outdir doubletdetection-out \
  --prefix sample1
```

Run custom upstream Python API code in the same runtime:

```sh
taf-doubletdetection python my_doubletdetection_analysis.py
```

## Helper Inputs

`doubletdetection-run` accepts one of:

- `--h5ad FILE`: AnnData input. By default the helper uses `adata.X`.
- `--h5ad FILE --layer counts`: use a named AnnData layer.
- `--h5ad FILE --use-raw`: use `adata.raw.X`.
- `--matrix-tsv FILE`: dense TSV matrix with cells as rows, genes as columns,
  and cell IDs in the first column.

The input should be a raw, unnormalized UMI count matrix. For multiple biological
or technical samples, doublet callers are normally run per sample rather than on
a merged matrix. Downstream TAFFISH flows should split by sample or call this
tool once per sample before combining summaries.

## Helper Outputs

For `--prefix sample1`, the helper writes:

- `sample1.doublet_scores.tsv`: `cell_id`, `doubletdetection_score`,
  `predicted_doublet`, `doubletdetection_label`, and `voting_average` when
  produced by the fitted classifier.
- `sample1.annotated.h5ad`: input AnnData with DoubletDetection columns in
  `obs`, unless `--no-h5ad` is used.
- `sample1.convergence.png`: convergence plot, unless `--no-plot` is used.
- `sample1.threshold.png`: threshold grid plot, unless `--no-plot` is used.
- `versions.tsv`: package versions for DoubletDetection and key runtime
  dependencies.
- `run.manifest.json`: input source, dimensions, and key parameters used.

## Runtime

The image extends `taf-scrnaseq-python` because DoubletDetection is part of the
same AnnData/Scanpy single-cell matrix ecosystem. The image installs
`doubletdetection==4.3.0.post1` from PyPI and keeps command mode enabled, so
users can run `python`, `pip`, `doubletdetection-run`, and the inherited
single-cell helper commands inside the same container.

The helper default uses DoubletDetection's Scanpy-backed `leiden` clustering
path. Users can choose `--clustering-algorithm leiden` or `phenograph`; the full
upstream Python API is also available for custom parameter sets. PhenoGraph can
be less deterministic because it does not expose the same random seed control as
the Scanpy-backed path.

## Upstream And Version Tracking

The source repository is `JonathanShor/DoubletDetection`. The versioned upstream
release used here is GitHub tag `v4.3.0.post1`, and the installed package is
PyPI `doubletdetection==4.3.0.post1`. The `.post1` suffix is retained because it
is an official post-release hotfix after `v4.3`; there is no upstream `4.3.0`
release to package.

## Boundaries

r1 packages the DoubletDetection Python API and the small
`doubletdetection-run` helper. It does not provide a full TAFFISH doublet-review
workflow, automatic per-sample splitting, barcode whitelist handling, batch
integration, or downstream cell filtering decisions. Those belong in future
scRNA-seq QC or annotation flows.

DoubletDetection has no production database or pretrained model requirement. Its
scientific interpretation still depends on sample design, expected doublet rate,
input preprocessing, clustering backend, thresholds, and manual review.

The upstream documentation also describes a `louvain` clustering backend. r1
does not expose that backend in the helper because the current `louvain` PyPI
package has no Python 3.12 wheel and attempts to install it would downgrade the
shared Scanpy/Leiden `igraph` stack. Use `leiden` or `phenograph` in this
TAFFISH image.

## Smoke Coverage

Smoke tests are offline and self-contained. They check:

- `doubletdetection-run`, Python, and the key runtime commands exist.
- Python reports `doubletdetection` version `4.3.0.post1`.
- DoubletDetection and key Python dependencies can be imported.
- `doubletdetection-run --help` is available.
- A tiny synthetic h5ad is generated locally, processed by
  `doubletdetection-run`, and checked for score TSV, annotated h5ad,
  convergence plot, threshold plot, versions TSV, and manifest output.

Smoke does not validate biological doublet-calling performance on real data.

## Citation

Gayoso A., Shor J., Carr A.J., Sharma R. and Pe'er D. DoubletDetection (Version
v3.0). Zenodo (2020). DOI: `10.5281/zenodo.2678041`.
