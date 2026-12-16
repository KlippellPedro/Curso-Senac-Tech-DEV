# CT Fight Pro — melhorias relacionais

## O que mudou nesta versão

- **Matrículas:** o formulário de cadastro utiliza listas suspensas para selecionar aluno e plano. O sistema guarda os IDs e gera os campos derivados (nome do aluno, nome do plano, modalidade, valor e datas) a partir dos cadastros existentes.
- **Cobrança automática:** a matrícula criada pelo formulário gera a primeira cobrança por meio do `MatriculaController`.
- **Pagamentos:** o formulário permite selecionar a matrícula; o aluno e o nome do aluno são recuperados dessa matrícula, evitando digitação inconsistente.
- **Frequência:** o aluno é selecionado do cadastro e o nome é preenchido automaticamente. A data é normalizada antes da procura por registro existente, e a turma passa a fazer parte da identificação da frequência.
- **Planos:** a modalidade é escolhida a partir das modalidades cadastradas, mantendo também o valor existente quando se edita um plano antigo.
- **Modalidades:** o professor é selecionado a partir dos professores cadastrados.
- **Vendas:** o produto é selecionado a partir dos produtos existentes.
- **Listas padronizadas:** presença/falta, formas de pagamento e status comuns passaram a usar listas suspensas.
- **Proteção contra exclusões:** a interface impede excluir cadastros que ainda tenham referências em matrículas, pagamentos, frequências, planos, modalidades, professores ou vendas.
- **Edição de matrícula:** aluno, plano e data inicial ficam bloqueados na edição para não alterar inadvertidamente o histórico de cobranças. A edição permite alterar o status.

## Como testar manualmente

1. Abra o sistema e cadastre um aluno.
2. Cadastre uma modalidade e um plano que utilize essa modalidade.
3. Entre em **Matrículas > Novo cadastro** e escolha aluno e plano nas listas suspensas.
4. Salve e confira se a matrícula aparece com os nomes corretos e se foi criada uma cobrança pendente em **Pagamentos**.
5. Crie uma frequência e confirme que o aluno é escolhido por lista, sem digitar seu ID.
6. Tente excluir o aluno ou a matrícula vinculada; o sistema deverá impedir a exclusão e explicar que há registros dependentes.
7. Faça backup antes de testar com dados reais.

## Próximas melhorias recomendadas

1. **Banco de dados relacional:** migrar os JSON para SQLite com chaves estrangeiras e transações. Se houver uso simultâneo em várias máquinas, avaliar PostgreSQL.
2. **Integridade nos controladores:** aplicar as mesmas regras de vínculo dentro dos controladores, não apenas na interface.
3. **IDs para todos os relacionamentos:** adicionar `modalidade_id`, `professor_id` e `produto_id` onde hoje ainda são armazenados nomes como texto; manter nomes apenas como snapshots de exibição quando necessário.
4. **Ficha completa do aluno:** mostrar dados pessoais, matrícula vigente, histórico de planos, pagamentos, frequência e observações.
5. **Financeiro auditável:** separar cobranças de recebimentos, registrar cada parcela/recebimento, permitir estorno com justificativa e emitir recibos.
6. **Estoque consistente:** ao registrar uma venda, validar quantidade disponível e baixar o estoque em uma operação controlada.
7. **Busca e filtros:** pesquisar alunos por nome, CPF ou telefone e filtrar por situação, modalidade e vencimento.
8. **Segurança e implantação:** mover os dados para uma pasta persistente fora da pasta de instalação, criar restauração de backup testada e reforçar permissões também no nível dos controladores.

## Observação

O sistema ainda usa arquivos JSON. As verificações de relacionamento implementadas nesta versão ajudam no uso pela interface, mas não substituem a integridade referencial de um banco de dados relacional. Faça testes com uma cópia dos dados antes de usar a versão atualizada em produção.


## Versão seguinte: SQLite e operações relacionais

- Migração automática de JSON para SQLite em `database/ct_fight_pro.db`.
- Chaves estrangeiras para matrícula-aluno/plano, pagamento-aluno/matrícula, frequência-aluno, venda-produto e movimentação de estoque-produto/venda.
- Transação para matrícula e primeira cobrança, e para venda, baixa de estoque e movimentação.
- Ficha do aluno consolidando cadastro, matrícula ativa, histórico de matrículas, pagamentos e frequência.
- Relatórios de inadimplência, vencimentos em sete dias e frequência por modalidade.
- Autorização centralizada aplicada nos controladores, não somente na exibição dos menus.

### Validações manuais recomendadas
1. Iniciar o sistema e confirmar que `database/ct_fight_pro.db` é criado e que os registros JSON são importados uma única vez.
2. Criar uma matrícula e confirmar que matrícula e cobrança aparecem juntas.
3. Registrar venda de produto com estoque disponível e confirmar redução do estoque e movimentação; tentar vender mais que o disponível e confirmar bloqueio.
4. Excluir uma venda e confirmar que o estoque é estornado.
5. Exportar os três novos relatórios em PDF e Excel.
6. Entrar como recepção/professor e tentar executar operações administrativas diretamente; os controladores devem negar acesso.
