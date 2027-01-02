# Turun ölçüm kabı: Crystal 1.21.0, iyi 0.22.0, wrk. Kaynak ve araç dışarıdan salt okunur bağlanır.
FROM crystallang/crystal:1.21.0-build
RUN apt-get update && apt-get install -y --no-install-recommends wrk python3 curl git ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /opt/iyi && curl -fsSL https://raw.githubusercontent.com/iyilang/iyi/v0.22.0/install.sh | HOME=/opt/iyi IYI_VERSION=0.22.0 sh \
 && chmod -R a+rX /opt/iyi && install -d -o 1500 -g 1500 /w
ENV PATH=/opt/iyi/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin HOME=/w PYTHONDONTWRITEBYTECODE=1
USER 1500:1500
WORKDIR /w
