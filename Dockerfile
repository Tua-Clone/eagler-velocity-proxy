FROM eclipse-temurin:21-jre
WORKDIR /proxy
RUN apt-get update && apt-get install -y curl jq python3 && rm -rf /var/lib/apt/lists/*
COPY . .
RUN mkdir -p plugins && \
    P="fill.papermc.io/v3/projects/velocity" && \
    VER=$(curl -fsSL "https://$P" | jq -r '.versions["3.0.0"][0]') && \
    URL=$(curl -fsSL "https://$P/versions/$VER/builds/latest" | jq -r '.downloads."server:default".url') && \
    curl -fsSL "$URL" -o velocity.jar && \
    M1="api.modrinth" && \
    M2="com/v2/project/eaglercraftxserver/version" && \
    EAGLER_URL=$(curl -fsSL "https://$M1.$M2" | jq -r '.[0].files[0].url') && \
    curl -fsSL "$EAGLER_URL" -o plugins/EaglerXServer.jar
EXPOSE 10000
CMD ["sh", "-c", "python3 proxy.py & java -Xms384M -Xmx384M -jar velocity.jar"]
