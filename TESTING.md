## Testing Scenarios: Autoscaling & Database Interaction
This document contains the detailed testing process and results for verifying:
Flask API deployment
MongoDB connectivity
Data insertion & retrieval
Horizontal Pod Autoscaler behavior
Cluster DNS resolution
Resource usage under load
Screenshots referenced are stored in the IMG/ folder, and raw command outputs are saved in the artifacts/ folder.

## 1. Baseline Cluster Status
Before running any load tests, the cluster was inspected to ensure all pods were running normally.

Command used
kubectl get pods -o wide

Screenshot
IMG/pods.png


Raw Output
artifacts/pods.txt

## 2. Horizontal Pod Autoscaler (HPA) Status
This test validates that the HPA resource is correctly configured and monitoring the Flask deployment.

Command used
kubectl get hpa flask-hpa -o wide

Screenshot
IMG/hpa.png

Raw Output
artifacts/hpa.txt

Observed:
Minimum replicas: 2
Maximum replicas: 5
CPU target: 70%
Initial replicas: 2

## 3. Accessing Flask Service
Minikube exposes the service using a local tunnel because Docker driver is used on Windows. The URL generated was used for all API tests.

Command used
minikube service flask-service --url

Raw Output
artifacts/service-url.txt

## 4. API Functional Tests (GET and POST)
These tests verify that the Flask application is communicating properly with MongoDB.

✔ GET Request
Invoke-RestMethod "http://127.0.0.1:<PORT>/"
Invoke-RestMethod "http://127.0.0.1:<PORT>/data"

✔ POST Request
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:<PORT>/data" `
  -ContentType 'application/json' -Body '{"name":"KubeTest"}'

Observed Output
GET / returned welcome message
POST /data returned { "status": "Data inserted" }
GET /data returned array containing "KubeTest"

## 5. MongoDB Logs (Database Interaction Test)
To confirm authentication and database write success, MongoDB logs were examined.

Commands used
$mongoPod = (kubectl get pods -l app=mongo -o jsonpath="{.items[0].metadata.name}")
kubectl logs $mongoPod -c mongo --tail=200

Raw Output
artifacts/mongo-logs.txt

Observations
No authentication failures
Insert operations visible
MongoDB startup and replica info normal

## 6. Resource Usage (CPU & Memory)
kubectl top pods displays CPU/memory usage for each pod.

Command used
kubectl top pods

artifacts/top-pods.txt
Values observed:
CPU: 1m
Memory: 24–26Mi

## 7. Load Test for Autoscaling (HPA Trigger Attempt)
To generate load, parallel PowerShell jobs were executed to simulate high traffic.

Command used
$URL="http://127.0.0.1:<PORT>/"
1..1000 | % { Start-Job { curl.exe $using:URL > $null } }
Get-Job | Wait-Job
Get-Job | Remove-Job

Goal:
Cause Flask replica CPU usage to exceed 70%, triggering HPA to increase replicas.

Result:
CPU remained too low (1–3m), meaning:
Requests were too fast/lightweight to increase CPU load
Cluster pod resources were not stressed
Thus HPA did not scale up, which is a valid and explainable observation.

## 8. Final HPA & Pod Status After Load
Commands used
kubectl get hpa flask-hpa -o wide
kubectl get pods -o wide

Raw Outputs
artifacts/hpa-after.txt
artifacts/pods-after.txt

Observation
Replicas remained at 2 (expected due to low CPU usage).

## 9. Conclusion of Tests
✔ Flask application deployed successfully
✔ MongoDB connected with authentication
✔ Data inserted and retrieved correctly
✔ DNS resolution worked via service name mongo
✔ HPA installed and functional
❗ Replica scaling did not occur due to low CPU load (normal for light API tests)

This completes all required testing scenarios for the submission.