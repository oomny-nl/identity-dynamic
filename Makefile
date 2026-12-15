LANGUAGE ?= en
export LANGUAGE
export TRACE_ID
DC = docker compose --progress quiet
.PHONY: demo test down build desk

desk:
	@echo 'http://127.0.0.1:8787'
	@$(DC) -f compose.yaml -f compose.desk.yaml up --build --attach lab lab

build:
	@$(DC) build

demo: build
	@$(DC) run --rm lab python demo.py

test: build
	@$(DC) run --rm lab sh -ec 'ruff check . && ruff format --check . && ty check . && pytest -q'

down:
	@$(DC) -f compose.yaml -f compose.desk.yaml down --volumes
