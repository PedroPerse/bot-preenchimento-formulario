# Bot Preenchimento de Formulário

Automação RPA em Python com Playwright para preencher formulários web automaticamente, lendo os dados de uma planilha Excel e tirando screenshots como comprovante de cada envio.

---

## Objetivo

Demonstrar e aplicar a técnica de **form-filling com RPA**: o bot abre um formulário no navegador, preenche todos os campos com dados vindos de uma planilha, clica em enviar e registra o resultado com screenshot — repetindo o processo para cada linha da planilha.

O formulário incluído no projeto (`formulario/index.html`) é um **Cadastro de Contribuinte** estilo SEFAZ/gov.br, criado localmente apenas para fins de demonstração. Nenhum dado é enviado a qualquer servidor ou órgão público.

---

## O Que a Automação Faz

1. Lê os dados das empresas na planilha `dados/empresas.xlsx`
2. Abre o formulário HTML no navegador Chromium
3. Para cada linha da planilha:
   - Preenche os campos de Identificação, Endereço, Contato e Dados Fiscais
   - Clica em **Enviar Cadastro**
   - Aguarda a confirmação na página
   - Tira um screenshot completo como comprovante
   - Limpa o formulário e passa para o próximo
4. Exibe o resumo no terminal e salva o log

---

## Pré-requisitos

- Python 3.10+
- pip

---

## Instalação

```bash
# 1. Clone o repositório
git clone https://github.com/PedroPerse/bot-preenchimento-formulario.git
cd bot-preenchimento-formulario

# 2. Instale as dependências
python -m pip install -r requirements.txt
python -m playwright install chromium
```

---

## Como Executar

```bash
python main.py
```

Ou pelo **VS Code**: selecione **"Bot Preenchimento Formulário"** no dropdown de debug e pressione `F5`.

---

## Estrutura da Planilha (`dados/empresas.xlsx`)

A planilha deve ter as seguintes colunas na primeira linha (cabeçalho):

| Coluna | Obrigatório | Descrição |
|---|---|---|
| `cnpj` | ✅ | CNPJ da empresa |
| `razao_social` | ✅ | Razão social |
| `nome_fantasia` | | Nome fantasia |
| `ie` | | Inscrição estadual |
| `cep` | | CEP |
| `logradouro` | ✅ | Rua/Avenida |
| `numero` | ✅ | Número |
| `complemento` | | Complemento |
| `bairro` | | Bairro |
| `municipio` | ✅ | Cidade |
| `uf` | ✅ | Estado (sigla: SP, RJ...) |
| `telefone` | | Telefone |
| `email` | ✅ | E-mail |
| `responsavel` | | Nome do responsável |
| `regime` | | `Simples Nacional`, `Lucro Presumido` ou `Lucro Real` |
| `cnae` | | Código CNAE principal |

A planilha de exemplo com 3 empresas já está em `dados/empresas.xlsx`.

---

## Resultados

- **Screenshots** salvas em `screenshots/` com nome: `{RAZAO_SOCIAL}_{TIMESTAMP}.png`
- **Log** em `logs/log_formulario.txt`

---

## Estrutura do Projeto

```
bot_preenchimento_formulario/
├── formulario/
│   └── index.html           # Formulário HTML local (estilo SEFAZ/gov.br)
├── dados/
│   └── empresas.xlsx        # Planilha com os dados a preencher
├── main.py                  # Ponto de entrada
├── requirements.txt
├── bot/
│   ├── config.py            # Configurações (browser, caminhos, timeout)
│   ├── logger.py            # Logger centralizado
│   ├── browser.py           # Gerenciador do Playwright
│   ├── leitor_dados.py      # Leitura e validação da planilha Excel
│   ├── form_bot.py          # Orquestrador principal
│   └── pages/
│       └── form_page.py     # Page Object com os métodos de preenchimento
├── screenshots/             # Comprovantes gerados (ignorado pelo git)
└── logs/                    # Logs de execução (ignorado pelo git)
```

---

## Como Adaptar para um Formulário Real

Este bot foi construído com uma arquitetura extensível. Para usá-lo em qualquer outro formulário (site real, sistema interno, portal gov.br, etc.), siga os passos:

### 1. Atualize o `form_path` em `bot/config.py`

Troque o caminho do HTML local pela URL do formulário real:

```python
form_path: str = "https://meu-sistema.com/cadastro"
```

### 2. Atualize os seletores em `bot/pages/form_page.py`

Inspecione o formulário real no navegador (`F12` → selecione o campo) e substitua os seletores `input#cnpj`, `input#razao_social`, etc. pelos seletores corretos do formulário que você quer preencher.

**Exemplo:**
```python
def preencher_identificacao(self, dados: dict):
    self._fill("input[name='company_name']", dados.get("razao_social", ""))
    self._fill("#tax_id", dados.get("cnpj", ""))
```

### 3. Adapte a planilha

Mude as colunas de `dados/empresas.xlsx` para refletir os campos do novo formulário e atualize `COLUNAS_OBRIGATORIAS` em `bot/leitor_dados.py`.

### 4. Ajuste o método `aguardar_confirmacao()` se necessário

Se o formulário real redireciona para outra página após o envio, substitua a verificação do elemento de confirmação por uma verificação de URL:

```python
def aguardar_confirmacao(self) -> bool:
    try:
        self.page.wait_for_url("**/sucesso**", timeout=10000)
        return True
    except Exception:
        return False
```

---

## Configurações (`bot/config.py`)

| Parâmetro | Padrão | Descrição |
|---|---|---|
| `browser_type` | `chromium` | Navegador (`chromium`, `firefox`, `webkit`) |
| `headless` | `False` | `True` roda sem abrir janela |
| `dados_path` | `dados/empresas.xlsx` | Caminho da planilha de dados |
| `screenshots_dir` | `screenshots` | Pasta para salvar os comprovantes |
| `log_dir` | `logs` | Pasta do arquivo de log |
| `timeout` | `30000` | Timeout em ms para elementos da página |
