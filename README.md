# Assignment Submission Portal - Jenkins CI (CSC418 Assignment 3)

Flask + SQLite portal with automated tests. CI is done with **Jenkins** using a
**Controller + Agent** architecture in Docker. Registration number used for all
resource names: `fa23-bai-008`.

## Project files
| File | Purpose |
|---|---|
| `app.py` | Flask submission portal (validates fields and URL, saves to SQLite) |
| `tests/test_app.py` | 3 automated tests (valid, missing reg no, invalid URL) |
| `generate_report.py` | Builds `ci-test-report.json` from real pytest results |
| `send_report.py` | Posts the JSON report to the local receiver |
| `receiver.py` | Local report receiver (port 5001, 0.0.0.0) |
| `Jenkinsfile` | Declarative pipeline, runs on the agent |
| `jenkins/Dockerfile.agent` | Agent image (inbound agent + Python + git) |

## Run the app locally
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py            # http://127.0.0.1:5000
python -m pytest tests/ -v
```

## Start the local report receiver (outside Docker, before every pipeline run)
```
set REPORT_TOKEN=your-secret          (PowerShell: $env:REPORT_TOKEN = "your-secret")
python receiver.py                    # listens on 0.0.0.0:5001
```
Jenkins sends reports to `http://host.docker.internal:5001/report`.
The same token must be stored in Jenkins as a *Secret text* credential with ID `report-token`.

## Jenkins setup (Docker Desktop, Windows 11, WSL 2)
```
docker network create fa23-bai-008-jenkins-network
docker volume create fa23-bai-008-jenkins-home
docker volume create fa23-bai-008-agent-workspace

docker run -d --name fa23-bai-008-jenkins-controller ^
  --network fa23-bai-008-jenkins-network --cpus 2 --memory 2g ^
  -p 8080:8080 -p 50000:50000 ^
  -v fa23-bai-008-jenkins-home:/var/jenkins_home jenkins/jenkins:lts-jdk17

docker build -t fa23-bai-008-agent-image -f jenkins/Dockerfile.agent .
```
In Jenkins: Manage Jenkins > Nodes > Built-In Node > set **Number of executors = 0**.
Create node `fa23-bai-008-linux` (Permanent Agent, 1 executor, label `fa23-bai-008-linux`,
remote root `/home/jenkins/agent`), copy its secret, then:
```
docker run -d --name fa23-bai-008-jenkins-agent ^
  --network fa23-bai-008-jenkins-network --cpus 1 --memory 1g ^
  -v fa23-bai-008-agent-workspace:/home/jenkins/agent ^
  -e JENKINS_URL=http://fa23-bai-008-jenkins-controller:8080 ^
  -e JENKINS_WEB_SOCKET=true -e JENKINS_AGENT_NAME=fa23-bai-008-linux ^
  -e JENKINS_SECRET=<secret> -e JENKINS_AGENT_WORKDIR=/home/jenkins/agent ^
  fa23-bai-008-agent-image
```
Create Pipeline job `fa23-bai-008-assignment-pipeline` ("Pipeline script from SCM",
Git, this repo, branch `main`, script path `Jenkinsfile`).

## Pipeline stages
Checkout > Environment Check > Install Dependencies > Test > Generate Report >
Archive Artifacts > Send Report. A failed test still generates, archives and sends
the report, and then marks the build FAILED. Builds start automatically via SCM polling
(every ~2 minutes).

## Resource monitoring
```
docker stats fa23-bai-008-jenkins-controller fa23-bai-008-jenkins-agent
```

## Demo (success, failure, fix)
1. Push working code -> green build and report `status: passed`.
2. `powershell demo/break.ps1` -> red build, report shows `failed`.
3. `powershell demo/fix.ps1` -> green build again.
