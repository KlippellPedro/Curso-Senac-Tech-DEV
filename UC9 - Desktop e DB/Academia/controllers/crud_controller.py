from utils.persistencia import Persistencia
from utils.validacoes import campo_obrigatorio
from Academia.utils.permissoes import exigir_permissao

class CrudController:
    def __init__(self, arquivo, campos, obrigatorios=None):
        self.arquivo=arquivo
        self.campos=campos
        self.obrigatorios=obrigatorios or []
    
    def listar(self):
        """Lista todos os registros do arquivo."""
        exigir_permissao(self.arquivo, "listar")
        return Persistencia.listar(self.arquivo)
    
    def salvar(self, registro_id,dados):
        acao="editar" if registro_id else "criar"
        exigir_permissao(self.arquivo, acao)

        if self.arquivo=="vendas":
            from controllers.venda_controller import VendaController
            if registro_id:
                raise ValueError("Venda já registradas não podem ser editadas. Exclua a venda para estornar o estoque e registrar novamenete.")
            return VendaController().registrar(dados)["id"]
        for campo in self.obrigatorios:
            campo_obrigatorio(dados.get(campo),campo)

        if registro_id:
            Persistencia.atualizar(self.arquivo, registro_id, dados)
            return int(registro_id)
        
        return Persistencia.inserir(self.arquivo, dados)["id"]

    def excluir(self, registro_id):
        exigir_permissao(self.arquivo, "excluir")
        if self.arquivo=="vendas":
            from controllers.venda_controller import VendaController
            return VendaController().excluir(registro_id)
        return Persistencia.excluir(self.arquivo, registro_id)