# BC250 Control Center

Configure, ajuste e monitore o AMD BC-250 no Linux a partir do desktop, terminal ou navegador da web.

Veja [o que mudou na versão 2.0.0](../releases/2.0.0.md).

Abrange o regulador de GPU, ajuste de CPU, unidades de computação, ventiladores, memória, mídia de atualização de BIOS, upscaling e preparação do sistema para as distribuições suportadas. As interfaces compartilham serviços de aplicação, limites de hardware e auxiliares privilegiados. Um plugin Decky opcional traz os controles diários para o modo de jogo do Steam.

<p align="center">
  <a href="https://movacx.github.io/bc250-control-center/gallery/#dashboard"><img src="../../assets/screenshots/demo.gif" alt="BC250 Control Center: desktop, mobile, TUI and Decky" width="100%"></a>
</p>

<p align="center">
  <a href="../../README.md"><img src="https://img.shields.io/badge/English-238636?style=for-the-badge" alt="Read in English"></a>
  <a href="README.es.md"><img src="https://img.shields.io/badge/Espa%C3%B1ol-1f6feb?style=for-the-badge" alt="Leer en español"></a>
  <a href="README.pt-BR.md"><img src="https://img.shields.io/badge/Portugu%C3%AAs-8250df?style=for-the-badge" alt="Ler em português"></a>
  <a href="README.ru.md"><img src="https://img.shields.io/badge/%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-bb2f7b?style=for-the-badge" alt="Читать на русском"></a>
  <a href="README.uk.md"><img src="https://img.shields.io/badge/%D0%A3%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%B0-0969da?style=for-the-badge" alt="Читати українською"></a>
  <a href="README.de.md"><img src="https://img.shields.io/badge/Deutsch-57606a?style=for-the-badge" alt="Auf Deutsch lesen"></a>
  <a href="README.fr.md"><img src="https://img.shields.io/badge/Fran%C3%A7ais-c9510c?style=for-the-badge" alt="Lire en français"></a>
  <a href="README.pl.md"><img src="https://img.shields.io/badge/Polski-0a7d6c?style=for-the-badge" alt="Czytaj po polsku"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/%E4%B8%AD%E6%96%87-9a6700?style=for-the-badge" alt="阅读中文说明"></a>
  <a href="README.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-0550ae?style=for-the-badge" alt="日本語で読む"></a>
</p>

<p align="center">
  <a href="https://ko-fi.com/movacx"><img src="https://img.shields.io/badge/Ko--fi-Donate-ff5e5b?style=for-the-badge&logo=kofi&logoColor=white" alt="Donate on Ko-fi"></a>
</p>

## Escolha sua interface

| Interface | Mais adequado para | Lançamento |
| --- | --- | --- |
| **Desktop · PyQt6** | Configuração, ajuste, diagnóstico e administração local | `bc250-control-center` |
| **TUI · maldições** | Um terminal, sessão Linux TTY ou SSH, sem necessidade de área de trabalho gráfica | `bc250-control-center-tui` |
| **Web · Multiplataforma Kotlin** | Um navegador no seu telefone, tablet ou computador na mesma rede local | `bc250-control-center web setup` e, em seguida, abra o endereço exibido ou emparelhe o QR |
| **Android** | A interface do telefone em um aplicativo que lembra seu quadro e sessão | Abra o APK e emparelhe-o com o serviço web da placa |
| **Decky · Acesso rápido** | Painel de acesso rápido do modo de jogo Steam para controles diários e monitoramento ao vivo | Instale em **Dashboard › Decky** e abra o menu Acesso rápido (`...`) |

O pacote desktop inclui TUI e acesso à web, mas nenhum deles precisa do desktop
janela para permanecer aberta. Você também pode instalar [apenas a TUI](#terminal-mode) ou
[somente acesso web](#web-interface), sem PyQt6 ou sessão gráfica. Android
e navegadores móveis se conectam a esse serviço web separado; a diretoria faz o
trabalho de hardware.

## Recursos

- Painel com CPU, GPU, resfriamento, carga por núcleo, temperatura GDDR6 por chip, BIOS instalado e barramentos de alimentação (usando o driver de kernel `bc250_vrm` quando disponível, com o daemon de telemetria modificado por I²C opcional como substituto)
- Gráficos de desempenho para CPU, GPU, VRAM, RAM, disco e rede, com visualização de sensor e exportação CSV
- Gerenciamento do governador GPU (Ciano, com Oberon como alternativa), faixas de frequência seguras e laboratório de tensão
- Ajuste de CPU através do SMU, teste de estabilidade e desbloqueio de núcleo opcional
- Unidades de Computação: diagnóstico de roteamento e registro, com estado ativo e de inicialização reportados separadamente; unidades disponíveis dependem da placa
Controle de ventilador: PWM manual, curvas de temperatura, perfis persistentes ou transferência para CoolerControl, fancontrol ou fan2go
- Memória: tamanho VRAM, ZRAM, ZSWAP e swap
- Criação de USB de atualização de BIOS (Menu Chipset P3.00, MeiMeiDXE v3, P5.00, P3.00, P2.00) com todos os arquivos verificados
- Upscaling por jogo: FSR4 INT8 através de OptiScaler Client e HelixSR, com backup e restauração de arquivos de jogo
- Preparação do sistema por distribuição, executada em terminal integrado
- Correções de compatibilidade para GFX1013, computação assíncrona, ACPI e Mesa; Dolby Digital 5.1 sobre HDMI; Controle de TV via HDMI-CEC
- Relatórios de problemas no aplicativo com códigos de erro, códigos de origem e erros brutos anexados
- 30 idiomas, temas claros e escuros, escala de UI, temperaturas em °C ou °F e navegação pelo controlador
- Interface de terminal com navegação por teclado, suporte para mouse, telemetria ao vivo e console de operação integrado
- Interface web HTTPS de rede local com layouts móveis, emparelhamento de QR e permissões de hardware por dispositivo

## Distribuições suportadas

-Arch Linux, CachyOS, Manjaro
- Fedora, Nobara
- Bazzite e outras variantes do Fedora Atomic
-SteamOS (beta)
-Ubuntu, Linux Mint, Debian 13

É necessário Python 3.11 ou mais recente. Outras distribuições, incluindo sistemas OpenRC, são detectadas e tratadas sempre que possível, mas não são testadas em todas as versões.

## Instalação

### AUR (Arch Linux, CachyOS, Artix/OpenRC, SteamOS)

Para Arch Linux, CachyOS, distribuições OpenRC baseadas em Arch (como Artix) e SteamOS:

```bash
yay -S bc250-control-center-git
```

### Pacotes de lançamento (Bazzite / Fedora Atomic)

Baixe o pacote `.rpm` para sua distribuição na [versão mais recente](https://github.com/movacx/bc250-control-center/releases/latest).

Bazzite e Fedora Atomic (é necessária uma reinicialização):

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

###SteamOS

O SteamOS mantém a partição do sistema somente leitura, portanto o pacote só pode ser instalado enquanto a proteção estiver desativada. Abra o Konsole no modo Desktop e execute:

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-x86_64.pkg.tar.zst
sudo steamos-readonly enable
```

As linhas `pacman-key` e `pacman -Syy` atualizam o chaveiro e os bancos de dados do pacote, que são redefinidos por uma atualização do SteamOS. Se você ainda não definiu uma senha para o usuário `deck`, execute `passwd` primeiro. Após uma atualização do SteamOS, **Reinstalar o BC250 Control Center** no menu Modo Desktop executa estas etapas para você.

## Primeiros passos

1. **Primeira execução:** selecione seu idioma, unidade de temperatura (°C ou °F) e tema e revise a configuração de dependência opcional.
2. **Visita guiada:** veja o que cada módulo lê e altera no quadro.
3. **Prepare o sistema BC250:** execute o fluxo de trabalho de preparação do Dashboard para instalar as ferramentas necessárias para sua distribuição dentro do terminal integrado.
4. **Verifique antes de aplicar:** leia a linha de status de cada módulo antes de alterar relógios, tensões, argumentos de inicialização ou serviços.

## Modo terminal

![Interface do terminal: painel, ajuste de CPU, unidades de computação, governador de GPU, controle de ventilador, desempenho e compatibilidade](../../assets/screenshots/tui/demo-tui.gif)

A TUI é executada em um emulador de terminal, um Linux TTY ou uma sessão SSH. Ele compartilha
os controles de hardware e serviços de monitoramento do aplicativo de desktop. Pitão
3.11 ou mais recente, `curses` e `psutil` são obrigatórios; PyQt6 não é.

### Com o aplicativo de desktop instalado

O pacote regular inclui o TUI. Comece com:

```bash
bc250-control-center-tui
```

### Instalação somente terminal

Clone o repositório e execute o instalador como seu usuário normal:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-tui.sh
```

O instalador coloca o aplicativo em `~/.local` e verifica seu Python
dependências. Ele solicita autorização do administrador para instalar arquivos ausentes
pacotes e auxiliares de hardware protegidos. Não instala PyQt6 ou desktop
lançador. No Bazzite/Fedora Atomic, este script ignora a instalação do auxiliar do sistema;
os auxiliares devem ser instalados através do RPM com `rpm-ostree`, seguido de reinicialização.

Inicie a interface:

```bash
~/.local/bin/bc250-control-center-tui
```

Se `~/.local/bin` já estiver em seu `PATH`, use `bc250-control-center-tui`.
Para atualizar uma instalação de origem, execute `git pull --ff-only` no mesmo checkout
e execute novamente o instalador. Para removê-lo:

```bash
bash tools/install-tui.sh --uninstall
```

As operações exibem seus resultados no console integrado. Administrador
as senhas são inseridas lá quando solicitadas; `Ctrl+C` interrompe a execução
comando. O console retém o resultado e a localização do log após a conclusão.

Para abrir uma página específica ou usar saída monocromática:

```bash
bc250-control-center-tui --page gpu --theme mono
```

Para SSH, a placa deve ter um servidor SSH habilitado e acessível:

```bash
ssh -t user@board-ip bc250-control-center-tui
```

Substitua `user` e `board-ip` pela conta e endereço Linux da placa.

##Plugin Decky

![Acesso rápido ao Decky: menu, GPU, voltagem, CPU, ventiladores, unidades de computação, memória, parâmetros de inicialização, monitoramento, perfis por jogo e suspensão](../../assets/screenshots/decky/demo-decky.gif)

BC250 Quick Access é um painel opcional para o menu de acesso rápido no modo de jogo do Steam. Ele fornece monitoramento ao vivo, GPU, unidade de computação, CPU, ventilador, memória, parâmetro de inicialização (incluindo `nvme.poll_queues=1`, desativação de UMA dinâmica e SMT ao vivo) e controles de suspensão nativos, perfis de GPU/ventilador/comunidade por jogo, relatórios de erros integrados e um seletor manual de idioma em **Configurações › Aparência** (juntamente com a detecção automática de idioma do Steam). A configuração avançada permanece no aplicativo de desktop.

Instale-o na seção **Decky** do Dashboard. Decky Loader também está instalado se estiver faltando; nada mais no aplicativo instala o Decky. Consulte o [README do plug-in](../../apps/decky/README.md) para obter detalhes.

##Interface web

![Painel da Web em um navegador de desktop](../../assets/screenshots/web/web-dashboard.png)

### Instale e inicie

Clone o repositório e execute o instalador somente web como seu usuário normal:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-web.sh
```

Isso prepara o acesso à web sem PyQt6 ou desktop gráfico e imprime o
endereço local, chave de acesso e QR de emparelhamento. O servidor web é executado separadamente do
a janela da área de trabalho.

Inicie, inspecione ou interrompa o serviço web a qualquer momento:

```bash
# Start or reconfigure web access
bc250-control-center web setup

# Show the current address, access key and status
bc250-control-center web status
```

Para remover uma instalação somente web:

```bash
bash tools/install-web.sh --uninstall
```

### Conecte-se de outro dispositivo

Abra **Acesso remoto** no aplicativo de desktop ou TUI, inicie o acesso pela Web e ative
**Acessível pela rede local** para conexão de outro dispositivo. Escolha o
endereço mostrado lá ou escaneie seu QR visível. Mantenha o nome local e o numérico
IP disponível: a resolução do nome depende do cliente e da rede.

### Emparelhamento e permissões

Digitalize o QR mostrado no quadro para emparelhar um telefone ou digite a **chave de acesso remoto**
mostrado ao lado do status em um navegador em um computador. De qualquer forma, o dispositivo fica
controle de hardware e permanece conectado. O QR funciona uma vez e se renova sozinho; o
a chave permanece a mesma até você substituí-la, portanto, mantenha-a privada: qualquer pessoa que a tenha
sua rede obtém controle de hardware. O controle de hardware é separado do Linux
senha de administrador exigida por operações privilegiadas. **Desconectar** assina um
dispositivo, mas apenas **Nova chave de acesso** impede alguém que conheça a chave
fazendo login novamente e desconecta todos os dispositivos.

A interface da web expõe Painel, CPU, Unidades de Computação, GPU, Tensão
laboratório, Ventiladores, Memória e swap, Parâmetros de inicialização (tabela unificada de 4 colunas),
Desempenho, caixa preta e configurações. O desempenho inclui CPU, GPU, memória,
históricos de disco, rede e sensores individuais. Temas e idioma são salvos
por navegador.

### HTTPS na sua rede local

O acesso à LAN usa HTTPS. Cada instalação cria uma autoridade de certificação local;
os navegadores podem avisar até que seu certificado público seja confiável nesse dispositivo.
Compare a impressão digital exibida antes de confiar nela. Com o acesso à LAN desativado,
apenas a própria placa pode se conectar por meio de loopback. O aplicativo não
abra portas do roteador ou configure um túnel público.

Os usuários não precisam do Node.js: os pacotes enviam os ativos da web criados.

## Documentação

- [Índice de documentação](../README.md) — visão geral de todos os guias e referências de hardware externo
- [Guia do usuário](../USER_GUIDE.md) — Pré-requisitos de BIOS, dimensionamento UMA, suporte de distribuição, governadores, sensores, sono nativo, parâmetros de inicialização, Decky e Web
- [Compatibilidade e recuperação do SteamOS](../STEAMOS_COMPATIBILITY.md) — Cabeçalhos de kernel Neptune/`nofrl`, limites do Real Toolkit e recuperação de slot
- [Erros conhecidos (espanhol)](../errors/README.md) — códigos de erro pesquisáveis (`BC250-AREA-NNN`) e correções específicas da distribuição
- [Arquitetura](../ARCHITECTURE.md) — limites de camada, `bc250d` daemon IPC e auxiliares de root
- [Guia de desenvolvimento](../DEVELOPMENT.md) — testes, contrato privilegiado, compilações web Kotlin/WASM, pacote Decky e verificações de localização
- [Política de segurança](../SECURITY.md) — limites de privilégios e relatórios de vulnerabilidades privadas

## aplicativo Android

O aplicativo Android usa o mesmo layout de telefone da web móvel: Dashboard, CPU,
unidades de computação, GPU, compatibilidade, memória e swap, drivers e desempenho.
Inicie o acesso à web no BC-250, conecte o telefone à mesma rede e emparelhe
com o QR ou endereço exibido. O aplicativo lembra a sessão e verifica o
certificado do conselho. A janela da área de trabalho pode permanecer fechada.

Baixe o APK dos anexos de lançamento e permita que seu telefone instale
quando o Android pergunta. A instalação do APK instala apenas o cliente do telefone; preparar
acesso à web no BC-250 separadamente usando as etapas acima. Mantenha os dois dispositivos ligados
a mesma rede local. Se o Android relatar um conflito de assinatura com um desenvolvedor
APK, desinstale essa cópia de desenvolvimento antes de instalar o APK de lançamento.

![Painel móvel e controles de hardware](../../assets/screenshots/mobile/mobile-interface.png)

## Relatando problemas

As janelas de erro mostram um código de diagnóstico (por exemplo `BC250-UPSCALE-001`), um código de origem que identifica a função onde ocorreu o erro (por exemplo `GPU-0142`) e o erro bruto com seu rastreamento.

Use **Informar este problema** na janela de erro ou **Configurações › Diagnóstico › Enviar um relatório**. O formulário de relatório abre dentro do aplicativo com os códigos, o erro bruto, as especificações do sistema e os erros recentes preenchidos. Você pode revisar tudo antes de enviar; os caminhos do diretório inicial são substituídos por `~`. Caso o formulário não possa ser enviado, ele será aberto no navegador com suas respostas mantidas. O formulário também está disponível [na web](https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform).

O relatório também anexa um diagnóstico de hardware, coletado sem root em cada distribuição: kernel e cabeçalhos, módulos de sensores carregados e suas mensagens de kernel (NCT6687, amdgpu), leituras de hwmon e `sensors`, GPU e linhas de falha do log do kernel, como a inicialização anterior terminou (desligamento limpo ou reinicialização abrupta), status de `bc250-native-sleep`, serviços, pacotes e o final do último log de fluxo de trabalho. Quando o log do kernel é fechado para o seu usuário, a área de trabalho solicita a senha uma vez através do polkit. Relatórios muito grandes para o formulário são cortados automaticamente, com as partes menos importantes primeiro; **Abrir no navegador** ainda copia o texto completo.

Para ler tudo o que um relatório anexa antes de enviá-lo, abra **Configurações › Diagnóstico › Ver diagnóstico completo**: cada seção (kernel, inicialização anterior, caixa preta, sensores, GPU, serviços, configuração, pacotes, logs) é expansível, classificada em guias, pesquisável e pode ser copiada ou salva como um arquivo. O terminal imprime o mesmo com `bc250-control-center-cli diagnose --full`.

**Configurações › Sobre › Suporte › Erros conhecidos** abre um manual off-line com guias pesquisáveis e um seletor de módulo. Cada artigo usa sua distribuição detectada. Ele apresenta a solução como texto e comandos copiáveis, com notas do desenvolvedor em uma guia separada. As janelas de erro correspondentes vinculam ao artigo relevante. O manual nunca executa comandos automaticamente.

Problemas no GitHub também são bem-vindos. Inclua sua distribuição, versão do kernel e a saída do terminal.

Consulte a [política de segurança](../SECURITY.md) para relatórios de vulnerabilidades privadas.

## Segurança

Overclocking, desbloqueio de unidades de computação, alteração do controle do ventilador e atualização do BIOS podem tornar o sistema instável, causar perda de dados ou danificar a placa. Altere uma configuração de cada vez e encontre uma forma de revertê-la. As verificações do aplicativo detectam erros comuns, mas não são uma garantia.

## Créditos

Este projeto baseia-se no trabalho da comunidade BC-250. Os projetos abaixo pertencem aos seus autores; o aplicativo os integra por meio de fluxos de trabalho revisados ​​e fixados. As licenças e o escopo de cada integração estão listados nos [avisos de terceiros](../THIRD_PARTY_NOTICES.md).

**GPU**
- [ciano-skillfish-governador](https://github.com/filippor/cyan-skillfish-governor/tree/smu): governador GPU
- [Governador de Oberon](https://gitlab.com/mothenjoyer69/oberon-governor): governador alternativo
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) e [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos): kernel e Mesa/RADV para GFX1013
- [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250): kernel e Mesa/RADV para Arch e CachyOS
- [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite): computação assíncrona no Bazzite 44, com patches RADV também criados para Arch, CachyOS e Fedora no kernel 7.2 ou mais recente

**Aumento de escala**
- [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) e [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork): Cliente OptiScaler, FSR4 por jogo
- [HelixSR](https://github.com/lonewolf0622/HelixSR): reconstrução DLSS Modelo E em jogos FSR 3.1

**CPU e Unidades de Computação**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc): detecção e ajuste de CPU através do SMU
- [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) e [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock): desbloqueio principal
- [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix): Estados de desempenho da CPU por meio de ACPI
- [bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide): guia comunitário para resfriamento, firmware e diagnóstico
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager), [bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) e [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock): unidades de computação

**Sensores, memória e ventiladores**
- [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry): Telemetria VRM e as fotos utilizadas no guia I2C
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms): módulo de kernel de telemetria ferroviária VRM (`bc250_vrm`, DKMS)
- [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms): módulo de kernel de temperatura do chip GDDR6 (`bc250_memory`, DKMS)
- [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature): carga útil e leitor de SMU de temperatura GDDR6
- [bc250_memcfg](https://github.com/fanoush/bc250_memcfg): tamanho VRAM através de CMOS
- [nct6687d](https://github.com/Fred78290/nct6687d): Sensores NCT e ventilador PWM
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec): cecd, daemon HDMI-CEC da Valve

**Gerenciamento de energia**
- [bc250-native-sleep](https://github.com/movacx/bc250-native-sleep): suspensão ACPI S3 nativa, hibernação S4, Quick Pause e ativação USB S5

**Firmware**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios): estoque P3.00 e BIOS do menu do chipset
- [AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script): UEFI Shell e MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250): espelho do kit de atualização da ASRock (P2.00 e P5.00)
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo): logotipo de inicialização personalizado

**Projetos relacionados** (não usados pelo aplicativo; licenças conforme relatadas pelo GitHub)
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite) (GPL-3.0): conjunto de configuração Bazzite
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) e [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm): pesquisa de codificação de vídeo VCN e um driver aberto do Windows (sem licença declarada; somente vinculado)

### Integração MastaG BC-250 (`linux-cachyos-bc250`)

No Arch Linux e CachyOS (nunca habilitado no Manjaro), o BC250 Control Center integra o repositório [MastaG's `linux-cachyos-bc250`](https://github.com/MastaG/linux-cachyos-bc250) como uma opção explícita e opcional. Todos os pacotes são construídos e hospedados pela MastaG; O Control Center configura apenas a URL do repositório verificado (`SigLevel = Optional TrustAll`) e executa `pacman` com verificações de dependência:

- **Kernels e cabeçalhos:** `stable`, `rc` e `bore` Variantes BC-250 com computação assíncrona GFX1013 e correções integradas (o kernel padrão do CachyOS permanece instalado como um substituto de inicialização).
- **Gráficos e Proton:** pacotes BC-250 Mesa/RADV correspondentes e versões opcionais do Proton BC-250 (`proton-cachyos-native-bc250`, `protonge-latest-bc250`, `proton-cachyos-slr-bc250`), além de predefinições por jogo do Proton MastaG.
- **Parâmetros de inicialização do kernel:** controles dedicados para `amdgpu.bc250_cc_write_mode=3` (desbloqueio de 40 CU), `amdgpu.bc250_dynamic_uma=1`, `amdgpu.bc250_hdmi21=0`, `amdgpu.cs_relink_ms=0`, peculiaridades de CH7218/DSC, `amdgpu.bc250_cc_wgp_mask` e `amdgpu.bc250_hdr10plus_vsif`.
- **`pahole` verificação de dependência:** em **Configurações adicionais › Compatibilidade**, a linha da pilha gráfica BC-250 verifica se os cabeçalhos do kernel LTO precisam do `pahole` corrigido do CachyOS. Se estiver faltando, **Prepare dependências** compila e instala antes de tentar novamente a instalação do kernel.

## Estrutura do projeto

```text
bc250-control-center/
├── daemon/                   Rust hardware broker and telemetry
├── sdk/bc250cc/              Application services, domain and system adapters
├── sdk/contract/             Shared privileged contract
├── apps/                     Desktop, terminal, web, CLI and Decky interfaces
├── platform/                 System units, Polkit, distro scripts and helpers
├── packaging/                Arch, RPM and Debian package builders
├── tools/                    Installers, launchers, development and QA utilities
├── cloud/                    Cloudflare report endpoint
├── assets/                   Icons, screenshots and gallery
├── docs/                     Documentation and third-party notices
└── tests/                    Unit, integration and packaging checks
```

Consulte o [índice da documentação](../README.md), [guia do usuário](../USER_GUIDE.md),
[arquitetura](../ARCHITECTURE.md), [guia de desenvolvimento](../DEVELOPMENT.md),
e [frontends](../../apps/README.md) para configuração, limites de camada e comandos de desenvolvimento.
