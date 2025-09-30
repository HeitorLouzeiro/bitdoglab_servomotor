# Controle de Servo Motor - MicroPython
# Projeto: Sistema de controle de servo com movimento contínuo
# Autor: Desenvolvido para embarcaTech
# Data: 17 de setembro de 2025

from machine import Pin, PWM
from time import sleep

# Constantes de configuração
PINO_SERVO = 17              # Pino GPIO conectado ao servo
FREQUENCIA_PWM = 50          # Frequência PWM padrão para servos (50Hz)
ANGULO_MINIMO = 0            # Ângulo mínimo (graus)
ANGULO_MAXIMO = 180          # Ângulo máximo (graus)
PASSO_MOVIMENTO = 10         # Incremento de movimento (graus)
VELOCIDADE_MOVIMENTO = 0.05  # Delay entre movimentos (segundos)
PAUSA_EXTREMOS = 1           # Pausa nos extremos (segundos)

# Configuração do servo motor
try:
    servo = PWM(Pin(PINO_SERVO))
    servo.freq(FREQUENCIA_PWM)
    print(f"✓ Servo inicializado no pino {PINO_SERVO}")
except Exception as e:
    print(f"✗ Erro ao inicializar servo: {e}")
    raise

def definir_angulo(angulo, parar_apos=False, tempo_espera=0.5):
    """
    Define o ângulo do servo motor
    
    Args:
        angulo (int): Ângulo desejado (0-180 graus)
        parar_apos (bool): Se True, para o servo após posicionar
        tempo_espera (float): Tempo para aguardar antes de parar o servo
    """
    # Validação do ângulo
    if not (ANGULO_MINIMO <= angulo <= ANGULO_MAXIMO):
        print(f"⚠ Ângulo {angulo} fora do range válido ({ANGULO_MINIMO}-{ANGULO_MAXIMO})")
        return False
    
    # Conversão do ângulo para duty cycle
    # Servo padrão: 1ms (0°) a 2ms (180°) em um período de 20ms
    duty_cycle = int(((angulo / 180) * 5000) + 1000)
    
    try:
        servo.duty_u16(duty_cycle)
        print(f"📐 Ângulo: {angulo}° | Duty: {duty_cycle}")
        
        if parar_apos:
            sleep(tempo_espera)  # Aguarda o servo se posicionar
            parar_servo()
            
        return True
    except Exception as e:
        print(f"✗ Erro ao definir ângulo: {e}")
        return False

def parar_servo():
    """
    Para o servo motor desligando o sinal PWM
    """
    try:
        servo.duty_u16(0)  # Duty cycle zero = sem sinal
        print("⏹ Servo parado (PWM desligado)")
        return True
    except Exception as e:
        print(f"✗ Erro ao parar servo: {e}")
        return False

def movimento_suave(angulo_inicial, angulo_final, passo):
    """
    Realiza movimento suave entre dois ângulos
    
    Args:
        angulo_inicial (int): Ângulo de início
        angulo_final (int): Ângulo de destino
        passo (int): Incremento do movimento
    """
    if angulo_inicial < angulo_final:
        # Movimento crescente
        for angulo in range(angulo_inicial, angulo_final + 1, passo):
            if definir_angulo(angulo):
                sleep(VELOCIDADE_MOVIMENTO)
    else:
        # Movimento decrescente
        for angulo in range(angulo_inicial, angulo_final - 1, -passo):
            if definir_angulo(angulo):
                sleep(VELOCIDADE_MOVIMENTO)

def ciclo_movimento():
    """Executa um ciclo completo de movimento do servo"""
    try:
        # Movimento de 0° para 180°
        print(f"🔄 Movendo de {ANGULO_MINIMO}° para {ANGULO_MAXIMO}°")
        movimento_suave(ANGULO_MINIMO, ANGULO_MAXIMO, PASSO_MOVIMENTO)
        
        print(f"⏸ Pausando em {ANGULO_MAXIMO}°")
        sleep(PAUSA_EXTREMOS)
        
        # Movimento de 180° para 0°
        print(f"🔄 Movendo de {ANGULO_MAXIMO}° para {ANGULO_MINIMO}°")
        movimento_suave(ANGULO_MAXIMO, ANGULO_MINIMO, PASSO_MOVIMENTO)
        
        print(f"⏸ Pausando em {ANGULO_MINIMO}°")
        sleep(PAUSA_EXTREMOS)
        
    except KeyboardInterrupt:
        print("\n⏹ Movimento interrompido pelo usuário")
        return False
    except Exception as e:
        print(f"✗ Erro durante movimento: {e}")
        return False
    
    return True

def menu_interativo():
    """Exibe o menu de opções para controle do servo"""
    print("\n" + "="*50)
    print("🎮 CONTROLE INTERATIVO DO SERVO MOTOR")
    print("="*50)
    print("Opções disponíveis:")
    print("1️⃣  Definir ângulo específico (0-180°)")
    print("2️⃣  Movimento automático contínuo")
    print("3️⃣  Posição central (90°)")
    print("4️⃣  Posição mínima (0°)")
    print("5️⃣  Posição máxima (180°)")
    print("6️⃣  Movimento suave para ângulo")
    print("7️⃣  Parar servo (desligar PWM)")
    print("8️⃣  Posicionar e parar")
    print("0️⃣  Sair")
    print("-"*50)

def obter_entrada_usuario(prompt, tipo=int, validacao=None):
    """
    Obtém entrada do usuário com validação
    
    Args:
        prompt (str): Mensagem para o usuário
        tipo (type): Tipo de dado esperado
        validacao (function): Função de validação opcional
    """
    while True:
        try:
            entrada = input(prompt)
            valor = tipo(entrada)
            
            if validacao and not validacao(valor):
                continue
                
            return valor
            
        except ValueError:
            print(f"❌ Entrada inválida! Digite um {tipo.__name__} válido.")
        except KeyboardInterrupt:
            print("\n🛑 Operação cancelada pelo usuário")
            return None

def validar_angulo(angulo):
    """Valida se o ângulo está no range válido"""
    if ANGULO_MINIMO <= angulo <= ANGULO_MAXIMO:
        return True
    else:
        print(f"❌ Ângulo deve estar entre {ANGULO_MINIMO}° e {ANGULO_MAXIMO}°")
        return False

def controle_interativo():
    """Loop principal do controle interativo"""
    angulo_atual = 90  # Posição inicial
    definir_angulo(angulo_atual)
    print(f"� Servo posicionado em {angulo_atual}°")
    
    while True:
        menu_interativo()
        
        opcao = obter_entrada_usuario("Digite sua opção: ", int, lambda x: 0 <= x <= 8)
        if opcao is None:
            break
            
        if opcao == 0:
            print("👋 Saindo do programa...")
            break
            
        elif opcao == 1:
            print(f"\n📐 Definir ângulo específico (atual: {angulo_atual}°)")
            novo_angulo = obter_entrada_usuario(
                f"Digite o ângulo desejado ({ANGULO_MINIMO}-{ANGULO_MAXIMO}°): ",
                int, validar_angulo
            )
            if novo_angulo is not None:
                if definir_angulo(novo_angulo):
                    angulo_atual = novo_angulo
                    print(f"✅ Servo posicionado em {angulo_atual}°")
                    
        elif opcao == 2:
            print("\n🔄 Iniciando movimento automático contínuo")
            print("Pressione Ctrl+C para parar...")
            try:
                contador = 0
                while True:
                    contador += 1
                    print(f"\n--- Ciclo {contador} ---")
                    if not ciclo_movimento():
                        break
            except KeyboardInterrupt:
                print("\n⏹ Movimento automático interrompido")
                
        elif opcao == 3:
            print("\n� Movendo para posição central (90°)")
            if definir_angulo(90):
                angulo_atual = 90
                print("✅ Servo na posição central")
                
        elif opcao == 4:
            print(f"\n📍 Movendo para posição mínima ({ANGULO_MINIMO}°)")
            if definir_angulo(ANGULO_MINIMO):
                angulo_atual = ANGULO_MINIMO
                print(f"✅ Servo na posição mínima ({ANGULO_MINIMO}°)")
                
        elif opcao == 5:
            print(f"\n📍 Movendo para posição máxima ({ANGULO_MAXIMO}°)")
            if definir_angulo(ANGULO_MAXIMO):
                angulo_atual = ANGULO_MAXIMO
                print(f"✅ Servo na posição máxima ({ANGULO_MAXIMO}°)")
                
        elif opcao == 6:
            print(f"\n🚀 Movimento suave (atual: {angulo_atual}°)")
            destino = obter_entrada_usuario(
                f"Digite o ângulo de destino ({ANGULO_MINIMO}-{ANGULO_MAXIMO}°): ",
                int, validar_angulo
            )
            if destino is not None:
                print(f"🎯 Movendo suavemente de {angulo_atual}° para {destino}°...")
                movimento_suave(angulo_atual, destino, PASSO_MOVIMENTO)
                angulo_atual = destino
                print(f"✅ Movimento concluído! Posição atual: {angulo_atual}°")
                
        elif opcao == 7:
            print("\n⏹ Parando servo motor...")
            if parar_servo():
                print("✅ Servo parado com sucesso")
                print("ℹ️  O servo não manterá mais a posição")
                
        elif opcao == 8:
            print(f"\n📍 Posicionar e parar servo (atual: {angulo_atual}°)")
            novo_angulo = obter_entrada_usuario(
                f"Digite o ângulo desejado ({ANGULO_MINIMO}-{ANGULO_MAXIMO}°): ",
                int, validar_angulo
            )
            if novo_angulo is not None:
                print(f"🎯 Posicionando em {novo_angulo}° e parando...")
                if definir_angulo(novo_angulo, parar_apos=True, tempo_espera=1.0):
                    angulo_atual = novo_angulo
                    print(f"✅ Servo posicionado em {angulo_atual}° e parado")

# Programa principal
print("🚀 Iniciando controle do servo motor")
print("📋 Configurações:")
print(f"   - Pino: {PINO_SERVO}")
print(f"   - Frequência PWM: {FREQUENCIA_PWM}Hz")
print(f"   - Range de movimento: {ANGULO_MINIMO}° - {ANGULO_MAXIMO}°")
print(f"   - Velocidade: {VELOCIDADE_MOVIMENTO}s por passo")

# Posicionar servo na posição inicial (90°)
print("\n📍 Inicializando servo na posição central...")
definir_angulo(90)
sleep(1)

try:
    controle_interativo()
    
except KeyboardInterrupt:
    print("\n\n🛑 Programa interrompido pelo usuário")
    
except Exception as e:
    print(f"\n✗ Erro inesperado: {e}")
    
finally:
    print("📍 Posicionando servo em posição segura (90°) e parando...")
    definir_angulo(90, parar_apos=True, tempo_espera=1.0)
    print("🏁 Programa encerrado")