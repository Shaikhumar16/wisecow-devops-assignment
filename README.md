# Wisecow: Containerization, Kubernetes, CI/CD and TLS

This repository implements the Wisecow DevOps assignment using the upstream Wisecow shell application, Docker, Kubernetes, GitHub Actions, GHCR, and two Python automation scripts.

## Repository contents

- `wisecow.sh`: Wisecow HTTP server (fortune + cowsay) based on the upstream project.
- `Dockerfile`: container image, non-root runtime, exposed port 4499 and health check.
- `k8s/deployment.yaml`: two application replicas with probes and resource requests/limits.
- `k8s/service.yaml`: ClusterIP Service exposing port 80 to pods on 4499.
- `k8s/ingress.yaml` and `k8s/cluster-issuer.yaml`: HTTPS Ingress and Let's Encrypt issuer example.
- `.github/workflows/ci-cd.yml`: build and push to GitHub Container Registry; optional Kubernetes deployment.
- `scripts/`: Linux system monitor and HTTP application health checker.

## 1. Run locally

Requirements: Docker Desktop or Docker Engine.

```bash
docker build -t wisecow:local .
docker run --rm -p 4499:4499 wisecow:local
```

Open http://localhost:4499.

## 2. Run the two Python scripts on Linux

```bash
python3 scripts/system_health_monitor.py
python3 scripts/application_health_checker.py http://localhost:4499
```

System monitor defaults: CPU > 80%, memory > 80%, disk > 80%, or process count > 300 triggers a console and log alert. It uses Linux /proc and therefore is intended for Linux.

The application checker reports UP only for HTTP 200. Non-200 HTTP responses, connection failures, and timeouts report DOWN. Logs are appended to files in the current directory.

## 3. GitHub Actions: build and push

The workflow builds on pushes to main and publishes:
- ghcr.io/shaikhumar16/wisecow:<commit-sha>
- ghcr.io/shaikhumar16/wisecow:latest

In GitHub repository Settings → Actions → General, set Workflow permissions to **Read and write permissions**. The workflow uses the built-in GITHUB_TOKEN.

After the first successful run, open the package under your GitHub profile → Packages. If Kubernetes nodes need anonymous pulls, change the package visibility to Public.

## 4. Kubernetes and TLS setup

Prerequisites: a Kubernetes cluster, kubectl, an NGINX Ingress Controller, cert-manager, and a DNS name you control.

1. Edit `k8s/ingress.yaml` and replace `wisecow.example.com` with your real hostname.
2. Edit the email in `k8s/cluster-issuer.yaml`.
3. Point the hostname's DNS A/AAAA record to the Ingress Controller's external address.
4. Install NGINX Ingress Controller and cert-manager using their official installation guides.
5. Apply resources:

```bash
kubectl apply -f k8s/cluster-issuer.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
kubectl get pods,svc,ingress
kubectl get certificate
```

Once DNS and HTTP-01 validation succeed, cert-manager provisions and renews the Let's Encrypt certificate. Visit https://your-hostname.

For an initial cluster smoke test without ingress:

```bash
kubectl port-forward service/wisecow 8080:80
```

Then visit http://localhost:8080.

TLS terminates at the Ingress. Client-to-Ingress is HTTPS; Ingress-to-Service is HTTP within the cluster. This is TLS at the cluster edge, not end-to-end encryption between every internal hop.

## 5. Optional continuous deployment

The build-and-push job runs automatically. The Kubernetes deploy job is deliberately disabled until a cluster is configured.

1. Create a Kubernetes service account or deployment identity with least-privilege permissions to update the Wisecow Deployment and apply required manifests.
2. Store a base64-encoded kubeconfig as repository secret `KUBE_CONFIG` (Settings → Secrets and variables → Actions → Secrets).
3. Add repository variable `ENABLE_K8S_DEPLOY` with value `true` (Actions → Variables).
4. Ensure the GitHub-hosted runner can reach the Kubernetes API. For a private cluster, use a suitably secured self-hosted runner or another deployment approach.
5. Ensure the cluster can pull the GHCR package (public package or imagePullSecret).
6. Push a commit to main and inspect the Actions run.

Never commit kubeconfig files, credentials, tokens, private keys, or TLS certificates.

## Upstream attribution

The Wisecow server is based on https://github.com/nyrahul/wisecow and is distributed under the Apache License 2.0. The script has been adapted for configurable port handling and HTTP response headers. See the upstream LICENSE file included in this repository.
