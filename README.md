# DoubletDetection

DoubletDetection scores cells in a raw single-cell RNA-seq count matrix and flags potential doublets.

DoubletDetection is developed by the [DoubletDetection project](https://doubletdetection.readthedocs.io/). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `doubletdetection` · `4.3.0.post1-r1`

📖 **Documentation** — Find installation instructions and package help on [TAFFISH Hub](https://taffish.github.io/en/apps/doubletdetection/4.3.0.post1-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/doubletdetection) and [GHCR](https://github.com/taffish/doubletdetection/pkgs/container/doubletdetection).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

**Python 3.12.13** includes DoubletDetection 4.3.0.post1. The default command is `doubletdetection-run`. Select `python` or `python3` for scripts with `import doubletdetection`.

The image inherits the scrnaseq-python 0.1.0-r1 commands, including `scrnaseq-python-versions`. `doubletdetection-run` does not support Louvain.

| Purpose | Packages and versions |
| --- | --- |
| Main packages | `doubletdetection 4.3.0.post1` · `PhenoGraph 1.5.7` |
| Objects and files | `scanpy 1.12.1` · `anndata 0.12.16` · `h5py 3.16.0` · `zarr 3.2.1` |
| Numerical work | `numpy 2.4.6` · `scipy 1.17.1` · `pandas 2.3.3` · `scikit-learn 1.9.0` · `scikit-misc 0.5.2` · `statsmodels 0.14.6` · `numba 0.65.1` |
| Graphs and embeddings | `igraph 1.0.0` · `leidenalg 0.12.0` · `networkx 3.6.1` · `umap-learn 0.5.12` |
| Plotting | `matplotlib 3.10.9` · `seaborn 0.13.2` |

Supply your own input matrix. No external reference model is required.

**Other Python distributions** — `array-api-compat 1.14.0`, `certifi 2026.5.20`, `contourpy 1.3.3`, `cycler 0.12.1`, `donfig 0.8.1.post1`, `fast-array-utils 1.4.1`, `fonttools 4.63.0`, `google-crc32c 1.8.0`, `joblib 1.5.3`, `kiwisolver 1.5.0`, `legacy-api-wrap 1.5`, `llvmlite 0.47.0`, `narwhals 2.22.0`, `natsort 8.4.0`, `numcodecs 0.16.5`, `packaging 26.2`, `patsy 1.0.2`, `pillow 12.2.0`, `pip 26.1.2`, `psutil 7.2.2`, `pynndescent 0.6.0`, `pyparsing 3.3.2`, `python-dateutil 2.9.0.post0`, `pytz 2026.2`, `PyYAML 6.0.3`, `scverse-misc 0.0.7`, `session-info2 0.4.1`, `setuptools 82.0.1`, `six 1.17.0`, `texttable 1.7.0`, `threadpoolctl 3.6.0`, `tqdm 4.67.3`, `typing_extensions 4.15.0`, `tzdata 2026.2`, `wheel 0.47.0`.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install doubletdetection 4.3.0.post1-r1
```

## Quick Start

Use `sample.raw.h5ad` with raw, unnormalized UMI counts for one sample in `adata.X`. Run where you can create `doubletdetection-out/`.

```sh
taf-doubletdetection-v4.3.0.post1-r1 doubletdetection-run \
  --h5ad sample.raw.h5ad \
  --outdir doubletdetection-out \
  --prefix sample1
```

Read `doubletdetection-out/sample1.doublet_scores.tsv` for per-cell scores and predictions. The same directory contains `sample1.annotated.h5ad`.

## Usage

Use `doubletdetection-run` with `--layer counts` if the raw counts are in that layer instead of `adata.X`.

### Why There Is A Helper Command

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

### TAFFISH help

```sh
taf-doubletdetection-v4.3.0.post1-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/doubletdetection/4.3.0.post1-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

### Helper Inputs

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

### Helper Outputs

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

## Technical Details

Release: [v4.3.0.post1-r1](https://github.com/taffish/doubletdetection/tree/v4.3.0.post1-r1) · [Package manifest](https://github.com/taffish/doubletdetection/blob/1f2c80f2678cfbcd81403c20cca9e6b72dac18fa/taffish.toml) · Image: `ghcr.io/taffish/doubletdetection:4.3.0.post1-r1`

<details>
<summary>Package overview</summary>

TAFFISH wrapper for DoubletDetection 4.3.0.post1, the Python package for
identifying likely doublets in single-cell RNA-seq count matrices.

</details>

<details>
<summary>Package Identity</summary>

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

</details>

<details>
<summary>Runtime</summary>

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

</details>

<details>
<summary>Upstream And Version Tracking</summary>

The source repository is `JonathanShor/DoubletDetection`. The versioned upstream
release used here is GitHub tag `v4.3.0.post1`, and the installed package is
PyPI `doubletdetection==4.3.0.post1`. The `.post1` suffix is retained because it
is an official post-release hotfix after `v4.3`; there is no upstream `4.3.0`
release to package.

</details>

<details>
<summary>Boundaries</summary>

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

</details>

<details>
<summary>Smoke Coverage</summary>

Smoke tests are offline and self-contained. They check:

- `doubletdetection-run`, Python, and the key runtime commands exist.
- Python reports `doubletdetection` version `4.3.0.post1`.
- DoubletDetection and key Python dependencies can be imported.
- `doubletdetection-run --help` is available.
- A tiny synthetic h5ad is generated locally, processed by
  `doubletdetection-run`, and checked for score TSV, annotated h5ad,
  convergence plot, threshold plot, versions TSV, and manifest output.

Smoke does not validate biological doublet-calling performance on real data.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: MIT.

### Citation

Gayoso A., Shor J., Carr A.J., Sharma R. and Pe'er D. DoubletDetection (Version
v3.0). Zenodo (2020). DOI: `10.5281/zenodo.2678041`.

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
