{{- range $i, $m := .Manifests }}
{{- if eq $m.kind "Service" }}

- op: set
  path: {{ $i }}.metadata.labels
  value:
    app: "{{ index $m.metadata.labels "app.kubernetes.io/name" }}"

- op: set
  path: {{ $i }}.spec.type
  value: NodePort

- op: delete
  path: {{ $i }}.spec.selector.app.kubernetes.io/instance

- op: set
  path: {{ $i }}.spec.selector
  value:
    app: "{{ index $m.metadata.labels "app.kubernetes.io/name" }}"

{{- end }}
{{- end }}