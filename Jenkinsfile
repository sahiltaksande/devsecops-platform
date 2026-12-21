
pipeline {
    agent any

    environment {
        AWS_DEFAULT_REGION = 'ap-south-1'
        AWS_ACCOUNT_ID = '742875367662'
        ECR_REGISTRY = '742875367662.dkr.ecr.ap-south-1.amazonaws.com'
        GITOPS_REPO = 'https://github.com/sahiltaksande/devsecops-gitops.git'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm

                script {
                    env.IMAGE_TAG = sh(
                        script: 'git rev-parse --short=12 HEAD',
                        returnStdout: true
                    ).trim()

                    env.GIT_COMMIT_FULL = sh(
                        script: 'git rev-parse HEAD',
                        returnStdout: true
                    ).trim()

                    def releaseTag = sh(
                        script: 'git describe --tags --exact-match HEAD 2>/dev/null || true',
                        returnStdout: true
                    ).trim()

                    if (!(releaseTag ==~ /^v[0-9]+\.[0-9]+\.[0-9]+$/)) {
                        error("Missing or invalid release tag on HEAD: '${releaseTag}'. Expected vX.Y.Z")
                    }

                    env.RELEASE_VERSION = releaseTag.substring(1)

                    echo "Image tag: ${env.IMAGE_TAG}"
                    echo "Release tag: ${releaseTag}"
                    echo "Release version: ${env.RELEASE_VERSION}"
                    echo "Full commit: ${env.GIT_COMMIT_FULL}"
                }
            }
        }

        stage('Gitleaks Secret Scan') {
            steps {
                sh '''
                    set -e
                    gitleaks detect --source . --no-git --redact --exit-code 1
                '''
            }
        }

        stage('User Service Tests') {
            steps {
                dir('user-service') {
                    sh '''
                        set -e
                        python3 -m venv venv
                        venv/bin/pip install -r requirements.txt
                        venv/bin/python -m pytest -v
                    '''
                }
            }
        }

        stage('Product Service Tests') {
            steps {
                dir('product-service') {
                    sh '''
                        set -e
                        python3 -m venv venv
                        venv/bin/pip install -r requirements.txt
                        venv/bin/python -m pytest -v
                    '''
                }
            }
        }

        stage('Order Service Tests') {
            steps {
                dir('order-service') {
                    sh '''
                        set -e
                        python3 -m venv venv
                        venv/bin/pip install -r requirements.txt
                        venv/bin/python -m pytest -v
                    '''
                }
            }
        }

        stage('Python Dependency Scan') {
            steps {
                sh '''
                    set -e
                    pip-audit -r user-service/requirements.txt
                    pip-audit -r product-service/requirements.txt
                    pip-audit -r order-service/requirements.txt
                '''
            }
        }

        stage('Frontend Dependency Scan') {
            steps {
                dir('frontend') {
                    sh '''
                        set -e
                        npm ci
                        npm audit --audit-level=high
                    '''
                }
            }
        }

        stage('SonarQube Analysis') {
            steps {
                script {
                    def scannerHome = tool 'sonar-scanner'

                    withSonarQubeEnv('sonarqube-local') {
                        sh "${scannerHome}/bin/sonar-scanner"
                    }
                }
            }
        }

        stage('Build Docker Images') {
            steps {
                sh '''
                    set -e

                    docker build -t devsecops-user-service:latest ./user-service
                    docker build -t devsecops-product-service:latest ./product-service
                    docker build -t devsecops-order-service:latest ./order-service
                    docker build -t devsecops-frontend:latest ./frontend
                '''
            }
        }

        stage('Trivy Image Scan') {
            steps {
                sh '''
                    set -e

                    trivy image --severity HIGH,CRITICAL --exit-code 1 --ignore-unfixed devsecops-user-service:latest
                    trivy image --severity HIGH,CRITICAL --exit-code 1 --ignore-unfixed devsecops-product-service:latest
                    trivy image --severity HIGH,CRITICAL --exit-code 1 --ignore-unfixed devsecops-order-service:latest
                    trivy image --severity HIGH,CRITICAL --exit-code 1 --ignore-unfixed devsecops-frontend:latest
                '''
            }
        }

        stage('AWS ECR Authentication') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'aws-credentials',
                        usernameVariable: 'AWS_ACCESS_KEY_ID',
                        passwordVariable: 'AWS_SECRET_ACCESS_KEY'
                    )
                ]) {
                    sh '''
                        set -e

                        aws sts get-caller-identity

                        aws ecr get-login-password \
                            --region "$AWS_DEFAULT_REGION" |
                        docker login \
                            --username AWS \
                            --password-stdin "$ECR_REGISTRY"
                    '''
                }
            }
        }

        stage('Push Images to ECR') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'aws-credentials',
                        usernameVariable: 'AWS_ACCESS_KEY_ID',
                        passwordVariable: 'AWS_SECRET_ACCESS_KEY'
                    )
                ]) {
                    sh '''
                        set -e

                        for service in user-service product-service order-service frontend
                        do
                            LOCAL_IMAGE="devsecops-${service}:latest"
                            ECR_IMAGE="${ECR_REGISTRY}/devsecops-${service}:${IMAGE_TAG}"

                            echo "Pushing ${ECR_IMAGE}"

                            docker tag "$LOCAL_IMAGE" "$ECR_IMAGE"
                            docker push "$ECR_IMAGE"
                        done
                    '''
                }
            }
        }

        stage('Retrieve ECR Image Digests') {
            steps {
                script {
                    withCredentials([
                        usernamePassword(
                            credentialsId: 'aws-credentials',
                            usernameVariable: 'AWS_ACCESS_KEY_ID',
                            passwordVariable: 'AWS_SECRET_ACCESS_KEY'
                        )
                    ]) {

                        env.DIGEST_USER_SERVICE = sh(
                            script: """
                                aws ecr describe-images \
                                  --repository-name devsecops-user-service \
                                  --image-ids imageTag=${env.IMAGE_TAG} \
                                  --region ${env.AWS_DEFAULT_REGION} \
                                  --query 'imageDetails[0].imageDigest' \
                                  --output text
                            """,
                            returnStdout: true
                        ).trim()

                        env.DIGEST_PRODUCT_SERVICE = sh(
                            script: """
                                aws ecr describe-images \
                                  --repository-name devsecops-product-service \
                                  --image-ids imageTag=${env.IMAGE_TAG} \
                                  --region ${env.AWS_DEFAULT_REGION} \
                                  --query 'imageDetails[0].imageDigest' \
                                  --output text
                            """,
                            returnStdout: true
                        ).trim()

                        env.DIGEST_ORDER_SERVICE = sh(
                            script: """
                                aws ecr describe-images \
                                  --repository-name devsecops-order-service \
                                  --image-ids imageTag=${env.IMAGE_TAG} \
                                  --region ${env.AWS_DEFAULT_REGION} \
                                  --query 'imageDetails[0].imageDigest' \
                                  --output text
                            """,
                            returnStdout: true
                        ).trim()

                        env.DIGEST_FRONTEND = sh(
                            script: """
                                aws ecr describe-images \
                                  --repository-name devsecops-frontend \
                                  --image-ids imageTag=${env.IMAGE_TAG} \
                                  --region ${env.AWS_DEFAULT_REGION} \
                                  --query 'imageDetails[0].imageDigest' \
                                  --output text
                            """,
                            returnStdout: true
                        ).trim()

                        if (!env.DIGEST_USER_SERVICE.startsWith('sha256:')) {
                            error('Invalid user-service digest')
                        }

                        if (!env.DIGEST_PRODUCT_SERVICE.startsWith('sha256:')) {
                            error('Invalid product-service digest')
                        }

                        if (!env.DIGEST_ORDER_SERVICE.startsWith('sha256:')) {
                            error('Invalid order-service digest')
                        }

                        if (!env.DIGEST_FRONTEND.startsWith('sha256:')) {
                            error('Invalid frontend digest')
                        }

                        echo 'All four ECR digests retrieved successfully.'
                    }
                }
            }
        }

        stage('Update GitOps Repository') {
            steps {
                dir('gitops') {

                    deleteDir()

                    checkout([
                        $class: 'GitSCM',
                        branches: [[name: '*/main']],
                        userRemoteConfigs: [[
                            url: "${env.GITOPS_REPO}",
                            credentialsId: 'github-gitops'
                        ]]
                    ])

                    withEnv([
                        "USER_DIGEST=${env.DIGEST_USER_SERVICE}",
                        "PRODUCT_DIGEST=${env.DIGEST_PRODUCT_SERVICE}",
                        "ORDER_DIGEST=${env.DIGEST_ORDER_SERVICE}",
                        "FRONTEND_DIGEST=${env.DIGEST_FRONTEND}",
                        "RELEASE_VERSION=${env.RELEASE_VERSION}",
                        "RELEASE_COMMIT=${env.GIT_COMMIT_FULL}"
                    ]) {

                        sh '''
                            set -e

                            python3 - <<'PY'
import os
from pathlib import Path

registry = os.environ["ECR_REGISTRY"]
release_version = os.environ["RELEASE_VERSION"]
release_commit = os.environ["RELEASE_COMMIT"]

deployments = {
    "user-service": os.environ["USER_DIGEST"],
    "product-service": os.environ["PRODUCT_DIGEST"],
    "order-service": os.environ["ORDER_DIGEST"],
    "frontend": os.environ["FRONTEND_DIGEST"],
}

annotations = {
    "app.devsecops.io/release-version": release_version,
    "app.devsecops.io/release-commit": release_commit,
    "app.devsecops.io/release-trigger": "jenkins-ci",
    "kubernetes.io/change-cause": f"Release {release_version} | Jenkins CI",
}

def indent(line):
    return len(line) - len(line.lstrip())

for service, digest in deployments.items():

    if not digest.startswith("sha256:"):
        raise SystemExit(f"Invalid digest for {service}: {digest}")

    path = Path("kubernetes/deployments") / f"{service}.yaml"

    if not path.exists():
        raise SystemExit(f"Missing manifest: {path}")

    lines = path.read_text().splitlines()

    template_index = next(
        (i for i, line in enumerate(lines)
         if line == "  template:"),
        None
    )

    if template_index is None:
        raise SystemExit(f"Pod template not found: {path}")

    metadata_index = next(
        (i for i in range(template_index + 1, len(lines))
         if lines[i] == "    metadata:"),
        None
    )

    if metadata_index is None:
        raise SystemExit(f"Pod template metadata not found: {path}")

    # Find the end of Pod template metadata.
    metadata_end = len(lines)

    for i in range(metadata_index + 1, len(lines)):
        if lines[i].strip() and indent(lines[i]) <= 4:
            metadata_end = i
            break

    # Preserve labels and remove previous annotations.
    metadata_body = lines[metadata_index + 1:metadata_end]
    preserved = []
    i = 0

    while i < len(metadata_body):
        line = metadata_body[i]

        if line == "      annotations:":
            i += 1

            while i < len(metadata_body):
                current = metadata_body[i]

                if current.strip() and indent(current) <= 6:
                    break

                i += 1

            continue

        preserved.append(line)
        i += 1

    # Add all four release annotations.
    new_annotations = ["      annotations:"]

    for key, value in annotations.items():
        new_annotations.append(f'        {key}: "{value}"')

    lines[metadata_index + 1:metadata_end] = (
        preserved + new_annotations
    )

    # Update only this Deployment's container image.
    image_matches = [
        i for i, line in enumerate(lines)
        if line.lstrip().startswith("image:")
        and f"{registry}/devsecops-{service}" in line
    ]

    if len(image_matches) != 1:
        raise SystemExit(
            f"Expected exactly one image for {service}, "
            f"found {len(image_matches)}"
        )

    image_index = image_matches[0]
    image_indent = " " * indent(lines[image_index])

    lines[image_index] = (
        f"{image_indent}image: "
        f"{registry}/devsecops-{service}@{digest}"
    )

    path.write_text(chr(10).join(lines) + chr(10))

    # Validate every annotation.
    updated = path.read_text()

    for key, value in annotations.items():
        expected = f'{key}: "{value}"'

        if expected not in updated:
            raise SystemExit(
                f"Annotation validation failed: {key} in {path}"
            )

    if f"{registry}/devsecops-{service}@{digest}" not in updated:
        raise SystemExit(f"Image validation failed: {path}")

    print(f"Updated and validated: {service}")
    print(f"  Release: {release_version}")
    print(f"  Commit: {release_commit}")
    print(f"  Change cause: Release {release_version} | Jenkins CI")
    print(f"  Digest: {digest}")

print("All four Deployment manifests updated successfully.")
print("PostgreSQL StatefulSet was not modified.")
PY
                        '''

                        sh '''
                            set -e

                            git config user.name "Jenkins CI"
                            git config user.email "jenkins@localhost"

                            git add kubernetes/deployments/

                            if git diff --cached --quiet; then
                                echo "No GitOps changes detected"
                            else
                                git commit -m "Release v${RELEASE_VERSION} - ${IMAGE_TAG}"
                            fi
                        '''

                        withCredentials([
                            usernamePassword(
                                credentialsId: 'github-gitops',
                                usernameVariable: 'GIT_USERNAME',
                                passwordVariable: 'GIT_TOKEN'
                            )
                        ]) {

                            sh '''
                                set +x

                                cat > "$WORKSPACE/git-askpass.sh" <<'EOF'
#!/bin/sh
case "$1" in
    *Username*) printf '%s\\n' "$GIT_USERNAME" ;;
    *Password*) printf '%s\\n' "$GIT_TOKEN" ;;
esac
EOF

                                chmod 700 "$WORKSPACE/git-askpass.sh"

                                trap 'rm -f "$WORKSPACE/git-askpass.sh"' EXIT

                                GIT_ASKPASS="$WORKSPACE/git-askpass.sh" \
                                GIT_TERMINAL_PROMPT=0 \
                                git push origin HEAD:main
                            '''
                        }
                    }
                }
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: Images pushed to ECR and all four GitOps Deployments updated with release annotations and change-cause.'
        }

        failure {
            echo 'FAILED: Check Jenkins Console Output for the failed stage.'
        }
    }
}
