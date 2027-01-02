# OSCam Patch-Manager 3.4.5

- Os botões do menu principal usam uma única linha, com altura e tamanho de letra uniformes em cada escala. A música só começa automaticamente quando ativada. As sessões anteriores já não alteram a opção ao fechar. Agradecemos a Kurtaran pelo aviso.
- O modo público do GitHub mostra separadamente a revisão OSCam e os patches publicados para EMU 802 e 803. Distingue falhas nos fluxos de aprovações de segurança pendentes.
- Por sugestão de Kurtaran, o leitor guarda a faixa, a posição, o volume e o estado. Se estava ativo, retoma a reprodução na posição guardada após reiniciar ou atualizar. Os efeitos sonoros podem ser desativados sem interromper a música.
- A transferência de patches inclui a fonte externa MOHAMED19OS/oscam-emu-patch com origem, revisão, EMU e SHA-256. Apenas gravação manual, sem aplicação automática nem aprovação por speedy005.

---

# OSCam Patch-Manager 3.4.4

- Selecione as ferramentas individualmente e reutilize as transferências verificadas. A cor da ação mantém a altura dos botões. Se o speedy OSCam Git estiver atrasado, o estado pisca a laranja e mostra ambas as revisões. Após a sincronização, pisca a verde ao ritmo da pergunta. Streamboard e GitHub aparecem em separado. Obrigado a Kurtaran pela sugestão.
- GitHub Control Center reúne a verificação privada de revisões e as execuções confirmadas. A consola mostra passos, ligações e registos disponíveis. Foi removido o botão de automatização de patches.

---

# OSCam Patch-Manager 3.4.3

- Verifique a configuração e os leitores do OSCam por linha. O diagnóstico CAM é apenas de leitura. O Multi-Box Sync pede confirmação para cada recetor e slot ativo. O Auto-Diff mostra as alterações do Git antes de guardar um novo patch. Obrigado a Del Piero pelas ideias da versão 1.8.

---

# OSCam Patch-Manager 3.4.2

- Os botões do menu principal têm a mesma altura que «Criar patch». O texto, os ícones e o espaçamento ajustam-se de 50 % a 200 %. O título da consola fica um pouco mais acima.

---

# OSCam Patch-Manager 3.4.1

- Cancelar fecha o ecrã inicial, interrompe o som imediatamente e abre a janela principal apenas uma vez, mesmo após uma atualização.
- Os botões de patches e ferramentas ocupam toda a linha. O espaçamento e a altura adaptam-se à escala, aos ícones e às legendas traduzidas.

---

# OSCam Patch-Manager 3.4.0

- A pasta do programa guarda a CAM, o script de arranque e a configuração cifrada por recetor e partição verificada. Após a troca, o serviço retoma o estado anterior. Se a recuperação for incerta, o registo é mantido.
- S3, S4 e NCam usam oscam-emu.patch para EMU 802 e 803. O patch anterior fica num ficheiro .bak com data.
- O som de arranque para ao cancelar e ao terminar normalmente.

---

# OSCam Patch-Manager 3.3.9

- Para atualizar a partir de 3.3.8, execute separadamente o atualizador verificado de 3.3.9. O botão anterior pode falhar ao ler as cópias do instalador e substituir backup.zip.
- Com Delpiero: resumo de recetores, multiboot e CAM, diagnóstico anónimo, histórico de cópias, espaço e designer CSS WebIF local.
- Ao desligar a música, a reprodução para imediatamente. O leitor e a janela principal mostram a mesma seleção.
- A atualização mantém intactas as cópias do instalador e preserva o arquivo ZIP da cópia de segurança anterior.

---

# OSCam Patch-Manager 3.3.8

- O reinício preserva os argumentos de arranque. A mudança de perfil restaura o separador e a porta. Se o porta-chaves estiver bloqueado, não são procuradas credenciais antigas. O restauro da CAM verifica o serviço antes e depois da cópia de segurança.
- A posição da janela adapta-se às alterações de DPI. A comparação CFG reconhece cabeçalhos de ficheiros adicionais. A confirmação do envio verifica o destino e o commit.
- As revisões do OSCam e do patch são apresentadas separadamente para EMU 802 e 803. Se forem diferentes, pode confirmar a base verificada do patch publicado.

---

# OSCam Patch-Manager 3.3.7

- Cancelar no ecrã inicial interrompe o arranque sem abrir a janela principal.
- A implementação de CAM inclui comparação de ficheiros, cópias de segurança e restauro. O Git Sync mostra a revisão verificada do espelho e o estado dos fluxos EMU. A reprodução de áudio e as janelas de atualização foram revistas.
- Agradecemos a Delpiero pelo protótipo de distribuição de CAM e pelas ideias para os passos numerados, o espaço de trabalho local e o editor integrado de scripts de arranque.

# OSCam Patch-Manager 3.3.6

- Janelas de atualização mais compactas com tamanho inicial limitado e título destacado.
- O compilador memoriza o tamanho da janela. Antes de instalar ou compilar pode criar a pasta de trabalho após confirmação. Se o campo estiver vazio sugere OSCam-Builder na pasta pessoal.
- A janela CAM mostra as impressões digitais SSH esperada e recebida numa área deslocável. A divergência bloqueia a ligação.
- A saída de áudio é verificada de novo após o arranque. Ao fechar a janela e reiniciar após atualizar há tempo para o som de saída.
- Graças à sugestão de Kurtaran, o compilador para várias arquiteturas aparece agora no topo das ferramentas de compilação personalizadas.
- A central do recetor permite perfis multiboot separados com definições WebIf e CAM, portas, serviços e caminhos por imagem. SSH e SFTP exigem a impressão SHA256 verificada no recetor para cada imagem e porta. Guarde, carregue ou elimine os acessos no chaveiro do sistema. O FTP não é cifrado.
- Selecione manualmente a imagem ativa. As chaves do servidor e os acessos guardados requerem que o chaveiro do sistema esteja desbloqueado. O Linux suporta o Secret Service. Mudar de ligação limpa os campos de palavra-passe.
- O perfil base permite comparar impressões digitais SSH e SFTP alteradas numa janela sem aceitação automática.
- O botão de envio do EMU 802/803 foi ocultado. As funções internas e as interfaces continuam disponíveis.
- A pesquisa CAM deteta systemd, init.d e processos OSCam e NCam com caminhos dinâmicos. Mantêm-se as pastas personalizadas e a seleção manual. A pesquisa SFTP trata tempos de espera excedidos. O estado usa o caminho real do programa.
- A janela CAM ficou mais compacta. O teste de áudio no Windows de 3.3.5 para 3.3.6 confirmou os cliques e efeitos sonoros após o reinício automático e o som de saída ao fechar.
- Para serviços nativos reconhecidos, o controlo CAM verifica processos e ficheiros PID, avisa sobre killall e confirma o reinício. Outros processos com o mesmo nome podem ser afetados. Se o proprietário da pasta for diferente, é possível autorizar uma vez ou por perfil e serviço com opção de revogação. O proprietário poderá substituir o programa após a verificação.
- A gestão de CAM mostra os programas detetados e o estado dos processos. Os caminhos dos scripts, executáveis e configurações podem ser selecionados por SFTP e guardados por imagem. Em caso de dúvida é necessário escolher uma configuração. Scripts inseguros não são executados.
- Ao sair ou reiniciar após uma atualização, o leitor guarda a posição e liberta o ficheiro de música e a saída de áudio. O volume mantém-se.
- Graças às sugestões de Kurtaran, o compilador multiarquitetura avisa sobre patches CFG/EMU duplicados e opções incompatíveis de bibliotecas estáticas. Não faz alterações automáticas. No Windows, a alteração apenas da hora de acesso já não impede a limpeza de cópias de segurança antigas dos patches.

---

# OSCam Patch-Manager 3.3.5

- Janelas de atualização com versões, progresso e registo de instalação mais claros.
- Central do sistema e Central do recetor com novos ícones, janelas adaptáveis e nomes em oito idiomas.
- As colunas do compilador adaptam-se à janela. Abra o guia com o botão de ajuda ou F1.
- Os cliques e outros efeitos verificam novamente a saída de áudio ao iniciar e ao mudar de dispositivo para lidar com breves atrasos após a atualização.
- O ecrã inicial usa chord.wav como alternativa na seleção automática de Impact.

---

# OSCam Patch-Manager 3.3.4

- Obrigado a Kurtaran pelos comentários sobre o tamanho das janelas. A confirmação de atualização e o registo de instalação adaptam-se ao abrir e ao mudar de monitor. O tamanho continua a poder ser ajustado manualmente.
- Em Ferramentas do sistema → Custom Build Tools encontra o novo compilador para várias arquiteturas, desenvolvido de forma independente. Obrigado a Delpiero pela inspiração, também reconhecida nos créditos.
- O compilador memoriza as pastas de trabalho, código-fonte e ferramentas, verifica os compiladores e deteta as versões OSCam e EMU nas fontes selecionadas. O atalho para o repositório EMU mantém-se. Os patches não são aplicados automaticamente.
- Compilação estática e dinâmica para ARM, Mipsel e SH4, individualmente ou num lote de seis variantes. O GigaBlue dispõe de um perfil dinâmico separado. Linux e Windows com WSL permitem acompanhar o registo e o progresso, cancelar, verificar binários e exportar para ZIP.
- Os SDK são transferidos separadamente após confirmação e verificados com SHA-256. O programa avisa sobre versões antigas do OpenSSL. Utilize apenas fontes e ferramentas de confiança.
- A interface suporta oito idiomas e 85 temas. Os botões, as dicas e as mensagens do compilador foram traduzidos. As ferramentas externas mantêm as mensagens originais.
- As ligações SSH e SFTP são interrompidas antes da autenticação se a chave do servidor confirmada para a sessão diferir da guardada.

---

# OSCam Patch-Manager 3.3.3

Ferramentas de compilação com pasta de trabalho, cópia e execução confirmada de scripts com registo em tempo real. Três separadores CAM, editor maior e diagnóstico. Verifique a impressão digital SSH antes de a aceitar para a sessão. Mensagens de instalação na janela de atualização. Corrigida a sobreposição dos botões de patches ao mudar de tema ou idioma.

---

# OSCam Patch-Manager 3.3.2

Ferramentas de sistema redimensionáveis e editor maior. Tema ativo na gestão CAM e testes de acesso FTP, FTPS, SFTP e SSH. Cópias sem subpastas com data e hora em Auto-Backup na pasta do programa e botão para a abrir. Corrigida a visualização HTML na consola. Teste SSH com verificação da chave do servidor. Deteção de serviços systemd e scripts init.d, seleção ou caminho personalizado no perfil e verificação do processo. Seleção de ficheiros existentes. Ao fechar, pode guardar, descartar ou cancelar. Cópia automática e verificação sem reiniciar a CAM. Ferramentas do sistema → Abrir pasta de patches Emu (portable/output/). Mensagens de autorização para integrar complementos e enviar pastas atualizadas.

---

# OSCam Patch-Manager 3.3.1

Perfis de recetor, editor FTP/FTPS/SFTP com cópia encriptada e restauro. Controlo SSH de uma CAM por systemd ou init.d. Ferramentas de sistema com Style Mix, Auto Backup e System Cleaner com quarentena.

---

# OSCam Patch-Manager 3.3.0

Ficheiros EMU separados, verificação do destino e cópia de segurança antes da substituição. oscam-emu-802.patch / oscam-emu-803.patch

EMU 803 · https://github.com/speedy005/oscam-emu-803.git

A versão 3.3.0 inclui as funcionalidades da versão de desenvolvimento 3.2.10. Foram corrigidos os textos em turco do botão de atualização e da escala da interface. A atualização aplica-se à versão 3.2.9.

---

# OSCam Patch-Manager 3.2.10

Renovar patch oferece os quatro métodos locais para EMU 802 e 803. A opção clássica 803 seleciona o repositório correto mesmo com a predefinição de 802. As revisões fixadas e os ramos personalizados não são transferidos. A verificação da versão mantém-se ativa.

---

# OSCam Patch-Manager 3.2.9

Criação clássica e comparação no GitHub para EMU 802 e 803 com verificação da versão. Janela maior com barra, percentagem e registo em tempo real. Reinício opcional após instalação bem-sucedida.

Os novos controlos, as mensagens de progresso, os erros de versão e o registo de instalação estão disponíveis nos oito idiomas.

A barra de atualização usa uma cor de contraste do tema. A causa de erros na procura de atualizações ao iniciar aparece apenas uma vez.

---

# OSCam Patch-Manager 3.2.8

A cópia do registo e a do estado em tempo real são independentes. Os contadores mantêm-se ao consultar o estado ou mudar de separador. Não é possível copiar nem cortar o texto original. A janela memoriza o tamanho e a posição. No Windows, as cópias dos perfis ficam em Receiver-Sicherungen em D:.

---

# OSCam Patch-Manager 3.2.7

Ferramentas do recetor surge antes de Escolher patch. Pode obter e copiar contagens do OSCam sem nomes, endereços ou canais. O HTTPS aceita Digest e Basic a pedido do servidor. TLS, HTTP 401 e HTTP 403 têm mensagens distintas. Guardar o perfil mantém as credenciais na memória. O acesso HTTP local e a consulta a cada 30 segundos requerem confirmação explícita para o recetor selecionado. Prefira HTTPS.

A verificação em direto processa o XML de estado do OSCam e descarta o registo CDATA final. O diagnóstico indica o caminho da API, o código HTTP, o tipo de conteúdo e a fase de análise. XML-OK confirma a leitura do estado. Só são copiados totais anónimos. Mesmo com Digest, o HTTP não cifra os dados. Utilize apenas numa rede local de confiança.

# OSCam Patch-Manager 3.2.6

Muito obrigado ao Delpiero pelas suas ideias e pelas novas funcionalidades que introduziu na sua versão modificada!

- Faça a gestão dos perfis dos recetores, abra o WebIf no navegador e consulte em tempo real o número de clientes e leitores. Pode guardar as credenciais no cofre do sistema.
- A pré-visualização do registo mostra apenas os tipos de eventos e a sua frequência. Antes de cada alteração é criada uma cópia de segurança dos perfis. A ferramenta de limpeza coloca os ficheiros temporários antigos em quarentena.
- Gere um ficheiro oscam.conf local e abra diretamente a pasta de compilação.
- Consulte o dia da semana e experimente o Style Mix, os quatro temas do Delpiero e o Speedy005 Neon Green. Pode pré-visualizar e guardar uma faixa personalizada ou repor a original.
