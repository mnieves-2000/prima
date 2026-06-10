AWS_VARS := terraform.tfvars.aws.example

.PHONY: init fmt validate \
        plan apply destroy env \
        plan-aws apply-aws destroy-aws env-aws \
        output

# ── Bootstrap ─────────────────────────────────────────────────────────────────

init:
	terraform init

fmt:
	terraform fmt -recursive

validate: init
	terraform validate

# ── LocalStack (default — terraform.tfvars is auto-loaded) ───────────────────

plan: init
	terraform plan

apply: init
	terraform apply -auto-approve

destroy: init
	terraform destroy -auto-approve

## Print a ready-to-use .env block for the project root.
env: apply
	@terraform output -raw dot_env

# ── Real AWS ──────────────────────────────────────────────────────────────────
# Copy terraform.tfvars.aws.example → terraform.tfvars.aws, fill in credentials,
# then use these targets.

plan-aws: init
	terraform plan -var-file=$(AWS_VARS)

apply-aws: init
	terraform apply -var-file=$(AWS_VARS) -auto-approve

destroy-aws: init
	terraform destroy -var-file=$(AWS_VARS) -auto-approve

env-aws: apply-aws
	@terraform output -raw dot_env

# ── Misc ──────────────────────────────────────────────────────────────────────

output:
	terraform output
