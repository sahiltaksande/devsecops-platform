
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm

                script {
                    def commit = sh(
                        script: 'git rev-parse HEAD',
                        returnStdout: true
                    ).trim()

                    if (!(commit ==~ /^[0-9a-f]{40}$/)) {
                        error("Invalid Git commit SHA: ${commit}")
                    }

                    def imageTag = commit.substring(0, 12)

                    env.GIT_COMMIT_FULL = commit
                    env.IMAGE_TAG = imageTag

                    echo "======================================"
                    echo "CHECKOUT INFORMATION"
                    echo "Full commit: ${commit}"
                    echo "Image tag: ${imageTag}"
                    echo "======================================"

                    sh '''
                        set -eu
                        echo "Git HEAD: $(git rev-parse HEAD)"
                        echo "Git short SHA: $(git rev-parse --short=12 HEAD)"
                    '''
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

        stage('Validate Image Tag') {
            steps {
                script {
                    def tag = env.IMAGE_TAG?.trim()
                    def commit = env.GIT_COMMIT_FULL?.trim()

                    if (!tag) {
                        error('IMAGE_TAG is empty. Checkout stage did not set it.')
                    }

                    if (!(tag ==~ /^[0-9a-f]{12}$/)) {
                        error("Invalid IMAGE_TAG: ${tag}")
                    }

                    if (!commit || commit.substring(0, 12) != tag) {
                        error('IMAGE_TAG does not match GIT_COMMIT_FULL.')
                    }

                    echo "Validated IMAGE_TAG: ${tag}"
                }
            }
        }

        stage('Build Docker Images') {
            steps {
                sh '''
                    set -eu

                    echo "Building images with tag: ${IMAGE_TAG}"

                    test -n "${IMAGE_TAG}"

                    docker build -t devsecops-user-service:${IMAGE_TAG} ./user-service
                    docker build -t devsecops-product-service:${IMAGE_TAG} ./product-service
                    docker build -t devsecops-order-service:${IMAGE_TAG} ./order-service
                    docker build -t devsecops-frontend:${IMAGE_TAG} ./frontend
                '''
            }
        }

        stage('Prepare Image Artifacts') {
            steps {
                sh '''
                    set -eu

                    test -n "${IMAGE_TAG}"

                    mkdir -p images

                    docker save \
                        -o images/user-service.tar \
                        devsecops-user-service:${IMAGE_TAG}

                    docker save \
                        -o images/product-service.tar \
                        devsecops-product-service:${IMAGE_TAG}

                    docker save \
                        -o images/order-service.tar \
                        devsecops-order-service:${IMAGE_TAG}

                    docker save \
                        -o images/frontend.tar \
                        devsecops-frontend:${IMAGE_TAG}
                '''
            }
        }

        stage('Trivy Image Scan') {
            steps {
                sh '''
                    set -e

                    trivy image --input images/user-service.tar \
                        --severity HIGH,CRITICAL --exit-code 1 --ignore-unfixed

                    trivy image --input images/product-service.tar \
                        --severity HIGH,CRITICAL --exit-code 1 --ignore-unfixed

                    trivy image --input images/order-service.tar \
                        --severity HIGH,CRITICAL --exit-code 1 --ignore-unfixed

                    trivy image --input images/frontend.tar \
                        --severity HIGH,CRITICAL --exit-code 1 --ignore-unfixed
                '''
            }
        }

        stage('Archive Tested Images') {
            steps {
                archiveArtifacts(
                    artifacts: 'images/*.tar',
                    fingerprint: true,
                    onlyIfSuccessful: true
                )
            }
        }

        stage('Trigger CD Pipeline') {
            steps {
                script {
                    echo "CI passed. Triggering CD."
                    echo "Commit: ${env.GIT_COMMIT_FULL}"
                    echo "Image tag: ${env.IMAGE_TAG}"
                    echo "CI build: ${env.BUILD_NUMBER}"

                    build(
                        job: 'devsecops-platform-cd',
                        parameters: [
                            string(
                                name: 'GIT_COMMIT',
                                value: env.GIT_COMMIT_FULL
                            ),
                            string(
                                name: 'IMAGE_TAG',
                                value: env.IMAGE_TAG
                            ),
                            string(
                                name: 'CI_BUILD_NUMBER',
                                value: env.BUILD_NUMBER
                            )
                        ],
                        wait: true,
                        propagate: true
                    )
                }
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: CI passed and CD completed successfully.'
        }

        failure {
            echo 'FAILED: CI or downstream CD failed. Check console output.'
        }

        always {
            echo 'CI pipeline execution finished.'
        }
    }
}
