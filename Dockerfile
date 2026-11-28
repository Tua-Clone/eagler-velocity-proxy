FROM eclipse-temurin:21-jre
WORKDIR /proxy
RUN apt-get update && apt-get install -y curl jq python3 && rm -rf /var/lib/apt/lists/*
COPY . .
RUN mkdir -p plugins && \
    P="fill.papermc.io/v3/projects/velocity" && \
    VER=$(curl -fsSL "https://$P" | jq -r '.versions["3.0.0"]') && \
    URL=$(curl -fsSL "https://$P/versions/$VER/builds/latest" | jq -r '.downloads."server:default".url') && \
    curl -fsSL "$URL" -o velocity.jar && \
    H="api.github" && \
    R="com/repos/lax1dude/eaglerxserver/releases/latest" && \
    EAGLER_URL=$(curl -fsSL "https://$H.$R" | jq -r '.assets[] | select((.name | ascii_downcase | contains("eaglerxserver")) and (.name | endswith(".jar"))) | .browser_download_url' | head -n 1) && \
    curl -fsSL "$EAGLER_URL" -o plugins/EaglerXServer.jar
EXPOSE 10000
CMD ["sh", "-c", "python3 proxy.py & java -Xms384M -Xmx384M -jar velocity.jar"]
