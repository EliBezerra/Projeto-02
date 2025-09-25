import json
from datetime import datetime

class Evento:
    def __init__(self, nome, data, local, capacidade_max, categoria, preco):
        self.__nome = nome
        self.__data = datetime.strptime(data, '%Y-%m-%d')
        self.__local = local
        self.__capacidade_max = capacidade_max
        self.__categoria = categoria
        self.__preco = preco
        self.__participantes = []
        if self.__data < datetime.now():
            raise ValueError("Data do evento não pode ser anterior à data atual")
        if capacidade_max <= 0:
            raise ValueError("Capacidade máxima deve ser um número positivo")
    def get_nome(self):
        return self.__nome
    def get_data(self):
        return self.__data
    def get_local(self):
        return self.__local
    def get_capacidade_max(self):
        return self.__capacidade_max
    def get_categoria(self):
        return self.__categoria
    def get_preco(self):
        return self.__preco
    def detalhes(self):
        return f"Evento: {self.__nome}, Data: {self.__data.strftime('%Y-%m-%d')}, Local: {self.__local}"
    def vagas_disponiveis(self):
        return self.__capacidade_max - len(self.__participantes)
    def inscrever_participante(self, participante):
        if self.vagas_disponiveis() <= 0:
            raise Exception("Evento está lotado")
        for p in self.__participantes:
            if p.get_email() == participante.get_email():
                raise Exception("E-mail já cadastrado neste evento")
        self.__participantes.append(participante)
    def cancelar_inscricao(self, email):
        for p in self.__participantes:
            if p.get_email() == email:
                self.__participantes.remove(p)
                return
        raise Exception("Participante não encontrado")
    def total_inscritos(self):
        return len(self.__participantes)
    def receita_total(self):
        return self.__preco * len(self.__participantes)
    def get_participantes(self):
        return self.__participantes

class Workshop(Evento):
    def __init__(self, nome, data, local, capacidade_max, categoria, preco, material_necessario):
        super().__init__(nome, data, local, capacidade_max, categoria, preco)
        self.__material_necessario = material_necessario
    def detalhes(self):
        return super().detalhes() + f", Material necessário: {self.__material_necessario}"

class Palestra(Evento):
    def __init__(self, nome, data, local, capacidade_max, categoria, preco, palestrante):
        super().__init__(nome, data, local, capacidade_max, categoria, preco)
        self.__palestrante = palestrante
    def detalhes(self):
        return super().detalhes() + f", Palestrante: {self.__palestrante}"

class Participante:
    def __init__(self, nome, email):
        self.__nome = nome
        self.__email = email
        self.__check_in = False
    def get_nome(self):
        return self.__nome
    def get_email(self):
        return self.__email
    def realizar_check_in(self):
        self.__check_in = True
    def check_in_realizado(self):
        return self.__check_in

class SistemaEventos:
    def __init__(self):
        self.__eventos = []
    def cadastrar_evento(self, evento):
        self.__eventos.append(evento)
    def listar_eventos(self):
        return [e.detalhes() for e in self.__eventos]
    def buscar_por_categoria(self, categoria):
        return [e for e in self.__eventos if e.get_categoria() == categoria]
    def buscar_por_data(self, data_str):
        data = datetime.strptime(data_str, '%Y-%m-%d')
        return [e for e in self.__eventos if e.get_data().date() == data.date()]
    def inscrever_participante(self, evento_nome, participante):
        for e in self.__eventos:
            if e.get_nome() == evento_nome:
                e.inscrever_participante(participante)
                return
        raise Exception("Evento não encontrado")
    def cancelar_inscricao(self, evento_nome, email):
        for e in self.__eventos:
            if e.get_nome() == evento_nome:
                e.cancelar_inscricao(email)
                return
        raise Exception("Evento não encontrado")
    def realizar_check_in(self, evento_nome, email):
        for e in self.__eventos:
            if e.get_nome() == evento_nome:
                for p in e.get_participantes():
                    if p.get_email() == email:
                        p.realizar_check_in()
                        return
                raise Exception("Participante não encontrado")
        raise Exception("Evento não encontrado")
    def eventos_com_vagas(self):
        return [e for e in self.__eventos if e.vagas_disponiveis() > 0]
    def receita_evento(self, evento_nome):
        for e in self.__eventos:
            if e.get_nome() == evento_nome:
                return e.receita_total()
        raise Exception("Evento não encontrado")
    def salvar_dados(self, arquivo='dados_eventos.json'):
        dados_serializaveis = []
        for e in self.__eventos:
            dados_evento = {
                'nome': e.get_nome(),
                'data': e.get_data().strftime('%Y-%m-%d'),
                'local': e.get_local(),
                'capacidade_max': e.get_capacidade_max(),
                'categoria': e.get_categoria(),
                'preco': e.get_preco(),
                'tipo': e.__class__.__name__,
                'participantes': [{'nome': p.get_nome(), 'email': p.get_email()} for p in e.get_participantes()]
            }
            if isinstance(e, Workshop):
                dados_evento['material_necessario'] = e._Workshop__material_necessario
            if isinstance(e, Palestra):
                dados_evento['palestrante'] = e._Palestra__palestrante
            dados_serializaveis.append(dados_evento)
        with open(arquivo, 'w') as f:
            json.dump(dados_serializaveis, f, indent=4)
    def carregar_dados(self, arquivo='dados_eventos.json'):
        try:
            with open(arquivo, 'r') as f:
                dados = json.load(f)
            self.__eventos = []
            for d in dados:
                if d['tipo'] == 'Workshop':
                    evento = Workshop(d['nome'], d['data'], d['local'], d['capacidade_max'], d['categoria'], d['preco'], d['material_necessario'])
                elif d['tipo'] == 'Palestra':
                    evento = Palestra(d['nome'], d['data'], d['local'], d['capacidade_max'], d['categoria'], d['preco'], d['palestrante'])
                else:
                    evento = Evento(d['nome'], d['data'], d['local'], d['capacidade_max'], d['categoria'], d['preco'])
                for p in d['participantes']:
                    participante = Participante(p['nome'], p['email'])
                    evento.inscrever_participante(participante)
                self.__eventos.append(evento)
        except FileNotFoundError:
            self.__eventos = []

def limpar_dados(arquivo='dados_eventos.json'):
    with open(arquivo, 'w') as f:
        f.write('[]')

def exibir_menu():
    print("\n----- Sistema de Gerenciamento de Eventos -----")
    print("1. Cadastrar Evento")
    print("2. Listar Eventos")
    print("3. Inscrever Participante")
    print("4. Cancelar Inscrição")
    print("5. Realizar Check-in")
    print("6. Listar Eventos com Vagas")
    print("7. Calcular Receita de Evento")
    print("8. Limpar Dados")
    print("9. Sair")

def main():
    sistema = SistemaEventos()
    sistema.carregar_dados()

    while True:
        exibir_menu()
        escolha = input("Escolha uma opção: ")

        if escolha == "1":
            tipo = input("Tipo de evento (Workshop/Palestra/Outro): ").strip().lower()
            nome = input("Nome do evento: ")
            data = input("Data (YYYY-MM-DD): ")
            local = input("Local: ")
            capacidade = int(input("Capacidade máxima: "))
            categoria = input("Categoria: ")
            preco = float(input("Preço do ingresso: "))
            try:
                if tipo == "workshop":
                    material = input("Material necessário: ")
                    evento = Workshop(nome, data, local, capacidade, categoria, preco, material)
                elif tipo == "palestra":
                    palestrante = input("Palestrante: ")
                    evento = Palestra(nome, data, local, capacidade, categoria, preco, palestrante)
                else:
                    evento = Evento(nome, data, local, capacidade, categoria, preco)
                sistema.cadastrar_evento(evento)
                sistema.salvar_dados()
                print("Evento cadastrado com sucesso!")
            except Exception as e:
                print(f"Erro ao cadastrar evento: {e}")

        elif escolha == "2":
            eventos = sistema.listar_eventos()
            print("\nEventos cadastrados:")
            for e in eventos:
                print("-", e)

        elif escolha == "3":
            evento_nome = input("Nome do evento para inscrição: ")
            nome = input("Nome do participante: ")
            email = input("Email do participante: ")
            participante = Participante(nome, email)
            try:
                sistema.inscrever_participante(evento_nome, participante)
                sistema.salvar_dados()
                print("Participante inscrito com sucesso!")
            except Exception as e:
                print(f"Erro na inscrição: {e}")

        elif escolha == "4":
            evento_nome = input("Nome do evento para cancelar inscrição: ")
            email = input("Email do participante: ")
            try:
                sistema.cancelar_inscricao(evento_nome, email)
                sistema.salvar_dados()
                print("Inscrição cancelada com sucesso!")
            except Exception as e:
                print(f"Erro ao cancelar inscrição: {e}")

        elif escolha == "5":
            evento_nome = input("Nome do evento para check-in: ")
            email = input("Email do participante: ")
            try:
                sistema.realizar_check_in(evento_nome, email)
                sistema.salvar_dados()
                print("Check-in realizado com sucesso!")
            except Exception as e:
                print(f"Erro no check-in: {e}")

        elif escolha == "6":
            eventos_com_vagas = sistema.eventos_com_vagas()
            if eventos_com_vagas:
                print("Eventos com vagas disponíveis:")
                for e in eventos_com_vagas:
                    print(f"- {e.get_nome()} (Vagas: {e.vagas_disponiveis()})")
            else:
                print("Nenhum evento com vagas disponíveis.")

        elif escolha == "7":
            evento_nome = input("Nome do evento para calcular receita: ")
            try:
                receita = sistema.receita_evento(evento_nome)
                print(f"Receita total do evento '{evento_nome}': R$ {receita:.2f}")
            except Exception as e:
                print(f"Erro ao calcular receita: {e}")

        elif escolha == "8":
            limpar_dados()
            sistema = SistemaEventos()
            print("Dados limpos com sucesso!")

        elif escolha == "9":
            print("Saindo do sistema. Até logo!")
            break
        else:
            print("Opção inválida. Tente novamente.")

if __name__ == '__main__':
    main()
