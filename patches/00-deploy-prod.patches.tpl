{{- $hasTraffic := false -}}

{{- range $i, $m := .Manifests }}

  {{- if or (eq $m.kind "HTTPRoute") (eq $m.kind "Ingress") }}
    {{- $hasTraffic = true }}
  {{- end }}

  {{- if eq $m.kind "Deployment" }}

    {{- $wl := index $.Workloads $m.metadata.name | default dict }}
    {{- $overrides := $wl.metadata.overrides | default dict }}
    {{- $deplParams := $overrides.deploymentParams | default dict }}

    {{- $nodeGroup := $deplParams.nodeGroup | default "ap-south-1b" }}
    {{- $strategy := $deplParams.strategy | default dict }}
    {{- $strategyType := $strategy.type | default "RollingUpdate" }}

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
  path: {{ $i }}.spec.template.spec.affinity
  value:
    podAntiAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
        - labelSelector:
            matchLabels:
              app: "{{ $m.metadata.name }}"
          topologyKey: kubernetes.io/hostname

- op: set
  path: {{ $i }}.metadata.annotations
  value:
    reloader.stakater.com/auto: "true"

{{- if eq $strategyType "Recreate" }}

- op: set
  path: {{ $i }}.spec.strategy
  value:
    type: Recreate

{{- else }}

- op: set
  path: {{ $i }}.spec.strategy
  value:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: {{ $strategy.maxSurge | default 2 }}
      maxUnavailable: {{ $strategy.maxUnavailable | default 0 }}

{{- end }}

{{- range $cname, $_ := $m.spec.template.spec.containers }}

{{- if $hasTraffic }}
- op: set
  path: {{ $i }}.spec.template.spec.containers.{{ $cname }}.lifecycle
  value:
    preStop:
      exec:
        command: ["/bin/sh", "-c", "sleep 30"]
{{- end }}

- op: delete
  path: {{ $i }}.spec.replicas

- op: delete
  path: {{ $i }}.spec.template.spec.containers.{{ $cname }}.env

{{- end }}

  {{- end }}

  {{- if eq $m.kind "CronJob" }}

    {{- $wl := index $.Workloads $m.metadata.name | default dict }}
    {{- $overrides := $wl.metadata.overrides | default dict }}
    {{- $deplParams := $overrides.deploymentParams | default dict }}
    {{- $nodeGroup := $deplParams.nodeGroup | default "ap-south-1b" }}

- op: set
  path: {{ $i }}.spec.jobTemplate.spec.template.spec.nodeSelector
  value:
    node-group: {{ $nodeGroup }}

  {{- end }}

{{- end }}
