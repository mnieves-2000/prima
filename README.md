# User Service

A REST API for user management built with FastAPI, backed by AWS DynamoDB and S3.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/v1/health` | Health check |
| GET | `/v1/users/` | List all users |
| GET | `/v1/users/{email}` | Get a user by email |
| POST | `/v1/users/` | Create a user (multipart: name, email, avatar file) |

Interactive docs available at `http://localhost:8000/docs` (Swagger UI) once the server is running.

## Project Structure

```
app/
├── main.py                  # FastAPI app factory and lifespan
├── config.py                # Environment-based configuration
├── logging_config.py        # Structured logging setup
├── api/
│   ├── deps.py              # Dependency injection
│   └── v1/
│       ├── router.py        # Route aggregator
│       ├── users.py         # User endpoints
│       └── health.py        # Health endpoint
├── models/
│   └── user.py              # Request/response schemas
├── services/
│   ├── user_service.py      # Business logic
│   └── s3_service.py        # S3 upload operations
├── repositories/
│   └── user_repository.py   # DynamoDB access layer
├── aws/
│   └── clients.py           # boto3 client factories
└── exceptions/
    ├── errors.py            # Custom exception hierarchy
    └── handlers.py          # HTTP error responses
tests/
scripts/
├── setup_localstack.sh      # Create AWS resources in LocalStack
└── test_api.sh              # Manual curl-based tests
```

## Libraries

### [FastAPI](https://fastapi.tiangolo.com)
Web framework for building APIs with Python. Chosen for its automatic OpenAPI/Swagger documentation, native Pydantic v2 integration for request validation, and async support. Endpoint parameter types and response models are declared once and enforced automatically.

### [Pydantic](https://docs.pydantic.dev)
Data validation library used for request/response schemas (`UserCreate`, `UserRead`) and configuration (`pydantic-settings`). Invalid input (bad email, missing fields) is rejected with a structured 422 response before the handler runs.

### [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
Extends Pydantic to load configuration from environment variables and `.env` files. All settings are typed and validated at startup — the app fails fast if a required variable is missing rather than failing at runtime.

### [boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
Official AWS SDK for Python. Used to interact with DynamoDB (user storage) and S3 (avatar storage). Client factories in `app/aws/clients.py` are created per-request (no module-level singletons) so that moto can intercept them correctly during tests.

### [tenacity](https://tenacity.readthedocs.io)
Retry library used to handle transient AWS failures. All DynamoDB and S3 operations are decorated with `@retry` using exponential backoff (3 attempts, 0.5s–4s wait). Retries only trigger on `ClientError`, so business errors like `UserNotFoundError` propagate immediately.

```python
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=0.5, max=4),
    retry=retry_if_exception_type(ClientError),
    reraise=True,
)
```

### [structlog](https://www.structlog.org)
Structured logging library that outputs JSON in production and human-readable output in debug mode. Every log entry is a key-value dict, making it easy to query in log aggregators (Splunk, Datadog, CloudWatch). Bridges stdlib logging so boto3 and uvicorn logs flow through the same pipeline.

### [uvicorn](https://www.uvicorn.org)
ASGI server that runs the FastAPI application. Used with the `standard` extras for production-grade performance (uvloop, httptools).

### [moto](https://docs.getmoto.org)
AWS service mocking library for tests. Wraps boto3 at the botocore level via `mock_aws()`, intercepting all DynamoDB and S3 calls without requiring real AWS credentials or a running LocalStack. Each test runs with a fresh table and bucket.

## Dependency Management

### Poetry

[Poetry](https://python-poetry.org) is the package manager for this project. It handles three things in one tool: declaring dependencies, resolving a consistent lock file, and managing an isolated virtual environment.

**Install Poetry** (once, system-wide):
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

**Core commands:**

| Command | What it does |
|---------|-------------|
| `poetry install` | Create/update the venv and install every dependency in `poetry.lock` |
| `poetry install --only main` | Install only runtime dependencies, skip dev group |
| `poetry add <pkg>` | Add a runtime dependency, update `pyproject.toml` and `poetry.lock` |
| `poetry add --group dev <pkg>` | Add a dev-only dependency |
| `poetry remove <pkg>` | Remove a dependency |
| `poetry update` | Re-solve all dependencies and write a new `poetry.lock` |
| `poetry run <cmd>` | Run a command inside the venv without activating it |
| `poetry shell` | Spawn a sub-shell with the venv activated |
| `poetry env info` | Show where the venv lives and which Python it uses |

### pyproject.toml

`pyproject.toml` is the single source of truth for the project. The relevant sections:

```toml
[tool.poetry.dependencies]   # Runtime — installed in production and dev
python = "^3.12"
fastapi = "^0.115.0"
...

[tool.poetry.group.dev.dependencies]  # Dev-only — tests, linting, type checking
pytest = "^8.2"
ruff   = "^0.5"
mypy   = "^1.10"
...
```

Version constraints use the caret (`^`) operator: `^1.34` means `>=1.34.0, <2.0.0`. Poetry will never upgrade across a major version automatically.

`poetry.lock` is the resolved, pinned version of every package in the dependency tree. It should always be committed so every developer and CI run installs identical versions. Never edit it by hand — `poetry update` rewrites it.

### Virtual environments

Poetry creates one venv per project, stored outside the project directory by default:

```
~/Library/Caches/pypoetry/virtualenvs/<project-name>-<hash>-py3.12/
```

To make it easier to find (e.g. for IDE configuration), you can tell Poetry to put the venv inside the project instead:

```bash
poetry config virtualenvs.in-project true   # applies globally
poetry install                              # recreates the venv at .venv/
```

With `virtualenvs.in-project = true` the venv lives at `.venv/` and most IDEs (VS Code, PyCharm) detect it automatically.

**Activating the venv manually** (optional — `poetry run` works without it):
```bash
poetry shell                 # spawns a new shell with the venv active
# or source directly:
source .venv/bin/activate    # if virtualenvs.in-project is true
```

**Checking which venv is active:**
```bash
poetry env info              # prints path, Python version, and whether it's active
which python                 # should point inside the venv when activated
```

## Getting Started

### Prerequisites
- Python 3.12+
- [Poetry](https://python-poetry.org)
- Docker + Docker Compose
- AWS CLI
- [LocalStack](https://localstack.cloud) (running locally on port `5566`)

---

### Option 1: Running the Application without Docker (Local Development)

This method runs the FastAPI application directly on your host machine, using LocalStack to mock AWS services.

**1. Start LocalStack**
Ensure LocalStack is running on your system:
```bash
localstack start -d
```

**2. Provision Infrastructure using AWS CLI**
Run the following commands to create the required DynamoDB table and S3 bucket in LocalStack:
```bash
# Create DynamoDB table
aws dynamodb create-table \
  --table-name users \
  --attribute-definitions AttributeName=email,AttributeType=S \
  --key-schema AttributeName=email,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --endpoint-url http://localhost:5566

# Create S3 bucket
aws s3 mb s3://user-avatars --endpoint-url http://localhost:5566
```

**3. Install Python Dependencies**
Install the dependencies inside a virtual environment:
```bash
poetry install
```

**4. Configure Environment Variables**
Copy the template `.env` file:
```bash
cp .env.example .env
```
Make sure `.env` is updated with your LocalStack endpoint:
```env
AWS_ENDPOINT_URL=http://localhost:5566
```

**5. Start the FastAPI App**
```bash
poetry run uvicorn app.main:app --reload --port 8000
```
The API will be available at `http://localhost:8000` and the interactive Swagger docs at `http://localhost:8000/docs`.

---

### Option 2: Running the Application with Docker

This method builds and runs the FastAPI application inside a container.

**1. Start LocalStack**
Ensure LocalStack is running on your system:
```bash
localstack start -d
```

**2. Provision Infrastructure**
Ensure you have created the S3 bucket and DynamoDB table in LocalStack (same as Step 2 of Option 1):
```bash
# Create DynamoDB table
aws dynamodb create-table \
  --table-name users \
  --attribute-definitions AttributeName=email,AttributeType=S \
  --key-schema AttributeName=email,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --endpoint-url http://localhost:5566

# Create S3 bucket
aws s3 mb s3://user-avatars --endpoint-url http://localhost:5566
```

**3. Configure Environment Variables**
Copy the template `.env` file:
```bash
cp .env.example .env
```
Since the container runs inside the Docker network, it must reach the host's loopback interface to connect to LocalStack. Update `.env` to point to the host:
```env
AWS_ENDPOINT_URL=http://host.docker.internal:5566
```

**4. Start the Application via Docker Compose**
```bash
docker-compose up --build
```
The API will be available at `http://localhost:8000`.

---

### Running Tests

Tests use moto to mock AWS — no real credentials or LocalStack needed.

```bash
poetry run pytest tests/ -v --cov=app --cov-report=term-missing
```

### Manual API Tests

```bash
./scripts/test_api.sh
# or against a different host:
./scripts/test_api.sh http://localhost:8000
```

## Infrastructure with Terraform

The project includes a Terraform configuration located in `infrastructure/terraform/` to manage cloud infrastructure. It automates the creation of the DynamoDB table, S3 bucket, and IAM roles/policies.

A `Makefile` is provided in that directory to simplify infrastructure commands.

### 1. Provisioning to LocalStack
If you prefer to use Terraform instead of manual `aws` CLI commands to spin up resources on LocalStack:
1. Navigate to the Terraform folder:
   ```bash
   cd infrastructure/terraform
   ```
2. Provision resources:
   ```bash
   make apply
   ```
3. Generate a `.env` file block with the generated LocalStack developer keys:
   ```bash
   make env
   ```

### 2. Provisioning to Real AWS
To deploy to a real AWS environment:
1. Copy the AWS variables template:
   ```bash
   cd infrastructure/terraform
   cp terraform.tfvars.aws.example terraform.tfvars.aws
   ```
2. Edit `terraform.tfvars.aws` to fill in your real AWS credentials and configuration.
3. Apply the configuration:
   ```bash
   make apply-aws
   ```

### 3. Summary of Makefile Targets
Run these within `infrastructure/terraform/`:
* `make init`: Initialize Terraform.
* `make fmt`: Auto-format all Terraform configurations.
* `make validate`: Validate configuration syntax.
* `make plan` / `make apply` / `make destroy`: Manage LocalStack infrastructure.
* `make plan-aws` / `make apply-aws` / `make destroy-aws`: Manage real AWS infrastructure.

## Deployment with Helm

The project includes a Helm chart located in `infrastructure/helm/user-service/` to deploy the application to a Kubernetes cluster (e.g. Minikube, Kind, or EKS).

### 1. Local Kubernetes Deployment (Minikube / Kind)

To deploy the service locally using Minikube or Kind and connect it to LocalStack:

1. **Build the Docker image locally**:
   Ensure your local shell is configured to talk to your cluster's Docker daemon (e.g. `eval $(minikube docker-env)`), then build the image:
   ```bash
   docker build -t user-service:latest .
   ```

2. **Deploy using the LocalStack overrides values file**:
   Install the chart from the `infrastructure/helm` directory, specifying the local overrides values file:
   ```bash
   helm install user-service ./infrastructure/helm/user-service -f ./infrastructure/helm/user-service/values.localstack.yaml
   ```
   *Note: This configuration sets the image pull policy to `Never` so it uses the locally built image, and routes AWS requests to `http://host.docker.internal:5566` where LocalStack is hosted.*

### 2. Production Kubernetes Deployment (EKS / GKE)

For a production deployment using real AWS credentials/resources:

1. **Configure standard values**:
   You can either modify the values inside `infrastructure/helm/user-service/values.yaml` directly or create a custom overrides file (e.g., `values.prod.yaml`):
   ```yaml
   aws:
     region: us-east-1
     dynamodbTable: users
     s3Bucket: user-avatars
     accessKeyId: "YOUR_PROD_ACCESS_KEY_ID"
     secretAccessKey: "YOUR_PROD_SECRET_ACCESS_KEY"
   ```
   *Note: On AWS clusters like EKS, we recommend using IAM Roles for Service Accounts (IRSA) instead of raw static credentials in Secrets. In this case, keep `accessKeyId` and `secretAccessKey` empty so Boto3 falls back to the IAM execution role credentials.*

2. **Deploy the chart**:
   ```bash
   helm install user-service ./infrastructure/helm/user-service -f values.prod.yaml
   ```

### 3. Cleanup Deployment
To uninstall/delete the deployment:
```bash
helm uninstall user-service
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `AWS_REGION` | AWS region | `us-east-1` |
| `AWS_ACCESS_KEY_ID` | AWS access key | — |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key | — |
| `AWS_ENDPOINT_URL` | Custom endpoint (LocalStack) | — |
| `DYNAMODB_TABLE` | DynamoDB table name | `users` |
| `S3_BUCKET` | S3 bucket name | `user-avatars` |
| `LOG_LEVEL` | Log level (`DEBUG`, `INFO`, …) | `INFO` |

## User Schema

```json
{
  "name": "Alice",
  "email": "alice@example.com",
  "avatar_url": "https://user-avatars.s3.us-east-1.amazonaws.com/avatars/abc123/alice.png"
}
```

`POST /v1/users/` accepts `multipart/form-data`:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | User's full name |
| `email` | string | Valid email address |
| `avatar` | file | Image file — uploaded to S3 |

## Error Responses

| Status | Cause |
|--------|-------|
| 404 | User email not found |
| 409 | Email already registered |
| 422 | Validation error (bad email, missing field) |
| 503 | AWS service unavailable after retries |
