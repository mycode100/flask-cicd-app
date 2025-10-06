pipeline {
    agent {
        label 'python-agent'  // Use your Docker Python agent
    }
    
    environment {
        APP_NAME = 'flask-cicd-app'
        IMAGE_TAG = "${BUILD_NUMBER}"
    }
    
    stages {
        stage('Checkout & Environment Setup') {
            steps {
                echo 'Setting up Python environment in Docker agent...'
                sh '''
                echo "🐍 Python Environment Setup"
                python3 --version
                pip3 --version
                
                echo "📦 Installing dependencies..."
                pip3 install --user -r requirements.txt
                
                echo "📁 Project structure:"
                ls -la
                '''
            }
        }
        
        stage('Run Tests') {
            steps {
                echo 'Running comprehensive test suite...'
                sh '''
                echo "🧪 Running unit tests with coverage..."
                python3 -m pytest test_app.py -v --cov=app --cov-report=term --cov-report=html
                
                echo "📊 Test Results Summary:"
                python3 -m pytest test_app.py --tb=short
                '''
            }
            post {
                always {
                    // Archive test results if coverage files exist
                    script {
                        if (fileExists('htmlcov/index.html')) {
                            publishHTML([
                                allowMissing: false,
                                alwaysLinkToLastBuild: false,
                                keepAll: true,
                                reportDir: 'htmlcov',
                                reportFiles: 'index.html',
                                reportName: 'Coverage Report'
                            ])
                        }
                    }
                }
            }
        }
        
        stage('Build Docker Image') {
            steps {
                echo 'Building production Docker image...'
                sh '''
                echo "🐳 Building Docker image: ${APP_NAME}:${IMAGE_TAG}"
                docker build -t ${APP_NAME}:${IMAGE_TAG} .
                docker tag ${APP_NAME}:${IMAGE_TAG} ${APP_NAME}:latest
                
                echo "📋 Docker images:"
                docker images | grep ${APP_NAME}
                '''
            }
        }
        
        stage('Deploy Application') {
            steps {
                echo 'Deploying Flask application...'
                sh '''
                echo "🚀 Deploying application..."
                
                # Stop and remove existing container
                docker stop flask-cicd-app-container 2>/dev/null || echo "No existing container to stop"
                docker rm flask-cicd-app-container 2>/dev/null || echo "No existing container to remove"
                
                # Run new container
                docker run -d \
                    --name flask-cicd-app-container \
                    -p 5000:5000 \
                    --health-cmd="curl -f http://localhost:5000/health || exit 1" \
                    --health-interval=30s \
                    --health-timeout=10s \
                    --health-retries=3 \
                    ${APP_NAME}:latest
                
                echo "⏳ Waiting for application to start..."
                sleep 15
                
                echo "🏥 Container health status:"
                docker ps --filter name=flask-cicd-app-container
                '''
            }
        }
        
        stage('Verify Deployment') {
            steps {
                echo 'Performing deployment verification...'
                sh '''
                echo "✅ Deployment verification started..."
                
                # Check if container is running
                if docker ps | grep -q flask-cicd-app-container; then
                    echo "✅ Container is running"
                else
                    echo "❌ Container not found"
                    exit 1
                fi
                
                # Test health endpoint
                echo "🏥 Testing health endpoint..."
                curl -f -s http://localhost:5000/health | python3 -m json.tool
                
                # Test API endpoints
                echo "🔍 Testing API endpoints..."
                echo "Home endpoint:"
                curl -f -s http://localhost:5000/ | python3 -m json.tool
                
                echo "Users endpoint:"
                curl -f -s http://localhost:5000/api/users | python3 -m json.tool
                
                echo "Single user endpoint:"
                curl -f -s http://localhost:5000/api/users/1 | python3 -m json.tool
                
                # Test POST endpoint
                echo "Testing POST endpoint:"
                curl -f -s -X POST http://localhost:5000/api/users \
                    -H "Content-Type: application/json" \
                    -d '{"name": "CI/CD User", "email": "cicd@example.com"}' \
                    | python3 -m json.tool
                '''
            }
        }
    }
    
    post {
        success {
            echo '🎉 Flask CI/CD Pipeline completed successfully!'
            echo '🌐 Application is running at: http://localhost:5000'
            echo '🏥 Health check: http://localhost:5000/health'
            echo '📊 API endpoints: http://localhost:5000/api/users'
            script {
                // Get container logs for success verification
                sh 'echo "📜 Application logs:" && docker logs --tail=10 flask-cicd-app-container'
            }
        }
        failure {
            echo '❌ Pipeline failed! Debugging information:'
            script {
                // Enhanced error reporting
                sh '''
                echo "🔍 Container status:"
                docker ps -a | grep flask-cicd-app || echo "No container found"
                
                echo "📜 Container logs:"
                docker logs flask-cicd-app-container 2>/dev/null || echo "No logs available"
                
                echo "🐳 Docker images:"
                docker images | grep flask-cicd-app || echo "No images found"
                
                echo "🔧 Python environment:"
                python3 --version || echo "Python not available"
                pip3 list | grep -E "(flask|pytest)" || echo "Flask/pytest not installed"
                '''
            }
        }
        always {
            echo '🧹 Cleaning up resources...'
            sh '''
            # Clean up old images (keep latest)
            docker image prune -f || true
            
            echo "✅ Cleanup completed"
            '''
        }
    }
}
