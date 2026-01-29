{{- $envFrom := list -}}

{{- range $i, $m := .Manifests }}
  {{- if eq $m.kind "ExternalSecret" }}
  {{- $envFrom = append $envFrom (dict "secretRef" (dict "name" $m.spec.target.name)) }}
  {{- end }}

  {{- if eq $m.kind "ConfigMap" }}
  {{- $envFrom = append $envFrom (dict "configMapRef" (dict "name" $m.metadata.name)) }}
  {{- end }}
{{- end }}

{{- range $i, $m := .Manifests }}
{{- if eq $m.kind "Deployment" }}

{{- range $cname, $_ := $m.spec.template.spec.containers }}

- op: set
  path: {{ $i }}.spec.template.spec.containers.{{ $cname }}.envFrom
  value: {{ $envFrom | toJson }}

{{- end }}

{{- end }}

{{- if eq $m.kind "CronJob" }}

{{- range $cname, $_ := $m.spec.jobTemplate.spec.template.spec.containers }}

- op: set
  path: {{ $i }}.spec.jobTemplate.spec.template.spec.containers.{{ $cname }}.envFrom
  value: {{ $envFrom | toJson }}

{{- end }}

{{- end }}
{{- end }}
