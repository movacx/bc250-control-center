# BC250 Control Center

Configure, ajuste e monitore o AMD BC-250 no Linux a partir do desktop, de um terminal ou de um navegador da web.

Ele cobre o governador de GPU, ajuste de CPU, unidades de computação, ventiladores, memória, mídia de atualização de BIOS, upscaling e preparação do sistema para as distribuições suportadas. As interfaces compartilham serviços de aplicação, limites de hardware e auxiliares privilegiados. Um plugin opcional Decky traz os controles diários para o modo de jogo do Steam.

<p align="center">
  <a href="https://movacx.github.io/bc250-control-center/gallery/#dashboard"><img src="../../assets/screenshots/demo.gif" alt="BC250 Control Center: Desktop, celular, TUI e Decky" width="100%"></a>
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

Mais capturas de tela estão na [gallery](https://movacx.github.io/bc250-control-center/gallery/).

## Escolha sua interface

| Interface | Indicada para | Iniciar |
| --- | --- | --- |
| **Desktop · PyQt6** | Configuração, ajustes, diagnóstico e administração local | `bc250-control-center` |
| **TUI · curses** | Terminal, TTY do Linux ou SSH, sem precisar de ambiente gráfico | `bc250-control-center-tui` |
| **Web · Kotlin Multiplatform** | Navegador do celular, tablet ou computador na mesma rede local | `bc250-control-center web setup`; depois abra o endereço ou QR de pareamento exibido |
| **Android** | Interface móvel em um aplicativo que lembra a placa e a sessão | Abra o APK e faça o pareamento com o serviço web da placa |

O pacote desktop inclui a TUI e o acesso web, mas nenhum deles exige que a janela desktop permaneça aberta. Você também pode instalar [somente a TUI](#terminal-mode) ou [somente o acesso web](#web-interface), sem PyQt6 nem sessão gráfica. Android e navegadores móveis se conectam a esse serviço web independente; a placa executa as operações no hardware.

## Recursos

- Painel com CPU, GPU, refrigeração, carga por núcleo, temperatura GDDR6 por chip, BIOS instalada e linhas de alimentação (lidas pelo bc250_vrm ou pela modificação I2C opcional)
- Gráficos de desempenho de CPU, GPU, VRAM, RAM, disco e rede, com visualização de sensores e exportação para CSV
- Gerenciamento do governador da GPU (Cyan, com Oberon como alternativa), faixas de frequência seguras e um laboratório de tensão
- Ajuste da CPU pela SMU, teste de estabilidade e desbloqueio opcional de núcleos
- Unidades de Computação: roteamento e diagnóstico de registro, com estado ativo e de inicialização relatados separadamente; unidades disponíveis dependem da placa
- Controle dos ventiladores: PWM manual, curvas por temperatura, perfis persistentes ou entrega ao CoolerControl, fancontrol ou fan2go
- Memória: tamanho da VRAM, ZRAM, ZSWAP e swap
- Criação de pendrive para atualizar a BIOS (P3.00 Chipset Menu, MeiMeiDXE v3, P5.00, P3.00, P2.00), com todos os arquivos verificados
- Upscaling por jogo: FSR4 INT8 pelo OptiScaler Client e HelixSR, com backup e restauração dos arquivos do jogo
- Preparação do sistema por distribuição, executada em um terminal integrado
- Correções de compatibilidade para GFX1013, async compute, ACPI e Mesa; Dolby Digital 5.1 por HDMI; controle da TV por HDMI-CEC
- Relatórios de problemas dentro do aplicativo, com códigos de erro, códigos de origem e o erro bruto anexado
- 30 idiomas, temas claro e escuro, escala da interface, temperaturas em °C ou °F e navegação por controle
- Interface de terminal com navegação por teclado, suporte para mouse, telemetria ao vivo e console de operação integrado
- Interface web HTTPS de rede local com layouts móveis, emparelhamento de QR e permissões de hardware por dispositivo

## Distribuições compatíveis

- Arch Linux, CachyOS, Manjaro
- Fedora, Nobara
- Bazzite e outras variantes atômicas do Fedora
- SteamOS (beta)
- Ubuntu, Linux Mint, Debian 13

É necessário Python 3.11 ou mais recente. Outras distribuições, incluindo sistemas com OpenRC, são detectadas e tratadas sempre que possível, mas não são testadas em todas as versões.

## Instalação

### AUR

Para Arch Linux, CachyOS e SteamOS:

```bash
yay -S bc250-control-center-git
```

### Pacotes das versões

Baixe o pacote da sua distribuição na [versão mais recente](https://github.com/movacx/bc250-control-center/releases/latest).

Arch Linux, CachyOS, Manjaro:

```bash
sudo pacman -U ./bc250-control-center-*-any.pkg.tar.zst
```

Fedora, Nobara:

```bash
sudo dnf install ./bc250-control-center-*.rpm
```

Bazzite e Fedora Atomic (é preciso reiniciar):

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

Ubuntu, Linux Mint, Debian:

```bash
sudo apt install ./bc250-control-center_*.deb
```

Use `apt install` em vez de `dpkg -i` para que as dependências sejam instaladas. Se um pacote ficou pela metade com `dpkg -i`, execute `sudo apt --fix-broken install`.

### SteamOS

O SteamOS mantém a partição do sistema somente leitura, então o pacote só pode ser instalado com essa proteção desativada. Abra o Konsole no Modo Desktop e execute:

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-any.pkg.tar.zst
sudo steamos-readonly enable
```

As linhas `pacman-key` e `pacman -Syy` atualizam o chaveiro e os bancos de dados de pacotes, que uma atualização do SteamOS redefine. Se você ainda não definiu uma senha para o usuário `deck`, execute `passwd` antes. Depois de uma atualização do SteamOS, **Reinstall BC250 Control Center** no menu do Modo Desktop faz esses passos por você.

## Atualizações

O aplicativo verifica novas versões, mostra o changelog, confere a soma de verificação do pacote e instala a atualização com o gerenciador de pacotes do sistema.

**SteamOS:** uma atualização do sistema do SteamOS remove os pacotes instalados no sistema, incluindo este. Depois de uma atualização do sistema, execute **Reinstall BC250 Control Center** no menu do Modo Desktop e depois rode Prepare BC250 system novamente. O SteamOS pede a senha do usuário `deck`; se você ainda não tiver uma, crie com `passwd`.

**Atualizando a partir da 1.19:** o atualizador da 1.19 não consegue instalar pacotes. Instale a versão atual uma vez manualmente; as seguintes se atualizam sozinhas.

```bash
# Bazzite / Fedora Atomic: replace a layered 1.19 package
sudo rpm-ostree uninstall bc250-control-center --install ./bc250-control-center-*.noarch.rpm
systemctl reboot

# A copy installed with install-local.sh: remove it, then install the package
bash scripts/uninstall-local.sh
```

## Primeiros passos

1. Abra o BC250 Control Center. A tela de primeira execução define idioma, unidade de temperatura (°C ou °F) e aparência e oferece instalar os componentes necessários.
2. Opcionalmente, faça o tour guiado, que explica o que cada módulo altera na placa.
3. No Painel, execute **Prepare BC250 system**. Ele mostra o que será instalado para a sua distribuição e roda no terminal integrado.
4. Leia a linha de status de um módulo antes de aplicar alterações; ela informa o que está pronto e o que falta.

### Dependências do kernel MastaG no Arch e CachyOS

Em **Ajustes adicionais › Compatibilidade**, a linha da pilha gráfica BC-250 verifica se os cabeçalhos do kernel precisam do `pahole` modificado do CachyOS. Se ele estiver ausente, **Preparar dependências** oferece compilar e instalar o pacote revisado do CachyOS. A confirmação explica a atualização dos pacotes do sistema e a compilação do código-fonte. Ao terminar, tente novamente **Atualizar / reparar kernel** ou a instalação de kernel escolhida.

O processo resolve as dependências e verifica se todos os pacotes solicitados estão incluídos antes de instalar. Resolva qualquer dependência ausente antes de continuar com o kernel e seus cabeçalhos.

<a id="terminal-mode"></a>

## Modo terminal

![Painel de terminal redesenhado](../../assets/screenshots/tui-dashboard.png)

A TUI é executada em um emulador de terminal, um TTY Linux ou uma sessão SSH. Ele compartilha os controles de hardware e serviços de monitoramento do aplicativo de desktop. Python 3.11 ou mais recente, `curses` e `psutil` são obrigatórios; PyQt6 não é.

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
bash scripts/install-tui.sh
```

O instalador coloca o aplicativo em `~/.local` e verifica suas dependências do Python. Ele solicita autorização do administrador para instalar pacotes ausentes e auxiliares de hardware protegidos. Ele não instala PyQt6 ou um inicializador de desktop. No Bazzite/Fedora Atomic, este script ignora a instalação do auxiliar do sistema; os helpers devem ser instalados através do RPM com `rpm-ostree`, seguido de uma reinicialização.

Inicie a interface:

```bash
~/.local/bin/bc250-control-center-tui
```

Se `~/.local/bin` já estiver no seu `PATH`, use `bc250-control-center-tui`. Para atualizar uma instalação a partir do código-fonte, execute `git pull --ff-only` no mesmo repositório e rode o instalador novamente. Para desinstalar:

```bash
bash scripts/install-tui.sh --uninstall
```

As operações exibem seus resultados no console integrado. As senhas do administrador são inseridas lá quando solicitadas; `Ctrl+C` interrompe o comando em execução. O console retém o resultado e a localização do log após a conclusão.

Para abrir uma página específica ou usar saída monocromática:

```bash
bc250-control-center-tui --page gpu --theme mono
```

Para SSH, a placa deve ter um servidor SSH habilitado e acessível:

```bash
ssh -t user@board-ip bc250-control-center-tui
```

Substitua `user` e `board-ip` pela conta e endereço Linux da placa.

<a id="web-interface"></a>

## Interface web

![Painel web em um navegador de computador](../../assets/screenshots/web-dashboard.png)

### Instalar e iniciar

Para usar a placa somente pelo navegador, instale a partir da pasta do repositório com:

```bash
bash scripts/install-web.sh
```

Isso prepara o acesso web sem o aplicativo gráfico e mostra o endereço local, a chave e o QR de pareamento. O servidor funciona separadamente da janela desktop. Use `bc250-control-center web setup` para iniciá-lo e `bc250-control-center web status` para consultar os dados da conexão novamente.

### Conectar por outro dispositivo

Abra **Acesso remoto** no aplicativo de desktop ou TUI, inicie o acesso à Web e ative **Acessível pela rede local** para conectar-se a partir de outro dispositivo. Escolha o endereço mostrado lá ou escaneie seu QR visível. Mantenha disponíveis o nome local e o IP numérico: a resolução do nome depende do cliente e da rede.

### Pareamento e permissões

Escaneie o QR mostrado na placa para parear um celular ou digite a **Chave de acesso remoto**, exibida ao lado do status, no navegador de um computador. Em ambos os casos, o dispositivo recebe controle do hardware e mantém a sessão. O QR funciona uma vez e se renova automaticamente; a chave permanece até ser substituída. Mantenha-a em segredo: quem a conhece na sua rede pode controlar o hardware. Essa permissão é independente da senha de administrador do Linux exigida pelas operações protegidas. **Desconectar** encerra a sessão de um dispositivo, mas somente **Nova chave de acesso** impede uma nova conexão com a chave antiga e encerra todas as sessões.

A web fornece Dashboard, CPU, Unidades de Computação, GPU, Laboratório de Tensão, Ventiladores, Desempenho, Caixa Preta e Configurações. O desempenho inclui CPU, GPU, memória, disco, rede e históricos de sensores individuais. Os temas e o idioma são salvos por navegador.

### HTTPS na rede local

O acesso à LAN usa HTTPS. Cada instalação cria uma autoridade de certificação local; os navegadores podem avisar até que seu certificado público seja confiável nesse dispositivo. Compare a impressão digital exibida antes de confiar nela. Com o acesso à LAN desabilitado, apenas a própria placa pode se conectar através de loopback. O aplicativo não abre portas do roteador nem configura um túnel público.

Os usuários não precisam do Node.js: os pacotes enviam os ativos da web criados.

## Aplicativo Android

O aplicativo Android usa o mesmo layout da web móvel: painel, CPU, unidades de computação, GPU, compatibilidade, memória e swap, drivers e desempenho. Inicie o acesso web na BC-250, conecte o celular à mesma rede e faça o pareamento pelo QR ou endereço exibido. O aplicativo lembra a sessão e verifica o certificado da placa. A janela desktop pode permanecer fechada.

Baixe o APK nos anexos da versão e permita a instalação quando o Android solicitar. O APK instala apenas o cliente do celular; prepare o acesso web na BC-250 separadamente seguindo os passos acima. Mantenha ambos os dispositivos na mesma rede local. Se o Android informar um conflito de assinatura com um APK de desenvolvimento, desinstale essa cópia antes de instalar o APK da versão publicada.

![Painel móvel e controles do hardware](../../assets/screenshots/mobile-interface.png)

## Plugin Decky

![Decky Quick Access: GPU, tensão, CPU e unidades de computação](../../assets/screenshots/decky-quick-access.png)

O BC250 Quick Access é um painel opcional para o menu de acesso rápido do Modo Jogo da Steam. Oferece controles de GPU, Unidades de Computação, CPU, ventiladores e VRAM, perfis de GPU e ventiladores por jogo e leituras ao vivo de async compute. A configuração avançada continua no aplicativo de desktop.

Instale-o pela seção **Decky** do Painel. O Decky Loader também é instalado se estiver faltando; nada mais no aplicativo instala o Decky. Veja o [README do plugin](../../integrations/decky/bc250-quick-access/README.md) para mais detalhes.

## Relatando problemas

As janelas de erro mostram um código de diagnóstico (por exemplo, `BC250-UPSCALE-001`), um código de origem que identifica a função onde o erro ocorreu (por exemplo, `GPU-0142`) e o erro bruto com o seu traceback.

Use **Relatar este problema** na janela de erro ou **Configurações › Diagnóstico › Enviar um relatório**. O formulário abre dentro do aplicativo com os códigos, o erro bruto, as especificações do sistema e os erros recentes já preenchidos. Você pode revisar tudo antes de enviar; os caminhos da pasta pessoal são substituídos por `~`. Se o formulário não puder ser enviado, ele abre no navegador com as suas respostas mantidas. O formulário também está [na web](https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform).

O relatório também anexa um diagnóstico de hardware, coletado sem root em todas as distribuições: kernel e cabeçalhos, módulos de sensores carregados e suas mensagens do kernel (NCT6687, amdgpu), leituras de hwmon e `sensors`, linhas de GPU e de falhas do log do kernel, como terminou o boot anterior (desligamento limpo ou reset abrupto), serviços, pacotes e o final do último log de fluxo de trabalho. Quando o log do kernel está fechado para o seu usuário, o desktop pede a senha uma vez pelo polkit. Relatórios grandes demais para o formulário são reduzidos automaticamente, começando pelas partes menos importantes; **Abrir no navegador** continua copiando o texto completo.

Para ler tudo o que um relatório anexa antes de enviá-lo, abra **Configurações › Diagnóstico › Ver diagnóstico completo**: cada seção (kernel, inicialização anterior, caixa preta, sensores, GPU, serviços, configuração, pacotes, logs) é expansível, classificada em guias, pesquisável e pode ser copiada ou salva como um arquivo. O terminal imprime o mesmo com `bc250-control-center-cli diagnose --full`.

**Configurações › Sobre › Suporte › Erros conhecidos** abre um manual offline com guias pesquisáveis e um seletor de módulos. Cada artigo considera a distribuição detectada. Ele apresenta a solução em texto e comandos copiáveis, com notas para desenvolvedores em outra aba. As janelas de erros correspondentes levam ao artigo relevante. O manual nunca executa comandos automaticamente.

Problemas no GitHub também são bem-vindos. Inclua sua distribuição, a versão do kernel e a saída do terminal.

## Segurança

Overclock, desbloqueio de Unidades de Computação, mudança do controle dos ventiladores e gravação de uma BIOS podem deixar o sistema instável, causar perda de dados ou danificar a placa. Mude uma coisa de cada vez e mantenha uma forma de reverter. As verificações do aplicativo pegam erros comuns, mas não são uma garantia.

## Créditos

Este projeto se apoia no trabalho da comunidade BC-250. Os projetos abaixo pertencem aos seus autores; o aplicativo os integra por meio de fluxos revisados e fixados em uma versão específica. Licenças e o alcance de cada integração estão nos [avisos de terceiros](../THIRD_PARTY_NOTICES.md).

**GPU**
- [cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor/tree/smu): governador da GPU
- [Oberon Governor](https://gitlab.com/mothenjoyer69/oberon-governor): governador alternativo
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) e [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos): kernel e Mesa/RADV para GFX1013
- [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250): kernel e Mesa/RADV para Arch e CachyOS
- [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite): async compute no Bazzite 44, com patches de RADV também compilados para Arch, CachyOS e Fedora com kernel 7.2 ou mais recente

**Upscaling**
- [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) e [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork): OptiScaler Client, FSR4 por jogo
- [HelixSR](https://github.com/lonewolf0622/HelixSR): reconstrução DLSS Model E em jogos com FSR 3.1

**CPU e Unidades de Computação**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc): detecção e ajuste da CPU pela SMU
- [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) e [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock): desbloqueio de núcleos
- [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix): estados de desempenho da CPU pelo ACPI
- [bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide): guia da comunidade sobre refrigeração, firmware e diagnóstico
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager), [bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) e [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock): Unidades de Computação

**Sensores, memória e ventiladores**
- [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry): telemetria dos reguladores de tensão (VRM) e as fotos do guia I2C
- [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature): temperatura da GDDR6
- [bc250_memcfg](https://github.com/fanoush/bc250_memcfg): tamanho da VRAM pelo CMOS
- [nct6687d](https://github.com/Fred78290/nct6687d): sensores NCT e PWM dos ventiladores
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec): cecd, o daemon HDMI-CEC da Valve

**Firmware**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios): BIOS P3.00 original e Chipset Menu
- [AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script): UEFI Shell e MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250): espelho do kit de atualização da ASRock (P2.00 e P5.00)
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo): logotipo de boot personalizado

**Projetos relacionados** (o aplicativo não os usa; licenças conforme o GitHub)
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms) e [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms) (GPL-2.0): temperaturas do VRM e da memória como módulos do kernel
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite) (GPL-3.0): suíte de configuração para o Bazzite
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) e [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm): pesquisa sobre codificação de vídeo VCN e um driver aberto para Windows (sem licença declarada; apenas linkados)

## Estrutura do projeto

```text
bc250-control-center/
├── src/bc250cc/              O núcleo, sem interface gráfica
│   ├── domain/               Regras e limites de cada módulo (GPU, CPU, CU, ventiladores, firmware…)
│   ├── application/          Casos de uso que combinam essas regras
│   ├── infrastructure/       Acesso ao sistema: sensores, serviços, pacotes, GitHub
│   ├── platform/             Diferenças entre distribuições e sistemas de boot
│   └── shared/               Versão, caminhos e contratos compartilhados por todos os processos
├── frontends/
│   ├── desktop/              Aplicativo de desktop em Qt
│   │   ├── pages/            Um arquivo por módulo (painel, GPU, CPU, ventiladores, firmware…)
│   │   ├── components/       Peças reutilizáveis da interface
│   │   ├── onboarding/       Tela de boas-vindas e tour guiado
│   │   ├── console/          Terminal integrado
│   │   ├── theme/            Temas, estilos, cores e ícones
│   │   └── i18n/             Traduções para 30 idiomas
│   ├── tui/                  Interface do terminal: tela de curses, páginas e console de operação
│   ├── web/                  Back-end HTTPS, operadores de ação validados e interface do navegador
│   │   ├── app/              Cliente Kotlin Multiplatform para navegadores e Android
│   │   └── dist/             Ativos compilados servidos por Python e enviados em pacotes
│   └── cli.py                Modo de linha de comando
├── integrations/
│   ├── decky/                Plugin Decky Quick Access para o Modo Jogo
│   └── report-endpoint/      Endpoint Cloudflare para relatórios enviados por usuários
├── privileged/               O que roda como root, isolado e revisado
│   ├── helpers/              Um auxiliar por tarefa privilegiada
│   ├── lib/                  Código compartilhado por esses auxiliares
│   └── policies/             Permissões do Polkit
├── packaging/                Pacotes .pkg.tar.zst, .rpm e .deb, e o PKGBUILD do AUR
├── scripts/
│   ├── entrypoints/          Iniciadores de desktop, CLI, daemon e TUI
│   ├── development/          Utilitários de construção e desenvolvimento web
│   ├── system/               Fluxos de trabalho de distribuição e preparação de sistema
│   └── qa/                   Verificações de embalagem, integração e distribuição
├── assets/                   Ícones, capturas de tela e galeria web
├── docs/                     Documentação, avisos de terceiros e traduções deste README
└── tests/                    Verificações de unidade, serviço, desktop, TUI, web e embalagem
```

Consulte [Architecture](../ARQUITECTURA_MVC.md) para limites de camada e [Frontends](../../frontends/README.md) para pontos de entrada de interface e comandos de desenvolvimento.
