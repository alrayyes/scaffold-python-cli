# slim (Debian, glibc), not alpine: the frozen PyInstaller binary this
# builds needs to link against the same glibc floor the .deb/.rpm
# packaging targets — alpine's musl would produce a binary that can't
# run on either.
#
# There's no shipped runtime image here — this template doesn't publish
# a container, only a `pyinstaller` build stage for scripts/build-binary.sh
# to freeze the CLI in. A project stamped from this template that wants
# a runtime image adds a final stage the day it needs one.
FROM ghcr.io/astral-sh/uv:0.14.0@sha256:63f073253f2826c7776cfd6072c08003422c4ada0ed87c7edc734ad2358f2c7f AS uv
FROM python:3.14-slim-bookworm@sha256:9ab8d9c8514b44f90cf0029dd42fdd7e9e211e639c8b995304cc04568dee900f AS builder

COPY --from=uv /uv /usr/local/bin/uv

WORKDIR /build
COPY pyproject.toml uv.lock README.md ./
COPY src/ src/

RUN uv sync --frozen --no-dev --no-editable

# Built with `docker build --target pyinstaller` by scripts/build-binary.sh,
# to freeze the CLI into one binary on the same glibc floor the .deb/.rpm
# packaging targets (see the header comment above).
FROM builder AS pyinstaller
# PyInstaller shells out to objdump to inspect the shared libraries it
# bundles; not part of the slim base image.
# --exclude-module setuptools: drop that flag if the project needs setuptools at
# runtime, or the build passes and the binary fails to import it.
RUN apt-get update && apt-get install -y --no-install-recommends binutils=2.40-2 \
  && rm -rf /var/lib/apt/lists/*
RUN uv sync --frozen --no-dev --group binary --no-editable && \
  uv run --no-sync pyinstaller --onefile --exclude-module setuptools --name scaffold-python-cli --distpath /dist /build/.venv/bin/scaffold-python-cli
COPY scripts/check-binary.sh scripts/
RUN PATH="/build/.venv/bin:$PATH" scripts/check-binary.sh /dist/scaffold-python-cli
