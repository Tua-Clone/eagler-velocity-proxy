FROM eclipse-temurin:21-jre
WORKDIR /proxy
COPY . .
EXPOSE 8080
CMD ["java", "-Xms512M", "-Xmx512M", "-jar", "velocity.jar"]
