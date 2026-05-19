import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Config:
    browser_type: str = "chromium"
    headless: bool = field(default_factory=lambda: os.getenv("HEADLESS", "false").lower() == "true")
    form_path: str = field(default_factory=lambda: str(Path(__file__).parent.parent / "formulario" / "index.html"))
    dados_path: str = "dados/empresas.xlsx"
    screenshots_dir: str = "screenshots"
    log_dir: str = "logs"
    timeout: int = 30000

    def browser_display_name(self) -> str:
        names = {"chromium": "Chromium (Chrome)", "firefox": "Firefox", "webkit": "Safari (WebKit)"}
        return names.get(self.browser_type, self.browser_type.capitalize())
