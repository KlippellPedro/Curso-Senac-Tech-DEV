"""Operações de usuários protegidas pela camada de negócio."""
from utils.persistencia import Persistencia
from utils.permissoes import exigir_permissao
from utils.seguranca import gerar_hash


class UsuarioController:
    def listar(self):
        exigir_permissao("usuarios", "usuarios")
        # Nunca devolve hashes de senha para a interface.
        return [{k: v for k, v in u.items() if k not in ("senha", "senha_hash")} for u in Persistencia.listar("usuarios")]

    def criar(self, nome, usuario, senha, perfil):
        exigir_permissao("usuarios", "usuarios")
        nome = str(nome or "").strip()
        usuario = str(usuario or "").strip()
        senha = str(senha or "")
        perfil = str(perfil or "").strip()
        if not nome or not usuario:
            raise ValueError("Informe nome e nome de usuário.")
        if len(senha) < 8:
            raise ValueError("A senha deve ter pelo menos 8 caracteres.")
        if perfil not in ("Administrador", "Recepção", "Professor"):
            raise ValueError("Selecione um perfil válido.")
        if any(u.get("usuario", "").casefold() == usuario.casefold() for u in Persistencia.listar("usuarios")):
            raise ValueError("Esse nome de usuário já existe.")
        return Persistencia.inserir("usuarios", {"nome": nome, "usuario": usuario,
            "senha_hash": gerar_hash(senha), "perfil": perfil, "ativo": True})
