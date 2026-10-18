FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir '.[serve]' && useradd --uid 10001 --create-home roleradar && mkdir -p /data && chown 10001:10001 /data
USER 10001
ENV ROLERADAR_BIND=0.0.0.0 ROLERADAR_DATABASE=/data/roleradar-india.sqlite PORT=8765
EXPOSE 8765
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8765/api/health', timeout=3)"
CMD ["roleradar", "--production"]
