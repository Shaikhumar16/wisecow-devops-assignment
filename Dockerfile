FROM debian:bookworm-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends bash cowsay fortune-mod netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

ENV PATH="/usr/games:${PATH}"
WORKDIR /tmp/wisecow

COPY wisecow.sh /usr/local/bin/wisecow.sh
RUN chmod 0755 /usr/local/bin/wisecow.sh \
    && useradd --system --uid 10001 --no-create-home wisecow \
    && chown -R wisecow:wisecow /tmp/wisecow

USER 10001
EXPOSE 4499
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD bash -c '</dev/tcp/127.0.0.1/4499' || exit 1

CMD ["/usr/local/bin/wisecow.sh"]
