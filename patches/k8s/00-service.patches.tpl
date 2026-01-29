{{- range $i, $m := .Manifests }}

{{- if eq $m.kind "Service" }}

  {{- $name := $m.metadata.name }}
  {{- $labels := $m.metadata.labels | default dict }}

  {{- $appName := index $labels "app.kubernetes.io/name" | default $name }}

  {{- $wl := index $.Workloads $name | default dict }}
  {{- $overrides := $wl.metadata.overrides | default dict }}
  {{- $svcParams := $overrides.serviceParams | default dict }}

  {{- $svcType := $svcParams.type | default "NodePort" }}

- op: set
  path: {{ $i }}.metadata.labels
  value:
    app: "{{ index $m.metadata.labels "app.kubernetes.io/name" }}"

- op: set
  path: {{ $i }}.spec.type
  value: {{ $svcType }}

- op: delete
  path: {{ $i }}.spec.selector.app.kubernetes.io/instance

- op: set
  path: {{ $i }}.spec.selector
  value:
    app: "{{ index $m.metadata.labels "app.kubernetes.io/name" }}"

{{- end }}
{{- end }}