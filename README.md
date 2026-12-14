# PyMediaDownloader

Aplicativo prático para download de vídeos e áudios, com interface gráfica desenvolvida inteiramente em Python.

---

## 📌 Sobre o Projeto

O PyMediaDownloader foi criado como um projeto de aprendizado para explorar o desenvolvimento de interfaces gráficas em Python. Foi minha primeira experiência criando uma aplicação com interface visual, saindo dos programas executados apenas pelo terminal.

O projeto utiliza o `yt-dlp` no backend para realizar os downloads, oferecendo uma experiência simples para o usuário final através da interface.

---

## ⚙️ Funcionalidades

* Download de vídeos (MP4) de 144p até 8K (4320p)
* Download de áudios (MP3) de 48kbps até 256kbps
* Fila de downloads com até 3 downloads simultâneos
* Janela "Lista de downloads" com status de cada item (aguardando, baixando, concluído ou erro)
* Remoção de itens da fila e limpeza dos concluídos
* Interface gráfica simples e intuitiva (Tkinter)
* Execução em segundo plano (sem travar a interface)
* Memória de preferências (`config.json` salva automaticamente as configurações)

---

## 🧠 Tecnologias Utilizadas

* Python 3
* Tkinter (interface gráfica)
* yt-dlp (motor de download)
* FFmpeg (conversão de áudio e junção de vídeo e áudio)
* threading (execução em segundo plano)
* subprocess (execução de comandos externos)
* json (salvar configurações)

---

## 📁 Estrutura do Projeto

```
PyDownloader/
├── ffmpeg/                  # FFmpeg local (você cria esta pasta)
│   ├── ffmpeg.exe
│   └── ffprobe.exe
├── src/
│   ├── main.py              # ponto de entrada
│   ├── config/              # configurações e opções de qualidade
│   ├── core/                # downloader e gerenciador da fila
│   ├── interface/           # janelas (principal e lista de downloads)
│   └── utils/               # localização do FFmpeg e do yt-dlp
├── tests/
├── instalar.bat
├── requirements.txt
└── README.md
```

---

## 🚀 Instalação

### Opção 1: Instalação automática (Windows)

O projeto inclui o `instalar.bat`, que verifica e instala as dependências automaticamente.

1. Baixe ou clone o repositório.
2. Entre na pasta do PyMediaDownloader.
3. Execute o arquivo `instalar.bat`.
4. Confirme a instalação quando solicitado.
5. Ao finalizar, escolha se deseja iniciar o aplicativo.

**Requisitos:** Windows 10 ou 11 com o gerenciador de pacotes `winget` disponível.

---

### Opção 2: Instalação manual (Windows)

#### 1. Instalar o Python

Abra o PowerShell como administrador e execute:

```powershell
winget install Python.Python.3.12
```

#### 2. Instalar o yt-dlp

```powershell
python -m pip install -U yt-dlp
```

Ou, usando o arquivo de dependências do projeto:

```powershell
python -m pip install -r requirements.txt
```

#### 3. Instalar o FFmpeg

O FFmpeg é necessário para converter áudios para MP3 e juntar áudio e vídeo em um único MP4. Veja a seção **"Como instalar o FFmpeg"** logo abaixo.

---

### Opção 3: Instalação manual (Linux)

#### 1. Instalar Python, pip e Tkinter

Em distribuições baseadas em Debian ou Ubuntu:

```bash
sudo apt update
sudo apt install python3 python3-pip python3-tk python3-venv
```

#### 2. Instalar o yt-dlp

Recomenda-se um ambiente virtual, para não modificar os pacotes Python do sistema. Dentro da pasta do projeto:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip yt-dlp
```

#### 3. Instalar o FFmpeg

```bash
sudo apt install ffmpeg
```

No Linux, o programa encontra o FFmpeg automaticamente pelo `PATH`, então não é preciso criar a pasta `ffmpeg/`.

**Observação:** os comandos acima são para distribuições baseadas em Debian ou Ubuntu, como o Linux Mint. Outras distribuições usam gerenciadores de pacotes diferentes.

---

## 🎞️ Como instalar o FFmpeg

O programa procura o FFmpeg nesta ordem:

1. `ffmpeg/ffmpeg.exe` dentro da pasta do projeto
2. O `PATH` do sistema (instalado com `winget`, `apt`, etc.)

Escolha **um** dos métodos abaixo.

### Método A: FFmpeg dentro da pasta do projeto (Windows)

Não exige instalação no sistema nem permissão de administrador, e o projeto fica portátil.

#### A1. Automático (PowerShell)

Abra o PowerShell **na pasta do projeto** e execute:

```powershell
Invoke-WebRequest -Uri "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip" -OutFile ffmpeg.zip
Expand-Archive ffmpeg.zip -DestinationPath ffmpeg_tmp

New-Item -ItemType Directory -Force ffmpeg | Out-Null
Copy-Item ffmpeg_tmp\*\bin\ffmpeg.exe ffmpeg\
Copy-Item ffmpeg_tmp\*\bin\ffprobe.exe ffmpeg\

Remove-Item ffmpeg.zip, ffmpeg_tmp -Recurse -Force
```

#### A2. Manual

1. Acesse https://www.gyan.dev/ffmpeg/builds/ e baixe o **ffmpeg-release-essentials.zip**.
2. Extraia o arquivo `.zip`.
3. Abra a pasta extraída e entre na subpasta `bin`.
4. Na raiz do projeto, crie uma pasta chamada `ffmpeg`.
5. Copie `ffmpeg.exe` e `ffprobe.exe` da pasta `bin` para dentro de `ffmpeg/`.

A estrutura final deve ser:

```
PyDownloader/
└── ffmpeg/
    ├── ffmpeg.exe
    └── ffprobe.exe
```

> ⚠️ Os dois arquivos precisam estar **diretamente** em `ffmpeg/`, sem a subpasta `bin`. O `ffprobe.exe` também é necessário, pois algumas conversões falham sem ele.

#### Teste

```powershell
.\ffmpeg\ffmpeg.exe -version
```

Se aparecer a versão do FFmpeg, está pronto.

### Método B: FFmpeg instalado no sistema (Windows)

```powershell
winget install Gyan.FFmpeg
```

Depois, **feche e abra o terminal novamente** (e o VS Code, se estiver usando), para o `PATH` ser atualizado. Teste com:

```powershell
ffmpeg -version
```

### Método C: Linux

```bash
sudo apt install ffmpeg
```

### Erro "O FFmpeg não foi encontrado"

* Confira se `ffmpeg.exe` está em `ffmpeg/`, e não em `ffmpeg/bin/`.
* Confira se o nome da pasta é exatamente `ffmpeg` (minúsculo), na **raiz** do projeto.
* Se usou o `winget`, reabra o terminal.
* Teste `ffmpeg -version` no terminal.

---

## ▶️ Executando o Programa

Na raiz do projeto, execute:

```bash
python -m src.main
```

> Use sempre `python -m src.main`, a partir da raiz. Rodar `python src/main.py` causa o erro `No module named 'src'`.

---

## 📝 Como Utilizar

1. Cole o link do vídeo ou música.
2. Escolha o formato:
   * MP4 (Vídeo)
   * MP3 (Áudio)
3. Escolha a qualidade desejada.
4. Se quiser, clique em **Alterar Pasta** para escolher onde salvar.
5. Clique em **Adicionar à fila**. Repita para quantos links quiser.
6. Clique em **Lista de downloads** para acompanhar o andamento.
7. Clique em **Pasta download** para abrir a pasta com os arquivos.

---

## 🔧 Solução de problemas

| Erro | Causa | Solução |
|---|---|---|
| `No module named 'src'` | Executou `python src/main.py` | Use `python -m src.main` na raiz do projeto |
| `O FFmpeg não foi encontrado` | FFmpeg ausente | Veja "Como instalar o FFmpeg" |
| `No module named yt_dlp` | yt-dlp não instalado | `python -m pip install -U yt-dlp` |
| Download falha de repente | yt-dlp desatualizado | `python -m pip install -U yt-dlp` |

---

## 🖥️ Sistemas Suportados

* Windows 10 ✔
* Windows 11 ✔ (testado)
* Linux ✔ (o botão "Pasta download" usa um recurso exclusivo do Windows e pode não funcionar)
* macOS ⚠ (não testado)

---

## ⚠️ Aviso Legal

Este projeto foi desenvolvido apenas para fins educacionais.

O usuário é responsável por garantir que o uso do software esteja de acordo com os direitos autorais e os termos das plataformas utilizadas, e o autor não se responsabiliza por qualquer uso indevido, danos, perda de dados ou violação de termos de serviço resultantes do uso deste software.

---

## 👨‍💻 Autor

Desenvolvido por **Guilherme (Guiboom)**