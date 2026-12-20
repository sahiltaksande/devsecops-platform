
pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out DevSecOps platform source code'
                checkout scm
            }
        }

        stage('User Service Tests') {
            steps {
                dir('user-service') {
                    sh '''
                        docker run --rm \
                          -v "$PWD:/app" \
                          -w /app \
                          python:3.12-slim \
                          sh -c "pip install --no-cache-dir -r requirements.txt && python -m pytest -v"
                    '''
                }
            }
        }

        stage('Product Service Tests') {
            steps {
                dir('product-service') {
                    sh '''
                        docker run --rm \
                          -v "$PWD:/app" \
                          -w /app \
                          python:3.12-slim \
                          sh -c "pip install --no-cache-dir -r requirements.txt && python -m pytest -v"
                    '''
                }
            }
        }

        stage('Order Service Tests') {
            steps {
                dir('order-service') {
                    sh '''
                        docker run --rm \
                          -v "$PWD:/app" \
                          -w /app \
                          python:3.12-slim \
                          sh -c "pip install --no-cache-dir -r requirements.txt && python -m pytest -v"
                    '''
                }
            }
        }
    }
}
