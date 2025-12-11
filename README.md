# Flask + MongoDB Deployment on Minikube (with Autoscaling)

This repository contains a Python Flask application connected to MongoDB, deployed on a Kubernetes cluster (Minikube).  
It includes:

- Dockerfile + Docker build/push instructions  
- Full Kubernetes manifests (Deployment, StatefulSet, Services, PVC, Secrets, HPA)  
- DNS resolution explanation  
- Resource requests & limits explanation  
- Design choices  
- Testing & verification outputs (`TESTING.md`)  
- Screenshots stored under `IMG/`

---

## 📁 Project Structure
flask-mongodb-app/
│── app.py
│── requirements.txt
│── Dockerfile
│── README.md
│── TESTING.md
│── IMG/
│ ├─ pods.png
│ ├─ hpa.png
│ ├─ service-url.png
│ ├─ mongo-logs.png
│── artifacts/
│ ├─ pods.txt
│ ├─ hpa.txt
│ ├─ top-pods.txt
│ ├─ mongo-logs.txt
│── k8s/
├─ mongo-secret.yaml
├─ mongo-headless-svc.yaml
├─ mongo-statefulset.yaml
├─ mongo-svc.yaml
├─ flask-deployment.yaml
├─ flask-service.yaml
└─ flask-hpa.yaml


---

## 🐳 Docker Image Build & Push Instructions

### **1. Build Docker image**
docker build -t <dockerhub-username>/flask-mongo-app:1.0.0 .

### **2. Login to Docker Hub**
docker login

### **3. Push image**
docker push <dockerhub-username>/flask-mongo-app:1.0.0


---

## ☸️ Deploying to Minikube
### **1. Start minikube**
minikube start
minikube addons enable metrics-server

### **2. Apply Kubernetes Resources**
kubectl apply -f k8s/

### **3. Verify Pods**
kubectl get pods -o wide


---

## 🌐 Accessing the Flask Service
minikube service flask-service --url


---

## 📦 MongoDB StatefulSet + Authentication
MongoDB uses:
StatefulSet
PVC (Persistent data)
Secret for credentials
Headless service for DNS

View Logs:
kubectl logs mongo-0 -c mongo


---

## 🔎 DNS Resolution in Kubernetes
Kubernetes uses CoreDNS so pods can reach each other using service names, not IPs.

Example:
Flask connects to MongoDB at:
mongo.default.svc.cluster.local

StatefulSet Pod DNS example:
mongo-0.mongo-headless.default.svc.cluster.local

DNS ensures stable communication even if pod IP changes.


---

## 📊 Resource Requests & Limits
requests:
  cpu: 0.2
  memory: 250Mi
limits:
  cpu: 0.5
  memory: 500Mi
Requests: minimum guaranteed
Limits: maximum allowed

Chosen for:
Stability on Minikube
Preventing resource starvation
Demonstrating Kubernetes best practices


---

## 📈 Horizontal Pod Autoscaler (HPA)
Configured for Flask:
Minimum replicas: 2
Maximum replicas: 5
CPU target: 70%

Check HPA:
kubectl get hpa flask-hpa -o wide
kubectl apply -f k8s/flask-hpa.yaml
