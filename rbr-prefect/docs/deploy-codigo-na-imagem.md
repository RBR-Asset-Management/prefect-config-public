# Guia: Código do flow na imagem Docker (`DockerSourceStrategy`)

Este guia explica como publicar um deploy cujo código já está dentro da imagem
Docker, em vez de ser clonado do GitHub a cada run.

---

## O que muda

| Aspecto | `GitHubSourceStrategy` (padrão) | `DockerSourceStrategy` |
|---|---|---|
| De onde vem o código | Clone do GitHub no início de cada run | Da própria imagem |
| Pull step no deployment | `git_clone` | Nenhum |
| O que identifica o que roda | Imagem + branch (ou commit) | Só a imagem, de preferência por digest |
| Rede no início do run | GitHub precisa estar no ar | Só o registry, e só se a imagem não está em cache |
| Checks de git no deploy | Sim | Não |
| Dependências Python | `auto_install` / `pip_packages` | As da imagem (`dependency_mode="image"`) |
| Mudou o código | Novo commit; a imagem não muda | Nova imagem, novo deploy |

---

## Quando usar

- O repositório é grande, ou o job roda muitas vezes por dia, e o clone a cada
  run pesa.
- Você quer que um único digest, assinado e varrido, diga tudo o que roda em
  produção, e que o rollback seja voltar esse digest.
- O run não deve depender do GitHub nem de credencial de leitura do repositório.

Continue com o padrão (`GitHubSourceStrategy`) quando a imagem genérica da RBR
serve e você não quer manter um build de imagem por projeto.

---

## A imagem

A imagem precisa ter, além do Prefect e das dependências, o código do flow. O
`entrypoint` do deploy é o caminho do arquivo do flow **relativo ao `WORKDIR`**
da imagem:

```dockerfile
FROM prefecthq/prefect:3-python3.12

WORKDIR /opt/prefect
COPY pyproject.toml uv.lock ./
RUN uv pip install --system -r pyproject.toml
COPY flows/ flows/
```

Com esse Dockerfile, o flow `meu_flow` de `flows/meu_flow.py` tem o entrypoint
`flows/meu_flow.py:meu_flow`.

As imagens genéricas da RBR (`RBRDocker.DEFAULT_IMAGE`, `SCRAPE_IMAGE`,
`SQL_IMAGE`) são recusadas: elas não trazem o código de flow nenhum.

---

## O deploy

```python
from rbr_prefect import DefaultDeploy
from rbr_prefect.deploy import DockerSourceStrategy

from flows.meu_flow import meu_flow

DefaultDeploy(
    flow_func=meu_flow,
    name="padrao",
    tags=["meu-projeto"],
    image="registry.rbr.local:5000/meu-projeto@sha256:<digest>",
    source_strategy=DockerSourceStrategy("flows/meu_flow.py"),
).deploy()
```

- `entrypoint` sem o nome da função (`"flows/meu_flow.py"`) recebe o nome da
  função do flow. Assim uma estratégia serve a vários flows do mesmo arquivo.
  Com o nome (`"flows/meu_flow.py:meu_flow"`), vale como está.
- O caminho é de dentro da imagem (Linux): use `/`, nunca `\`.
- `github_url` e `branch`, se passados, são ignorados.
- `dependency_mode` é forçado para `"image"`: nada é instalado em runtime.
- Só funciona com execução em Docker. `ProcessDeploy` com
  `DockerSourceStrategy` levanta `ValueError`.

---

## Referencie a imagem por digest

Uma tag pode ser sobrescrita no registry; um digest não. Como a imagem é a única
fonte do que roda, o deploy por tag deixa de dizer que código está em produção.
Use `nome@sha256:...`, que é o que o pipeline de build já devolve.

---

## `dependency_mode="image"` com o código no GitHub

O modo `image` também pode ser usado com a `GitHubSourceStrategy`: o código vem
do clone, e as dependências já estão numa imagem própria. Nada é injetado
(`PREFECT_RUNNER_AUTO_INSTALL_DEPENDENCIES` nem `EXTRA_PIP_PACKAGES`).
