import socket
import datetime
import pytz
import threading
import sys

clientes = []
server_socket = None
rodando = True

comandos = {
    "BR": ("Horário Brasil", "America/Sao_Paulo"),
    "UTC": ("Horário UTC", "UTC"),
    "NY": ("Horário Nova York", "America/New_York"),
    "LDN": ("Horário de London", "Europe/London"),
    "UNIVERSAL": ("Horário universal", "Universal"),
    "JPN": ("Horário do Japão", "Japan"),
    "BS": ("Horário de Buenos Aires", "America/Argentina/Buenos_Aires")
}

def obter_horario(fuso):
    agora = datetime.datetime.now(pytz.timezone(fuso))
    return agora.strftime("%d/%m/%Y %H:%M:%S")

def processar_comando(cmd):
    if not cmd:
        return "nenhum dado recebido"
    
    cmd = cmd.strip().upper()

    if cmd.upper() in comandos:
        descricao, fuso = comandos[cmd]
        return f"{descricao}: {obter_horario(fuso)}"
    else:
        return "Comando inválido. Digite BR, UTC, NY, JPN, LDN, UNIVERSAL, BS ou sair."

def broadcast(msg):
    """Envia a mensagem para todos os clientes conectados"""
    for c in clientes:
        try:
            c.send(msg.encode())
        except:
            pass  # ignora se o cliente já caiu

def atenderCliente(conn, addr):
    print(f"Conexão de {addr}")

    while rodando:
        try:
            data = conn.recv(1024).decode("utf-8")
            if not data:
                break

            if data.lower() == "sair":
                print(f"Cliente {addr} saiu.")
                break

            resposta = processar_comando(data)
            conn.send(resposta.encode())  # responde só para quem pediu

        except (ConnectionResetError, ConnectionAbortedError):
            print(f"Cliente {addr} desconectou de forma inesperada.")
            break
        except Exception as e:
            print(f"Erro na conexão com {addr}: {e}")
            break

    if conn in clientes:
        clientes.remove(conn)
    conn.close()
    print(f"Conexão encerrada com {addr}")

def servidor():
    global server_socket, rodando
    host = "172.31.96.30"
    port = 5000
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((host, port))
    server_socket.listen()
    print(f"Servidor ouvindo em {host}:{port}")

    while rodando:
        try:
            conn, addr = server_socket.accept()
            clientes.append(conn)
            thread = threading.Thread(target=atenderCliente, args=(conn, addr))
            thread.start()
        except OSError:
            break

def comandos_servidor():
    global rodando, server_socket
    while True:
        cmd = input()
        if cmd.lower() == "sair":
            print("Encerrando servidor e todos os clientes...")
            rodando = False
            broadcast("Servidor encerrando conexão.")

            for c in clientes:
                try:
                    c.close()
                except:
                    pass
            clientes.clear()

            if server_socket:
                server_socket.close()

            sys.exit(0)
        else:
            resposta = processar_comando(cmd)
            print(f"Servidor enviou: {resposta}")
            broadcast(f"[Servidor] {resposta}" + "\n")

if __name__ == "__main__":
    t1 = threading.Thread(target=servidor)
    t1.start()
    comandos_servidor()
