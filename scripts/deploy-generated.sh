#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="$ROOT_DIR/k8s/generated"

if [[ ! -f "$OUT_DIR/00-namespace.yaml" ]]; then
  echo "Manifests ainda nao foram gerados. Rode primeiro: scripts/render-k8s.sh <usuario/repo:tag>"
  exit 1
fi

kubectl apply -f "$OUT_DIR/00-namespace.yaml"

for file in "$OUT_DIR"/*.yaml; do
  if [[ "$file" != *"00-namespace.yaml" ]]; then
    kubectl apply -f "$file"
  fi
done

echo "Deploy concluido."
kubectl -n trabalho-devops get pods,svc,pvc
