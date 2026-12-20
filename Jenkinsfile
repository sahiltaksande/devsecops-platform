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
                        python -m pip install -r requirements.txt
                        python -m pytest -v
                    '''
                }
            }
        }

        stage('Product Service Tests') {
            steps {
                dir('product-service') {
                    sh '''
                        python -m pip install -r requirements.txt
                        python -m pytest -v
                    '''
                }
            }
        }

        stage('Order Service Tests') {
            steps {
                dir('order-service') {
                    sh '''
                        python -m pip install -r requirements.txt
                        python -m pytest -v
                    '''
                }
            }
        }
    }
}