# 🚀 End-to-End CI/CD Pipeline with Amazon EKS

<p align="center">
  <img src="https://img.shields.io/badge/AWS-Cloud-orange?style=flat-square&amp;logo=amazonaws" alt="AWS" />
  <img src="https://img.shields.io/badge/Kubernetes-EKS-326CE5?style=flat-square&amp;logo=kubernetes" alt="Kubernetes" />
  <img src="https://img.shields.io/badge/CI%2FCD-Jenkins-D24939?style=flat-square&amp;logo=jenkins" alt="Jenkins" />
  <img src="https://img.shields.io/badge/GitOps-Argo%20CD-EF7B4D?style=flat-square&amp;logo=argo" alt="Argo CD" />
  <img src="https://img.shields.io/badge/IaC-Terraform-844FBA?style=flat-square&amp;logo=terraform" alt="Terraform" />
  <img src="https://img.shields.io/badge/Containers-Docker-2496ED?style=flat-square&amp;logo=docker" alt="Docker" />
</p>

An end-to-end container delivery platform that automates application validation, image builds, artifact promotion, and GitOps-based Kubernetes deployments using **Jenkins, Amazon ECR, Amazon EKS, Terraform, and Argo CD**.

The project emphasizes tested artifact reuse, immutable image references, release traceability, and Git-based rollback.

> **Build once. Test the artifact. Promote the same artifact. Deploy through Git.**

---

## 📌 1. Project Overview

The platform delivers a microservices-based application consisting of four containerized components: **User Service, Product Service, Order Service, and Frontend**, backed by PostgreSQL.

### Key Features

- Automated testing, code quality analysis, and security scanning.
- Separate CI and CD pipelines with parameterized artifact promotion.
- Commit-based image tags and immutable digest-based deployments.
- Terraform-provisioned AWS infrastructure.
- Argo CD automated synchronization and self-healing.
- Traceable releases using Jenkins build numbers and source commits.
- Demonstrated Git-based application rollback.

---

## 🏗️ 2. System Architecture

```text
Developer → GitHub (Platform Repository)
                    │
                    │ Manual CI trigger
                    ▼
             Jenkins CI Pipeline
         Tests · Quality · Security
           Build · Scan · Archive
                    │
                    │ Successful CI triggers CD
                    ▼
             Jenkins CD Pipeline
             Retrieve CI artifacts
                    │
                    ├── Push images ────────► Amazon ECR
                    │                             │
                    │                             │ Image pulls
                    ▼                             │
           GitHub (GitOps Repository)             │
           Update image digests                  │
                    │                             │
                    ▼                             ▼
                Argo CD ─── Auto-sync ─────► Amazon EKS
                                               Workloads
```

**Application traffic:** Internet → Application Load Balancer → EKS application pods, with path-based routing configured through Kubernetes Gateway API resources. Backend services connect to PostgreSQL.

### Repository Separation

| Repository | Responsibility |
|---|---|
| `devsecops-platform` | Application source, Dockerfiles, Jenkins pipelines, Terraform |
| `devsecops-gitops` | Kubernetes manifests, Gateway API resources, Argo CD configuration |

Application source and deployment configuration are maintained independently, with Git serving as the source of truth for deployed manifests.

---

## 🧰 3. Technology Stack

| Area | Technologies |
|---|---|
| Cloud & Infrastructure | AWS, Terraform, Amazon VPC |
| Containers & Orchestration | Docker, Kubernetes, Amazon EKS |
| CI/CD & GitOps | Jenkins, Argo CD, GitHub |
| Container Registry | Amazon ECR |
| Quality & Security | SonarQube, Gitleaks, Trivy, dependency auditing |
| Testing | Automated service tests |
| Database & Storage | PostgreSQL, Amazon EBS CSI Driver |
| Networking | Application Load Balancer, Gateway API, AWS Load Balancer Controller |

---

## ☁️ 4. Infrastructure Provisioning

AWS infrastructure is provisioned using **Terraform**, independently of application delivery.

| Component | Implementation |
|---|---|
| Networking | VPC, public and private subnets, route tables, Internet Gateway, NAT Gateway |
| Kubernetes | Amazon EKS cluster with managed worker nodes |
| Container Registry | Amazon ECR repositories for all four application images |
| Access Control | IAM roles and OIDC-based IRSA for Kubernetes controllers |
| Private Connectivity | VPC endpoints for supported AWS services |
| Persistent Storage | EBS CSI Driver and dynamically provisioned EBS storage |

### Kubernetes Platform

- Four application Deployments and their Services.
- PostgreSQL StatefulSet with persistent storage.
- Database migration Jobs.
- Gateway API resources and AWS Load Balancer Controller integration.
- Argo CD for application deployment and reconciliation.

Terraform manages the AWS infrastructure; Argo CD manages application resources declared in Git.

---

## 🔄 5. Continuous Integration (CI)

**Jenkins job:** `devsecops-platform-ci`

CI validates source changes and produces tested container artifacts eligible for deployment.

| Stage | Responsibility |
|---|---|
| Checkout & Release Identification | Retrieve source code and generate a 12-character commit-based image tag |
| Gitleaks | Detect committed secrets |
| Service Tests | Run user, product, and order service tests |
| Dependency Scans | Audit Python and frontend dependencies |
| SonarQube | Analyze code quality |
| Image Tag Validation | Validate the generated image tag |
| Docker Build | Build images for all four application components |
| Artifact Preparation | Export images as Docker archives |
| Trivy | Scan the exported images for vulnerabilities |
| Archive Artifacts | Archive and fingerprint validated image artifacts |
| Trigger CD | Automatically start CD after successful CI execution |

### Artifact Identification

```text
Source commit: fe6d0d7d863a31ce196190f2b3a4445584dd2e80
Image tag:     fe6d0d7d863a
```

The image tag identifies the source revision used to build the container.

### Trigger Behaviour

1. A developer pushes code to GitHub.
2. CI is started manually through Jenkins **Build Now**.
3. Successful CI automatically triggers the downstream CD job.
4. Failed CI prevents the downstream CD job from being triggered.

GitHub webhook-based CI triggering is a planned improvement.

---

## 🚀 6. Continuous Delivery (CD)

**Jenkins job:** `devsecops-platform-cd`

CD promotes the exact image artifacts produced and validated by CI, without rebuilding them.

### Parameters Passed from CI

| Parameter | Purpose |
|---|---|
| `GIT_COMMIT` | Full source commit SHA |
| `IMAGE_TAG` | Twelve-character commit-based image tag |
| `CI_BUILD_NUMBER` | Exact successful CI build containing the archived artifacts |

### CD Workflow

1. Validate input parameters and check out the exact source revision.
2. Retrieve the four Docker image archives from the specified CI build using Jenkins Copy Artifact.
3. Load the previously tested images.
4. Authenticate to Amazon ECR using Jenkins-managed AWS credentials.
5. Push images to their respective ECR repositories.
6. Retrieve the SHA-256 digest of each published image.
7. Update Kubernetes manifests in the GitOps repository with image digests and release metadata.
8. Commit and push the deployment changes to GitHub.

**Why reuse CI artifacts?** Rebuilding during CD could produce different artifacts from those that passed testing. Promoting the archived images preserves artifact consistency between CI and CD.

---

## 🔐 7. Image Management & Security

### Amazon ECR

All four application components have dedicated ECR repositories:

- `devsecops-user-service`
- `devsecops-product-service`
- `devsecops-order-service`
- `devsecops-frontend`

**Tag immutability:** Enabled on all four repositories to prevent an existing image tag from being overwritten.

### Digest-Based Deployment

Images are published using commit-based tags, but Kubernetes manifests reference the exact image digest.

```yaml
# Illustrative image reference
image: AWS_ACCOUNT_ID.dkr.ecr.ap-south-1.amazonaws.com/devsecops-user-service@sha256:IMAGE_DIGEST
```

This identifies the exact image deployed instead of relying on a tag alone.

### Credential Management

Jenkins Credentials Store manages credentials for:

- Platform and GitOps repository access.
- AWS authentication for ECR publishing.
- SonarQube authentication.

Credentials are referenced by the pipelines rather than hardcoded in Jenkinsfiles. Kubernetes application secrets are managed separately from pipeline credentials.

---

## 🔀 8. GitOps Deployment with Argo CD

Argo CD monitors the GitOps repository and reconciles the live Kubernetes cluster with the desired state defined in Git.

| Setting | Value |
|---|---|
| Application | `devsecops-platform` |
| Repository | `devsecops-gitops` |
| Branch | `main` |
| Manifest Path | `kubernetes` |
| Destination Namespace | `devsecops` |
| Sync Policy | Automated |
| Self-Healing | Enabled |

### Deployment Workflow

**Jenkins CD → GitOps commit → Argo CD detects the revision → Automatic sync → Kubernetes rolling deployment**

Jenkins CD does not deploy directly to the Kubernetes cluster. Its Git commit changes the desired state, and Argo CD detects and applies that change. Self-healing also reconciles unintended manual changes made to managed resources.

---

## 📊 9. Release Traceability

Jenkins build numbers are used as deployment release identifiers, with annotations linking releases to source code and container images.

| Annotation | Purpose |
|---|---|
| `release-version` | Jenkins deployment release identifier |
| `release-commit` | Source commit SHA |
| `release-trigger` | Deployment trigger |
| `ci-build-number` | Associated CI build |
| `cd-build-number` | Associated CD build |
| `deployed-by` | Deployment system |
| `deployment-strategy` | Deployment strategy |
| `image-source` | Image source |

A deployment can therefore be correlated with its CI execution, CD execution, source revision, and exact container image.

---

## ↩️ 10. Git-Based Rollback

Rollback is performed by restoring the previous desired state in the GitOps repository, rather than changing a Kubernetes Deployment directly.

Using `kubectl rollout undo` alone changes the live state but not Git. Argo CD self-healing could reconcile that change back to the unwanted Git-defined version.

### Demonstrated Rollback: Build 33 → Build 32

```text
Build 32 → Build 33 → Git revert → Argo CD auto-sync → Build 32 restored
```

1. Identify the previous known-good deployment.
2. Revert the unwanted GitOps deployment commit and push the revert.
3. Argo CD detects the new Git revision and synchronizes the previous image references.
4. Verify the restored workloads and Kubernetes rollout history.

The rollback was demonstrated through a Git revert, Argo CD synchronization, and Kubernetes rollout history.

---

## 📸 11. Implementation Evidence

Project screenshots document successful pipeline execution, ECR image management, Kubernetes deployment, and rollback verification.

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

## 🧠 12. Key Engineering Decisions

| Decision | Engineering Rationale |
|---|---|
| Separate application and GitOps repositories | Separate source development from deployment configuration |
| Commit-based image tags | Connect container images to source revisions |
| CI artifact promotion | Deploy the same artifacts that passed validation |
| Immutable tags and digest references | Prevent tag overwrites and select exact images |
| Jenkins build-based release identifiers | Correlate source, pipeline execution, and deployment history |
| Argo CD auto-sync and self-healing | Keep Kubernetes resources aligned with Git |
| Git-based rollback | Restore a previous desired state through the same delivery workflow |

---

## 🔮 13. Future Improvements

- GitHub webhooks, pull-request validation, and branch protection.
- Environment-specific promotion and production approval gates.
- Kubernetes runtime security and policy enforcement.
- Centralized logging and distributed tracing.
- Automated post-deployment smoke tests.
- Progressive delivery using canary deployments.
- Health-based automated rollback.

*These are planned enhancements, not features of the current implementation.*

---

## 🎯 Project Outcome

The project demonstrates the complete application delivery lifecycle: **source validation → tested container artifacts → ECR publishing → GitOps deployment → release verification → rollback**.

It combines cloud infrastructure automation, secure CI/CD practices, immutable image delivery, and declarative Kubernetes deployment in a single production-oriented workflow.

<p align="center">
  <b>Build once. Promote with confidence. Make every release traceable.</b>
</p>
