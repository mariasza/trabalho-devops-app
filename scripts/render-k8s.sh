#!/usr/bin/env bash
set -euo pipefail

IMAGE="${1:-}"

if [[ -z "$IMAGE" ]]; then
  echo "Uso: scripts/render-k8s.sh <usuario/repo:tag>"
  exit 1
fi

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="$ROOT_DIR/k8s/generated"

rm -f "$OUT_DIR"/*.yaml
mkdir -p "$OUT_DIR"

cp "$ROOT_DIR"/k8s/base/*.yaml "$OUT_DIR"/

sed "s|__APP_IMAGE__|$IMAGE|g" \
  "$ROOT_DIR/k8s/templates/app-deployment.yaml.tpl" \
  > "$OUT_DIR/20-app-deployment.yaml"

echo "Manifests renderizados em: $OUT_DIR"
echo "Imagem aplicada: $IMAGE"
