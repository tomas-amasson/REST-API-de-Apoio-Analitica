FROM python:3.12.3
WORKDIR /dapi

COPY libraries.txt .
RUN pip install --no-cache-dir -r libraries.txt

ENV JAVA_HOME=/dapi/knime_5.8.4/plugins/org.knime.binary.jre.linux.x86_64_17.0.5.20221116/jre
ENV PATH="${JAVA_HOME}/bin:${PATH}"
ENV TZ=America/Sao_Paulo


RUN apt-get update && apt-get install -y \
    libwayland-egl1 \
    libwayland-cursor0 \
    libnss3 \
    libnspr4 \
    libdbus-1-3 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libxkbcommon0 \
    libasound2 \
    libatspi2.0-0 \
    && rm -rf /var/lib/apt/lists/*

CMD ["python3", "dash-vis.py"]
