# Sistema Escolar Pro

Aplicação de gerenciamento de alunos em Python, com interface web responsiva em tema escuro, banco SQLite e modo desktop.

## Recursos
- Dashboard com total de alunos, média geral e aprovados (nota >= 6).
- Cadastro, edição e exclusão com confirmação.
- Pesquisa por ID ou nome e filtro por turma.
- Validação de dados no servidor.
- Persistência em SQLite.
- Exportação CSV compatível com planilhas.
- Interface responsiva em tema escuro.
- Execução pelo navegador ou em janela desktop.

## Requisitos
- Python 3.10 ou superior.

## Instalação
Abra o terminal na pasta do projeto e execute:

```bash
python -m venv .venv
```

Ative o ambiente virtual:

Windows:
```powershell
.venv\Scripts\activate
```

Linux/macOS:
```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Modo navegador
```bash
python app.py
```
Acesse http://127.0.0.1:5000

## Modo desktop
```bash
python desktop.py
```
Com `pywebview` instalado, o sistema abre em uma janela própria. Sem ele, abre no navegador padrão.

## Banco de dados e backup
O arquivo `sistema_escolar.db` é criado automaticamente na pasta do projeto. Para fazer backup, feche o sistema e copie esse arquivo para outro local.

## Observações de segurança
Esta versão foi projetada para uso local em um computador. Não exponha o servidor à internet sem implementar autenticação, proteção CSRF, HTTPS, gestão de usuários, política de backup e configuração segura da chave secreta. Antes de publicar, altere `app.secret_key` em `app.py`.

## Gerar executável (opcional)
Depois de instalar as dependências:
```bash
pip install pyinstaller
pyinstaller --onefile --noconsole desktop.py
```
A configuração de empacotamento pode exigir ajustes específicos do sistema operacional e do pywebview.
