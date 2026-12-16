// CSC418 Assignment 3 - Jenkins pipeline (runs on the Jenkins Agent, never the Controller)
pipeline {
    agent { label 'fa23-bai-008-linux' }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '20', artifactNumToKeepStr: '20'))
    }

    // Automatic triggering without a tunnel: Jenkins polls GitHub for new commits.
    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        REPORT_URL = 'http://host.docker.internal:5001/report'
    }

    stages {
        stage('Checkout') {
            steps {
                // Checks out the exact revision that triggered this build
                checkout scm
                sh 'git log -1 --oneline'
            }
        }

        stage('Environment Check') {
            steps {
                echo "Job name     : ${env.JOB_NAME}"
                echo "Build number : ${env.BUILD_NUMBER}"
                echo "Agent name   : ${env.NODE_NAME}"
                sh 'echo "Workspace    : $WORKSPACE" && hostname && python3 --version'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --default-timeout=100 --retries 10 -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                // Do not stop the pipeline on test failure: the report must still be
                // generated, archived and sent. The build is marked FAILED in post{}.
                script {
                    env.TEST_EXIT = sh(
                        returnStatus: true,
                        script: '''
                            . venv/bin/activate
                            python -m pytest tests/ -v --json-report --json-report-file=pytest-results.json
                        '''
                    ).toString()
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '''
                    . venv/bin/activate
                    python generate_report.py
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'ci-test-report.json, pytest-results.json', fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                withCredentials([string(credentialsId: 'report-token', variable: 'REPORT_TOKEN')]) {
                    sh '''
                        . venv/bin/activate
                        python send_report.py
                    '''
                }
            }
        }
    }

    post {
        always {
            script {
                // A failed test must mark the whole build as FAILED
                if (env.TEST_EXIT && env.TEST_EXIT != '0') {
                    currentBuild.result = 'FAILURE'
                    echo 'Automated tests FAILED -> build marked FAILED'
                }
            }
        }
    }
}
