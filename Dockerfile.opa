FROM openpolicyagent/opa:1.23.2@sha256:f57f4160734681b7214bc24d9f39492de30aef329159fda6fed053b5b0ad8363
COPY *.rego /rules/
RUN ["opa", "test", "/rules"]
