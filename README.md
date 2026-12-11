# InfoGcope — Bot Gerencial GCOPE / CAGECE

Bot assíncrono no Telegram desenvolvido em **Python 3.11+**, **Aiogram 3**, **SQLAlchemy 2.0 Async** e **SQLite**, estruturado sob **Clean Architecture**, **Arquitetura em Camadas** e **Separação por Domínios**.

## Setup Rápido (Windows PowerShell)

```powershell
# 1. Criar ambiente virtual
python -m venv .venv

# 2. Ativar ambiente virtual
.\.venv\Scripts\Activate.ps1

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Configurar variáveis de ambiente
Copy-Item .env.example .env
# Edite o arquivo .env e cole o seu BOT_TOKEN

# 5. Executar o bot
python run.py
```

## Setup Rápido (Linux / macOS)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edite o .env e cole o seu BOT_TOKEN
python run.py
```

## Executar Testes Automatizados

```bash
pytest -v
```

## Como Adicionar um Novo Tópico (ex: dentro de Coordenação de Perdas)

1. **Domínio (`domain/entities/` e `domain/repositories/`)**: defina o DTO imutável e a interface abstrata do repositório.
2. **Infraestrutura (`infrastructure/database/models.py` e `repositories/`)**: mapeie a tabela ORM e implemente o repositório SQLAlchemy Async.
3. **Aplicação (`application/perdas/<novo_topico>.py`)**: escreva o Use Case recebendo a interface do repositório.
4. **Apresentação (`presentation/telegram/routers/perdas/<novo_topico>.py`)**: crie um `Router()`, registre-o em `routers/perdas/__init__.py` e adicione o botão em `keyboards/perdas_kb.py`.
