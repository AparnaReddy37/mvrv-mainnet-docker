SHELL := /bin/bash

up:
	docker compose up -d --build

down:
	docker compose down -v

logs:
	docker compose logs -f --tail=200

bash-api:
	docker compose exec api bash

bash-worker:
	docker compose exec worker bash

ps:
	docker compose ps

seed:
	docker compose exec worker python -m app.scripts.seed_demo

hourly:
	docker compose exec worker python -m app.scripts.run_hourly_once

daily:
	docker compose exec worker python -m app.scripts.run_daily_once

test:
	docker compose exec worker pytest -q
