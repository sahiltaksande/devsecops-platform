
pipeline {
    agent any

    environment {
        AWS_DEFAULT_REGION = 'ap-south-1'
        AWS_ACCOUNT_ID = '742875367662'
        ECR_REGISTRY = '742875367662.dkr.ecr.ap-south-1.amazonaws.com'
        GITOPS_REPO = 'https://github.com/sahiltaksande/devsecops-gitops.git'
        RELEASE_VERSION = '2.0'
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

                    echo "Building images with tag: ${env.IMAGE_TAG}"
                    echo "Release version: ${env.RELEASE_VERSION}"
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
                        "RELEASE_COMMIT=${env.IMAGE_TAG}"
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
}

def indentation(line):
    return len(line) - len(line.lstrip())

for service, digest in deployments.items():

    if not digest.startswith("sha256:"):
        raise SystemExit(f"Invalid digest for {service}: {digest}")

    path = Path("kubernetes/deployments") / (service + ".yaml")

    if not path.exists():
        raise SystemExit(f"Missing manifest: {path}")

    lines = path.read_text().splitlines()

    # Locate Deployment spec
    spec_index = next(
        (i for i, line in enumerate(lines)
         if line == "spec:"),
        None
    )

    if spec_index is None:
        raise SystemExit(f"Deployment spec not found: {path}")

    # Locate Pod template
    template_index = next(
        (i for i in range(spec_index + 1, len(lines))
         if lines[i] == "  template:"),
        None
    )

    if template_index is None:
        raise SystemExit(f"Pod template not found: {path}")

    # Locate Pod template metadata
    metadata_index = next(
        (i for i in range(template_index + 1, len(lines))
         if lines[i] == "    metadata:"),
        None
    )

    if metadata_index is None:
        raise SystemExit(f"Pod template metadata not found: {path}")

    # Locate annotations within Pod template metadata
    annotations_index = next(
        (i for i in range(metadata_index + 1, len(lines))
         if indentation(lines[i]) <= 4
         or lines[i] == "      annotations:"),
        None
    )

    if annotations_index is not None and lines[annotations_index] == "      annotations:":
        block_start = annotations_index + 1
        block_end = block_start

        while block_end < len(lines):
            line = lines[block_end]

            if line.strip() and indentation(line) <= 6:
                break

            block_end += 1

        existing = {}

        for key, value in annotations.items():
            existing[key] = f'        {key}: "{value}"'

        for key, new_line in existing.items():
            found = False

            for i in range(block_start, block_end):
                if lines[i].strip().startswith(key + ":"):
                    lines[i] = new_line
                    found = True
                    break

            if not found:
                lines.insert(block_end, new_line)
                block_end += 1

    else:
        new_annotations = ["      annotations:"]

        for key, value in annotations.items():
            new_annotations.append(f'        {key}: "{value}"')

        lines[metadata_index + 1:metadata_index + 1] = new_annotations

    # Update immutable image digest
    image_updated = False

    for index, line in enumerate(lines):
        if (
            line.lstrip().startswith("image:")
            and f"devsecops-{service}" in line
        ):
            indent = line[:indentation(line)]

            lines[index] = (
                f"{indent}image: "
                f"{registry}/devsecops-{service}@{digest}"
            )

            image_updated = True
            break

    if not image_updated:
        raise SystemExit(f"Image reference not found for {service}")

    path.write_text("\\n".join(lines) + "\\n")

    print(f"Updated {service}")
    print(f"  Image digest: {digest}")
    print(f"  Release version: {release_version}")
    print(f"  Release commit: {release_commit}")

print("All four deployment manifests updated successfully.")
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
            echo 'SUCCESS: Images pushed to ECR and GitOps repository updated with release annotations.'
        }

        failure {
            echo 'FAILED: Check the Jenkins Console Output for the failed stage.'
        }
    }
}
