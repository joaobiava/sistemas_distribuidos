import socket
import threading

def receber_msgs(sock):
    while True:
        try:
            msg = sock.recv(1024).decode()
            if not msg:
                print("Conexão encerrada pelo servidor.")
                break
            print(msg)
        except:
            break

def cliente():
    host = "172.31.96.30"
    port = 5000

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((host, port))

    print("Conectado ao servidor de horário!")
    print("Digite BR, UTC, NY, JPN, LDN, UNIVERSAL, BS ou sair para encerrar.")

    # thread separada para ouvir o servidor
    threading.Thread(target=receber_msgs, args=(client_socket,), daemon=True).start()

    while True:
        msg = input(">> ")
        client_socket.send(msg.encode())

        if msg.lower() == "sair":
            break

    client_socket.close()
    print("Conexão encerrada.")

if __name__ == "__main__":
    cliente()
