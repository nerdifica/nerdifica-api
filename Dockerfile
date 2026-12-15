# syntax=docker/dockerfile:1

FROM python:3.15-slim AS build
WORKDIR /app
COPY pyproject.toml requirements.lock ./
COPY src ./src
# Dependencies come only from the hashed lockfile. Regenerate with:
#   uv pip compile pyproject.toml --python-version 3.15 --python-platform x86_64-unknown-linux-gnu --generate-hashes --upgrade -o requirements.lock
RUN pip install --no-cache-dir --require-hashes -r requirements.lock \
  && pip install --no-cache-dir --no-deps . \
  && python -m pip uninstall -y pip

FROM python:3.15-slim AS runtime
WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1
# Pick up Debian security fixes newer than the base image. pip is not needed
# at runtime and vendors its own (often vulnerable) copies of urllib3, msgpack
# and setuptools, so it is removed here and in the build stage.
# APT_REFRESH (the build day, set by CI) busts the layer cache once a day: without it the GHA
# cache keeps an old upgrade layer and fixes published since then never reach the image.
ARG APT_REFRESH
RUN echo "apt refresh: ${APT_REFRESH:-none}" && apt-get update && apt-get upgrade -y --no-install-recommends \
  && rm -rf /var/lib/apt/lists/* \
  && groupadd --system api && useradd --system --gid api --home-dir /app api \
  && python -m pip uninstall -y pip
COPY --from=build /usr/local/lib/python3.15/site-packages /usr/local/lib/python3.15/site-packages
COPY --from=build /usr/local/bin /usr/local/bin
# Code stays root-owned: the app user can run it but not modify it.
COPY src ./src
USER api
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]