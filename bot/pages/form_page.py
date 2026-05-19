from pathlib import Path
from typing import Optional

from playwright.sync_api import Page

from ..logger import get_logger


class FormPage:
    def __init__(self, page: Page, form_path: str, log_dir: str = "logs"):
        self.page = page
        self.form_path = form_path
        self.logger = get_logger(log_dir)

    def navegar(self):
        url = Path(self.form_path).as_uri()
        self.logger.info(f"Abrindo formulário: {url}")
        self.page.goto(url, wait_until="domcontentloaded")

    def preencher_identificacao(self, dados: dict):
        self.logger.info("Preenchendo identificação")
        self._fill("input#cnpj", dados.get("cnpj", ""))
        self._fill("input#razao_social", dados.get("razao_social", ""))
        self._fill("input#nome_fantasia", dados.get("nome_fantasia", ""))
        self._fill("input#ie", dados.get("ie", ""))

    def preencher_endereco(self, dados: dict):
        self.logger.info("Preenchendo endereço")
        self._fill("input#cep", dados.get("cep", ""))
        self._fill("input#logradouro", dados.get("logradouro", ""))
        self._fill("input#numero", dados.get("numero", ""))
        self._fill("input#complemento", dados.get("complemento", ""))
        self._fill("input#bairro", dados.get("bairro", ""))
        self._fill("input#municipio", dados.get("municipio", ""))
        self._select("select#uf", dados.get("uf", ""))

    def preencher_contato(self, dados: dict):
        self.logger.info("Preenchendo contato")
        self._fill("input#telefone", dados.get("telefone", ""))
        self._fill("input#email", dados.get("email", ""))
        self._fill("input#responsavel", dados.get("responsavel", ""))

    def preencher_fiscal(self, dados: dict):
        self.logger.info("Preenchendo dados fiscais")
        self._select("select#regime", dados.get("regime", ""))
        self._fill("input#cnae", dados.get("cnae", ""))

    def submeter(self):
        self.logger.info("Submetendo formulário")
        self.page.locator("button#btn-enviar").click()

    def aguardar_confirmacao(self) -> bool:
        try:
            confirmacao = self.page.locator("#mensagem-confirmacao")
            confirmacao.wait_for(state="visible", timeout=5000)
            self.logger.info("Confirmação de envio recebida")
            return True
        except Exception:
            self.logger.warning("Confirmação não detectada")
            return False

    def resetar(self):
        self.logger.info("Resetando formulário")
        try:
            self.page.locator("button#btn-novo").click()
            self.page.locator("#mensagem-confirmacao").wait_for(state="hidden", timeout=3000)
        except Exception:
            self.navegar()

    def _fill(self, seletor: str, valor: str):
        try:
            campo = self.page.locator(seletor).first
            campo.click()
            campo.fill(valor)
        except Exception as e:
            self.logger.warning(f"Não foi possível preencher '{seletor}': {e}")

    def _select(self, seletor: str, valor: str):
        try:
            self.page.locator(seletor).select_option(label=valor)
        except Exception:
            try:
                self.page.locator(seletor).select_option(value=valor)
            except Exception as e:
                self.logger.warning(f"Não foi possível selecionar '{seletor}' com '{valor}': {e}")
