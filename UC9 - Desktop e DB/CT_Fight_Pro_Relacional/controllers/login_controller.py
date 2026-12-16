# Importa a classe responsável por consultar, cadastrar e atualizar dados persistidos.
from utils.persistencia import Persistencia

# Importa as funções responsáveis por gerar e verificar hashes de senhas.
from utils.seguranca import gerar_hash, verificar_senha


# Define a classe responsável pelas operações de autenticação dos usuários.
class LoginController:

    # Define o método que verifica se o usuário e a senha informados são válidos.
    # usuario: nome de usuário digitado na tela de login.
    # senha: senha digitada pelo usuário.
    def autenticar(self, usuario, senha):

        # Busca todos os usuários cadastrados no armazenamento.
        usuarios = Persistencia.listar("usuarios")

        # Verifica se ainda não existe nenhum usuário cadastrado.
        if not usuarios:

            # Cadastra um usuário administrador padrão para permitir o primeiro acesso.
            # O dicionário contém os dados que serão armazenados.
            Persistencia.inserir("usuarios", {

                # Define o nome de exibição do administrador.
                "nome": "Administrador",

                # Define o nome de usuário utilizado para entrar no sistema.
                "usuario": "admin",

                # Gera um hash da senha padrão, em vez de armazenar a senha diretamente.
                "senha_hash": gerar_hash("admin123"),

                # Define o perfil de acesso desse usuário.
                "perfil": "Administrador",

                # Indica que a conta está ativa e pode ser utilizada.
                "ativo": True
            })

            # Atualiza a lista para incluir o administrador recém-cadastrado.
            usuarios = Persistencia.listar("usuarios")

        # Percorre todos os usuários cadastrados para verificar as credenciais.
        for item in usuarios:

            # Obtém o hash da senha armazenada.
            # Se não existir "senha_hash", utiliza o campo "senha" como alternativa
            # para permitir a compatibilidade com cadastros antigos.
            # Se nenhum dos campos existir, utiliza uma string vazia.
            senha_guardada = item.get("senha_hash") or item.get("senha", "")

            # Verifica três condições:
            # 1. O nome de usuário cadastrado corresponde ao informado.
            # 2. A conta está ativa; se "ativo" não existir, considera True.
            # 3. A senha informada corresponde à senha armazenada.
            if (
                item.get("usuario") == usuario
                and item.get("ativo", True)
                and verificar_senha(senha, senha_guardada)
            ):

                # Verifica se o cadastro ainda possui o campo antigo "senha".
                # Isso permite migrar contas antigas para o armazenamento por hash.
                if item.get("senha"):

                    # Remove o campo antigo "senha" e obtém seu valor.
                    # Em seguida, gera um hash desse valor e armazena em "senha_hash".
                    item["senha_hash"] = gerar_hash(item.pop("senha"))

                    # Atualiza o cadastro do usuário com o hash e sem a senha antiga.
                    # O ID identifica qual registro deverá ser atualizado.
                    Persistencia.atualizar("usuarios", item["id"], item)

                # Retorna os dados do usuário autenticado.
                # A tela seguinte poderá utilizar essas informações, por exemplo,
                # para identificar o nome e o perfil de acesso.
                return item

        # Se nenhum usuário corresponder às credenciais, retorna None.
        # Isso indica que a autenticação não foi realizada.
        return None