from utils.persistencia import Persistencia
from utils.seguranca import gerar_hash,verificar_senha

class LoginController:
    def autenticar(self,usuario,senha):
        usuarios=Persistencia.listar("usuarios")
        if not usuarios:
            Persistencia.inserir("usuarios",{
                "nome": "Administrador",
                "usuario": "admin",
                "senha_hash": gerar_hash("admin123"),
                "perfil": "Administrador",
                "ativo":True
            })
            usuarios= Persistencia.listar("usuarios")
        for item in usuarios:
            senha_guardada=item.get("senha_hash") or item.get("senha","")
            if(
                item.get("usuario")==usuario
                and item.get("ativo", True)
                and verificar_senha(senha,senha_guardada)
            ):
                if item.get("senha"):
                    item["senha_hash"]== gerar_hash(item.pop("senha"))
                    Persistencia.atualizar("usuarios", item["id"],item)
                return item
        return None