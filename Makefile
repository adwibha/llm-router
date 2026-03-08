.PHONY: up down status logs test demo seed clean-data summary savings

up:
	docker-compose up -d --build

down:
	docker-compose down -v

status:
	docker-compose ps

logs:
	docker-compose logs -f

test:
	docker-compose run --rm -v $(PWD):/workspace -e PYTHONPATH=/workspace/backend -e RUNNING_BACKEND_URL=http://backend:8000 backend pytest /workspace/tests -v

demo:
	docker-compose run --rm -e LLM_ROUTER_URL=http://backend:8000 backend python scripts/demo.py

seed:
	docker-compose run --rm -e DATABASE_URL=postgresql+asyncpg://user:pass@postgres:5432/llmrouter backend python scripts/seed_data.py

clean-data:
	docker-compose run --rm -e DATABASE_URL=postgresql+asyncpg://user:pass@postgres:5432/llmrouter backend python scripts/clear_data.py
	docker-compose restart prometheus grafana

summary:
	curl -s http://localhost:8000/analytics/summary | jq

savings:
	curl -s http://localhost:8000/analytics/cost-savings | jq
