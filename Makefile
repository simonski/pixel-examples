FRONTEND_IMAGE ?= ghcr.io/simonski/todo-frontend:latest
BACKEND_IMAGE ?= ghcr.io/simonski/todo-backend:latest
FRONTEND_PORT ?= 8080

.DEFAULT_GOAL := help

.PHONY: help build up down logs ps push clean

help:
	@printf "Todo example commands\n\n"
	@printf "Usage:\n"
	@printf "  make <target>\n\n"
	@printf "Targets:\n"
	@printf "  %-8s %s\n" "help" "Show this usage guide"
	@printf "  %-8s %s\n" "build" "Build the frontend and backend images"
	@printf "  %-8s %s\n" "up" "Start the full stack in the background"
	@printf "  %-8s %s\n" "down" "Stop the running stack"
	@printf "  %-8s %s\n" "logs" "Stream compose logs"
	@printf "  %-8s %s\n" "ps" "Show running services"
	@printf "  %-8s %s\n" "push" "Push the configured frontend and backend images"
	@printf "  %-8s %s\n" "clean" "Stop the stack and remove volumes/orphans"
	@printf "\nVariables:\n"
	@printf "  %-15s %s\n" "FRONTEND_IMAGE" "$(FRONTEND_IMAGE)"
	@printf "  %-15s %s\n" "BACKEND_IMAGE" "$(BACKEND_IMAGE)"
	@printf "  %-15s %s\n" "FRONTEND_PORT" "$(FRONTEND_PORT)"

build:
	TODO_FRONTEND_IMAGE=$(FRONTEND_IMAGE) TODO_BACKEND_IMAGE=$(BACKEND_IMAGE) docker compose build

up:
	TODO_FRONTEND_IMAGE=$(FRONTEND_IMAGE) TODO_BACKEND_IMAGE=$(BACKEND_IMAGE) TODO_FRONTEND_PORT=$(FRONTEND_PORT) docker compose up --build -d

run:
	TODO_FRONTEND_IMAGE=$(FRONTEND_IMAGE) TODO_BACKEND_IMAGE=$(BACKEND_IMAGE) TODO_FRONTEND_PORT=$(FRONTEND_PORT) docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f

ps:
	docker compose ps

push:
	TODO_FRONTEND_IMAGE=$(FRONTEND_IMAGE) TODO_BACKEND_IMAGE=$(BACKEND_IMAGE) docker compose push

clean:
	docker compose down -v --remove-orphans
