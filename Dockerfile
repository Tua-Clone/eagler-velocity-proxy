FROM eclipse-temurin:21-jre
WORKDIR /proxy
RUN apt-get update && apt-get install -y curl jq && rm -rf /var/lib/apt/lists/*
COPY . .
RUN mkdir -p plugins && \
    P="api.papermc.io/v2/projects/velocity" && \
    VER=$(curl -s "https://$P" | jq -r '.versions[-1]') && \
    BUILD=$(curl -s "https://$P/versions/$VER" | jq -r '.builds[-1]') && \
    curl -L "https://$P/versions/$VER/builds/$BUILD/downloads/velocity-$VER-$BUILD.jar" -o velocity.jar && \
    H="api.github" && \
    R="com/repos/lax1dude/eaglerxserver/releases/latest" && \
    EAGLER_URL=$(curl -s "https://$H.$R" | jq -r '.assets[] | select(.name | endswith(".jar")) | .browser_download_url' | head -n 1) && \
    curl -L "$EAGLER_URL" -o plugins/EaglerXServer.jar
EXPOSE 8080
CMD ["java", "-Xms512M", "-Xmx512M", "-jar", "velocity.jar"]
