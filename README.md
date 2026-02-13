# ServiceNow Automation Bot 🤖

Scripts em Python para automatizar a abertura e fechamento de chamados em massa no ServiceNow, utilizando Selenium WebDriver e integração com Excel.

## 🎯 Objetivo
Automatizar tarefas repetitivas de Service Desk, permitindo que o analista processe centenas de chamados a partir de uma planilha Excel, reduzindo o tempo operacional e erros humanos.

## ✨ Funcionalidades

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
Crie um atalho para o Edge com os seguintes parâmetros para habilitar a porta de depuração:
```bash
"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --remote-debugging-port=9222 --user-data-dir="C:\EdgeDebugData"