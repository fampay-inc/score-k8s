{{- range $name, $spec := .Workloads }}
{{- range $cname, $_ := $spec.containers }}
{{- with $spec.resources.config.params.data }}

- op: set
  path: services.{{ $name }}-{{ $cname }}.environment
  value: {{ toJson . }}

{{- end }}
{{- end }}
{{- end }}
