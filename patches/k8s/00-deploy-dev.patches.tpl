{{- range $i, $m := .Manifests }}
{{- if eq $m.kind "Deployment" }}

{{- $nodeGroup := "dev" }}

{{- range $name, $spec := $.Workloads }}
  {{- if eq $name $m.metadata.name }}
    {{- with $spec.metadata.overrides.deploymentParams }}
      {{- $nodeGroup = default "dev" .nodeGroup }}
    {{- end }}
  {{- end }}
{{- end }}

- op: set
  path: {{ $i }}.metadata.labels
  value:
    app: {{ $m.metadata.name }}

- op: set
  path: {{ $i }}.spec.template.metadata.labels
  value:
    app: {{ $m.metadata.name }}

- op: delete
  path: {{ $i }}.spec.selector.matchLabels

- op: set
  path: {{ $i }}.spec.selector.matchLabels.app
  value: {{ $m.metadata.name }}

- op: set
  path: {{ $i }}.spec.template.spec.nodeSelector
  value:
    node-group: {{ $nodeGroup }}

- op: set
  path: {{ $i }}.metadata.annotations
  value:
    reloader.stakater.com/auto: "true"

{{- range $cname, $_ := $m.spec.template.spec.containers }}

- op: delete
  path: {{ $i }}.spec.replicas

- op: delete
  path: {{ $i }}.spec.template.spec.containers.{{ $cname }}.env

{{- end }}

{{- end }}

{{- if eq $m.kind "CronJob" }}

{{- $nodeGroup := "dev" }}

{{- range $name, $spec := $.Workloads }}
  {{- if eq $name $m.metadata.labels.app }}
    {{- with $spec.metadata.overrides.deploymentParams }}
      {{- $nodeGroup = default "dev" .nodeGroup }}
    {{- end }}
  {{- end }}
{{- end }}

- op: set
  path: {{ $i }}.spec.jobTemplate.spec.template.spec.nodeSelector
  value:
    node-group: {{ $nodeGroup }}

{{- end }}

{{- end }}
