ARG SCRNASEQ_PYTHON_IMAGE=ghcr.io/taffish/scrnaseq-python:0.1.0-r1
ARG DOUBLETDETECTION_VERSION=4.3.0.post1
ARG PIP_INDEX_URL=https://pypi.org/simple

FROM ${SCRNASEQ_PYTHON_IMAGE}

ARG DOUBLETDETECTION_VERSION
ARG PIP_INDEX_URL

ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV PIP_NO_CACHE_DIR=1
ENV PIP_DEFAULT_TIMEOUT=120
ENV PIP_RETRIES=5
ENV PIP_INDEX_URL=${PIP_INDEX_URL}
ENV PYTHONNOUSERSITE=1
ENV MPLBACKEND=Agg
ENV NUMBA_CACHE_DIR=/tmp/numba-cache
ENV XDG_CACHE_HOME=/tmp
ENV OPENBLAS_NUM_THREADS=1
ENV OMP_NUM_THREADS=1

RUN set -eux; \
    python -m pip install --upgrade \
      "doubletdetection==${DOUBLETDETECTION_VERSION}"; \
    python -m pip check; \
    mkdir -p /opt/doubletdetection/bin /opt/doubletdetection/share/testdata /opt/doubletdetection/share/doc/doubletdetection; \
    python -m pip freeze --all > /opt/doubletdetection/share/doc/doubletdetection/requirements.freeze.txt; \
    printf "%s\n" "${DOUBLETDETECTION_VERSION}" > /opt/doubletdetection/share/doc/doubletdetection/VERSION

COPY docker/doubletdetection_run.py /opt/doubletdetection/bin/doubletdetection_run.py
COPY docker/doubletdetection_smoke.py /opt/doubletdetection/share/testdata/doubletdetection_smoke.py

RUN set -eux; \
    chmod 0755 /opt/doubletdetection/bin/doubletdetection_run.py /opt/doubletdetection/share/testdata/doubletdetection_smoke.py; \
    ln -sf /opt/doubletdetection/bin/doubletdetection_run.py /usr/local/bin/doubletdetection-run; \
    test "$(python -c 'import importlib.metadata as md; print(md.version("doubletdetection"))')" = "${DOUBLETDETECTION_VERSION}"; \
    python -c 'import importlib.metadata as md; import doubletdetection, anndata, matplotlib, numpy, pandas, phenograph, scanpy, scipy, sklearn, tqdm; print(md.version("doubletdetection"))' | grep -Fx "${DOUBLETDETECTION_VERSION}" >/dev/null; \
    doubletdetection-run --help | grep -F 'Run DoubletDetection doublet detection' >/dev/null; \
    tmp=/tmp/taf-doubletdetection-runtime-check; \
    rm -rf "$tmp"; \
    mkdir -p "$tmp"; \
    python /opt/doubletdetection/share/testdata/doubletdetection_smoke.py "$tmp/out"; \
    test -s "$tmp/out/doubletdetection.doublet_scores.tsv"; \
    test -s "$tmp/out/doubletdetection.annotated.h5ad"; \
    test -s "$tmp/out/doubletdetection.convergence.png"; \
    test -s "$tmp/out/doubletdetection.threshold.png"; \
    test -s "$tmp/out/versions.tsv"; \
    grep -F 'doubletdetection' "$tmp/out/versions.tsv" >/dev/null; \
    rm -rf "$tmp"

WORKDIR /root

ENV DOUBLETDETECTION_HOME=/opt/doubletdetection
ENV DOUBLETDETECTION_TESTDATA=/opt/doubletdetection/share/testdata
ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=doubletdetection
