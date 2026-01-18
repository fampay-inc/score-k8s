{{- range $i, $m := .Manifests }}
{{- if eq $m.kind "Service" }}

- op: set
  path: {{ $i }}.metadata.labels
  value:
    app: "{{ index $m.metadata.labels "app.kubernetes.io/name" }}"

- op: set
  path: {{ $i }}.spec.type
  value: NodePort
{{- end }}
{{- end }}