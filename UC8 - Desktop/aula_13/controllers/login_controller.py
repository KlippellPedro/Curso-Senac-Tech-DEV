"""Importa o módulo uuid para geração de IDs únicos e universais para novos usuarios"""
import uuid
"""Importa o caminho do arquivo JSON de usuários definido na configuração global"""
from config import FILE_USUARIOS
from utils.persistencia import Persistencia
from models.usuario import Usuario

class LoginController:
    def __init__(self):
        self.usuario_atual=None
        self.usuarios={}
        self._carregar_usuarios()
    
    def _carregar_usuarios(self):
        dados_json=Persistencia.carregar(FILE_USUARIOS, [])
        """Se a base de dados estiver completamente vazia, cria automaticamente um administrador padrão de fabrica"""
        if not dados_json:
            admin_padrao=Usuario(id_usuario=str(uuid.uuid4()), nome="Administrador padrão", login="admin", senha_plana="admin123", papel="Administrador")
            self.usuarios[admin_padrao.login]= admin_padrao
            self._salvar_usuarios()
        else:
            for dados in dados_json:
                usuario=Usuario.from_dict(dados)
                self.usuarios[usuario.login]=usuario

    def _salvar_usuarios(self):
        """Método que grava o dicionário atual no arquivo JSON"""
        lista_usuarios_dict=[user.to_dict() for user in self.usuarios.values()]
        Persistencia.salvar(FILE_USUARIOS, lista_usuarios_dict)
    
    def autenticar(self,login_digitado:str, senha_digitada:str) ->bool:
        """Valida as credenciais fornecidas contra a base de usuarios ativa na memoria do sistema. 
        Retorna True se as credenciais estiverem corretas e define o usuário logado, ou False caso contrário"""
        if login_digitado not in self.usuarios:
            return False
        usuario=self.usuarios[login_digitado]
        if usuario.verificar_senha(senha_digitada):
            self.usuario_atual=usuario
            return True
        return False
    
    def deslogar(self):
        self.usuario_atual=None
    
    def cadastrar_novo_usuario(self,nome:str,login:str,senha_plana:str,papel:str)->tuple:
        """Cria um novo usuario no sistema se o login escolhido ainda estiver disponivel, Retorna uma tupla (bool, str) com o status do suceso e a mensagem descritiva da operação"""
        if login in self.usuarios:
            return False, "Este login de usuario já está em uso por outro colaborador."
        
        if papel not in["Administrador", "Caixa"]:
            return False, "Papel de acesso inválido, Selecione entre administrador ou caixa"
        
        novo_usuario=Usuario(
            id_usuario=str(uuid.uuid4()),
            nome=nome,
            login=login,
            senha_plana=senha_plana,
            papel=papel
        )
        self.usuarios[login]= novo_usuario
        self._salvar_usuarios()
        return True, "Usuario cadastrado com sucesso no sistema!"