
pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Gitleaks Secret Scan') {
            steps {
                sh '''
                    gitleaks detect --source . --no-git --redact --exit-code 1
                '''
            }
        }

        stage('User Service Tests') {
            steps {
                dir('user-service') {
                    sh '''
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
                    trivy image --severity HIGH,CRITICAL --exit-code 1 --ignore-unfixed devsecops-user-service:latest
                    trivy image --severity HIGH,CRITICAL --exit-code 1 --ignore-unfixed devsecops-product-service:latest
                    trivy image --severity HIGH,CRITICAL --exit-code 1 --ignore-unfixed devsecops-order-service:latest
                    trivy image --severity HIGH,CRITICAL --exit-code 1 --ignore-unfixed devsecops-frontend:latest
                '''
            }
        }
    }
}
