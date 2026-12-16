# CT Fight Pro — Sistema Desktop para Academia de Artes Marciais

## Requisitos
- Python 3.10 ou superior
- Windows, Linux ou macOS

## Instalação no Windows
1. Extraia a pasta do projeto.
2. Abra o terminal na pasta que contém `main.py` e `requirements.txt`.
3. Crie o ambiente virtual: `python -m venv .venv`
4. Ative-o no PowerShell: `.\.venv\Scripts\Activate.ps1` (ou, no CMD, `.venv\Scripts\activate.bat`).
5. Instale as dependências: `python -m pip install -r requirements.txt`
6. Execute: `python main.py`

## Primeiro acesso
- Usuário: `admin`
- Senha inicial: `admin123` (se o arquivo de usuários não tiver sido personalizado).

Troque a senha padrão assim que possível. As senhas são armazenadas com hash PBKDF2.

## Banco de dados e migração
- O banco principal é `database/ct_fight_pro.db`, criado automaticamente na primeira inicialização.
- Na primeira execução, os registros dos JSON antigos em `database/` são importados para SQLite, mantendo os IDs quando possível.
- A migração é registrada para não importar os JSON novamente a cada execução.
- O banco usa chaves estrangeiras para matrículas, pagamentos, frequência, vendas e movimentações de estoque.
- Matrícula + primeira cobrança e venda + baixa de estoque + movimentação são transações atômicas.
- Os JSON são mantidos como legado; faça backups antes de removê-los ou arquivá-los.

## Funcionalidades atualizadas
- Cadastros relacionais com seleção de aluno, plano, matrícula, modalidade, professor e produto por listas suspensas.
- Ficha completa do aluno com dados cadastrais, matrícula atual, histórico de matrículas/planos, pagamentos e frequência.
- Vendas calculadas pelo preço do cadastro, com validação de estoque, baixa automática e registro de movimentação.
- Exclusão de venda com estorno da quantidade no estoque. Vendas existentes não podem ser editadas diretamente; exclua e registre novamente para manter o histórico coerente.
- Relatórios exportáveis em PDF e Excel: inadimplência, vencimentos dos próximos sete dias e frequência por modalidade, além dos relatórios gerais existentes.
- Perfis Administrador, Recepção e Professor, com autorização centralizada aplicada nos controladores e restrição dos menus.
- Backup consistente do SQLite usando a API de backup do próprio banco.
- Pagamentos parciais, fluxo de caixa, fechamento de caixa, matrícula rápida e registro de frequência.

## Permissões
- **Administrador:** acesso completo, relatórios, financeiro, estoque, usuários e backups.
- **Recepção:** alunos, matrículas, pagamentos, frequência e ficha do aluno.
- **Professor:** consulta de alunos e registro/consulta de frequência.

As permissões são verificadas nos controladores, além da interface. O acesso direto sem sessão autenticada é bloqueado.

## Testes antes de uso real
Esta é uma aplicação desktop local, não um sistema contábil certificado. Teste em Windows todas as telas, os fluxos financeiros, as impressões e os backups. Valide os procedimentos internos de caixa e estoque. Para operação concorrente em várias máquinas, avalie um banco servidor como PostgreSQL e implemente autenticação, auditoria, restauração de backup e políticas LGPD adequadas ao contexto da academia.
