# Torrent Management

Interface web local para enviar magnet links ao qBittorrent em um computador Windows.

## Requisitos

- Windows
- Python 3 no `PATH`
- qBittorrent instalado em `C:\Program Files\qBittorrent\qbittorrent.exe`
- Celular e computador na mesma rede local

## Como Rodar

No Windows, abra o terminal nesta pasta e rode:

```bat
run.bat
```

O servidor sobe na porta `8080` e escuta em todas as interfaces de rede:

```text
http://localhost:8080
http://IP_DO_COMPUTADOR:8080
```

No celular, acesse:

```text
http://IP_DO_COMPUTADOR:8080
```

## Inicializar Com O Windows

Execute uma vez:

```bat
install-startup-task.bat
```

Isso cria uma tarefa chamada `Torrent Management` no Agendador de Tarefas do Windows, executada quando o usuario fizer login.

Para remover:

```bat
uninstall-startup-task.bat
```

## Firewall

Se o celular nao conseguir acessar `http://IP_DO_COMPUTADOR:8080`, libere a porta `8080` no Firewall do Windows para rede privada.

## API

Endpoint:

```http
POST /api/torrents
Content-Type: application/json
```

Body:

```json
{
  "magnet": "magnet:?xt=urn:btih:SEU_HASH_AQUI"
}
```

Resposta de sucesso:

```json
{
  "ok": true,
  "message": "Torrent sent to qBittorrent"
}
```

## Observacao De Seguranca

Este projeto nao usa senha. Qualquer aparelho na mesma rede que acesse a URL podera enviar magnet links ao qBittorrent.
