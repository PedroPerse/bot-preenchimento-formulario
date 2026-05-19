import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from playwright.sync_api import Page

from .config import Config
from .logger import get_logger
from .pages.form_page import FormPage


class ResultadoFormulario:
    def __init__(self, empresa: str, screenshot: Optional[str], sucesso: bool, erro: Optional[str] = None):
        self.empresa = empresa
        self.screenshot = screenshot
        self.sucesso = sucesso
        self.erro = erro


class FormBot:
    def __init__(self, config: Config, page: Page):
        self.config = config
        self.page = page
        self.logger = get_logger(config.log_dir)
        self._form = FormPage(page, config.form_path, config.log_dir)

    def executar(self, empresas: list[dict]) -> list[ResultadoFormulario]:
        self.logger.info("=" * 60)
        self.logger.info("  INICIANDO AUTOMAÇÃO — BOT PREENCHIMENTO DE FORMULÁRIO")
        self.logger.info("=" * 60)

        Path(self.config.screenshots_dir).mkdir(parents=True, exist_ok=True)
        self._form.navegar()
        resultados = []

        for i, empresa in enumerate(empresas, start=1):
            nome = empresa.get("razao_social", f"Empresa {i}")
            self.logger.info(f"[{i}/{len(empresas)}] Preenchendo: {nome}")
            resultado = self._preencher(empresa)
            resultados.append(resultado)

            if i < len(empresas):
                self._form.resetar()

        self._exibir_resumo(resultados)
        return resultados

    def _preencher(self, dados: dict) -> ResultadoFormulario:
        nome = dados.get("razao_social", "desconhecido")
        try:
            self._form.preencher_identificacao(dados)
            self._form.preencher_endereco(dados)
            self._form.preencher_contato(dados)
            self._form.preencher_fiscal(dados)
            self._form.submeter()
            sucesso = self._form.aguardar_confirmacao()
            screenshot = self._tirar_screenshot(nome)
            return ResultadoFormulario(nome, screenshot, sucesso=sucesso)
        except Exception as e:
            self.logger.error(f"Erro ao preencher '{nome}': {e}")
            screenshot = self._tirar_screenshot(nome + "_erro")
            return ResultadoFormulario(nome, screenshot, sucesso=False, erro=str(e))

    def _tirar_screenshot(self, nome: str) -> Optional[str]:
        try:
            slug = re.sub(r"[^\w]", "_", nome)[:40]
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            caminho = Path(self.config.screenshots_dir) / f"{slug}_{ts}.png"
            self.page.screenshot(path=str(caminho), full_page=True)
            self.logger.info(f"Screenshot salvo: {caminho}")
            return str(caminho)
        except Exception as e:
            self.logger.warning(f"Erro ao tirar screenshot: {e}")
            return None

    def _exibir_resumo(self, resultados: list[ResultadoFormulario]):
        self.logger.info("-" * 60)
        self.logger.info("  RESUMO FINAL")
        self.logger.info("-" * 60)
        for r in resultados:
            status = "SUCESSO" if r.sucesso else f"FALHA ({r.erro})"
            self.logger.info(f"  {r.empresa} → {status}")
        self.logger.info("=" * 60)
