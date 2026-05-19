import sys

from bot.browser import BrowserManager
from bot.config import Config
from bot.form_bot import FormBot
from bot.leitor_dados import ler_empresas
from bot.logger import get_logger


def main():
    config = Config()
    logger = get_logger(config.log_dir)

    logger.info("Carregando dados da planilha")
    try:
        empresas = ler_empresas(config.dados_path)
    except FileNotFoundError as e:
        logger.error(str(e))
        logger.error("Crie a planilha em 'dados/empresas.xlsx' antes de executar.")
        sys.exit(1)
    except ValueError as e:
        logger.error(str(e))
        sys.exit(1)

    if not empresas:
        logger.warning("Nenhuma empresa encontrada na planilha. Encerrando.")
        sys.exit(0)

    logger.info("Carregando configurações da automação")
    logger.info(f"  Navegador  : {config.browser_display_name()}")
    logger.info(f"  Modo       : {'Silencioso (headless)' if config.headless else 'Visível'}")
    logger.info(f"  Empresas   : {len(empresas)} para preencher")
    logger.info(f"  Formulário : {config.form_path}")
    logger.info(f"  Screenshots: ./{config.screenshots_dir}/")
    logger.info(f"  Logs       : ./{config.log_dir}/")

    try:
        with BrowserManager(config) as page:
            bot = FormBot(config, page)
            resultados = bot.executar(empresas)

        sucessos = sum(1 for r in resultados if r.sucesso)
        logger.info(f"Automação finalizada — {sucessos}/{len(resultados)} formulário(s) preenchido(s) com SUCESSO")
        sys.exit(0 if sucessos > 0 else 1)

    except KeyboardInterrupt:
        logger.warning("Automação interrompida pelo usuário")
        sys.exit(130)
    except Exception as erro:
        logger.error(f"Erro fatal: {erro}")
        sys.exit(1)


if __name__ == "__main__":
    main()
