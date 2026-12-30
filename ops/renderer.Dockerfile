FROM python:3.12-slim-bookworm
ENV LANG=C.UTF-8 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    g++ libcairo2 ffmpeg fontconfig fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /studio
COPY renderer/requirements.txt ./requirements.txt
RUN python3 -m pip install --no-cache-dir -r requirements.txt
COPY renderer/assets/Inter_700Bold.ttf /usr/local/share/fonts/Inter_700Bold.ttf
RUN fc-cache -f && fc-match 'Inter:style=Bold'
COPY contracts /studio/contracts
COPY renderer /studio/renderer
COPY examples /studio/examples
COPY tests /studio/tests
RUN python3 -B renderer/run.py plan examples/tilapia --out /tmp/smoke && rm -rf /tmp/smoke
USER 1000:1000
ENTRYPOINT ["python3","-B","renderer/run.py"]
CMD ["--help"]
