# rbr-prefect

Utilitário de deploy de flows Prefect para a RBR Asset Management.

## Instalação

```bash
pip install rbr-prefect
```

Ou para desenvolvimento local:

```bash
pip install -e .
```

## Uso Básico

```python
from rbr_prefect import DefaultDeploy
from flows.my_flow import my_flow

deploy = DefaultDeploy(
    flow_func=my_flow,
    name="my-flow-prod",
    tags=["dados-externos"],
)
deploy.parameters = deploy.override(country_name="Brazil")
deploy.deploy()
```

Para flows de scraping com Playwright:

```python
from rbr_prefect import ScrapeDeploy
from flows.scraper import scraper_flow

deploy = ScrapeDeploy(
    flow_func=scraper_flow,
    name="scraper-prod",
    tags=["BTG", "scraping"],
)
deploy.deploy()
```

## Agendamento

```python
from cronexpressions import every

deploy = DefaultDeploy(
    flow_func=my_flow,
    name="my-flow-prod",
    tags=["dados-externos"],
)
deploy.schedule(cron=every().weekday.at("09:00"))
deploy.deploy()
```

## Envio de e-mail (`EnvioEmailTrigger`)

Dispara o flow de envio de e-mail (Microsoft Graph / Outlook) já registrado no
servidor Prefect:

```python
from rbr_prefect import EnvioEmailTrigger

trigger = EnvioEmailTrigger(
    to=["fulano@rbrasset.com.br"],
    subject="Relatório diário",
    body_html="<p>Segue em anexo o relatório.</p>",
    attachments=["relatorio.pdf"],
    remetente="comitech@rbrasset.com.br",
)
trigger.run()            # dispara e retorna
# trigger.run(wait=True) # ou aguarda o envio terminar
```

O parâmetro `remetente` escolhe a caixa de saída e aceita apenas
`notificacoes@`, `informes@`, `comitech@` e `noreply@rbrasset.com.br` (tipo
`Remetente` em `rbr_prefect.constants`). O padrão é `noreply@rbrasset.com.br`.
Um valor fora da lista levanta `ValueError` na construção do trigger.

> **Mudança de comportamento (1.2.0):** antes, todo e-mail saía por
> `comitech@rbrasset.com.br`. Agora o padrão do flow é `noreply@`. Para
> continuar enviando por `comitech@`, passe `remetente="comitech@rbrasset.com.br"`.

---

## Documentação

- [Deploy não-interativo (agentes de IA e automação)](docs/deploy-nao-interativo.md)
  — como rodar o deploy de forma autônoma sem perder as proteções dos prompts.
- [Código do flow na imagem Docker (`DockerSourceStrategy`)](docs/deploy-codigo-na-imagem.md)
  — como publicar sem clone do GitHub a cada run.
- [Deploy em worker process (`ProcessDeploy`)](docs/deploy-process.md) — como
  rodar flows direto no worker, sem Docker.
- [Migração para auto-install de dependências (1.0.0)](docs/migracao-auto-install.md)
  — o que mudou na gestão de dependências e como migrar.

---

## Release: Bump de Versão e Publicação no PyPI

O processo de publicação é inteiramente local, sem pipeline de CI/CD.

### Pré-requisitos

1. **bump2version** instalado:
   ```bash
   uv add --dev bump2version
   ```

2. **Credenciais do PyPI** configuradas localmente via variável de ambiente:
   ```bash
   export UV_PUBLISH_TOKEN="pypi-xxxxxxxxxxxxxxxxxxxx"
   ```

   Ou via arquivo `~/.pypirc`:
   ```ini
   [distutils]
   index-servers = pypi

   [pypi]
   username = __token__
   password = pypi-xxxxxxxxxxxxxxxxxxxx
   ```

### Fluxo Completo de Release

```bash
# 1. Garantir que o branch main está limpo e atualizado
git checkout main
git pull origin main
git status  # deve estar limpo

# 2. Executar os testes (quando implementados)
uv run pytest

# 3. Bumpar a versão
#    Escolher: patch (0.1.0 → 0.1.1) | minor (0.1.0 → 0.2.0) | major (0.1.0 → 1.0.0)
bump2version patch

# O bump2version automaticamente:
#   - Atualiza a versão em pyproject.toml e rbr_prefect/__init__.py
#   - Cria o commit: "Bump version: 0.1.0 → 0.1.1"
#   - Cria a tag: "v0.1.1"

# 4. Push do commit e da tag
git push origin main
git push origin --tags

# 5. Build dos artifacts
uv build

# 6. Publicação no PyPI
uv publish
```

### Tipos de Bump

| Comando | Exemplo | Quando usar |
|---------|---------|-------------|
| `bump2version patch` | 0.1.0 → 0.1.1 | Bug fixes, pequenas correções |
| `bump2version minor` | 0.1.0 → 0.2.0 | Novas funcionalidades retrocompatíveis |
| `bump2version major` | 0.1.0 → 1.0.0 | Breaking changes |

### Verificando a Versão

```python
import rbr_prefect
print(rbr_prefect.__version__)
```

Ou via importlib:

```python
import importlib.metadata
print(importlib.metadata.version("rbr-prefect"))
```

---

## Licença

MIT
