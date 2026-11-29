FROM eclipse-temurin:21-jre-jammy
WORKDIR /proxy
RUN apt-get -o Acquire::ForceIPv4=true -o Acquire::Retries=5 update && \
    apt-get -o Acquire::ForceIPv4=true -o Acquire::Retries=5 install -y --no-install-recommends curl jq && \
    rm -rf /var/lib/apt/lists/*
COPY . .
RUN mkdir -p plugins && \
    P="fill.papermc.io/v3/projects/velocity" && \
    VER=$(curl -4 -fsSL --retry 5 "https://$P" | jq -r '.versions["3.0.0"][0]') && \
    URL=$(curl -4 -fsSL --retry 5 "https://$P/versions/$VER/builds/latest" | jq -r '.downloads."server:default".url') && \
    curl -4 -fsSL --retry 5 "$URL" -o velocity.jar && \
    M1="api.modrinth" && \
    M2="com/v2/project/eaglercraftxserver/version" && \
    EAGLER_URL=$(curl -4 -fsSL --retry 5 "https://$M1.$M2" | jq -r '.[0].files[0].url') && \
    curl -4 -fsSL --retry 5 "$EAGLER_URL" -o plugins/EaglerXServer.jar
EXPOSE 10000
CMD ["java", "-Xms256M", "-Xmx320M", "-jar", "velocity.jar"]
