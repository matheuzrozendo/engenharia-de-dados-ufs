import os
import psycopg2
from psycopg2 import errors
from dotenv import load_dotenv

# --- CREDENCIAIS ---
load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASSWORD")
DB_PORT = os.getenv("DB_PORT")

def obter_conexao():
    """Conecta ao banco de dados PostgreSQL na AWS."""
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        port=DB_PORT
    )

# --- FUNÇÕES AUXILIARES DE ENTRADA SEGURA ---
def ler_inteiro(mensagem: str) -> int:
    """Solicita um número inteiro ao usuário até que um valor válido seja inserido."""
    while True:
        entrada = input(mensagem).strip()
        try:
            return int(entrada)
        except ValueError:
            print("❌ Entrada inválida! Por favor, digite um número inteiro.")

def ler_float(mensagem: str) -> float:
    """Solicita um número decimal ao usuário até que um valor válido seja inserido."""
    while True:
        entrada = input(mensagem).strip().replace(",", ".")
        try:
            return float(entrada)
        except ValueError:
            print("❌ Entrada inválida! Por favor, digite um número válido (ex: 2500.50).")

# ==========================================
# 1. CRUD: USUÁRIO
# ==========================================
def criar_usuario():
    print("\n--- [CREATE] Cadastrar Usuário ---")
    cpf = input("CPF (11 dígitos): ")
    nome = input("Nome: ")
    data_nasc = input("Data Nascimento (YYYY-MM-DD): ")
    emails = [e.strip() for e in input("E-mails (separados por vírgula): ").split(",") if e.strip()]
    telefones = [t.strip() for t in input("Telefones (separados por vírgula): ").split(",") if t.strip()]
    login = input("Login: ")
    senha = input("Senha: ")

    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = """
                    INSERT INTO universidade_completa.usuario (cpf, nome, data_nascimento, email, telefone, login, senha)
                    VALUES (%s, %s, %s, %s, %s, %s, %s);
                """
                cursor.execute(sql, (cpf, nome, data_nasc, emails, telefones, login, senha))
                conn.commit()
                print("✅ Usuário cadastrado com sucesso!")
    except errors.UniqueViolation:
        print("❌ Erro: CPF ou Login já existe.")
    except Exception as e:
        print(f"❌ Erro ao cadastrar usuário: {e}")

def listar_usuarios():
    print("\n--- [READ] Listar Usuários ---")
    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT cpf, nome, data_nascimento, email, telefone, login FROM universidade_completa.usuario ORDER BY nome;")
                rows = cursor.fetchall()
                if not rows:
                    print("Nenhum usuário encontrado.")
                for r in rows:
                    print(f"CPF: {r[0]} | Nome: {r[1]} | Nasc: {r[2]} | Emails: {r[3]} | Fones: {r[4]} | Login: {r[5]}")
    except Exception as e:
        print(f"❌ Erro ao listar usuários: {e}")

def atualizar_usuario():
    print("\n--- [UPDATE] Atualizar Usuário ---")
    cpf = input("Digite o CPF do usuário a alterar: ")
    novo_nome = input("Novo Nome: ")
    novo_login = input("Novo Login: ")

    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = "UPDATE universidade_completa.usuario SET nome = %s, login = %s WHERE cpf = %s;"
                cursor.execute(sql, (novo_nome, novo_login, cpf))
                if cursor.rowcount > 0:
                    conn.commit()
                    print("✅ Usuário atualizado com sucesso!")
                else:
                    print("⚠️ Usuário não encontrado.")
    except Exception as e:
        print(f"❌ Erro ao atualizar usuário: {e}")

def deletar_usuario():
    print("\n--- [DELETE] Excluir Usuário ---")
    cpf = input("Digite o CPF do usuário a remover: ")

    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = "DELETE FROM universidade_completa.usuario WHERE cpf = %s;"
                cursor.execute(sql, (cpf,))
                if cursor.rowcount > 0:
                    conn.commit()
                    print("✅ Usuário removido com sucesso!")
                else:
                    print("⚠️ Usuário não encontrado.")
    except Exception as e:
        print(f"❌ Erro ao deletar usuário: {e}")

# ==========================================
# 2. CRUD: PROFESSOR
# ==========================================
def criar_professor():
    print("\n--- [CREATE] Cadastrar Professor ---")
    mat = input("Matrícula: ")
    cpf = input("CPF vinculado: ")
    depto = input("Departamento (Ex: DCOMP): ")
    formacao = input("Formação (Graduacao, Especializacao, Mestrado, Doutorado): ")
    data_adm = input("Data Admissão (YYYY-MM-DD): ")
    jornada = input("Jornada (20h, 40h, DE): ")
    salario = ler_float("Salário: ")

    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = """
                    INSERT INTO universidade_completa.professor (mat_professor, cpf, departamento, formacao, data_admissao, tipo_jornada_trabalho, salario)
                    VALUES (%s, %s, %s, %s, %s, %s, %s);
                """
                cursor.execute(sql, (mat, cpf, depto, formacao, data_adm, jornada, salario))
                conn.commit()
                print("✅ Professor cadastrado com sucesso!")
    except errors.ForeignKeyViolation:
        print("❌ Erro: O CPF informado não existe na tabela de usuários.")
    except Exception as e:
        print(f"❌ Erro ao cadastrar professor: {e}")

def listar_professores():
    print("\n--- [READ] Listar Professores ---")
    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = """
                    SELECT p.mat_professor, u.nome, p.departamento, p.formacao, p.tipo_jornada_trabalho, p.salario
                    FROM universidade_completa.professor p
                    LEFT JOIN universidade_completa.usuario u ON p.cpf = u.cpf;
                """
                cursor.execute(sql)
                for r in cursor.fetchall():
                    print(f"Matrícula: {r[0]} | Nome: {r[1]} | Depto: {r[2]} | Formação: {r[3]} | Jornada: {r[4]} | Salário: R$ {r[5]:.2f}")
    except Exception as e:
        print(f"❌ Erro ao listar professores: {e}")

def atualizar_professor():
    print("\n--- [UPDATE] Atualizar Professor ---")
    mat = input("Matrícula do professor: ")
    novo_salario = ler_float("Novo Salário: ")
    nova_jornada = input("Nova Jornada (20h, 40h, DE): ")

    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = "UPDATE universidade_completa.professor SET salario = %s, tipo_jornada_trabalho = %s WHERE mat_professor = %s;"
                cursor.execute(sql, (novo_salario, nova_jornada, mat))
                if cursor.rowcount > 0:
                    conn.commit()
                    print("✅ Professor atualizado com sucesso!")
                else:
                    print("⚠️ Professor não encontrado.")
    except Exception as e:
        print(f"❌ Erro ao atualizar professor: {e}")

def deletar_professor():
    print("\n--- [DELETE] Excluir Professor ---")
    mat = input("Matrícula do professor a remover: ")

    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = "DELETE FROM universidade_completa.professor WHERE mat_professor = %s;"
                cursor.execute(sql, (mat,))
                if cursor.rowcount > 0:
                    conn.commit()
                    print("✅ Professor removido com sucesso!")
                else:
                    print("⚠️ Professor não encontrado.")
    except Exception as e:
        print(f"❌ Erro ao deletar professor: {e}")

# ==========================================
# 3. CRUD: TURMA
# ==========================================
def criar_turma():
    print("\n--- [CREATE] Cadastrar Turma ---")
    cod_disc = input("Código da Disciplina (Ex: COMP001): ")
    numero = ler_inteiro("Número da Turma: ")
    ano = ler_inteiro("Ano: ")
    semestre = ler_inteiro("Semestre (1 ou 2): ")

    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = """
                    INSERT INTO universidade_completa.turma (cod_disc, numero, ano, semestre)
                    VALUES (%s, %s, %s, %s) RETURNING id_turma;
                """
                cursor.execute(sql, (cod_disc, numero, ano, semestre))
                id_gerado = cursor.fetchone()[0]
                conn.commit()
                print(f"✅ Turma cadastrada com sucesso! ID Gerado: {id_gerado}")
    except errors.ForeignKeyViolation:
        print("❌ Erro: Disciplina ou Semestre não cadastrados.")
    except Exception as e:
        print(f"❌ Erro ao cadastrar turma: {e}")

def listar_turmas():
    print("\n--- [READ] Listar Turmas ---")
    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT id_turma, cod_disc, numero, ano, semestre FROM universidade_completa.turma ORDER BY ano DESC, semestre;")
                for r in cursor.fetchall():
                    print(f"ID: {r[0]} | Disciplina: {r[1]} | Turma N°: {r[2]} | Período: {r[3]}/{r[4]}")
    except Exception as e:
        print(f"❌ Erro ao listar turmas: {e}")

def atualizar_turma():
    print("\n--- [UPDATE] Atualizar Turma ---")
    id_turma = ler_inteiro("ID da Turma a alterar: ")
    novo_numero = ler_inteiro("Novo Número da Turma: ")

    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = "UPDATE universidade_completa.turma SET numero = %s WHERE id_turma = %s;"
                cursor.execute(sql, (novo_numero, id_turma))
                if cursor.rowcount > 0:
                    conn.commit()
                    print("✅ Turma atualizada com sucesso!")
                else:
                    print("⚠️ Turma não encontrada.")
    except Exception as e:
        print(f"❌ Erro ao atualizar turma: {e}")

def deletar_turma():
    print("\n--- [DELETE] Excluir Turma ---")
    id_turma = ler_inteiro("ID da Turma a remover: ")

    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = "DELETE FROM universidade_completa.turma WHERE id_turma = %s;"
                cursor.execute(sql, (id_turma,))
                if cursor.rowcount > 0:
                    conn.commit()
                    print("✅ Turma removida com sucesso!")
                else:
                    print("⚠️ Turma não encontrada.")
    except Exception as e:
        print(f"❌ Erro ao deletar turma: {e}")

# ==========================================
# 4. CRUD: LECIONA
# ==========================================
def criar_leciona():
    print("\n--- [CREATE] Associar Professor à Turma ---")
    id_turma = ler_inteiro("ID da Turma: ")
    mat_professor = input("Matrícula do Professor: ")

    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = "INSERT INTO universidade_completa.leciona (id_turma, mat_professor) VALUES (%s, %s);"
                cursor.execute(sql, (id_turma, mat_professor))
                conn.commit()
                print("✅ Associação cadastrada com sucesso!")
    except errors.ForeignKeyViolation:
        print("❌ Erro: Turma ou Professor não encontrados.")
    except Exception as e:
        print(f"❌ Erro ao vincular: {e}")

def listar_leciona():
    print("\n--- [READ] Listar Atribuições (Leciona) ---")
    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = """
                    SELECT l.id_turma, t.cod_disc, l.mat_professor, u.nome
                    FROM universidade_completa.leciona l
                    JOIN universidade_completa.turma t ON l.id_turma = t.id_turma
                    JOIN universidade_completa.professor p ON l.mat_professor = p.mat_professor
                    JOIN universidade_completa.usuario u ON p.cpf = u.cpf;
                """
                cursor.execute(sql)
                for r in cursor.fetchall():
                    print(f"Turma ID: {r[0]} ({r[1]}) <-- Lecionada por: {r[3]} (Mat: {r[2]})")
    except Exception as e:
        print(f"❌ Erro ao listar atribuições: {e}")


def atualizar_leciona():
    print("\n--- [UPDATE] Atualizar Professor da Turma ---")

    id_turma = ler_inteiro("ID da Turma: ")
    mat_antiga = input("Matrícula do Professor Atual: ")
    mat_nova = input("Matrícula do Novo Professor: ")

    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = """
                    UPDATE universidade_completa.leciona
                    SET mat_professor = %s
                    WHERE id_turma = %s
                    AND mat_professor = %s;
                """

                cursor.execute(
                    sql, (mat_nova, id_turma, mat_antiga)
                )

                if cursor.rowcount > 0:
                    conn.commit()
                    print("✅ Associação atualizada com sucesso!")
                else:
                    print("⚠️ Associação não encontrada.")

    except errors.ForeignKeyViolation:
        print("❌ Erro: Novo professor não encontrado.")

    except errors.UniqueViolation:
        print("❌ Erro: Essa associação já existe.")

    except Exception as e:
        print(f"❌ Erro ao atualizar associação: {e}")


def deletar_leciona():
    print("\n--- [DELETE] Removendo Associação (Leciona) ---")
    id_turma = ler_inteiro("ID da Turma: ")
    mat_professor = input("Matrícula do Professor: ")

    try:
        with obter_conexao() as conn:
            with conn.cursor() as cursor:
                sql = "DELETE FROM universidade_completa.leciona WHERE id_turma = %s AND mat_professor = %s;"
                cursor.execute(sql, (id_turma, mat_professor))
                if cursor.rowcount > 0:
                    conn.commit()
                    print("✅ Vinculação removida com sucesso!")
                else:
                    print("⚠️ Registro não encontrado.")
    except Exception as e:
        print(f"❌ Erro ao deletar associação: {e}")

# ==========================================
# MENU PRINCIPAL
# ==========================================
def menu():
    acoes = {
        "1": criar_usuario,
        "2": listar_usuarios,
        "3": atualizar_usuario,
        "4": deletar_usuario,
        "5": criar_professor,
        "6": listar_professores,
        "7": atualizar_professor,
        "8": deletar_professor,
        "9": criar_turma,
        "10": listar_turmas,
        "11": atualizar_turma,
        "12": deletar_turma,
        "13": criar_leciona,
        "14": listar_leciona,
        "15": atualizar_leciona,
        "16": deletar_leciona,
    }

    while True:
        print("\n==========================================")
        print("     SISTEMA UNIVERSITÁRIO - PARTE 1     ")
        print("==========================================")
        print("1.  [CREATE] Cadastrar Usuário")
        print("2.  [READ]   Listar Usuários")
        print("3.  [UPDATE] Atualizar Usuário")
        print("4.  [DELETE] Deletar Usuário")
        print("------------------------------------------")
        print("5.  [CREATE] Cadastrar Professor")
        print("6.  [READ]   Listar Professores")
        print("7.  [UPDATE] Atualizar Professor")
        print("8.  [DELETE] Deletar Professor")
        print("------------------------------------------")
        print("9.  [CREATE] Cadastrar Turma")
        print("10. [READ]   Listar Turmas")
        print("11. [UPDATE] Atualizar Turma")
        print("12. [DELETE] Deletar Turma")
        print("------------------------------------------")
        print("13. [CREATE] Vincular Professor a Turma (Leciona)")
        print("14. [READ]   Listar Leciona")
        print("15. [UPDATE] Atualizar Vinculação Leciona")
        print("16. [DELETE] Remover Vinculação Leciona")
        print("------------------------------------------")
        print("0.  Sair")
        
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "0":
            print("Encerrando o programa...")
            break

        acao = acoes.get(opcao)
        if acao:
            acao()
        else:
            print("Opção inválida!")

if __name__ == "__main__":
    menu()