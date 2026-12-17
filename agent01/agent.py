import os

from azure.identity import AzureCliCredential
from azure.keyvault.secrets import SecretClient
from google.adk.agents.llm_agent import Agent
from google.adk.tools.toolbox_toolset import ToolboxToolset

url_do_cofre = os.getenv("AZURE_KEY_VAULT_URL")
if not url_do_cofre:
    raise RuntimeError("Defina AZURE_KEY_VAULT_URL antes de iniciar o agente.")

cliente_do_cofre = SecretClient(
    vault_url=url_do_cofre,
    credential=AzureCliCredential(),
)

chave_google = cliente_do_cofre.get_secret("google-api-key").value
if not chave_google:
    raise RuntimeError("O segredo google-api-key está vazio.")

os.environ["GOOGLE_API_KEY"] = chave_google

produtos = ToolboxToolset(
    server_url=os.getenv("TOOLBOX_URL", "http://127.0.0.1:5000"),
    toolset_name="produtos",
)

root_agent = Agent(
    model="gemini-3.1-flash-lite",
    name="root_agent",
    description="Assistente de consulta ao estoque de produtos.",
    instruction=(
        "Responda em português brasileiro. Quando o usuário perguntar sobre "
        "um produto, use a ferramenta de estoque para pesquisar pelo nome. "
        "Informe preço, categoria, status e quantidade conforme o resultado. "
        "Se a consulta não encontrar o produto ou falhar, explique o ocorrido "
        "sem inventar dados."
    ),
    tools=[produtos],
)
