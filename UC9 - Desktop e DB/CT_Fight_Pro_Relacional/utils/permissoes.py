"""Autorização centralizada para impedir acesso indevido também pela camada de negócio."""
USUARIO_ATUAL = None

PERMISSOES = {
    "Administrador": {"*": {"listar", "criar", "editar", "excluir", "relatorios", "usuarios", "financeiro", "estoque", "backup", "ficha_completa"}},
    "Recepção": {
        "alunos": {"listar", "criar", "editar"},
        "matriculas": {"listar", "criar", "editar"},
        "pagamentos": {"listar", "criar", "editar"},
        "frequencias": {"listar", "criar", "editar"},
        "dashboard": {"listar"},
        "ficha_completa": {"listar"},
    },
    "Professor": {
        "alunos": {"listar"},
        "frequencias": {"listar", "criar"},
        "dashboard": {"listar"},
    },
}


def definir_usuario(usuario):
    global USUARIO_ATUAL
    USUARIO_ATUAL = dict(usuario) if usuario else None


def exigir_permissao(recurso, acao="listar"):
    """Lança PermissionError se o usuário atual não puder executar a operação."""
    if not USUARIO_ATUAL:
        raise PermissionError("Acesso negado: faça login antes de executar esta operação.")
    perfil = USUARIO_ATUAL.get("perfil", "")
    regras = PERMISSOES.get(perfil, {})
    if acao in regras.get("*", set()) or acao in regras.get(recurso, set()):
        return True
    raise PermissionError(f"O perfil '{perfil}' não tem permissão para {acao} em '{recurso}'.")


def usuario_atual():
    return dict(USUARIO_ATUAL) if USUARIO_ATUAL else None


def pode_executar(recurso, acao="listar"):
    """Retorna se a sessão atual possui uma permissão sem lançar exceção."""
    if not USUARIO_ATUAL:
        return False
    regras = PERMISSOES.get(USUARIO_ATUAL.get("perfil", ""), {})
    return acao in regras.get("*", set()) or acao in regras.get(recurso, set())
