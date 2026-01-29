{{- $image := "" -}}

{{- range $_, $m := .Manifests }}
  {{- if eq $m.kind "Deployment"}}
    {{- with index $m.spec.template.spec.containers 0 }}
      {{- $image = .image }}
    {{- end }}
  {{- end }}
{{- end }}
{{- if eq $image "" }}
{{- fail "cronjob patch: could not find Deployment image" }}
{{- end }}
{{- range $i, $m := .Manifests }}
{{- if eq $m.kind "CronJob" }}

{{- range $cname, $_ := $m.spec.jobTemplate.spec.template.spec.containers }}
- op: set
  path: {{ $i }}.spec.jobTemplate.spec.template.spec.containers.{{ $cname }}.image
  value: "{{ $image }}-migrate"
{{- end }}

{{- end }}
{{- end }}
