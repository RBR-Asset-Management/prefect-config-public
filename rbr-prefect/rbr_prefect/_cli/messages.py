"""
Constantes de texto e factories de mensagens para o terminal.

Este arquivo é a fonte única da verdade para todos os textos exibidos ao dev.
Nenhum texto literal deve aparecer em ui.py ou em outros arquivos de lógica.

A única dependência interna permitida é constants.py, e apenas para interpolar
nomes de flags e env vars nas instruções de NonInteractiveMessages — o dev
precisa ler o texto exato que deve digitar, e duplicar esses nomes aqui os
deixaria dessincronizados do contrato real.
"""

from rbr_prefect.constants import RBRNonInteractive


class DeployMessages:
    """Mensagens do fluxo principal de auditoria e execução do deploy."""

    # Cabeçalhos do painel de auditoria
    RESOLVED_HEADER = "Valores resolvidos automaticamente"
    OVERRIDES_HEADER = "Overrides aplicados"
    ENV_HEADER = "Variáveis de ambiente (env resolvido)"

    # Labels das linhas do painel de auditoria
    LABEL_GITHUB_URL = "github_url"
    LABEL_SOURCE = "source"
    SOURCE_DOCKER_IMAGE = "codigo embutido na imagem Docker"
    LABEL_BRANCH = "branch"
    LABEL_ENTRYPOINT = "entrypoint"
    LABEL_PARAMETERS = "parameters"
    LABEL_IMAGE = "image"

    LABEL_REQUIREMENTS = "requirements"

    LABEL_WORK_POOL = "work_pool_name"
    LABEL_TAGS = "tags"
    LABEL_SCHEDULE = "schedule"
    LABEL_NAME = "name"

    # Separador de passagem de responsabilidade
    HANDOFF_MESSAGE = "Configuracao validada. Passando para o Prefect..."

    # Confirmar configurações
    DEPLOY_CONFIRM = "Confirma o deploy com as configuracoes acima?"
    DEPLOY_ABORTED = "Deploy abortado pelo usuario."

    # Templates e factories
    _DEPLOY_STARTING = "Iniciando deploy: '{name}'"

    @staticmethod
    def deploy_starting(name: str) -> str:
        return DeployMessages._DEPLOY_STARTING.format(name=name)


class WorkPoolMessages:
    """Mensagens relacionadas ao prompt de confirmacao de override do work pool."""

    OVERRIDE_WARNING = (
        "Sobrescrever o work pool e incomum e raramente necessario. "
        "O work pool padrao RBR e suficiente para a grande maioria dos flows."
    )
    OVERRIDE_ABORTED = "Deploy abortado pelo usuario."

    _OVERRIDE_CONFIRM = "Confirma a sobrescrita do work pool para '{pool}'?"

    @staticmethod
    def override_confirm(pool: str) -> str:
        return WorkPoolMessages._OVERRIDE_CONFIRM.format(pool=pool)


class ConcurrencyMessages:
    """Mensagens relacionadas ao prompt de confirmacao de concurrency limit."""

    WARNING = (
        "Configurar concurrency limit diretamente no deploy e incomum. "
        "O work pool e a queue ja gerenciam concorrencia por padrao."
    )
    ABORTED = "Deploy abortado pelo usuario."
    CONFIRM = "O controle de concorrencia ja existe no work pool. Confirma mesmo assim?"


class EnvMessages:
    """Mensagens relacionadas ao override total do env."""

    OVERRIDE_WARNING = (
        "OVERRIDE TOTAL do env aplicado - "
        "toda a configuracao de ambiente base da RBR foi ignorada."
    )


class JobVariablesMessages:
    """Mensagens relacionadas ao override total de job_variables."""

    OVERRIDE_WARNING = (
        "OVERRIDE TOTAL de job_variables aplicado - "
        "toda a configuracao base de job_variables da RBR foi ignorada."
    )


class ScheduleMessages:
    """Mensagens relacionadas a configuracao avancada de schedule."""

    ADVANCED_WARNING = (
        "Interval e rrule sao configuracoes avancadas de schedule. "
        "Para a maioria dos casos, o parametro cron e suficiente."
    )
    ADVANCED_CONFIRM = "Confirma o uso de schedule avancado (interval/rrule)?"
    ABORTED = "Deploy abortado pelo usuario."


class RequirementsMessages:
    """Mensagens relacionadas ao painel de requirements."""

    PANEL_HEADER = "Python Requirements"
    NO_REQUIREMENTS = (
        "Nenhum requirements detectado — EXTRA_PIP_PACKAGES não sera injetado"
    )

    AUTO_DETECTED_PYPROJECT = "Auto-detectado via pyproject.toml"
    AUTO_DETECTED_TXT = "Auto-detectado via requirements.txt"
    FROM_IMAGE = "Dependencias ja instaladas na imagem Docker (dependency_mode=image)"

    _EXPLICIT_FILE = "Arquivo explícito: {path}"
    _TRUNCATED = "... e mais {n} pacotes"

    @staticmethod
    def explicit_file(path: str) -> str:
        return RequirementsMessages._EXPLICIT_FILE.format(path=path)

    @staticmethod
    def truncated(n: int) -> str:
        return RequirementsMessages._TRUNCATED.format(n=n)


class GitCheckMessages:
    """Mensagens relacionadas ao git pre-flight check antes do deploy."""

    PANEL_HEADER = "Git Pre-Flight Check"
    SUCCESS = "Repositório limpo — código sincronizado com o remote."
    ISSUES_CONFIRM = "Foram encontrados problemas no repositório. Confirma o deploy mesmo assim?"
    ABORTED = "Deploy abortado pelo usuário."
    SKIPPED = (
        "Verificação Git ignorada via RBR_SKIP_GIT_CHECK — o estado do "
        "repositório NÃO foi verificado. Esta variável está depreciada: prefira "
        f"{RBRNonInteractive.FLAG_ACCEPT_GIT_ISSUES}, que roda os checks e exige "
        "nomear as issues aceitas."
    )
    BYPASS_ENV_VAR = "RBR_SKIP_GIT_CHECK"

    # Labels dos checks (usados como valor do campo GitCheckIssue.check)
    CHECK_DIRTY_MAIN = "Alterações não commitadas (repo principal)"
    CHECK_DIRTY_SUBMODULES = "Alterações não commitadas (submódulos)"
    CHECK_UNPUSHED_MAIN = "Commits locais sem push (repo principal)"
    CHECK_UNPUSHED_SUBMODULES = "Commits locais sem push (submódulos)"
    CHECK_SUBMODULE_PINS = "Commit pinado ausente no remote (submódulos)"
    CHECK_SUBPROCESS_ERROR = "Erro inesperado ao executar verificação Git"

    # Coluna de id na tabela de issues — o dev precisa ver o id para poder
    # nomeá-lo no ack escopado.
    COLUMN_ID = "id"
    COLUMN_CHECK = "Verificação"
    COLUMN_DETAILS = "Detalhe"

    _ISSUES_ACCEPTED = (
        "Issues aceitas na invocação: {ids} — deploy prossegue sem confirmação."
    )

    @staticmethod
    def issues_accepted(ids: str) -> str:
        return GitCheckMessages._ISSUES_ACCEPTED.format(ids=ids)


class NonInteractiveMessages:
    """
    Mensagens do relatório de confirmações pendentes em modo não-interativo.

    Cada instrução é o texto literal que o dev ou o agente precisa acrescentar —
    no construtor ou na linha de comando — para autorizar a confirmação
    correspondente. Não são descrições do que fazer: são o que digitar.
    """

    PANEL_HEADER = "Confirmações pendentes"

    INTRO = (
        "Este deploy exige confirmações que não foram declaradas, e não há "
        "terminal interativo para pedi-las. Declare cada item abaixo e execute "
        "novamente."
    )

    COLUMN_PENDING = "Pendência"
    COLUMN_INSTRUCTION = "Como declarar"

    LABEL_MODE = "modo não-interativo"
    LABEL_GIT_ISSUES = "issues de git não aceitas"

    _ACK_INSTRUCTION = 'acknowledge=["{ack_id}"] no construtor do deploy'

    _GIT_INSTRUCTION = "{flag}={ids}"

    _MODE_INSTRUCTION = "{flag} na linha de comando"

    _ENV_ALTERNATIVE = "(alternativa: {env}={value})"

    @staticmethod
    def ack_instruction(ack_id: str) -> str:
        return NonInteractiveMessages._ACK_INSTRUCTION.format(ack_id=ack_id)

    @staticmethod
    def git_instruction(ids: str) -> str:
        flag = NonInteractiveMessages._GIT_INSTRUCTION.format(
            flag=RBRNonInteractive.FLAG_ACCEPT_GIT_ISSUES, ids=ids
        )
        env = NonInteractiveMessages._ENV_ALTERNATIVE.format(
            env=RBRNonInteractive.ENV_ACCEPT_GIT_ISSUES, value=ids
        )
        return f"{flag}  {env}"

    @staticmethod
    def mode_instruction() -> str:
        flag = NonInteractiveMessages._MODE_INSTRUCTION.format(
            flag=RBRNonInteractive.FLAG_NON_INTERACTIVE
        )
        env = NonInteractiveMessages._ENV_ALTERNATIVE.format(
            env=RBRNonInteractive.ENV_NON_INTERACTIVE, value="1"
        )
        return f"{flag}  {env}"


class ProcessMessages:
    """Mensagens relacionadas a deploys em work pool do tipo process."""

    PANEL_HEADER = "Deploy Process — Dependencias"
    WORKER_DEPS_WARNING = (
        "Deploys em work pool process NAO gerenciam dependencias Python. "
        "Garanta que todas as dependencias do flow ja estejam instaladas no "
        "ambiente Python do worker. EXTRA_PIP_PACKAGES e auto-install via uv "
        "nao se aplicam a process pools."
    )


class ValidationMessages:
    """Mensagens de erro de validacao lancadas como excecoes."""

    TAGS_REQUIRED = "Pelo menos uma tag e obrigatoria."
    REQUIREMENTS_PATH_INVALID = "O caminho para o requirements.txt não existe."
    NAME_REQUIRED = "O parametro 'name' e obrigatorio."
    OUTSIDE_GIT_REPO = (
        "Nao foi possivel detectar um repositorio Git. "
        "Verifique se o script de deploy esta dentro de um repositorio Git "
        "ou forneca 'github_url' e 'branch' explicitamente."
    )
    NO_REMOTE_ORIGIN = (
        "Nao foi encontrado um remote 'origin' no repositorio Git. "
        "Forneca 'github_url' explicitamente."
    )
    ENTRYPOINT_OUTSIDE_REPO = (
        "O arquivo da funcao flow esta fora do repositorio Git detectado. "
        "Forneca o 'entrypoint' explicitamente."
    )
    SOURCE_FILE_NOT_FOUND = (
        "Nao foi possivel localizar o arquivo fonte (.py) da funcao flow."
    )
    ENV_MUTEX = (
        "Apenas 'env_override' ou 'extra_env' pode ser fornecido, nao ambos. "
        "Use 'extra_env' para adicionar variaveis ao env base RBR, "
        "ou 'env_override' para substituir completamente o env."
    )
    JOB_VARIABLES_MUTEX = (
        "Apenas 'job_variables_override' ou 'extra_job_variables' pode ser fornecido, nao ambos. "
        "Use 'extra_job_variables' para adicionar chaves ao dict base RBR, "
        "ou 'job_variables_override' para substituir completamente."
    )
    SCHEDULE_REQUIRED = (
        "E necessario fornecer exatamente um dos parametros: cron, interval ou rrule."
    )
    PYPROJECT_NOT_FOUND = (
        "dependency_mode=auto_install exige um pyproject.toml na raiz do repositorio, "
        "mas nenhum foi encontrado. Crie um pyproject.toml com 'prefect' em "
        "[project].dependencies, ou use dependency_mode='pip_packages' com um requirements.txt."
    )
    PREFECT_NOT_IN_PYPROJECT = (
        "dependency_mode=auto_install exige que 'prefect' conste em [project].dependencies "
        "do pyproject.toml — caso contrario o auto-install nao sera ativado em runtime. "
        "Adicione 'prefect' as dependencias, ou use dependency_mode='pip_packages'."
    )

    # --- Codigo embutido na imagem (DockerSourceStrategy) ---
    DOCKER_ENTRYPOINT_REQUIRED = (
        "DockerSourceStrategy exige 'entrypoint': o caminho do arquivo do flow dentro "
        "da imagem, relativo ao WORKDIR dela (ex.: 'flows/meu_flow.py' ou "
        "'flows/meu_flow.py:meu_flow')."
    )
    DOCKER_ENTRYPOINT_NOT_POSIX = (
        "O 'entrypoint' de DockerSourceStrategy e um caminho dentro da imagem Linux: "
        "use barra normal como separador, nunca barra invertida."
    )
    DOCKER_SOURCE_REQUIRES_DOCKER_EXECUTION = (
        "DockerSourceStrategy so funciona com execucao em container Docker: o codigo "
        "esta na imagem, e um work pool do tipo process nao usa imagem."
    )

    # --- Envio de e-mail (EnvioEmailTrigger) ---
    EMAIL_TO_REQUIRED = (
        "A lista de destinatarios 'to' e obrigatoria e nao pode ser vazia."
    )
    EMAIL_SUBJECT_REQUIRED = "O assunto 'subject' e obrigatorio."
    EMAIL_BODY_REQUIRED = "O corpo 'body_html' e obrigatorio."

    _INVALID_PARAM = (
        "Parametro de override invalido: '{param}'. "
        "A funcao '{flow}' nao possui esse parametro."
    )
    _SCHEDULE_MUTEX = (
        "Apenas um tipo de schedule pode ser configurado por vez. "
        "Forneca 'cron', 'interval' ou 'rrule' - nao multiplos simultaneamente."
    )
    _DEPENDENCY_MODE_INVALID = (
        "dependency_mode invalido: '{mode}'. Valores aceitos: {allowed}."
    )
    _ACKNOWLEDGE_INVALID = (
        "Id de acknowledge invalido: {ids}. Valores aceitos: {allowed}. "
        "Um id desconhecido nao e ignorado de proposito — o acknowledge existe "
        "para capturar erro de digitacao, e aceitar um id invalido em silencio "
        "faria o deploy prosseguir sem a autorizacao que o dev acreditou dar."
    )
    _EMAIL_REMETENTE_INVALID = (
        "Remetente invalido: '{remetente}'. Valores aceitos: {allowed}. "
        "O deployment de envio de e-mail rejeita qualquer outra caixa de saida."
    )
    _ATTACHMENT_INVALID_TYPE = (
        "Anexo #{index} tem tipo invalido: '{kind}'. Use um caminho (str ou Path), "
        "uma tupla (nome, bytes) ou um dict {{'name': str, 'content': str base64}}."
    )
    _ATTACHMENT_NOT_FOUND = "Anexo #{index}: arquivo nao encontrado em '{path}'."
    _ATTACHMENT_NOT_FILE = "Anexo #{index}: '{path}' nao e um arquivo."
    _ATTACHMENT_DICT_KEYS = (
        "Anexo #{index}: o dict deve conter 'name' (str nao vazia) e "
        "'content' (str em base64)."
    )
    _ATTACHMENT_INVALID_B64 = (
        "Anexo #{index} ('{name}'): 'content' nao e um base64 valido. "
        "Forneca o conteudo codificado em base64 ou passe o caminho do arquivo."
    )
    _ATTACHMENT_TOO_LARGE = (
        "Anexo #{index} ('{name}') tem {size_mb:.1f} MB, acima do limite de "
        "{limit_mb:.0f} MB por anexo imposto pelo flow."
    )

    @staticmethod
    def invalid_param(param: str, flow: str) -> str:
        return ValidationMessages._INVALID_PARAM.format(param=param, flow=flow)

    @staticmethod
    def schedule_mutex() -> str:
        return ValidationMessages._SCHEDULE_MUTEX

    _DOCKER_SOURCE_IMAGE_REQUIRED = (
        "DockerSourceStrategy exige uma imagem propria, com o codigo do flow dentro. "
        "'{image}' e uma imagem generica da RBR e nao contem o flow. Passe 'image=' "
        "com a imagem que voce buildou (de preferencia por digest: nome@sha256:...)."
    )

    @staticmethod
    def docker_source_image_required(image: str) -> str:
        return ValidationMessages._DOCKER_SOURCE_IMAGE_REQUIRED.format(image=image)

    @staticmethod
    def dependency_mode_invalid(mode: str, allowed: str) -> str:
        return ValidationMessages._DEPENDENCY_MODE_INVALID.format(
            mode=mode, allowed=allowed
        )

    @staticmethod
    def acknowledge_invalid(ids: str, allowed: str) -> str:
        return ValidationMessages._ACKNOWLEDGE_INVALID.format(
            ids=ids, allowed=allowed
        )

    @staticmethod
    def email_remetente_invalid(remetente: str, allowed: str) -> str:
        return ValidationMessages._EMAIL_REMETENTE_INVALID.format(
            remetente=remetente, allowed=allowed
        )

    @staticmethod
    def attachment_invalid_type(index: int, kind: str) -> str:
        return ValidationMessages._ATTACHMENT_INVALID_TYPE.format(
            index=index, kind=kind
        )

    @staticmethod
    def attachment_not_found(index: int, path: str) -> str:
        return ValidationMessages._ATTACHMENT_NOT_FOUND.format(index=index, path=path)

    @staticmethod
    def attachment_not_file(index: int, path: str) -> str:
        return ValidationMessages._ATTACHMENT_NOT_FILE.format(index=index, path=path)

    @staticmethod
    def attachment_dict_keys(index: int) -> str:
        return ValidationMessages._ATTACHMENT_DICT_KEYS.format(index=index)

    @staticmethod
    def attachment_invalid_b64(index: int, name: str) -> str:
        return ValidationMessages._ATTACHMENT_INVALID_B64.format(index=index, name=name)

    @staticmethod
    def attachment_too_large(
        index: int, name: str, size_mb: float, limit_mb: float
    ) -> str:
        return ValidationMessages._ATTACHMENT_TOO_LARGE.format(
            index=index, name=name, size_mb=size_mb, limit_mb=limit_mb
        )


class EmailTriggerMessages:
    """Mensagens do disparo do fluxo de envio de e-mail (EnvioEmailTrigger)."""

    PANEL_HEADER = "Envio de E-mail — Disparo"
    RESULT_HEADER = "Envio de E-mail — Resultado"

    # Labels do painel de disparo
    LABEL_FROM = "remetente"
    LABEL_TO = "destinatarios"
    LABEL_CC = "cc"
    LABEL_BCC = "bcc"
    LABEL_SUBJECT = "assunto"
    LABEL_ATTACHMENTS = "anexos"
    LABEL_MODE = "modo"

    # Labels do painel de resultado
    LABEL_FLOW_RUN = "flow run"
    LABEL_FLOW_RUN_ID = "id"
    LABEL_STATE = "estado"

    # Modos de execucao
    MODE_WAIT = "aguarda conclusao"
    MODE_FIRE_AND_FORGET = "dispara e retorna"


__all__ = ["_localize_weekdays", "_localize_months"]
