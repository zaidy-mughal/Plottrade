# Plottrade DevOps lab

## A · Docker Compose

Use Docker with Compose v2 or later. The old AWS-only setup is available with
`docker compose -f docker-compose.aws.yml up -d`. For the lab, run commands from the project root.
On a fresh checkout, create a private root `.env` with a random JWT key. Copy only the public Vite
settings listed below from `client/.env` if you use Google sign-in or Cloudinary uploads.
Keep the API path at the Dockerfile default of `/api`.

```bash
test -e .env || (umask 077 && echo "JWT_SECRET=$(openssl rand -hex 32)" > .env)
docker compose up -d --build --wait
docker compose ps
curl -fsS http://localhost:8080/api/listings
```

Open http://localhost:8080. Nginx serves React and forwards /api to backend:5000.
The API connects to db:27017 on the Compose network. Only nginx exposes a host port.
MongoDB stores data on the mongo-data volume. Stop with `docker compose down` to retain it.
Use disposable test accounts on a trusted network because the lab uses HTTP cookies.

## B · GitHub Actions

1. Create three public Docker Hub repositories under your account named
   `plottrade-frontend`, `plottrade-backend` and `plottrade-db`. Generate a read/write access token.
2. In GitHub → Settings → Secrets and variables → Actions → New repository secret, add
   `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN`. For the optional integrations also add
   `VITE_CLOUDINARY_URL`, `VITE_FIREBASE_API_KEY`, `VITE_FIREBASE_AUTH_DOMAIN`,
   `VITE_FIREBASE_PROJECT_ID`, `VITE_FIREBASE_STORAGE_BUCKET`,
   `VITE_FIREBASE_MESSAGING_SENDER_ID` and `VITE_FIREBASE_APP_ID`.
   Vite embeds these values in public browser code. Never use private credentials there.
3. Push with `git push -u origin codex/devops-lab`. Open a pull request into main.
   Review the build and Selenium jobs. The publishing and staging jobs skip pull requests.
4. Merge the PR. In Actions → CI-CD open the **main push** run, capture all four green jobs
   and download selenium-report. Use the full 40-character main commit SHA for section C.
   Staging uses a temporary kind cluster that disappears when the job finishes.

## C · Kubernetes on Docker

With kind and kubectl on PATH, use an isolated kubeconfig. Skip cluster creation when reusing
the existing lab cluster. Replace the two placeholders with the registry owner and main SHA.

```bash
export KUBECONFIG="$HOME/.kube/plottrade-lab"
kind create cluster --name plottrade --kubeconfig "$KUBECONFIG"
kubectl config current-context  # expect kind-plottrade
export DOCKERHUB_USERNAME=your_username IMAGE_TAG=full_main_sha
scripts/deploy-lab.sh
kubectl get pods -o wide
kubectl get svc
kubectl get pvc
hostname -I
kubectl port-forward --address 127.0.0.1,YOUR_LAN_IP service/frontend 8081:80
```

Replace YOUR_LAN_IP with the host's Wi-Fi or Ethernet IPv4 address. Keep forwarding open.
Check http://YOUR_LAN_IP:8081 and /api/listings from the same network. Restart forwarding
after a rollout. Two nginx pods and two API pods share one MongoDB pod with a 1 GiB claim.
The script creates a signing key on first deployment. Deleting this kind cluster removes its data.

## D · Selenium

Use Chrome and Python 3.12. The lab suite uses a new buyer on each run.
The older tests target a separate development server.

```bash
cd e2e
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest tests/test_app.py -v --html=reports/lab.html --self-contained-html
BASE_URL=http://localhost:8081 .venv/bin/python -m pytest tests/test_app.py -v
```

## E · Submission

Include source, Dockerfiles, Compose, workflow, manifests, Selenium code and the short report.
Capture Compose status, the main workflow graph, pods, services, the running app and pytest results.
Use the registration number for the enclosing folder and ZIP. Exclude .env files, kubeconfigs,
tokens, virtual environments and node_modules.

### Rehearse without publishing

For a fresh cluster before Docker Hub publication, build the images with a unique local tag.
Use the same isolated kubeconfig as in section C.

```bash
export IMAGE_TAG=lab
docker compose build
docker save $(docker compose config --images) -o /tmp/plottrade-images.tar
kind load image-archive /tmp/plottrade-images.tar --name plottrade
scripts/deploy-lab.sh
```

The local import verifies the application and manifests. To demonstrate a registry pull,
repeat section C with the published SHA in the existing cluster and capture the updated pods.
