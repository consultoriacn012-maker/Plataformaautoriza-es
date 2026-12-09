# Central de Autorizações Lagoa

Aplicação interna multiusuário. O servidor inicia com um único gestor, sem contas de demonstração ou tickets reais. Permissões, justificativas, prazos e validação de categoria Outro são aplicados no servidor.

## Homologação no Render

O Blueprint aponta para o banco exclusivo `central-autorizacoes-lagoa-db`, já criado no workspace. O serviço web usa plano Free e gera a senha inicial em `LAGOA_MANAGER_PASSWORD`; consulte essa variável no painel Environment do serviço, faça login como `gestor` e troque a senha. Não publique o valor no GitHub.

**Atenção:** o PostgreSQL gratuito criado em 09/12/2026 expira em 08/01/2027. Use somente dados fictícios na homologação. Antes de utilizar dados reais, migre para armazenamento durável, configure backups, revise segurança e privacidade, e torne o repositório privado. Nenhum plano pago está previsto neste Blueprint.

## Local

Python 3.10+ com SQLite 3.35+. Execute `python server.py --init-manager`, defina as credenciais e inicie `python server.py`. Rode `python test_fluxo.py` para testar o fluxo isoladamente. O frontend aberto diretamente como arquivo é apenas demonstração.
