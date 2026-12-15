"""
Testes da DockerSourceStrategy: o codigo do flow embutido na imagem Docker.

O contrato: o deployment sai sem source (sem pull step, sem clone em runtime),
com o entrypoint de dentro da imagem; nada de git e consultado; as dependencias
sao as da imagem; e imagem generica da RBR e recusada.
"""

# standard library
from unittest.mock import MagicMock, patch

# third-party
import pytest

# internal
from rbr_prefect import DefaultDeploy, ProcessDeploy
from rbr_prefect._cli.messages import (
    DeployMessages,
    RequirementsMessages,
    ValidationMessages,
)
from rbr_prefect.constants import (
    RBRBaseEnvVariables,
    RBRDependencyMode,
    RBRDocker,
)
from rbr_prefect.deploy import DockerSourceStrategy

IMAGE = "registry.exemplo:5000/meu-robo@sha256:" + "a" * 64
ENTRYPOINT_FILE = "flows/teste_flow.py"


@pytest.fixture
def no_git():
    """Qualquer chamada ao git (ou a outro subprocesso) reprova o teste."""
    with patch(
        "subprocess.run", side_effect=AssertionError("git nao deveria ser chamado")
    ) as mock_run:
        yield mock_run


def _make_deploy(flow_func, **kwargs):
    kwargs.setdefault("image", IMAGE)
    kwargs.setdefault("source_strategy", DockerSourceStrategy(ENTRYPOINT_FILE))
    return DefaultDeploy(flow_func=flow_func, name="test", tags=["test"], **kwargs)


# =============================================================================
# TestDockerSourceStrategy
# =============================================================================


class TestDockerSourceStrategy:
    """A estrategia em si: entrypoint dentro da imagem e nenhum objeto de source."""

    def test_build_returns_none(self):
        assert DockerSourceStrategy(ENTRYPOINT_FILE).build() is None

    def test_entrypoint_gets_flow_function_name(self, flow_func):
        strategy = DockerSourceStrategy(ENTRYPOINT_FILE)
        assert strategy.resolve_entrypoint(flow_func) == f"{ENTRYPOINT_FILE}:teste_flow"

    def test_entrypoint_with_function_is_kept(self, flow_func):
        strategy = DockerSourceStrategy(f"{ENTRYPOINT_FILE}:outro_flow")
        assert strategy.resolve_entrypoint(flow_func) == f"{ENTRYPOINT_FILE}:outro_flow"

    @pytest.mark.parametrize("entrypoint", ["", "   "])
    def test_empty_entrypoint_raises(self, entrypoint):
        with pytest.raises(ValueError) as exc_info:
            DockerSourceStrategy(entrypoint)
        assert str(exc_info.value) == ValidationMessages.DOCKER_ENTRYPOINT_REQUIRED

    def test_windows_path_raises(self):
        with pytest.raises(ValueError) as exc_info:
            DockerSourceStrategy("flows" + chr(92) + "teste_flow.py")
        assert str(exc_info.value) == ValidationMessages.DOCKER_ENTRYPOINT_NOT_POSIX


# =============================================================================
# TestInstantiationWithDockerSource
# =============================================================================


class TestInstantiationWithDockerSource:
    """O que o BaseDeploy impoe quando o codigo esta na imagem."""

    def test_no_git_at_instantiation(self, no_git, flow_func):
        deploy = _make_deploy(flow_func)
        assert deploy._entrypoint == f"{ENTRYPOINT_FILE}:teste_flow"
        no_git.assert_not_called()

    @pytest.mark.parametrize("image", RBRDocker.IMAGES_WITHOUT_FLOW_CODE)
    def test_generic_rbr_image_raises(self, no_git, flow_func, image):
        with pytest.raises(ValueError) as exc_info:
            _make_deploy(flow_func, image=image)
        assert str(exc_info.value) == ValidationMessages.docker_source_image_required(
            image
        )

    def test_default_image_raises_when_image_omitted(self, no_git, flow_func):
        with pytest.raises(ValueError):
            DefaultDeploy(
                flow_func=flow_func,
                name="test",
                tags=["test"],
                source_strategy=DockerSourceStrategy(ENTRYPOINT_FILE),
            )

    def test_process_execution_raises(self, no_git, flow_func):
        with pytest.raises(ValueError) as exc_info:
            ProcessDeploy(
                flow_func=flow_func,
                name="test",
                tags=["test"],
                source_strategy=DockerSourceStrategy(ENTRYPOINT_FILE),
            )
        assert (
            str(exc_info.value)
            == ValidationMessages.DOCKER_SOURCE_REQUIRES_DOCKER_EXECUTION
        )

    def test_dependency_mode_is_forced_to_image(self, no_git, flow_func):
        deploy = _make_deploy(flow_func, dependency_mode=RBRDependencyMode.AUTO_INSTALL)
        assert deploy._dependency_mode == RBRDependencyMode.IMAGE

    def test_env_has_no_dependency_installation(self, no_git, flow_func):
        env = _make_deploy(flow_func)._resolve_env()
        assert RBRBaseEnvVariables.PREFECT_RUNNER_AUTO_INSTALL_DEPENDENCIES not in env
        assert RBRBaseEnvVariables.EXTRA_PIP_PACKAGES not in env
        assert RBRBaseEnvVariables.PREFECT_API_SSL_CERT_FILE in env

    def test_requirements_come_from_image(self, no_git, flow_func):
        deploy = _make_deploy(flow_func)
        deploy._resolve_env()
        assert deploy._requirements is None
        assert deploy._requirements_detection_mode == RequirementsMessages.FROM_IMAGE

    def test_description_names_image_and_entrypoint(self, no_git, flow_func):
        description = _make_deploy(flow_func)._build_description()
        assert IMAGE in description
        assert f"{ENTRYPOINT_FILE}:teste_flow" in description
        assert DeployMessages.SOURCE_DOCKER_IMAGE in description


class TestImageDependencyModeWithGitHubSource:
    """dependency_mode=image tambem vale com o codigo vindo do GitHub."""

    def test_image_mode_injects_nothing(self, mock_git, mock_flow_file, flow_func):
        deploy = DefaultDeploy(
            flow_func=flow_func,
            name="test",
            tags=["test"],
            image=IMAGE,
            dependency_mode=RBRDependencyMode.IMAGE,
        )
        env = deploy._resolve_env()
        assert RBRBaseEnvVariables.PREFECT_RUNNER_AUTO_INSTALL_DEPENDENCIES not in env
        assert RBRBaseEnvVariables.EXTRA_PIP_PACKAGES not in env


# =============================================================================
# TestDeployWithDockerSource
# =============================================================================


class TestDeployWithDockerSource:
    """O deploy(): sem source, sem git, com o entrypoint da imagem."""

    def _run_deploy(self, flow_func, **kwargs):
        deployment = MagicMock()
        with (
            patch.object(flow_func, "to_deployment", return_value=deployment) as to_dep,
            patch.object(flow_func, "from_source") as from_source,
            patch("rbr_prefect.deploy.prefect_deploy") as prefect_deploy,
            patch("rbr_prefect.deploy.print_git_check_panel") as git_panel,
        ):
            _make_deploy(flow_func, **kwargs).deploy()

        return {
            "deployment": deployment,
            "to_deployment": to_dep,
            "from_source": from_source,
            "prefect_deploy": prefect_deploy,
            "git_panel": git_panel,
        }

    def test_deploys_without_source(self, no_git, mock_ui, non_interactive, flow_func):
        calls = self._run_deploy(flow_func)

        calls["from_source"].assert_not_called()
        calls["prefect_deploy"].assert_called_once()
        args, kwargs = calls["prefect_deploy"].call_args
        assert args == (calls["deployment"],)
        assert kwargs["image"] == IMAGE
        assert kwargs["build"] is False
        assert kwargs["push"] is False

    def test_entrypoint_is_the_one_inside_the_image(
        self, no_git, mock_ui, non_interactive, flow_func
    ):
        calls = self._run_deploy(flow_func)
        assert calls["deployment"].entrypoint == f"{ENTRYPOINT_FILE}:teste_flow"

    def test_no_git_check_runs(self, no_git, mock_ui, non_interactive, flow_func):
        calls = self._run_deploy(flow_func)
        calls["git_panel"].assert_not_called()
        no_git.assert_not_called()

    def test_deployment_carries_the_deploy_configuration(
        self, no_git, mock_ui, non_interactive, flow_func
    ):
        calls = self._run_deploy(flow_func)
        kwargs = calls["to_deployment"].call_args.kwargs

        assert kwargs["name"] == "test"
        assert kwargs["tags"] == ["test"]
        assert kwargs["schedules"] == []
        assert IMAGE in kwargs["description"]
        job_env = kwargs["job_variables"]["env"]
        assert RBRBaseEnvVariables.PREFECT_RUNNER_AUTO_INSTALL_DEPENDENCIES not in job_env

    def test_real_deployment_has_no_pull_step(
        self, no_git, mock_ui, non_interactive, flow_func
    ):
        """Com o RunnerDeployment de verdade: sem storage e com o entrypoint escrito."""
        captured = {}

        def fake_prefect_deploy(deployment, **kwargs):
            captured["deployment"] = deployment

        with patch("rbr_prefect.deploy.prefect_deploy", side_effect=fake_prefect_deploy):
            _make_deploy(flow_func).deploy()

        deployment = captured["deployment"]
        assert deployment.storage is None
        assert deployment.entrypoint == f"{ENTRYPOINT_FILE}:teste_flow"
