apiVersion: apps/v1
kind: Deployment
metadata:
  name: simple-cloud-app
  namespace: trabalho-devops
  labels:
    app: simple-cloud-app
spec:
  replicas: 4
  selector:
    matchLabels:
      app: simple-cloud-app
  template:
    metadata:
      labels:
        app: simple-cloud-app
        tier: backend
    spec:
      containers:
        - name: app
          image: __APP_IMAGE__
          imagePullPolicy: Always
          ports:
            - containerPort: 5000
          env:
            - name: REDIS_HOST
              value: redis-service
            - name: REDIS_PORT
              value: "6379"
            - name: APP_VERSION
              value: "1.0.0"
          livenessProbe:
            httpGet:
              path: /health/live
              port: 5000
            initialDelaySeconds: 10
            periodSeconds: 20
            timeoutSeconds: 2
            failureThreshold: 3
          readinessProbe:
            httpGet:
              path: /health/ready
              port: 5000
            initialDelaySeconds: 5
            periodSeconds: 10
            timeoutSeconds: 2
            failureThreshold: 3
          resources:
            requests:
              cpu: "100m"
              memory: "128Mi"
            limits:
              cpu: "500m"
              memory: "256Mi"
