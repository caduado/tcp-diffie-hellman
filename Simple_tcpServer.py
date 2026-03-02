from socket import *
from encryption.cifra_de_cesar import encriptar, decriptar
from encryption.diffie_hellman import (
    public_key,
    shared_secret,
    generate_private_key,
    derive_shift,
    checa_primo,
)

def realizar_handshake(conn):
    print("Iniciando protocolo Diffie-Hellman...\n")

    # Escolha dos parâmetros públicos
    p = p = 7919  # Primo grande
    g = 5           # Gerador

    # Validação do primo
    if not checa_primo(p):
        print("Erro: valor de p não é primo!")
        conn.close()
        exit()

    # Chave privada do servidor
    priv_servidor = generate_private_key(p)

    # Chave pública do servidor
    pub_servidor = public_key(g, priv_servidor, p)

    # Envio dos parâmetros públicos
    parametros = f"{p}|{g}|{pub_servidor}"
    conn.send(parametros.encode("utf-8"))

    # Recebimento da chave pública do cliente
    pub_cliente = int(conn.recv(65000).decode("utf-8"))

    # Cálculo do segredo compartilhado
    segredo = shared_secret(pub_cliente, priv_servidor, p)

    # Derivação da chave da cifra
    deslocamento = derive_shift(segredo)

    print("Handshake concluído com sucesso!")
    print(f"Segredo compartilhado: {segredo}")
    print(f"Shift derivado: {deslocamento}\n")

    return deslocamento


# ================== SERVIDOR ==================

serverPort = 1300
serverSocket = socket(AF_INET, SOCK_STREAM)
serverSocket.bind(("", serverPort))
serverSocket.listen(1)

print("Servidor TCP aguardando conexão...\n")

connectionSocket, addr = serverSocket.accept()
print(f"Conexão estabelecida com {addr}\n")

# Executa handshake
shift = realizar_handshake(connectionSocket)

# Loop principal
while True:
    dados = connectionSocket.recv(65000).decode("utf-8")

    if dados.lower() == "exit":
        print("Cliente encerrou a conexão.")
        break

    mensagem_decifrada = decriptar(dados, shift)
    print(f"Recebido criptografado: {dados}")
    print(f"Decifrado: {mensagem_decifrada}")

    resposta = mensagem_decifrada.upper()
    resposta_criptografada = encriptar(resposta, shift)

    connectionSocket.send(resposta_criptografada.encode("utf-8"))

connectionSocket.close()
serverSocket.close()