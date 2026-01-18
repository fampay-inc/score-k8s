{{- range $i, $m := .Manifests }}
{{- if eq $m.kind "Deployment" }}

- op: set
  path: {{ $i }}.metadata.labels
  value:
    app: {{ $m.metadata.name }}

- op: set
  path: {{ $i }}.spec.template.metadata.labels
  value:
    app: {{ $m.metadata.name }}

- op: delete
  path: {{ $i }}.spec.selector.matchLabels.app.kubernetes.io/instance

- op: set
  path: {{ $i }}.spec.selector.matchLabels.app
  value: {{ $m.metadata.name }}

- op: set
  path: {{ $i }}.spec.template.spec.nodeSelector
  value:
    node-group: ap-south-1b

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

- op: set
  path: {{ $i }}.spec.strategy
  value:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 2
      maxUnavailable: 0

{{- range $cname, $_ := $m.spec.template.spec.containers }}

- op: set
  path: {{ $i }}.spec.template.spec.containers.{{ $cname }}.lifecycle
  value:
    preStop:
      exec:
        command: ["/bin/sh", "-c", "sleep 30"]

- op: delete
  path: {{ $i }}.spec.replicas

- op: delete
  path: {{ $i }}.spec.template.spec.containers.{{ $cname }}.env

{{- end }}

{{- end }}

{{- if eq $m.kind "CronJob" }}

- op: set
  path: {{ $i }}.spec.jobTemplate.spec.template.spec.nodeSelector
  value:
    node-group: ap-south-1b

{{- end }}

{{- end }}
