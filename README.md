# Agente de estoque com Google ADK e MCP Toolbox

Projeto de estudo da formação **Afya — Agentes de IA para Desenvolvedores**, da DIO. O agente conversa em português e consulta um catálogo fictício para informar **preço, categoria, status do cadastro e quantidade em estoque**.

## 🎬 Demonstração do agente

[![Demonstração em vídeo do agente consultando o estoque](assets/demonstracao-agente.png)](assets/demonstracao-agente.mp4)

[▶ Assistir ou baixar o vídeo (3min11s)](assets/demonstracao-agente.mp4)

A gravação apresenta a execução local com a persona Joãozinho, incluindo uma consulta ao catálogo fictício por meio do MCP Toolbox. A conversa simula uma cotação. A ferramenta executa somente consultas de leitura, sem realizar reservas ou modificar o estoque.

## Como funciona

```mermaid
flowchart LR
    U[Usuário] --> A[Agente ADK]
    A --> G[Gemini 3.1 Flash-Lite]
    A --> T[MCP Toolbox]
    T --> B[SQLite com 18 produtos fictícios]
    K[Azure Key Vault] -->|Chave carregada ao iniciar| A
```

O Gemini interpreta a pergunta e decide quando chamar a ferramenta `search-all-products-inventory`. O Toolbox executa a consulta SQL parametrizada. A fonte da demonstração usa SQLite em memória, com os produtos definidos na consulta do [arquivo de configuração](mcp-database/tools-local.yaml).

## Estrutura

| Caminho | Função |
| --- | --- |
| `agent01/agent.py` | Define o agente, lê a chave no Azure e conecta o grupo `produtos`. |
| `mcp-database/tools-local.yaml` | Define a fonte SQLite, a consulta de estoque e o grupo de ferramentas. |
| `requirements.txt` | Lista as dependências Python usadas no projeto. |

## Como executar no Windows

### 1. Preparar o ambiente

Use Python 3.12, a Azure CLI e um Azure Key Vault com um segredo chamado `google-api-key`. O valor deve ser uma chave válida da API Gemini. Sua conta Azure precisa de permissão para ler o segredo. [Configurar segredos no Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/secrets/quick-create-portal)

No PowerShell, abra a pasta que contém este README e execute:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Iniciar o Toolbox

Coloque o binário oficial do MCP Toolbox **v1.20.0** na pasta `mcp-database`. No Windows x64, salve-o com o nome `toolbox-amd64.exe`. [Release oficial](https://github.com/googleapis/mcp-toolbox/releases/tag/v1.20.0)

Na raiz do projeto, execute e deixe esse PowerShell aberto:

```powershell
.\mcp-database\toolbox-amd64.exe --config ".\mcp-database\tools-local.yaml" --address 127.0.0.1 --port 5000 --allowed-hosts 127.0.0.1 --allowed-origins http://127.0.0.1:8000
```

Confira se o terminal indica uma fonte `estoque-local`, uma ferramenta `search-all-products-inventory` e o grupo `produtos`.

### 3. Iniciar o agente

Em uma segunda janela do PowerShell, na raiz do projeto:

```powershell
az login
$env:AZURE_KEY_VAULT_URL = "https://NOME-DO-SEU-COFRE.vault.azure.net/"
.\.venv\Scripts\adk.exe web --host 127.0.0.1 --port 8000
```

Substitua o endereço de exemplo pela URL do seu cofre. Abra [a interface local](http://127.0.0.1:8000), selecione `agent01` e faça uma pergunta. A URL fica definida na janela atual. Se você abrir outra janela para iniciar o agente, configure a variável nela também.

Para mudar a porta do Toolbox, defina `TOOLBOX_URL` na janela do ADK com o endereço correspondente.

### 4. Testar

| Pergunta | Resultado esperado |
| --- | --- |
| Qual o preço e a quantidade do Painel Solar Demo? | R$ 599,90 e 3 unidades. |
| Qual produto solar está sem estoque? | Controlador de Carga Solar Demo, com 0 unidades. |
| Use a busca com termo vazio e liste todos os produtos. | 18 produtos de demonstração. |

Na interface, a chamada de `search-all-products-inventory` confirma que a resposta veio da ferramenta. Um produto pode estar ativo e ter saldo zero, pois o status do cadastro e a quantidade são campos separados.

## Catálogo de demonstração

Use esta lista para comparar os preços, os saldos e o status que o agente informa. Os dados são fictícios. O status do cadastro e a quantidade em estoque são independentes.

| Produto | Categoria | Preço | Estoque | Status |
| --- | --- | ---: | ---: | --- |
| Argamassa AC-II 20 kg Demo | Construção | R$ 29,90 | 32 | Ativo |
| Cimento 50 kg Demo | Construção | R$ 37,90 | 65 | Ativo |
| Cabo Flexível Demo | Elétrica | R$ 49,90 | 12 | Ativo |
| Caixa de Distribuição Demo | Elétrica | R$ 89,90 | 9 | Ativo |
| Disjuntor Bipolar 32 A Demo | Elétrica | R$ 42,90 | 18 | Ativo |
| Interruptor Simples Demo | Elétrica | R$ 14,90 | 27 | Ativo |
| Tomada 20 A Demo | Elétrica | R$ 16,90 | 42 | Ativo |
| Cabo Solar 6 mm² Demo | Energia solar | R$ 179,90 | 8 | Ativo |
| Conector Solar MC4 Demo | Energia solar | R$ 18,90 | 36 | Ativo |
| Controlador de Carga Solar Demo | Energia solar | R$ 289,90 | 0 | Ativo |
| Inversor Solar 3 kW Demo | Energia solar | R$ 2.499,00 | 4 | Ativo |
| Microinversor Solar Demo | Energia solar | R$ 1.299,00 | 6 | Ativo |
| Painel Solar Demo | Energia solar | R$ 599,90 | 3 | Ativo |
| Registro Esfera 25 mm Demo | Hidráulica | R$ 22,90 | 14 | Ativo |
| Tubo PVC 25 mm Demo | Hidráulica | R$ 24,90 | 21 | Ativo |
| Fita LED 5 m Demo | Iluminação | R$ 34,90 | 2 | Inativo |
| Lâmpada LED 9 W Demo | Iluminação | R$ 9,90 | 50 | Ativo |
| Refletor LED 50 W Demo | Iluminação | R$ 68,90 | 0 | Ativo |

Para verificar situações diferentes, pergunte pelo **Controlador de Carga Solar Demo**, que está ativo e sem estoque, ou pela **Fita LED 5 m Demo**, que está inativa e tem duas unidades registradas.

## Credenciais e dados da demonstração

A chave é lida pelo código com a sessão local do `az login`. O programa mantém a chave no ambiente do processo. O Git ignora arquivos `.env`, bancos locais de sessão, ambientes virtuais e executáveis baixados.

As consultas do catálogo são de leitura e os preços e saldos são fictícios. O catálogo é definido no YAML. Para acrescentar produtos, edite as linhas de `VALUES`, salve e reinicie o Toolbox. A ordem dos campos é nome, categoria, preço, status ativo e quantidade.

