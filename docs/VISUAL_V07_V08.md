# Casa Palma — v07 e correções v08

Atualização: 25 outubro 2026. Execução efetiva no Blender por MCP; originais preservados.

## Estado honesto da entrega

A v07 não estava concluída. Tinha o master e 26 previews, mas faltavam a galeria, a produção 4K e o fecho das verificações. A v08 integra o seu mobiliário e acrescenta as correções solicitadas. A v08 tem 28 previews e seis estudos 4K nativos; ambas têm galeria local; a v07 fica como arquivo de estudo. Não se declara concluído o projeto integral nem equivalência à fotografia profissional.

Galeria corrente: `model/visual-v08/index.html`. A contagem de imagens e 4K deriva dos ficheiros existentes, com resolução, amostras e hashes em `render-log.json`. Zero imagens aprovadas como finais.

## Correções verificadas

- Cobertura: intradorso a 2,00 m sobre a sala em ambas as faces interiores das fachadas. Antes, os 2 m eram aplicados ao limite da laje, para além da fachada oposta. Cumeeira de 3 m e nível entre pisos permanecem hipóteses.
- Fachada oposta: conjuntos anteriormente nos planos Y=3,89064 / 4,19064 / 4,29065 m alinhados em Y=3,890643 m. Pilares e fechos têm faces contínuas; paredes de retorno ajustadas. Isto é uma reinterpretação solicitada pelo cliente, não certificação do CAD.
- Janelas: todas com altura nominal 1,60 m, peitoril 0,35 m e topo 1,95 m relativamente ao piso. Larguras CAD mantidas por confirmação explícita do cliente em 25/10; não são todas iguais em largura.
- Testes sobre as malhas efetivas em `verification.json`: alturas da cobertura, alinhamento dos caixilhos, alturas/peitoris, caixa de água e cabimento dos sólidos da piscina no envelope provisório em L.

## Piscina — comparação com a referência

| Elemento | v08 | Diferença / limite |
|---|---|---|
| Água | Caixa nominal 3 × 2 × 0,72 m; inset de 1 mm, interfaces materiais separadas | Reflexos e cáusticas ainda não equivalem à referência |
| Frente | Painel transparente de retenção, rodapé baixo e perfis próprios | Espessura/ancoragem apenas visuais, sem dimensionamento estrutural |
| Revestimento | Material porcelânico de aparência limestone claro herdado da especificação Casa Palma | Não substituído por pedra natural nem amostra certificada |
| Interior | Banco submerso lateral e três degraus, skimmer visual e lentes | Instalações hidráulicas e impermeabilização por projetar |
| Lounge | Banco traseiro elevado e banco lateral com almofadas, costuras e volumes de apoio | Terraço em L impede reproduzir a plataforma larga e chaise da fotografia na mesma posição |
| Implantação | Piscina deslocada 0,70 m para a sala para libertar faixa traseira; dimensões de água conservadas | Proposta reversível, circulação/guarda/estrutura não validadas |
| Vegetação | Malhas autorais, folhas curvas e espessura | Densidade e naturalismo inferiores à referência; faixa vegetal é estudo visual |
| Contexto | Céu procedural, iluminação solar e interior calculada | Não é uma vista real de Lisboa |

A galeria mostra referência e render lado a lado. Nenhuma fotografia de terceiros foi convertida em textura ou asset. A fotografia da piscina foi fornecida pelo cliente e já constava do arquivo do projeto.

## Preservação e reprodução

Master v07 original conservado; cópia adicional da sessão aberta em `Casa_Palma_Master_v07_session_20261024.blend` apenas local. Master v08 separado. Elementos substituídos conservados quando possível em coleção sem ligação às cenas; os ficheiros anteriores são a referência integral de recuperação.

Para reproduzir a v08, abrir v07 e executar, por ordem, `blender_correct_v08.py`, `blender_refine_v08.py`, `blender_qa_v08.py`, `blender_windows_v08.py`, `blender_finish_qa_v08.py`, `blender_pool_qa_v08.py`, `blender_pool_names_v08.py`, `blender_water_v08.py`, `blender_verify_v08.py`. Scripts de criação/refinamento são etapas únicas, não operações idempotentes. O primeiro recusa sobrescrever v08 existente.

Renderizar com `blender_render_v08.py`, passando `VIEW_IDS` e `FINAL=True` para resolução 3840×2160/256 samples. O nome `FINAL` seleciona resolução, **não aprovação**. Previews: 1920×1080/64 samples, Cycles/OptiX. Galerias: `gallery_v07_v08.py`. PNGs sem perda ficam locais/ignorados; JPGs e logs são versionados.

## Pendências materiais

Ligação da escada e vazio de laje, alturas de obra/cumeeira, acesso ao terraço e seu nível +0,36 m, guarda e estrutura da piscina, circulação junto ao lounge, modelos exatos de equipamentos e acabamentos, detalhamento das carpintarias, sanitários e cadeiras. A qualidade fotográfica ainda é inferior aos benchmarks. O modelo continua utilizável e editável fora do ChatGPT, mas não é projeto de execução.

Não foi verificada a interação da galeria num navegador automatizado: a sessão anterior recusou acesso `file://`; o bloqueio não foi contornado. Ligações, imagens e dimensões são verificadas por script.

## Asset reutilizável da piscina

`model/blender/Casa_Palma_Pool_Reference_v08.blend` contém a cena e coleção independentes da piscina, câmera e iluminação de estudo. Criado por `blender_export_pool_v08.py` a partir das mesmas malhas de produção; não é um modelo diferente usado para melhorar artificialmente a comparação.

A primeira exportação isolada via `bpy.data.libraries.write` provocou uma falha nativa do Blender5.2.3RC (`BKE_view_layer_copy_data`). Master e renders já estavam guardados. A exportação foi concluída num processo Blender separado através de gravação completa, com728objetos do conjunto e sem alterar o master. MCP recuperado e verificado.
