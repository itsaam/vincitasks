#!/usr/bin/env bash
set -euo pipefail

environment=$1
image=$2
container="vincitasks-${environment}"

echo "Déploiement de ${image} sur ${environment}"
if ! docker pull "$image"; then
  echo "Impossible de récupérer l’image ${image}." >&2
  exit 1
fi

if docker container inspect "$container" >/dev/null 2>&1; then
  docker rm -f "$container"
fi
docker run -d --name "$container" --pull=never -p 127.0.0.1:8000:8000 -e SECRET_KEY "$image"
