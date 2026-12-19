---
paths:
  - "**/*.tf"
  - "**/*.tfvars"
  - "**/*.tftest.hcl"
  - "**/.terraform.lock.hcl"
  - "**/backend*.hcl"
  - "**/.tflint.hcl"
applyTo: "**/*.tf,**/*.tfvars,**/*.tftest.hcl,**/.terraform.lock.hcl,**/backend*.hcl,**/.tflint.hcl"
---
# Terraform and azurerm

## Versions and files

- Pin `azurerm` in `required_providers` as `~> <major>.<minor>`, with the major taken from the repo profile's `stack:` line (never a hard-coded `5.0`), set `required_version`, and pin each registry module `version`, because unpinned versions change plans.
- Run `terraform fmt -check` and `terraform validate` in CI, because the style guide requires both before commit.
- Give every `variable` a `type` and a `description`, and every `output` a `description`, because the style guide requires it.
- With azurerm 5 or later: set `resource_provider_registrations` on purpose (`none` or `legacy`), because the default changed from `legacy` to `none` in azurerm 5.0.

## Contracts with function code

- When a change renames a Terraform output, an app setting name or a connection setting name, grep the function code and `host.json` for the old name, because function code reads those names at run time and a rename breaks at deploy, not in tests.
- Set `site_config.application_stack.java_version` to the same version as the `pom.xml` `<javaVersion>`, because the two must agree.

## Safe apply

- Write resources, `local-exec` provisioners and deploy scripts so a second `apply` converges, because `apply` can stop half way and the next run starts from whatever it left behind.
- Add `lifecycle { prevent_destroy = true }` to stateful resources (storage, Log Analytics, Key Vault), because it rejects a plan that destroys them. It does not help if someone deletes the block.
- Justify each `ignore_changes` entry in a comment, because it hides drift on those attributes.
- Use `for_each` when instances differ and `count` only for near-identical ones, because `count` indexes shift and recreate resources.

## State and backend

- Use a separate state `key` per environment and pass backend values with `-backend-config`, because this keeps environments apart and names out of code.

## Function app resources

- Give each function app its own storage account in the same region, and no Data Lake-enabled account for Event Hubs triggers, because the host keeps triggers and checkpoints there.

## Security

### Versions and files

- Commit `.terraform.lock.hcl`, because the lock file fixes the provider versions and hashes every run uses.
- Never commit `*.tfstate*`, `.terraform/`, plan files or secret `*.tfvars`, because state and plans hold secrets in plain text.

### State and backend

- Configure the `azurerm` backend with `use_azuread_auth = true` and `use_oidc = true`, not `access_key` or SAS, because access keys are kept only for backward compatibility.

### Secrets and identity

- Set `sensitive = true` on variables and outputs that hold secrets, because otherwise plan output shows them.
- Give each function app a managed identity (`identity` block) and use `storage_uses_managed_identity = true`, not `storage_account_access_key`, because the two options conflict and the key is a secret.
- Grant the function app identity the narrowest role on the narrowest scope it needs (for example a data role on one storage account, not Contributor on the resource group), because a broad role turns one compromised app into a compromised environment.
- On `azurerm_linux_function_app`, set `https_only = true`, `ftp_publish_basic_authentication_enabled = false`, `webdeploy_publish_basic_authentication_enabled = false`, and `site_config.minimum_tls_version` to `"1.2"` or higher, because `https_only` defaults to `false` and both basic-auth flags default to `true`.

## Observability

### Function app resources

- Set `site_config.application_insights_connection_string`, not `application_insights_key`, because the exporter needs the connection string.
