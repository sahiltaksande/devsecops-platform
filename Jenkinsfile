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
    }
}