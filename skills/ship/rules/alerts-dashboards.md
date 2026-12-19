# Alerts and dashboards pack

Load when: `**/*alert*.tf`, `**/*monitor*.tf`, `**/*dashboard*.tf`, `**/*workbook*.tf`, `**/*.kql`, `**/workbooks/**/*.json`, `**/dashboards/**/*.json`, `**/applicationinsights.json`.

Apply a rule only when its `applies` tag matches the repo profile's `stack:` line. A rule with no `applies` tag holds for every version. When a version is unknown, apply only the untagged rules and add the Note "version unknown: N version rules skipped". Each reviewer applies only the rules tagged with its lens.

## Metrics

- Never use a user id, request id, raw URL or error text as a metric dimension; use small fixed sets (route template, status class, provider), because each value combination is a separate series and unbounded values belong in logs and traces. [lens: observability] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L125-L130]
- Chart and alert on latency percentiles (p50, p95, p99), never averages, because an average hides the slow tail that users feel. [lens: observability] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L132]

## Alert design

- Alert on symptoms users feel (error rate, p99 latency, queue age), not causes (CPU, one restart), because cause alerts fire when nothing is wrong and miss failures nobody predicted. [lens: observability] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L154-L162]
- Use two severities only, page (user-facing, act now) and ticket (degraded, act this week), and set `severity` on every rule on purpose, because the metric alert default is 3, the value drives routing, and a third tier becomes noise. [lens: observability] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L170]
- Put a runbook link in each rule's `custom_properties` (or description), because responders need what it means, the first query and who to call; `custom_properties` go into webhook and Logic App payloads, not email or SMS. [lens: observability] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L168]
- Take each threshold and window from an SLO or from history, and use `dynamic_criteria` when no good static threshold is known, because a guessed threshold either pages for nothing or stays silent. [lens: observability] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L169]
- Add a Service Health and a Resource Health activity-log alert for the function app, because they are free and report platform outages. [lens: observability] [source: https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/best-practices-alerts#reliability]

## Log alert rules

- Use `azurerm_monitor_scheduled_query_rules_alert_v2`, not the v1 resource, for new log alerts, because v2 has identity, dimensions and failing periods. [lens: code] [source: https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/monitor_scheduled_query_rules_alert_v2]
- Give every log search alert an `identity` block and grant that identity Reader on the queried workspaces, because without it the rule runs with the permissions of its last editor. [lens: security] [source: https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/best-practices-alerts#security]
- Keep `evaluation_frequency` as long as the need allows (prefer `PT5M` or more), because cost rises with frequency and `PT1M` forbids `search`, `union`, `take` and `ingestion_time()`. [lens: observability] [source: https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/best-practices-alerts#cost-optimization]
- Set `auto_mitigation_enabled = true` when the condition can clear, and do not combine it with `mute_actions_after_alert_duration`, because the v2 default is `false` and alerts then stay open. [lens: observability] [source: https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/monitor_scheduled_query_rules_alert_v2]
- Split an alert by at most six dimensions and never by timestamps, GUIDs or other volatile values, because each combination is a separate, billed alert. [lens: observability] [source: https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-create-log-alert-rule#configure-alert-rule-conditions]
- Write alert KQL with relative time inside the query (`ago(5m)`), and do not use `bag_unpack()`, `pivot()`, `narrow()` or a column named `AggregatedValue`, because log alert queries do not support them. [lens: observability] [source: https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-create-log-alert-rule#configure-alert-rule-conditions]
- When a change renames or removes a log field, a custom dimension, a metric name or the cloud role name, keep every alert and workbook query valid against the fields the code now emits, because a query on a missing field returns no rows and the alert never fires. [lens: observability] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L190-L197]

## Actions and proof

- Attach every rule to an action group, and use secure webhook actions instead of plain webhooks, because secure webhooks authenticate. [lens: security] [source: https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/best-practices-alerts#security]
- Before merge, fire each new alert once on purpose (force the error, or lower the threshold for a moment) and find the forced error by its request id, and list this as a Manual step in the MR, because an alert that was never fired is not known to work. [lens: observability] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L194-L197]

## Dashboards and telemetry config

- Keep dashboards and workbooks as code (`azurerm_application_insights_workbook` or `azurerm_portal_dashboard` with a JSON template in the repo), because portal-only edits are lost. [lens: observability] [source: https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/application_insights_workbook]

## Not yet verified

- Set the cloud role name for each service (`role.name` in `applicationinsights.json` or `APPLICATIONINSIGHTS_CONFIGURATION_CONTENT`), because dashboards and alerts split by role. The source documents the standalone Java agent; it is not verified that the built-in Functions integration (decision Q24) reads this setting. Report it as a Note until verified. [lens: observability] [source: https://learn.microsoft.com/en-us/azure/azure-monitor/app/java-standalone-config#json-configuration-source]
