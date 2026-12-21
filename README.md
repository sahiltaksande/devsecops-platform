# 🚀 End-to-End CI/CD Pipeline with AWS EKS

<p align="center">
  <img src="https://img.shields.io/badge/AWS-Cloud-orange?logo=amazonaws" />
  <img src="https://img.shields.io/badge/Kubernetes-EKS-326CE5?logo=kubernetes" />
  <img src="https://img.shields.io/badge/CI%2FCD-Jenkins-D24939?logo=jenkins" />
  <img src="https://img.shields.io/badge/GitOps-Argo%20CD-EF7B4D?logo=argo" />
  <img src="https://img.shields.io/badge/IaC-Terraform-844FBA?logo=terraform" />
  <img src="https://img.shields.io/badge/Containers-Docker-2496ED?logo=docker" />
</p>

**An end-to-end container delivery platform** that automates application testing, image creation, artifact promotion, and Kubernetes deployments using Jenkins, Amazon ECR, Amazon EKS, and Argo CD.

The project demonstrates how application changes move from source control to running Kubernetes workloads, with traceable releases, immutable image references, GitOps-based deployments, and a Git-based rollback process.

---

## 📌 1. Project Overview

This project implements a CI/CD workflow for a microservices-based application consisting of:

- User Service
- Product Service
- Order Service
- Frontend

The platform uses Jenkins for continuous integration and delivery, Amazon ECR for container image storage, Amazon EKS for Kubernetes workloads, and Argo CD for GitOps-based deployment management.

> **Core engineering principle:** Build once, test the artifact, promote that exact artifact, and deploy it through a controlled and traceable process.

### ✨ Key Features

- Automated source checkout, testing, and quality analysis.
- Secret and dependency scanning.
- Docker image building and vulnerability scanning.
- Reuse of tested CI artifacts during CD instead of rebuilding images.
- ECR image publishing with source-commit-based tags.
- Deployment using immutable image digests.
- GitOps-based Kubernetes deployments through Argo CD.
- Deployment metadata for release traceability.
- Rollback through Git history and Argo CD reconciliation.

---

## 🏗️ 2. System Architecture

```text
                  DEVELOPER
                      |
                      | Push code
                      v
               GitHub - Platform Repo
                      |
                      | Manually start CI
                      v
              JENKINS CI PIPELINE
                      |
          +-----------+-----------+
          |           |           |
       Gitleaks     Tests      SonarQube
          |           |           |
          +-----------+-----------+
                      |
              Dependency Scans
                      |
              Docker Image Build
                      |
                Trivy Scan
                      |
             Archive CI Artifacts
                      |
               CI SUCCESS
                      |
             Automatically trigger
                      |
                      v
              JENKINS CD PIPELINE
                      |
             Retrieve exact CI
                build artifacts
                      |
                Push images
                      v
                 Amazon ECR
                      |
             Retrieve image digests
                      |
             Update Kubernetes
                GitOps manifests
                      |
                      v
               GitHub - GitOps Repo
                      |
                   Argo CD
                  Auto Sync
                      |
                      v
                  Amazon EKS
                      |
             Kubernetes Workloads
                      |
              Rolling Deployment
                      |
               Health Verification
```

### 📂 Repository Separation

| Repository | Responsibility |
|---|---|
| `devsecops-platform` | Application source code, Dockerfiles, Jenkins pipelines, and Terraform infrastructure |
| `devsecops-gitops` | Kubernetes manifests and Argo CD application configuration |

Separating application source from deployment configuration keeps application development and infrastructure delivery concerns independent.

---

## 🧰 3. Technology Stack

| Area | Technologies |
|---|---|
| Cloud | AWS |
| Infrastructure as Code | Terraform |
| Containerization | Docker |
| Orchestration | Kubernetes, Amazon EKS |
| CI/CD | Jenkins |
| Image Registry | Amazon ECR |
| GitOps | Argo CD |
| Code Quality | SonarQube |
| Secret Scanning | Gitleaks |
| Image Scanning | Trivy |
| Source Control | Git, GitHub |
| Application Testing | Automated service tests |

---

## ☁️ 4. Infrastructure Provisioning

AWS infrastructure is provisioned using **Terraform**.

### Infrastructure Components

- VPC with public and private networking.
- Internet Gateway and NAT Gateway.
- Public and private route tables.
- EKS cluster and managed worker nodes.
- Amazon ECR repositories.
- IAM permissions required by the infrastructure and workloads.
- VPC endpoints for supported AWS services.

### Kubernetes Platform

The cluster hosts:

- Four application Deployments.
- PostgreSQL StatefulSet.
- Database migration Job.
- Kubernetes Services.
- Gateway API routing resources.
- AWS Load Balancer Controller integration.
- Argo CD for deployment reconciliation.

Infrastructure provisioning and application delivery are handled as separate responsibilities: Terraform manages infrastructure, while Argo CD manages application resources from Git.

---

## 🔄 5. Continuous Integration (CI)

**Jenkins Job:** `devsecops-platform-ci`

CI validates application changes and produces the container artifacts that are eligible for deployment.

### CI Pipeline Stages

| Stage | Responsibility |
|---|---|
| Checkout | Retrieve source code and identify the exact commit |
| Release Identification | Generate an image tag from the first 12 characters of the commit SHA |
| Gitleaks | Detect accidentally committed secrets |
| Service Tests | Execute user, product, and order service tests |
| Dependency Scans | Check Python and frontend dependencies |
| SonarQube | Perform code quality analysis |
| Image Tag Validation | Validate the generated image tag |
| Docker Build | Build images for all four application components |
| Artifact Preparation | Export images as Docker archives |
| Trivy | Scan exported images for vulnerabilities |
| Archive Artifacts | Store and fingerprint tested image archives |
| Trigger CD | Start CD only after successful CI execution |

### 🏷️ Artifact Identification

Images are tagged using the source commit SHA.

```text
Source commit:
fe6d0d7d863a31ce196190f2b3a4445584dd2e80

Image tag:
fe6d0d7d863a
```

This connects the container image to the source revision from which it was built.

### CI Trigger Behaviour

**Current implementation:**

1. Developer pushes code to GitHub.
2. CI is manually started using Jenkins Build Now.
3. If CI succeeds, Jenkins automatically triggers CD.
4. If CI fails, the deployment pipeline is not triggered.

A GitHub webhook or pull-request-based CI trigger can be added as a future improvement.

---

## 🚀 6. Continuous Delivery (CD)

**Jenkins Job:** `devsecops-platform-cd`

The CD pipeline promotes the exact images produced by a successful CI build. It does not rebuild the application images.

### Parameters Passed from CI

| Parameter | Purpose |
|---|---|
| `GIT_COMMIT` | Full source commit SHA |
| `IMAGE_TAG` | Twelve-character commit-based image tag |
| `CI_BUILD_NUMBER` | Identifies the exact successful CI build |

### CD Pipeline Stages

1. **Validate Parameters** — Verify the commit SHA, image tag, and CI build number.
2. **Checkout Source** — Check out the exact source commit and verify the checked-out revision.
3. **Retrieve CI Artifacts** — Copy image archives from the specified CI build using Jenkins Copy Artifact.
4. **Load Images** — Load the four previously tested Docker images.
5. **Authenticate to ECR** — Use Jenkins-managed AWS credentials.
6. **Publish Images** — Push application images to their respective ECR repositories.
7. **Retrieve Image Digests** — Obtain the SHA-256 digest for each published image.
8. **Update GitOps Repository** — Update Kubernetes manifests with image digests and release metadata.
9. **Commit and Push** — Commit deployment configuration changes to GitOps.

### 🔁 Why Reuse CI Artifacts?

Rebuilding images during CD could produce different artifacts from those that passed CI.

This implementation avoids that problem:

```text
       CONTINUOUS INTEGRATION
       ----------------------
       Build -> Scan -> Archive
                    |
                    v
       CONTINUOUS DELIVERY
       -------------------
       Retrieve same artifact
                    |
                    v
             Push to ECR
                    |
                    v
             Deploy to EKS
```

**The artifact tested in CI is the artifact promoted by CD.**

---

## 🔐 7. Container Image Management & Security

Amazon ECR stores the four application images:

- `devsecops-user-service`
- `devsecops-product-service`
- `devsecops-order-service`
- `devsecops-frontend`

### Image Tagging

Images are tagged using the source commit SHA.

```text
742875367662.dkr.ecr.ap-south-1.amazonaws.com/devsecops-user-service:fe6d0d7d863a
```

### Tag Immutability

<badge color="success">Enabled</badge> Tag immutability is enabled on all four application repositories.

This prevents an existing image tag from being overwritten with a different image.

### Digest-Based Deployments

Kubernetes manifests reference images using their SHA-256 digests rather than relying only on tags.

```yaml
image: 742875367662.dkr.ecr.ap-south-1.amazonaws.com/devsecops-user-service@sha256:<IMAGE_DIGEST>
```

This provides an exact image reference for each deployment and avoids ambiguity if image tags are reused elsewhere.

### Credential Management

Pipeline credentials are stored in **Jenkins Credentials Store** rather than hardcoded in Jenkinsfiles.

The pipelines use managed credentials for:

- Platform repository access.
- GitOps repository access.
- AWS authentication.
- SonarQube authentication.

---

## 🔀 8. GitOps Deployment with Argo CD

Argo CD continuously monitors the GitOps repository and reconciles the Kubernetes cluster with the desired state defined in Git.

### Argo CD Configuration

| Setting | Value |
|---|---|
| Application | `devsecops-platform` |
| Repository | `devsecops-gitops` |
| Branch | `main` |
| Manifest Path | `kubernetes` |
| Namespace | `devsecops` |
| Sync Policy | Automated |
| Self-Healing | Enabled |

### Deployment Workflow

1. Jenkins CD updates the Kubernetes image references.
2. Jenkins commits and pushes the changes to GitHub.
3. Argo CD detects the new Git revision.
4. Argo CD compares the desired state with the live cluster state.
5. Argo CD synchronizes the changes.
6. Kubernetes performs the required rolling deployments.

> **Git is the source of truth for application deployment configuration.**

Manual changes made directly to the cluster can be reconciled by Argo CD because self-healing is enabled.

---

## 📊 9. Release Traceability

Each deployment is associated with its Jenkins build and source commit.

The deployment manifests include metadata such as:

| Annotation | Purpose |
|---|---|
| `release-version` | Identifies the Jenkins deployment release |
| `release-commit` | Records the source commit |
| `release-trigger` | Identifies the deployment trigger |
| `ci-build-number` | Identifies the CI build |
| `cd-build-number` | Identifies the CD build |
| `deployed-by` | Identifies the deployment system |
| `deployment-strategy` | Records the deployment strategy |
| `image-source` | Records the image source |

Jenkins build numbers are used as deployment release identifiers rather than introducing a separate semantic versioning scheme.

This makes it possible to correlate a Kubernetes deployment with its CI build, CD build, source commit, and container image.

---

## ↩️ 10. Rollback Strategy

Rollback is performed through Git rather than directly changing the Kubernetes Deployment.

### Why Git-Based Rollback?

Argo CD continuously reconciles the cluster with the GitOps repository.

Using `kubectl rollout undo` alone would change the live cluster without changing the desired state in Git. Argo CD could subsequently reconcile the cluster back to the Git-defined version.

### Rollback Workflow

1. Identify the previous known-good deployment commit.
2. Revert the unwanted deployment commit in the GitOps repository.
3. Push the revert commit to GitHub.
4. Argo CD detects the new Git revision.
5. Argo CD synchronizes the previous image references.
6. Kubernetes rolls the workloads back to the previous images.
7. Verify the restored deployment and rollout history.

### Demonstrated Rollback

The project demonstrated a rollback from the build-33 deployment to the previous build-32 deployment.

```text
        BUILD 32
            |
            v
        BUILD 33
            |
            v
     Git Revert of Build 33
            |
            v
       Argo CD Auto-Sync
            |
            v
  Previous Build 32 Images Restored
```

The rollback was verified through the Git revert push, Argo CD synchronization, and Kubernetes rollout history.

---

## 📁 11. Repository Structure

The project is maintained across two repositories.

### Platform Repository

**`devsecops-platform`**

Contains:

- Application source code.
- Dockerfiles.
- Jenkins CI pipeline.
- Jenkins CD pipeline.
- Terraform infrastructure definitions.

### GitOps Repository

**`devsecops-gitops`**

Contains:

- Kubernetes Deployment manifests.
- Service manifests.
- StatefulSet and migration resources.
- Gateway API configuration.
- Argo CD application configuration.

Keeping these repositories separate allows the CI pipeline to focus on building and validating application artifacts while the CD pipeline updates deployment configuration.

---

## 📸 12. Screenshots & Implementation Evidence

The screenshots below provide evidence of the implemented workflow.

| Evidence | What It Demonstrates |
|---|---|
| CI Pipeline | Successful CI execution and pipeline stages |
| CD Pipeline | Artifact retrieval, ECR publishing, and GitOps update |
| ECR Repositories | Application repositories and tag immutability |
| Argo CD Application | Healthy and Synced application state |
| Kubernetes Workloads | Running application workloads and readiness |
| Image Verification | Digest-based image references |
| Git Rollback | Revert commit pushed to GitHub |
| Argo CD Rollback | Automatic reconciliation after rollback |
| Rollout History | Kubernetes deployment revision history |

### Screenshot Directory

```text
screenshots/
├── 01-ci/
│   └── ci-pipeline-success.png
├── 02-cd/
│   └── cd-pipeline-success.png
├── 03-ecr/
│   └── ecr-repositories.png
├── 05-argocd/
│   └── application-synced-healthy.png
├── 06-kubernetes/
│   ├── workloads.png
│   └── image-digests.png
└── 07-rollback/
    ├── gitops-rollback.png
    ├── argocd-rollback-sync.png
    └── user-service-rollout-history.png
```

---

## 🧠 13. Key Engineering Decisions

| Decision | Reason |
|---|---|
| Separate platform and GitOps repositories | Separate application delivery from deployment configuration |
| Commit-based image tags | Connect images to source revisions |
| Reuse archived CI artifacts | Avoid rebuilding images during CD |
| ECR tag immutability | Prevent overwriting existing application image tags |
| Digest-based deployment | Identify exact container images |
| Jenkins build numbers | Provide traceable deployment release identifiers |
| Argo CD auto-sync and self-heal | Keep cluster state aligned with Git |
| Git-based rollback | Restore desired state through the same GitOps workflow |

---

## 🔮 14. Future Improvements

Potential improvements to extend the platform:

- Trigger CI automatically through GitHub webhooks.
- Add pull-request validation and branch protection.
- Introduce approval gates before production deployment.
- Add Kubernetes runtime security and policy enforcement.
- Integrate centralized logging and distributed tracing.
- Add automated post-deployment smoke tests.
- Implement progressive delivery strategies such as canary deployments.
- Add automated rollback based on deployment health metrics.

*These are planned enhancements, not claims about the current implementation.*

---

## 🎯 Project Outcome

This project demonstrates an end-to-end application delivery workflow using Jenkins, AWS, Kubernetes, and GitOps.

The implementation covers the complete path from source code validation to Kubernetes deployment, including artifact traceability, image security checks, digest-based releases, automated reconciliation, and Git-based rollback.

**Build once. Test the artifact. Promote the same artifact. Deploy through Git. Make every release traceable.**

---

<p align="center">
  <b>Built to demonstrate practical Cloud & DevOps engineering.</b>
</p>
