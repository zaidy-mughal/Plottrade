#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

owner=${DOCKERHUB_USERNAME:-zaydecode}
tag=${IMAGE_TAG:-latest}
[[ $owner =~ ^[a-z0-9_-]+$ && $tag =~ ^[a-zA-Z0-9_.-]+$ ]] || exit 2

# Keep the signing key across deployments to the same namespace.
if [[ -z $(kubectl get secret plottrade-secret --ignore-not-found -o name) ]]; then
  openssl rand -hex 32 | tr -d '\n' |
    kubectl create secret generic plottrade-secret --from-file=JWT_SECRET=/dev/stdin
fi

for tier in database backend frontend; do
  sed -e "s|image: zaydecode/|image: $owner/|" -e "s/:latest$/:$tag/" "k8s/$tier.yaml" |
    kubectl apply -f -
done
for deployment in db backend frontend; do
  kubectl rollout status "deployment/$deployment" --timeout=300s
done
kubectl get pods,svc
