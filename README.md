# Kubernetes + ETL: ingestão de dados da Random User para PostgreSQL

## Visão geral

Este projeto demonstra uma solução completa de engenharia de dados em ambiente Kubernetes, combinando containers, orquestração, persistência, automação e processamento ETL. A aplicação Python consome a API Random User, transforma os dados e os carrega em um banco PostgreSQL executando dentro de um cluster Kind.

O objetivo principal é mostrar, de forma prática e profissional, como construir um pipeline de dados simples, confiável e automatizado em um ambiente realista de produção, com foco em:

- orquestração com Kubernetes;
- persistência de dados;
- gerenciamento de configuração com ConfigMap e Secret;
- containerização com Docker;
- automação com CronJob;
- integração entre aplicações Python e PostgreSQL.

---

## Arquitetura da solução

A solução é composta por:

- um cluster Kubernetes criado com Kind;
- um namespace dedicado para a infraestrutura e o fluxo ETL;
- um banco PostgreSQL com persistência em volume local;
- uma aplicação Python que realiza a ingestão, transformação e carga (ETL);
- um CronJob que executa a aplicação a cada 5 minutos.

```mermaid
flowchart LR
    A[API Random User] --> B[Python ETL]
    B --> C[PostgreSQL]
    C --> D[Persistência em PVC]
    B --> E[CronJob Kubernetes]
    E --> B
```

### Fluxo de execução

1. A aplicação Python acessa a API Random User.
2. Os dados são extraídos e transformados em um formato estruturado.
3. Os registros são inseridos na tabela PostgreSQL.
4. O CronJob executa esse processo automaticamente a cada 5 minutos.

---

## Tecnologias utilizadas

- Kubernetes
- Kind
- Docker
- Python
- Requests
- SQLAlchemy
- PostgreSQL
- ConfigMap e Secret do Kubernetes
- PersistentVolume e PersistentVolumeClaim
- CronJob

---

## Estrutura do projeto

```text
k8s-infra-postgres/
├── kind-cluster.yaml
├── namespace.yaml
├── postgres/
│   ├── configmap.yaml
│   ├── secret.yaml
│   ├── deployment.yaml
│   ├── service.yaml
│   └── pv.yaml
└── job/
    ├── Dockerfile
    ├── requirements.txt
    ├── cronjob-app.yaml
    └── src/
        └── main.py
```

### Descrição dos principais arquivos

- kind-cluster.yaml: configuração do cluster Kind com 3 nós.
- namespace.yaml: definição do namespace onde os recursos serão aplicados.
- postgres/: arquivos de configuração do PostgreSQL no Kubernetes.
- job/: aplicação ETL, imagem Docker e CronJob.

---

## Pré-requisitos

Antes de iniciar, certifique-se de ter instalado:

- Docker
- Kind
- kubectl
- Python 3 (opcional, para testes locais)

Também é recomendável ter uma conta no Docker Hub para publicar a imagem da aplicação.

---

## Como criar o cluster Kind

O cluster é definido no arquivo kind-cluster.yaml e utiliza 3 nós.

### 1. Criar o cluster

```bash
kind create cluster --config kind-cluster.yaml
```

### 2. Verificar os nós

```bash
kubectl get nodes
```

### 3. Criar o diretório de persistência local

O cluster usa um hostPath para persistência do PostgreSQL. Certifique-se de que o caminho exista:

```bash
mkdir -p /home/borge/kubern-data/hostdir/data-pv
```

---

## Como subir o PostgreSQL no Kubernetes

### 1. Aplicar o namespace

```bash
kubectl apply -f namespace.yaml
```

### 2. Criar o ConfigMap e o Secret

```bash
kubectl apply -f postgres/configmap.yaml
kubectl apply -f postgres/secret.yaml
```

### 3. Criar o PersistentVolume e o PersistentVolumeClaim

```bash
kubectl apply -f postgres/pv.yaml
```

### 4. Subir o deployment e o serviço do PostgreSQL

```bash
kubectl apply -f postgres/deployment.yaml
kubectl apply -f postgres/service.yaml
```

### 5. Validar os recursos

```bash
kubectl get pods -n banco
kubectl get pvc -n banco
kubectl get svc -n banco
```

O PostgreSQL ficará disponível no serviço postgres-service dentro do namespace banco.

---

## Como executar o ETL manualmente

A aplicação ETL está contida na pasta job e pode ser executada manualmente em um container ou localmente.

### Opção 1: executar a aplicação diretamente no Kubernetes

```bash
kubectl run random-user-manual --rm -it --restart=Never \
  --image=borge98/random-user-job:1.0 \
  --namespace=banco \
  --env="POSTGRES_URL=postgresql://admin:admin123@postgres-service:5432/development"
```

### Opção 2: executar localmente com Python

```bash
cd job
pip install -r requirements.txt
export POSTGRES_URL=postgresql://admin:admin123@localhost:5432/development
python src/main.py
```

> Para a execução local, é necessário que o PostgreSQL esteja acessível na porta 5432 do host.

---

## Como configurar o CronJob

O CronJob já está definido em job/cronjob-app.yaml e está configurado para executar a cada 5 minutos.

### Arquivo principal

```yaml
spec:
  schedule: "*/5 * * * *"
```

### Aplicar o CronJob

```bash
kubectl apply -f job/cronjob-app.yaml
```

### Verificar o CronJob

```bash
kubectl get cronjob -n banco
kubectl get jobs -n banco
kubectl get pods -n banco
```

Se você quiser alterar a frequência, basta modificar o campo schedule no arquivo YAML.

---

## Como validar os dados no PostgreSQL

### 1. Acessar o banco via port-forward

```bash
kubectl port-forward svc/postgres-service 5432:5432 -n banco
```

Em outro terminal:

```bash
psql -h localhost -U admin -d development
```

Senha:

```text
admin123
```

### 2. Consultar os dados carregados

```sql
SELECT COUNT(*) AS total_registros FROM random_users;
SELECT * FROM random_users LIMIT 5;
```

### 3. Verificar a estrutura da tabela

```sql
\d random_users
```

---

## Exemplos de comandos kubectl

```bash
kubectl get pods -n banco
kubectl get svc -n banco
kubectl get pvc -n banco
kubectl get cronjob -n banco
kubectl describe pod <nome-do-pod> -n banco
kubectl logs <nome-do-pod> -n banco
kubectl delete pod <nome-do-pod> -n banco
```

---

## Como construir e publicar a imagem Docker

A aplicação ETL está preparada para ser empacotada em container.

### Build da imagem

```bash
docker build -t <seu-usuario>/random-user-job:1.0 ./job
```

### Publicar no Docker Hub

```bash
docker push <seu-usuario>/random-user-job:1.0
```

Depois, atualize o arquivo job/cronjob-app.yaml para usar sua imagem.

---

## Por que este projeto é forte para portfólio

Este projeto demonstra competências técnicas relevantes para um perfil de Engenheiro de Dados, incluindo:

- desenvolvimento de pipelines ETL em Python;
- consumo de APIs externas para ingestão de dados;
- modelagem e carga de dados em banco relacional;
- uso de containers e orquestração com Kubernetes;
- automação de processos com CronJob;
- boas práticas de separação de configuração via ConfigMap e Secret;
- domínio de ambientes de infraestrutura local e escalável.

Em termos de portfólio, este projeto mostra que o autor é capaz de construir soluções completas de dados, desde a ingestão até a persistência em ambientes containerizados, com foco em automação e confiabilidade.

---

## Conclusão

Este repositório representa uma implementação prática de um pipeline ETL simples, mas profissional, executado em um ambiente Kubernetes. Ele é ideal para demonstrar habilidades em infraestrutura, automação, integração de dados e desenvolvimento de soluções orientadas a dados.
