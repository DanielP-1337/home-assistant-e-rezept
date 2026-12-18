#!/bin/sh
# Run from the repository root. No ports, no HA credentials, no network in the test.
set -eu
version=${1:-stable}
image="ghcr.io/home-assistant/home-assistant:$version"
docker pull "$image"
docker run --rm --network none --read-only --tmpfs /tmp:rw,nosuid,nodev,size=128m \
    --mount "type=bind,src=$PWD/custom_components,dst=/project/custom_components,readonly" \
    --mount "type=bind,src=$PWD/tests,dst=/project/tests,readonly" \
    --mount "type=bind,src=$PWD/dashboard,dst=/project/dashboard,readonly" \
    --entrypoint python "$image" -B -u /project/tests/docker_smoke.py
