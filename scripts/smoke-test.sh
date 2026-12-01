#!/usr/bin/env bash
set -euo pipefail

expected=$1

for attempt in {1..20}; do
  if body=$(curl -fsS --max-time 2 http://127.0.0.1:8000/health); then
    if jq -e --arg version "$expected" '.status == "ok" and .version == $version' <<< "$body" >/dev/null; then
      echo "Test de fumée réussi pour ${expected} : ${body}"
      exit 0
    fi
    echo "Réponse inattendue pour la version ${expected} : ${body}" >&2
    exit 1
  fi
  if (( attempt < 20 )); then sleep 2; fi
done

echo "L’application ne répond pas sur /health." >&2
exit 1
