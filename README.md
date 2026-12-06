# CI/CD Pipeline Integration Project

Campus Status is a simple Python web application with a homepage and a JSON health endpoint. The project integrates GitHub, GitHub Actions, Terraform and Docker using Option A (Docker).

## Automated deployment

1. Push the project to a GitHub repository. The workflow in `.github/workflows/ci-cd.yml` starts automatically on a push.
2. GitHub Actions checks out the code, runs three application tests, builds the Docker image, validates and applies the Terraform configuration, and checks the deployed application over HTTP.
3. The workflow runs on an Ubuntu hosted runner. Terraform connects to the Docker socket on that runner and provisions a network and container. The deployment is temporary and the tests run before the runner is removed.
4. Open the successful workflow run in the Actions tab and download the `Canvas-Submission` artifact. It contains the individual PDF report and real verification logs. Submit the PDF through Canvas.

No AWS credentials, Docker Hub account, or self-hosted runner is required. Edit `student.txt` before pushing if there are additional group members. If the repository is private, grant the instructor access as required.

## Optional local deployment

Requires Python 3, Docker and Terraform 1.6 or newer (below 2.0). Start Docker first. Run from the project root:

```bash
python3 -m unittest discover -s tests -v
docker build -t campus-status:local .
export TF_VAR_image_id=$(docker image inspect --format '{{.Id}}' campus-status:local)
# Set the Docker socket for your active local Docker context.
export TF_VAR_docker_host=$(docker context inspect --format '{{.Endpoints.docker.Host}}')
terraform -chdir=terraform init
terraform -chdir=terraform validate
terraform -chdir=terraform apply -auto-approve
bash scripts/verify.sh
```

Open http://127.0.0.1:8080 in a browser to view the app. Clean up when finished:

```bash
terraform -chdir=terraform destroy -auto-approve
```

## Project structure

- `app.py`, `index.html`: application source
- `Dockerfile`: builds the application image
- `terraform/main.tf`: Docker network and container configuration
- `.github/workflows/ci-cd.yml`: automated CI/CD workflow
- `tests/test_app.py`: application tests
- `scripts/verify.sh`: post-deployment checks
- `scripts/report.py`: PDF report generated from actual workflow evidence
