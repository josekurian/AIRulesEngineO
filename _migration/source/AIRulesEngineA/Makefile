IMAGE := rules-engine
TAG   := latest

.PHONY: help build up dev down test logs shell clean

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	  awk 'BEGIN {FS=":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

build:    ## Build the Docker image
	docker build -t $(IMAGE):$(TAG) .

up: build ## Build + start web server at http://localhost:8000
	docker compose up web

dev: build ## Start with --reload (live code changes)
	docker compose --profile dev up dev

down:     ## Stop all containers
	docker compose down

test: build ## Run test suite inside Docker
	docker compose --profile test run --rm test

logs:     ## Tail web server logs
	docker compose logs -f web

shell: build ## Open interactive shell inside container
	docker run --rm -it -e PYTHONPATH=/app \
	  -v $(PWD)/rules_engine:/app/rules_engine \
	  $(IMAGE):$(TAG) python

clean:    ## Remove containers + image
	docker compose down --rmi local 2>/dev/null || true
	docker rmi $(IMAGE):$(TAG) 2>/dev/null || true
