# Trabalho DevOps - solução mínima pronta

Este projeto foi montado para atingir a rubrica com a menor complexidade possível:

- aplicação Python/Flask instrumentada com métricas Prometheus;
- Redis interno via `ClusterIP`;
- `Deployment` da aplicação com **4 réplicas**;
- aplicação exposta por `NodePort`;
- `readinessProbe` e `livenessProbe`;
- Prometheus com armazenamento persistente via `PersistentVolumeClaim`;
- Grafana no cluster, provisionado com dashboard pronto e **único componente de monitoramento acessível externamente**;
- pipeline em `Jenkinsfile`;
- stress test com **interface gráfica** (`Locust`) e também por **script** (`k6`).

## Estrutura do projeto

```text
app/                         # aplicação Flask + Dockerfile
docker-compose.local.yml     # bind mount + volume Docker
docker-compose.jenkins.yml   # Jenkins local com volume + bind do docker.sock
jenkins/                     # imagem do Jenkins com docker CLI + kubectl
k8s/base/                    # manifests fixos
k8s/templates/               # manifest template da app
k8s/generated/               # manifests renderizados com sua imagem
scripts/                     # utilitários
stress/                      # locust (UI) e k6 (script)
Jenkinsfile                  # pipeline pronta
```

## O que já está pronto

### Aplicação

Endpoints da app:

- `/` resposta principal
- `/work?loops=300000` gera carga de CPU para o stress test
- `/metrics` métricas Prometheus
- `/health/live` liveness
- `/health/ready` readiness com teste de conexão ao Redis

### Kubernetes

Já estão prontos:

- Namespace `trabalho-devops`
- `Deployment` da app com 4 réplicas
- `Service` NodePort da app em `30080`
- `Deployment` + `Service` ClusterIP do Redis
- Prometheus com PVC
- Grafana com datasource e dashboard provisionados
- `Service` NodePort do Grafana em `30300`

### Docker

O arquivo `docker-compose.local.yml` demonstra:

- **bind mount**: `./app:/app`
- **volume nomeado**: `redis_data:/data`

O arquivo `docker-compose.jenkins.yml` também demonstra:

- **volume nomeado**: `jenkins_home:/var/jenkins_home`
- **bind mount**: `/var/run/docker.sock:/var/run/docker.sock`

## Passo a passo mínimo para você executar

### 1) Buildar e publicar no Docker Hub

Faça login e publique sua imagem:

```bash
docker login
docker build -t mariainfnet/trabalho-devops-app:1.0.0 ./app
docker push mariainfnet/trabalho-devops-app:1.0.0
docker tag mariainfnet/trabalho-devops-app:1.0.0 mariainfnet/trabalho-devops-app:latest
docker push mariainfnet/trabalho-devops-app:latest
```

### 2) Renderizar os manifests com a sua imagem

```bash
./scripts/render-k8s.sh mariainfnet/trabalho-devops-app:latest
```

### 3) Aplicar no cluster

```bash
./scripts/deploy-generated.sh
```

Se quiser fazer manualmente:

```bash
kubectl apply -f k8s/generated/00-namespace.yaml
kubectl apply -f k8s/generated/
```

### 4) Verificar se tudo subiu

```bash
kubectl -n trabalho-devops get pods
kubectl -n trabalho-devops get svc
kubectl -n trabalho-devops get pvc
```

Resultado esperado:

- 4 pods da app
- 1 pod do Redis
- 1 pod do Prometheus
- 1 pod do Grafana
- `app-service` em NodePort `30080`
- `grafana-service` em NodePort `30300`
- `prometheus-pvc` em `Bound`

### 5) Descobrir o IP do nó

Em Minikube com driver Docker, use túneis:

```bash
minikube service -n trabalho-devops app-service --url
minikube service -n trabalho-devops grafana-service --url
```

Ou abra diretamente no navegador:

```bash
minikube service -n trabalho-devops app-service
minikube service -n trabalho-devops grafana-service
```

**Nota:** Os túneis precisam ficar rodando. Os comandos vão imprimir as URLs locais (ex: `http://127.0.0.1:xxxxx`).

Em cluster genérico (cloud/bare metal):

```bash
kubectl get nodes -o wide
# Acesse: http://IP_DO_NODE:30080/ (app) e http://IP_DO_NODE:30300/ (grafana)
```

Login padrão do Grafana:

- usuário: `admin`
- senha: `admin123`

## Stress test

### Opção 1: interface gráfica com Locust

Instale e rode (substitua pela URL do túnel do app-service):

```bash
pip install locust
locust -f stress/locustfile.py --host http://127.0.0.1:PORT_DO_APP_TUNNEL
```

Abra:

```text
http://127.0.0.1:8089
```

Na interface, informe por exemplo:

- Number of users: `100`
- Spawn rate: `10`

Enquanto o teste roda, abra o Grafana e tire o print do dashboard variando.

### Opção 2: script com k6

```bash
k6 run -e BASE_URL=http://127.0.0.1:PORT_DO_APP_TUNNEL stress/k6.js
```

## Pipeline com Jenkins

### Subir Jenkins local

```bash
docker compose -f docker-compose.jenkins.yml up -d --build
```

Abra:

```text
http://127.0.0.1:8080
```

### Configuração mínima do Jenkins

1. Criar um job do tipo **Pipeline**.
2. Apontar para este repositório.
3. Cadastrar credencial `dockerhub-creds` do tipo username/password.
4. Cadastrar credencial `kubeconfig-lab` do tipo **Secret file**, usando seu arquivo `kubeconfig`.
5. Executar o pipeline.

A pipeline já faz:

- checkout
- login no Docker Hub
- build da imagem
- push
- render dos manifests
- deploy no Kubernetes

## Evidências que você precisa coletar

Tire prints destes itens para colar no relatório:

1. `docker image ls`
2. `docker push` concluído
3. `kubectl get pods -n trabalho-devops`
4. `kubectl get svc -n trabalho-devops`
5. aplicação aberta no NodePort
6. Grafana aberto com dashboard
7. Jenkins pipeline executando/concluída
8. stress test em execução
9. dashboard do Grafana sofrendo alteração durante o stress test

## Possíveis ajustes manuais

### PVC do Prometheus

Se seu cluster **não tiver StorageClass padrão**, o PVC pode ficar em `Pending`.
Nesse caso, você precisa:

- editar `k8s/base/33-prometheus-pvc.yaml`
- adicionar `storageClassName: NOME_DA_SUA_STORAGECLASS`

Veja as storage classes:

```bash
kubectl get storageclass
```

### Pull da imagem privada

Se seu repositório Docker Hub estiver privado:

- torne a imagem pública, ou
- configure `imagePullSecrets` no `Deployment`

## Roteiro rápido para demonstrar a rubrica

1. mostrar a imagem da app no Docker Hub
2. mostrar o `docker-compose.local.yml` e `docker-compose.jenkins.yml` para bind/volume
3. mostrar `kubectl get pods` com 4 réplicas da app
4. mostrar `kubectl get svc` com NodePort da app e Grafana, ClusterIP do Redis e Prometheus
5. mostrar liveness/readiness no manifest da app
6. abrir Grafana com dashboard pronto
7. iniciar Locust ou k6
8. mostrar o dashboard mudando
9. mostrar pipeline no Jenkins

## Observação importante

O trabalho pede PDF no final. Então:

1. preencha o arquivo `.docx` do relatório;
2. insira seus prints;
3. exporte para PDF;
4. renomeie no formato exigido pelo Moodle.

Sugestão de nome final:

```text
SEUNOME_NOMEDADISCIPLINA_pd.pdf
```
