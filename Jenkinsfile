pipeline {
    agent any
    
    environment {
        APP_NAME = 'flask-cicd-app'
        IMAGE_TAG = "${BUILD_NUMBER}"
    }
    
    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out code from Git...'
                // Code is already checked out by Jenkins
                sh 'ls -la'
            }
        }
        
        stage('Setup Python Environment') {
            steps {
                echo 'Setting up Python environment...'
                sh '''
                python3 --version
                pip3 --version
                pip3 install -r requirements.txt
                '''
            }
        }
        
        stage('Run Tests') {
            steps {
                echo 'Running unit tests...'
                sh '''
                python3 -m pytest test_app.py -v --cov=app --cov-report=xml --cov-report=term
                '''
            }
            post {
                always {
                    // Archive test results
                    publishHTML([
                        allowMissing: false,
                        alwaysLinkToLastBuild: false,
                        keepAll: true,
                        reportDir: '.',
                        reportFiles: 'coverage.xml',
                        reportName: 'Coverage Report'
                    ])
                }
            }
        }
        
        stage('Build Docker Image') {
            steps {
                echo 'Building Docker image...'
                sh '''
                docker build -t ${APP_NAME}:${IMAGE_TAG} .
                docker tag ${APP_NAME}:${IMAGE_TAG} ${APP_NAME}:latest
                '''
            }
        }
        
        stage('Deploy') {
            steps {
                echo 'Deploying application...'
                sh '''
                # Stop any running container
                docker stop flask-cicd-app-container || true
                docker rm flask-cicd-app-container || true
                
                # Run new container
                docker run -d \
                    --name flask-cicd-app-container \
                    -p 5000:5000 \
                    ${APP_NAME}:latest
                
                # Wait for container to start
                sleep 10
                '''
            }
        }
        
        stage('Verify Deployment') {
            steps {
                echo 'Verifying deployment...'
                sh '''
                # Check if container is running
                docker ps | grep flask-cicd-app-container
                
                # Test health endpoint
                curl -f http://localhost:5000/health
                
                # Test API endpoint
                curl -f http://localhost:5000/api/users
                '''
            }
        }
    }
    
    post {
        success {
            echo 'Pipeline completed successfully! 🎉'
            echo 'Application is running at http://localhost:5000'
        }
        failure {
            echo 'Pipeline failed! 😞'
            sh 'docker logs flask-cicd-app-container || true'
        }
        always {
            // Clean up
            sh 'docker system prune -f || true'
        }
    }
}
