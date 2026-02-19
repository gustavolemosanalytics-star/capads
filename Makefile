# Dev local
up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

restart:
	docker-compose restart backend worker

# Database (roda contra o Railway PostgreSQL via DATABASE_URL do .env)
migrate:
	docker-compose exec backend alembic upgrade head

makemigrations:
	docker-compose exec backend alembic revision --autogenerate -m "$(msg)"

downgrade:
	docker-compose exec backend alembic downgrade -1

# Utils
shell:
	docker-compose exec backend python

test:
	docker-compose exec backend pytest -v

genkey:
	python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# Railway deploy helpers
railway-migrate:
	railway run alembic upgrade head

railway-logs:
	railway logs
