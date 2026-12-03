import itertools
import sqlite3
import unicodedata
from pathlib import Path

DB_PATH = Path(__file__).with_name("asker.db")


def normalize_text(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.lower())
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return " ".join(without_accents.split())


INTENTS_CATALOG: list[dict] = [
    {
        "agent_id": "agent_4_secretario",
        "topic": "carteirinha-estudantil",
        "answer": (
            "Para solicitar ou emitir sua **carteirinha de estudante** (documento estudantil / meia-entrada), "
            "acesse o **Portal do Aluno ou aplicativo da instituição > Secretaria > Carteirinha Estudantil** "
            "e envie uma foto 3x4 digitalizada junto com um documento com foto. A versão digital fica disponível "
            "após a validação da matrícula ativa."
        ),
        "prefixes": [
            "", "oi ", "ola ", "por favor ", "me diz ", "quero saber ", "queria saber ",
            "como faco para ", "como faco pra ", "onde eu consigo ", "preciso ", "gostaria de ",
            "pode me ajudar a ", "sabe me dizer como ", "qual o procedimento para ",
        ],
        "actions": [
            "pedir", "solicitar", "emitir", "tirar", "fazer", "pegar", "renovar",
            "gerar", "baixar", "acessar", "conseguir", "desbloquear",
        ],
        "objects": [
            "carteirinha", "carteirinha de estudante", "carteirinha estudantil",
            "carteira de estudante", "carteira estudantil", "documento de estudante",
            "carteirinha digital", "carteirinha da faculdade", "carteirinha universitaria",
            "carteirinha para meia entrada", "id estudantil", "cie",
        ],
        "suffixes": [
            "", " digital", " online", " pelo app", " na secretaria", " urgente", " da faculdade",
        ],
    },
    {
        "agent_id": "agent_2_financeiro",
        "topic": "parcelamento-rematricula",
        "answer": "Sim, a rematrícula pode ser parcelada em até **12x sem juros** diretamente na parte financeira do aplicativo da instituição.",
        "prefixes": [
            "", "quero saber se ", "me diz se ", "tem como ", "da pra ", "posso ", "consigo ",
            "como funciona para ", "qual a regra para ", "voces deixam ",
        ],
        "actions": [
            "parcelar", "dividir", "financiar", "pagar parcelado", "negociar parcelamento de",
        ],
        "objects": [
            "rematricula", "a rematricula", "minha rematricula", "renovacao de matricula",
            "valor da rematricula", "boleto da rematricula", "taxa de rematricula",
        ],
        "suffixes": [
            "", " em 12x", " em 12 vezes", " sem juros", " no cartao", " no boleto", " pelo app",
        ],
    },
    {
        "agent_id": "agent_2_financeiro",
        "topic": "segunda-via-boleto",
        "answer": (
            "Você deve acessar a **parte financeira do aplicativo da sua instituição**; lá você encontra "
            "a segunda via atualizada do boleto, linha digitável, código de barras e opções de pagamento via PIX ou cartão."
        ),
        "prefixes": [
            "", "quero ", "preciso ", "onde pego ", "como tiro ", "como emitir ", "me manda ",
            "nao achei ", "quero baixar ", "como consigo ",
        ],
        "actions": [
            "segunda via de", "2a via de", "atualizar", "gerar", "baixar", "pagar", "ver",
        ],
        "objects": [
            "boleto", "meu boleto", "boleto vencido", "boleto atrasado", "fatura",
            "minha fatura", "fatura em aberto", "mensalidade atrasada", "codigo de barras",
            "linha digitavel", "carne",
        ],
        "suffixes": [
            "", " deste mes", " atrasado", " vencido", " no app", " atualizado", " com juros",
        ],
    },
    {
        "agent_id": "agent_2_financeiro",
        "topic": "formas-pagamento-pix-cartao",
        "answer": (
            "Você deve acessar a **parte financeira do aplicativo da sua instituição**; lá estão disponíveis "
            "as opções de pagamento via **PIX, cartão de crédito e boleto bancário**."
        ),
        "prefixes": [
            "", "quero saber ", "me diz ", "aceita ", "tem como pagar com ", "como faco para ",
            "onde escolho ", "quais sao ",
        ],
        "actions": [
            "pagar com", "usar", "escolher", "ver", "consultar",
        ],
        "objects": [
            "pix", "cartao de credito", "cartao", "boleto", "formas de pagamento",
            "opcoes de pagamento", "pagamento recorrente", "debito automatico",
        ],
        "suffixes": [
            "", " na mensalidade", " no financeiro", " no aplicativo", " da faculdade",
        ],
    },
    {
        "agent_id": "agent_2_financeiro",
        "topic": "negociacao-dividas-acordo",
        "answer": (
            "Para renegociar mensalidades em atraso, simular acordos ou retirar bloqueio financeiro, "
            "acesse **Financeiro > Acordos e Negociação** no aplicativo/portal da instituição ou fale com o setor financeiro."
        ),
        "prefixes": [
            "", "preciso ", "quero ", "como faco para ", "tem como ", "onde consigo ", "gostaria de ",
        ],
        "actions": [
            "negociar", "renegociar", "fazer acordo de", "parcelar", "quitar", "regularizar",
        ],
        "objects": [
            "divida", "minhas dividas", "mensalidades atrasadas", "pendencia financeira",
            "debitos", "parcelas vencidas", "bloqueio financeiro", "acordo financeiro",
        ],
        "suffixes": [
            "", " com desconto", " atrasadas", " do semestre passado", " online", " no app",
        ],
    },
    {
        "agent_id": "agent_2_financeiro",
        "topic": "comprovante-imposto-renda",
        "answer": (
            "Os comprovantes de pagamento e o **Informe de Rendimentos para Imposto de Renda** ficam disponíveis "
            "na aba **Financeiro > Comprovantes / Declarações Fiscais** do portal ou aplicativo da instituição."
        ),
        "prefixes": [
            "", "onde pego ", "como baixar ", "preciso de ", "quero ", "onde fica ", "como emitir ",
        ],
        "actions": [
            "comprovante de", "recibo de", "informe de", "declaracao de", "extrato de",
        ],
        "objects": [
            "pagamento", "mensalidades pagas", "imposto de renda", "irpf",
            "quitacao", "pagamentos realizados", "declaracao anual de quitacao",
        ],
        "suffixes": [
            "", " do ano passado", " para imposto de renda", " em pdf", " no portal",
        ],
    },
    {
        "agent_id": "agent_2_financeiro",
        "topic": "reembolso-estorno-duplicidade",
        "answer": (
            "Em caso de pagamento em duplicidade ou solicitação de reembolso, abra um protocolo em "
            "**Secretaria / Financeiro > Solicitação de Reembolso** anexando os dois comprovantes."
        ),
        "prefixes": [
            "", "paguei duas vezes ", "como peco ", "quero ", "preciso de ", "onde solicito ",
        ],
        "actions": [
            "reembolso de", "estorno de", "devolucao de", "ressarcimento de",
        ],
        "objects": [
            "mensalidade paga em duplicidade", "boleto pago duas vezes", "pix duplicado",
            "valor pago a mais", "taxa indevida", "pagamento duplicado",
        ],
        "suffixes": [
            "", " no financeiro", " como resolver", " urgente",
        ],
    },
    {
        "agent_id": "agent_2_financeiro",
        "topic": "desconto-pontualidade-convenio",
        "answer": (
            "Descontos de pontualidade são aplicados automaticamente para pagamentos realizados até a data limite "
            "descrita no boleto. Convênios empresariais ou bolsas devem ser vinculados via protocolo na Secretaria/Financeiro."
        ),
        "prefixes": [
            "", "quero saber sobre ", "como funciona ", "tenho direito a ", "perdi o ", "onde vejo ",
        ],
        "actions": [
            "desconto de", "abatimento de", "convenio de", "bolsa de",
        ],
        "objects": [
            "pontualidade", "empresa conveniada", "pagamento antecipado", "irmao na faculdade",
            "segunda graduacao", "transferencia", "ex aluno",
        ],
        "suffixes": [
            "", " na mensalidade", " como aplicar", " no boleto",
        ],
    },
    {
        "agent_id": "agent_2_financeiro",
        "topic": "fies-prouni-financiamento",
        "answer": (
            "Para aditamento do **FIES**, atualização semestral do **ProUni** ou financiamentos estudantis privados, "
            "acompanhe os prazos do MEC e envie a documentação na aba **Bolsas e Financiamentos** do portal."
        ),
        "prefixes": [
            "", "como faco ", "preciso renovar ", "duvida sobre ", "onde entrego documentos do ",
        ],
        "actions": [
            "aditamento do", "renovacao do", "atualizacao do", "uso do", "documentacao do",
        ],
        "objects": [
            "fies", "prouni", "financiamento estudantil", "pravaler", "bolsa integral", "bolsa parcial",
        ],
        "suffixes": [
            "", " deste semestre", " no portal", " prazos",
        ],
    },
    {
        "agent_id": "agent_3_vida_academica",
        "topic": "avaliacoes-substitutiva-exame",
        "answer": (
            "As avaliações seguem as etapas **A1, A2 e A3**. Caso tenha perdido alguma prova ou precise recuperar nota, "
            "verifique o prazo de solicitação de **Prova Substitutiva / Exame Final** no calendário acadêmico."
        ),
        "prefixes": [
            "", "perdi a ", "como funciona ", "quando e ", "preciso fazer ", "quero saber sobre ",
        ],
        "actions": [
            "prova", "avaliacao", "substitutiva", "segunda chamada", "exame final", "revisao de",
        ],
        "objects": [
            "a1", "a2", "a3", "media final", "nota da prova", "recuperacao", "prova perdida",
        ],
        "suffixes": [
            "", " como pedir", " tem taxa", " no calendario",
        ],
    },
    {
        "agent_id": "agent_3_vida_academica",
        "topic": "dp-dependencia-adaptacao",
        "answer": (
            "Disciplinas em **Dependência (DP)** ou **Adaptação** são cursadas conforme oferta na grade do semestre "
            "e podem ser incluídas na rematrícula pelo Portal do Aluno."
        ),
        "prefixes": [
            "", "reprovei e preciso ", "como funciona ", "quanto custa ", "onde incluo ",
        ],
        "actions": [
            "fazer", "cursar", "incluir", "pagar", "matricular em",
        ],
        "objects": [
            "dp", "dependencia", "materia reprovada", "disciplina em adaptacao", "recuperacao de materia",
        ],
        "suffixes": [
            "", " no proximo semestre", " online", " na rematricula",
        ],
    },
    {
        "agent_id": "agent_3_vida_academica",
        "topic": "aproveitamento-dispensa-disciplina",
        "answer": (
            "O **aproveitamento de estudos / dispensa de disciplina** é solicitado no portal em **Secretaria > Aproveitamento**, "
            "anexando o histórico escolar e os planos de ensino (ementas) da instituição de origem."
        ),
        "prefixes": [
            "", "quero ", "como faco para ", "posso ", "onde solicito ",
        ],
        "actions": [
            "eliminar", "dispensar", "aproveitar", "pedir equivalencia de",
        ],
        "objects": [
            "materia", "disciplina", "materias ja cursadas", "creditos", "ementa", "aproveitamento de estudos",
        ],
        "suffixes": [
            "", " de outra faculdade", " no portal", " prazo",
        ],
    },
    {
        "agent_id": "agent_3_vida_academica",
        "topic": "colacao-grau-formatura",
        "answer": (
            "Para participar da **Colação de Grau**, é necessário concluir 100% da carga horária, estar aprovado em todas as UCs, "
            "entregar as horas de atividades complementares e estar regular com o ENADE."
        ),
        "prefixes": [
            "", "quando vai ser ", "o que precisa para ", "como funciona ", "quero saber sobre ",
        ],
        "actions": [
            "colacao de grau", "formatura", "conclusao de curso", "cerimonia de formatura",
        ],
        "objects": [
            "requisitos", "documentos", "data", "enade", "assinatura de ata",
        ],
        "suffixes": [
            "", " para me formar", " este ano",
        ],
    },
    {
        "agent_id": "agent_4_secretario",
        "topic": "declaracoes-atestados-diploma",
        "answer": (
            "Declarações de matrícula, atestados de vínculo, histórico oficial e solicitação de **diploma digital** "
            "são emitidos na aba **Secretaria > Documentos e Protocolos** do portal/aplicativo."
        ),
        "prefixes": [
            "", "preciso de ", "onde tiro ", "como emitir ", "quero solicitar ", "como consigo ",
        ],
        "actions": [
            "declaracao de", "atestado de", "certificado de", "diploma de", "historico escolar",
        ],
        "objects": [
            "matricula", "vinculo", "frequencia", "conclusao", "escolaridade", "graduacao",
        ],
        "suffixes": [
            "", " assinado", " com qr code", " em pdf", " urgente",
        ],
    },
    {
        "agent_id": "agent_4_secretario",
        "topic": "abono-faltas-atestado-medico",
        "answer": (
            "Atestados médicos comuns justificam a ausência para fins de prova substitutiva, mas **não abonam faltas** "
            "pela legislação do MEC (salvo regime domiciliar previsto no Decreto-Lei 1.044/69 ou gestante). Protocolos são abertos na Secretaria."
        ),
        "prefixes": [
            "", "estou doente e quero ", "como entrego ", "posso ", "onde mando ",
        ],
        "actions": [
            "abonar", "justificar", "entregar atestado para", "protocolar",
        ],
        "objects": [
            "faltas", "minhas faltas", "atestado medico", "licenca medica", "regime domiciliar",
        ],
        "suffixes": [
            "", " na secretaria", " no portal", " por doenca",
        ],
    },
    {
        "agent_id": "agent_5_suporte_tecnologico",
        "topic": "acesso-ava-senha-app",
        "answer": (
            "Para problemas de acesso ao **AVA, Portal ou Aplicativo**, clique em **Esqueci minha senha** na tela de login "
            "ou confira se o RA/CPF está sem pontos e traços. Persistindo o erro, abra chamado no Suporte Tecnológico."
        ),
        "prefixes": [
            "", "nao consigo ", "estou com erro para ", "como faco para ", "deu problema ao ",
        ],
        "actions": [
            "entrar no", "acessar o", "logar no", "redefinir senha do", "desbloquear",
        ],
        "objects": [
            "ava", "portal do aluno", "aplicativo", "app", "sistema", "email institucional", "office 365",
        ],
        "suffixes": [
            "", " senha invalida", " usuario bloqueado", " no celular",
        ],
    },
    {
        "agent_id": "agent_7_servico_ao_aluno",
        "topic": "atividades-complementares-acc",
        "answer": (
            "Os certificados de **Atividades Complementares (ACC)** devem ser enviados em PDF na aba "
            "**Vida Acadêmica > Atividades Complementares** do portal para validação da coordenação."
        ),
        "prefixes": [
            "", "onde envio ", "como valido ", "quero lancar ", "preciso entregar ",
        ],
        "actions": [
            "horas complementares", "atividades complementares", "certificados de acc", "horas de palestra",
        ],
        "objects": [
            "no portal", "para formar", "como funciona", "quantas horas faltam",
        ],
        "suffixes": [
            "", " validacao", " prazo",
        ],
    },
    {
        "agent_id": "agent_7_servico_ao_aluno",
        "topic": "wifi-estacionamento-campus",
        "answer": (
            "O acesso ao **Wi-Fi do campus** utiliza o mesmo login e senha do Portal do Aluno. "
            "Informações sobre estacionamento, achados e perdidos e acessibilidade ficam na Central de Atendimento ao Aluno no campus."
        ),
        "prefixes": [
            "", "qual a senha do ", "como conecto no ", "tem ", "onde fica ",
        ],
        "actions": [
            "wifi", "wi-fi", "internet", "estacionamento", "achados e perdidos", "cantina",
        ],
        "objects": [
            "da faculdade", "do campus", "para alunos", "como acessar",
        ],
        "suffixes": [
            "", " login", " gratuito",
        ],
    },
]


def build_database() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = NORMAL;")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS knowledge_base (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT NOT NULL,
                topic TEXT NOT NULL,
                question_norm TEXT NOT NULL UNIQUE,
                answer TEXT NOT NULL
            )
            """
        )
        conn.execute("DELETE FROM knowledge_base")

        conn.execute("DROP TABLE IF EXISTS knowledge_fts")
        conn.execute(
            """
            CREATE VIRTUAL TABLE knowledge_fts USING fts5(
                question_norm,
                topic,
                agent_id UNINDEXED,
                answer UNINDEXED,
                tokenize = 'unicode61 remove_diacritics 2'
            )
            """
        )

        rows_to_insert: list[tuple[str, str, str, str]] = []
        seen_questions: set[str] = set()

        for item in INTENTS_CATALOG:
            agent_id = item["agent_id"]
            topic = item["topic"]
            answer = item["answer"]

            for prefix, action, obj, suffix in itertools.product(
                item["prefixes"],
                item["actions"],
                item["objects"],
                item["suffixes"],
            ):
                raw_q = f"{prefix}{action} {obj}{suffix}"
                norm_q = normalize_text(raw_q)
                if len(norm_q) < 4 or norm_q in seen_questions:
                    continue
                seen_questions.add(norm_q)
                rows_to_insert.append((agent_id, topic, norm_q, answer))

        conn.executemany(
            """
            INSERT OR IGNORE INTO knowledge_base (agent_id, topic, question_norm, answer)
            VALUES (?, ?, ?, ?)
            """,
            rows_to_insert,
        )

        conn.executemany(
            """
            INSERT INTO knowledge_fts (question_norm, topic, agent_id, answer)
            VALUES (?, ?, ?, ?)
            """,
            [(q, t, a_id, ans) for a_id, t, q, ans in rows_to_insert],
        )

        conn.commit()
        total = conn.execute("SELECT COUNT(*) FROM knowledge_base").fetchone()[0]
        print(f"HIPER BANCO CRIADO COM SUCESSO: {total} linhas unicas indexadas em {DB_PATH.name}!")


if __name__ == "__main__":
    build_database()