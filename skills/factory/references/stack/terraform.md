# Terraform and azurerm pack

Load when: `**/*.tf`, `**/*.tfvars`, `**/*.tftest.hcl`, `**/.terraform.lock.hcl`, `**/backend*.hcl`, `**/.tflint.hcl`.

Apply a rule only when its `applies` tag matches the repo profile's `stack:` line. A rule with no `applies` tag holds for every version. When a version is unknown, apply only the untagged rules and add the Note "version unknown: N version rules skipped". Each reviewer applies only the rules tagged with its lens.

## Versions and files

- Pin `azurerm` in `required_providers` as `~> <major>.<minor>`, with the major taken from the repo profile's `stack:` line (never a hard-coded `5.0`), set `required_version`, and pin each registry module `version`, because unpinned versions change plans. [lens: code] [source: https://developer.hashicorp.com/terraform/language/style#version-pinning]
- Commit `.terraform.lock.hcl`, because the lock file fixes the provider versions and hashes every run uses. [lens: security] [source: https://developer.hashicorp.com/terraform/language/style#gitignore]
- Never commit `*.tfstate*`, `.terraform/`, plan files or secret `*.tfvars`, because state and plans hold secrets in plain text. [lens: security] [source: https://developer.hashicorp.com/terraform/language/style#gitignore]
- Run `terraform fmt -check` and `terraform validate` in CI, because the style guide requires both before commit. [lens: code] [source: https://developer.hashicorp.com/terraform/language/style#code-style]
- Give every `variable` a `type` and a `description`, and every `output` a `description`, because the style guide requires it. [lens: code] [source: https://developer.hashicorp.com/terraform/language/style#variables]
- Set `resource_provider_registrations` on purpose (`none` or `legacy`), because the default changed from `legacy` to `none` in azurerm 5.0. [lens: code] [applies: azurerm>=5] [source: https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs]

## Contracts with function code

- When a change renames a Terraform output, an app setting name or a connection setting name, grep the function code and `host.json` for the old name, because function code reads those names at run time and a rename breaks at deploy, not in tests. [lens: code] [source: https://github.com/cursor/plugins/blob/d42aff08aa58965d2735c4ead61a9af82b89d0d0/pstack/skills/blast-radius/SKILL.md#L35]
- Set `site_config.application_stack.java_version` to the same version as the `pom.xml` `<javaVersion>`, because the two must agree. [lens: code] [source: https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/linux_function_app]

## Safe apply

- Write resources, `local-exec` provisioners and deploy scripts so a second `apply` converges, because `apply` can stop half way and the next run starts from whatever it left behind. [lens: code] [source: https://github.com/cursor/plugins/blob/d42aff08aa58965d2735c4ead61a9af82b89d0d0/pstack/skills/principle-make-operations-idempotent/SKILL.md#L9-L15]
- Add `lifecycle { prevent_destroy = true }` to stateful resources (storage, Log Analytics, Key Vault), because it rejects a plan that destroys them. It does not help if someone deletes the block. [lens: code] [source: https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle#prevent_destroy]
- Justify each `ignore_changes` entry in a comment, because it hides drift on those attributes. [lens: code] [source: https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle#ignore_changes]
- Use `for_each` when instances differ and `count` only for near-identical ones, because `count` indexes shift and recreate resources. [lens: code] [source: https://developer.hashicorp.com/terraform/language/style#dynamic-resource-count]

## State and backend

- Configure the `azurerm` backend with `use_azuread_auth = true` and `use_oidc = true`, not `access_key` or SAS, because access keys are kept only for backward compatibility. [lens: security] [source: https://developer.hashicorp.com/terraform/language/backend/azurerm#microsoft-entra-id]
- Use a separate state `key` per environment and pass backend values with `-backend-config`, because this keeps environments apart and names out of code. [lens: code] [source: https://developer.hashicorp.com/terraform/language/backend/azurerm#configuration-variables]

## Secrets and identity

- Set `sensitive = true` on variables and outputs that hold secrets, because otherwise plan output shows them. [lens: security] [source: https://developer.hashicorp.com/terraform/language/style#variables]
- Give each function app a managed identity (`identity` block) and use `storage_uses_managed_identity = true`, not `storage_account_access_key`, because the two options conflict and the key is a secret. [lens: security] [source: https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/linux_function_app]
- Grant the function app identity the narrowest role on the narrowest scope it needs (for example a data role on one storage account, not Contributor on the resource group), because a broad role turns one compromised app into a compromised environment. [lens: security] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/agents/security-auditor.md#L39]
- On `azurerm_linux_function_app`, set `https_only = true`, `ftp_publish_basic_authentication_enabled = false`, `webdeploy_publish_basic_authentication_enabled = false`, and `site_config.minimum_tls_version` to `"1.2"` or higher, because `https_only` defaults to `false` and both basic-auth flags default to `true`. [lens: security] [source: https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/linux_function_app]

## Function app resources

- Give each function app its own storage account in the same region, and no Data Lake-enabled account for Event Hubs triggers, because the host keeps triggers and checkpoints there. [lens: code] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-best-practices#storage-account-configuration]
- Set `site_config.application_insights_connection_string`, not `application_insights_key`, because the exporter needs the connection string. [lens: observability] [source: https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/linux_function_app]
