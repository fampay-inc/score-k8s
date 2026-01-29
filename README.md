# ttdev-score

Codebase that houses all custom provisioners used within the fam ecosystem.

## Directory Structure

### `provisioners/`
Each Provisioner has its own directory. Each provisioner directory contains sub-directories for each supported platform:
-   `compose/`: Configuration for `score-compose`.
-   `k8s/`: Configuration for `score-k8s`.

Each provisioner directory also houses a `test/` directory with the input `sample.yaml` file. Each platform directory also houses a `test/` directory with the expected output `sample_output.yaml` file.

**Directory Structure:**
```text
ttdev-score/
├─ patches/
│  ├─ k8s/
│  │  ├─ 00-deploy-dev.patches.tpl
│  │  ├─ 00-deploy-prod.patches.tpl
│  │  └─ 01-secrets.patches.tpl
│  ├─ compose/
│  │  └─ 00-compose-env.patches.tpl
├─ provisioners/
│  ├─ configmap/
│  │  ├─ test/
│  │  │  └─ sample.yaml                 # Input score.yaml file for testing
│  │  ├─ compose/
│  │  │  └─ provisioner.yaml            # score-compose provisioner definition
│  │  │  ├─ test/
│  │  │  │  └─ sample_output.yaml       # Expected output for score-compose
│  │  ├─ k8s/
│  │  │  └─ provisioner.yaml            # score-k8s provisioner definition
│  │  │  ├─ test/
│  │  │  │  └─ sample_output_dev.yaml   # Expected output for score-k8s dev environment
│  │  │  │  └─ sample_output_prod.yaml  # Expected output for score-k8s prod environment
```

### `internal/`
Contains internal scripts used for testing and scaffolding.
-   `run_tests.py`: Main test runner script.
-   `create_provisioner.py`: Script to scaffold a new provisioner.

### `patches/`
Contains global patch templates used during `score-k8s init` and `score-compose init`, organized by platform.

### `tests/integration/golden/`
Contains files that include all provisioners and patches for integration testing.

## Usage
### 1. Using just to init and generate manifests
**Kubernetes (`score-k8s`):**
```bash
TEST_ENV=dev just generate-k8s </path/to/score.yaml> --image <image_name> --namespace <namespace>
TEST_ENV=prod just generate-k8s </path/to/score.yaml> --image <image_name> --namespace <namespace>
```

**Docker Compose (`score-compose`):**
```bash
just generate-compose </path/to/score.yaml> --image <image_name> --namespace <namespace>
```

### 2. Initialize Score
Before generating manifests, you need to initialize `score-k8s` or `score-compose` with the custom provisioners and patches.

**Kubernetes (`score-k8s`):**
```bash
score-k8s init \
  --provisioners provisioners/configmap/k8s/provisioner.yaml \
  --provisioners provisioners/cronjob/k8s/provisioner.yaml \
  ... (all provisioners) ...
  --patch-templates patches/k8s/00-deploy-prod.patches.tpl \
  ... (all patches)
```

**Docker Compose (`score-compose`):**
```bash
score-compose init \
  --provisioners provisioners/configmap/compose/provisioner.yaml \
  ... (all provisioners)
```

### 3. Generate Manifests
Once initialized, you can generate manifests from a `score.yaml` file.

**Kubernetes:**
```bash
score-k8s generate --image foobar --namespace test score.yaml
```

**Docker Compose:**
```bash
score-compose generate --image foobar --namespace test score.yaml
```

### 4. Development & Testing

**Run All Tests:**
```bash
TEST_ENV=dev just test
TEST_ENV=prod just test
TEST_ENV=dev just gold-test
TEST_ENV=prod just gold-test
```

**Create New Provisioner:**
This will create all the necessary files for a new provisioner, including a blank provisioner for compose.
```bash
just new_provisioner my-new-provisioner
```
