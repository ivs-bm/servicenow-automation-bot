# ServiceNow Automation Bot 🤖

Scripts em Python para automatizar a abertura e fechamento de chamados em massa no ServiceNow, utilizando Selenium WebDriver e integração com Excel.

## 🎯 Objetivo
Automatizar tarefas repetitivas de Service Desk, permitindo que o analista processe centenas de chamados a partir de uma planilha Excel, reduzindo o tempo operacional e erros humanos.

## ✨ Preparação

* **Abertura em Massa:** Lê uma planilha Excel e preenche formulários no Portal de Serviços.
* **Fechamento Inteligente:** Localiza incidentes existentes, aplica templates de encerramento baseados no nome do analista e valida o status.
* **Bypass de Autenticação:** Utiliza o modo de depuração do Edge (`--remote-debugging-port`) para se conectar a uma sessão de navegador já autenticada, contornando a necessidade de lidar com MFA/SSO via código.
* **Shadow DOM Handling:** Algoritmo recursivo capaz de interagir com elementos dentro de iFrames e Shadow DOMs complexos do ServiceNow.
* **Resiliência:** Sistema de verificação de URL e retentativas automáticas (Retry Logic) para lidar com lentidão ou falhas de carregamento da plataforma.

## 🛠️ Tecnologias Utilizadas

* Python 3.12+
* Selenium WebDriver
* Pandas (Manipulação de dados)
* Microsoft Edge (Modo Debug)

## 🚀 Como Usar

### 1. Preparação
Crie um atalho para o Edge na sua Área de Trabalho. 
Clique com botão direito > Propriedades e, no campo "Destino", adicione os parâmetros ao final para habilitar a porta de depuração:

"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --remote-debugging-port=9222 --user-data-dir="C:\EdgeDebugData"

### 2. Instalação das Dependências
​Abra o terminal na pasta do projeto e instale as bibliotecas necessárias:

pip install pandas selenium openpyxl xlsxwriter requests

### 3. Configuração
Edite as variáveis globais no início dos scripts main_open.py e main_close.py com a URL da sua instância ServiceNow e o ID do item de catálogo.

### 4. Execução
1. Feche todas as janelas do Edge.
2. Abra o Edge pelo atalho especial que você criou (passo 1).
3. Faça login no ServiceNow manualmente.
4. Execute o script desejado via terminal:
 
   ### Para abrir chamados:   
   python main_open.py

   ### Para fechar chamados:
   python main_close.py
 
 
 ## ⚠️ Nota

Este projeto foi desenvolvido para fins de produtividade pessoal e educacional. Certifique-se de estar em conformidade com as políticas de segurança da informação da sua empresa antes de utilizar automações. As URLs e usuários neste repositório foram anonimizados.

Desenvolvido por Ivson Buratto  


   
   

