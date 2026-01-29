# Run all tests
test:
  python3 internal/run_tests.py

gold-test:
  python3 tests/integration/golden/test_golden.py


# Create a new provisioner
new-provisioner name:
  python3 internal/create_provisioner.py {{name}}


# Default TEST_ENV if not set
TEST_ENV := env_var_or_default("TEST_ENV", "dev")
default_image := "foobar"
default_namespace := "test"

# Choose patch template based on TEST_ENV
PATCH_ENV := if TEST_ENV == "prod" {
  "patches/k8s/00-deploy-prod.patches.tpl"
} else {
  "patches/k8s/00-deploy-dev.patches.tpl"
}

# Generate K8s manifests from a score file
generate-k8s file image=default_image namespace=default_namespace:
  score-k8s init --no-sample \
    --provisioners provisioners/configmap/k8s/provisioner.yaml \
    --provisioners provisioners/cronjob/k8s/provisioner.yaml \
    --provisioners provisioners/envoy-backend/k8s/provisioner.yaml \
    --provisioners provisioners/envoy-security-policy/k8s/provisioner.yaml \
    --provisioners provisioners/http-route-no-auth/k8s/provisioner.yaml \
    --provisioners provisioners/http-route-auth/k8s/provisioner.yaml \
    --provisioners provisioners/hpa/k8s/provisioner.yaml \
    --provisioners provisioners/pdb/k8s/provisioner.yaml \
    --provisioners provisioners/pod-monitor/k8s/provisioner.yaml \
    --provisioners provisioners/ps-external-secret/k8s/provisioner.yaml \
    --provisioners provisioners/ps-secretstore/k8s/provisioner.yaml \
    --provisioners provisioners/service-account/k8s/provisioner.yaml \
    --provisioners provisioners/service-monitor/k8s/provisioner.yaml \
    --provisioners provisioners/sg-policy/k8s/provisioner.yaml \
    --provisioners provisioners/sm-external-secret/k8s/provisioner.yaml \
    --provisioners provisioners/sm-secretstore/k8s/provisioner.yaml \
    --patch-templates {{PATCH_ENV}} \
    --patch-templates patches/k8s/00-service.patches.tpl \
    --patch-templates patches/k8s/01-secrets.patches.tpl \
    --patch-templates patches/k8s/01-cron.patches.tpl

  score-k8s generate --image {{image}} --namespace {{namespace}} --generate-namespace {{file}}

# Generate Compose manifests from a score file
generate-compose file image=default_image:
  score-compose init --no-sample \
    --provisioners provisioners/configmap/compose/provisioner.yaml \
    --provisioners provisioners/cronjob/compose/provisioner.yaml \
    --provisioners provisioners/envoy-backend/compose/provisioner.yaml \
    --provisioners provisioners/envoy-security-policy/compose/provisioner.yaml \
    --provisioners provisioners/http-route-no-auth/compose/provisioner.yaml \
    --provisioners provisioners/http-route-auth/compose/provisioner.yaml \
    --provisioners provisioners/hpa/compose/provisioner.yaml \
    --provisioners provisioners/pdb/compose/provisioner.yaml \
    --provisioners provisioners/ps-external-secret/compose/provisioner.yaml \
    --provisioners provisioners/ps-secretstore/compose/provisioner.yaml \
    --provisioners provisioners/service-account/compose/provisioner.yaml \
    --provisioners provisioners/service-monitor/compose/provisioner.yaml \
    --provisioners provisioners/sg-policy/compose/provisioner.yaml \
    --provisioners provisioners/sm-external-secret/compose/provisioner.yaml \
    --provisioners provisioners/sm-secretstore/compose/provisioner.yaml \
    --patch-templates patches/compose/00-compose-env.patches.tpl

  score-compose generate --image {{image}} {{file}}
