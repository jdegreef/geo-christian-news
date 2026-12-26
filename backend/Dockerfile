FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /bin/
ENV PYTHONUNBUFFERED=1 UV_LINK_MODE=copy HOME=/home/app
RUN useradd --create-home --uid 10001 app && mkdir /app && chown app /app
WORKDIR /app
USER app
COPY --chown=app pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev
COPY --chown=app . .
RUN DJANGO_SECRET_KEY=build-only .venv/bin/python manage.py collectstatic --noinput
ENV PATH=/app/.venv/bin:$PATH
# The website reuses a connection for up to 4 seconds. Gunicorn must not close it first (it would
# after 2), or a page that uses it at that moment fails.
CMD ["sh", "-c", "exec gunicorn config.wsgi --bind 0.0.0.0:${PORT:-8000} --workers 1 --threads 4 --keep-alive 65"]
