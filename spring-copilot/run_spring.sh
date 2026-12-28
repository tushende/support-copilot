#!/usr/bin/env bash
# Mac: start the Spring AI app.   From the project folder:  bash spring-copilot/run_spring.sh
cd "$(dirname "$0")" || exit 1
if [ ! -f ../.env ]; then echo "No .env found in the project folder. Run the Day installer first."; exit 1; fi
set -a; . ../.env; set +a          # loads GEMINI_API_KEY and the model names from .env
chmod +x mvnw
./mvnw spring-boot:run
