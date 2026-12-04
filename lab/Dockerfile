# Run the lab suite in a container (Chapter 18).
#   docker build -t playbook-lab .
#   docker run --rm --shm-size=1g -v "$PWD/artifacts:/lab/artifacts" playbook-lab
# Uses Debian's Chromium and its matching chromedriver, so nothing is
# downloaded when the tests start.
FROM python:3.12-slim-trixie

RUN apt-get update \
    && apt-get install -y --no-install-recommends chromium chromium-driver fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /lab
COPY requirements.lock.txt .
RUN python -m pip install --no-cache-dir -r requirements.lock.txt

COPY . .

ENV LAB_CHROME_BINARY=/usr/bin/chromium \
    LAB_CHROMEDRIVER=/usr/bin/chromedriver \
    CHROME_ARGS="--no-sandbox --disable-dev-shm-usage" \
    PYTHONDONTWRITEBYTECODE=1

# Print versions first, so a failure can be matched to a browser build.
CMD ["sh", "-c", "chromium --version && python -m pytest -n 2 -q --junitxml=artifacts/junit.xml"]
