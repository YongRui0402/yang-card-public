"""BackendRunner:backend 的 Behave runner。

Feature File 直接從 specs/ 讀(不複製),Step Definition 與 hooks 放在這個資料夾。
執行:uv run python -m behave -r tests.backend.runner:BackendRunner <Feature File 資料夾>
"""

from pathlib import Path

from specformula.bdd.behave.runner import SpecFormulaRunner

HERE = Path(__file__).resolve().parent


class BackendRunner(SpecFormulaRunner):
    def setup_paths(self) -> None:
        self.config.steps_dir = str(HERE / "steps")
        self.config.environment_file = str(HERE / "environment.py")
        super().setup_paths()
