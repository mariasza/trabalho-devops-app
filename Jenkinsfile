pipeline {
    agent any

    environment {
        APP_NAME = 'trabalho-devops-app'
        K8S_NAMESPACE = 'trabalho-devops'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Docker Hub Login') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
                    sh 'echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin'
                }
            }
        }

        stage('Build and Push Image') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
                    sh '''
                        IMAGE="$DH_USER/$APP_NAME:$BUILD_NUMBER"
                        LATEST_IMAGE="$DH_USER/$APP_NAME:latest"

                        docker build -t "$IMAGE" ./app
                        docker tag "$IMAGE" "$LATEST_IMAGE"

                        docker push "$IMAGE"
                        docker push "$LATEST_IMAGE"

                        echo "$IMAGE" > image.txt
                    '''
                }
            }
        }

        stage('Render Kubernetes Manifests') {
            steps {
                sh '''
                    IMAGE=$(cat image.txt)
                    chmod +x scripts/render-k8s.sh
                    scripts/render-k8s.sh "$IMAGE"
                '''
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                withCredentials([file(credentialsId: 'kubeconfig-lab', variable: 'KUBECONFIG_FILE')]) {
                    sh '''
                        export KUBECONFIG="$KUBECONFIG_FILE"
                        chmod +x scripts/deploy-generated.sh
                        scripts/deploy-generated.sh
                    '''
                }
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'k8s/generated/*.yaml, image.txt', fingerprint: true
        }
    }
}
