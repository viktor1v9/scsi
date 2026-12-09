FROM python:3.13.14-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN addgroup --system scsi \
    && adduser --system --ingroup scsi --home /home/scsi scsi

COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY --chown=scsi:scsi . .
RUN mkdir -p /app/media /app/staticfiles /var/lib/celery \
    && chown -R scsi:scsi /app/media /app/staticfiles /var/lib/celery

USER scsi

EXPOSE 8000

ENTRYPOINT ["/bin/sh", "/app/docker/entrypoint.sh"]
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
