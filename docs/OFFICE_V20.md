# Escritório e correções — v20

## 26-10-2026 — Escritório e correções P1 v20

Pedido do cliente: aparadores sob janelas com metade da largura, aproximadamente50% da profundidade embutida; pavimento de pedra a partir da ilha cobrindo cozinha; teto integralmente branco; escritório inspirado em escritorio.png.

Executado no Masterv20, preservando v19: dois aparadores reduzidos de1,50 para0,75m, deslocados27,5cm em direção à parede, com cerca25cm para dentro da face interior. Cavidades Boolean reversíveis e saliências exteriores modeladas. A parede existente tem15cm: o pormenor do nicho/saliência é uma proposta geométrica baseada na indicação do cliente, não levantamento CAD nem solução estrutural validada. Não declarar obra aprovada.

Pedra da cozinha: campo desdeX1,709 atéX4,10m (face da ilha voltada para sala),Y−0,498 até3,8156m. Material existente tipoNeolith, limite exato interpretado a partir da indicação; junta/construção a confirmar. Duas águas do teto com material branco dedicado; corrigida atribuição indevida de carvalho numa água da v19.

Escritório: secretária1,20×0,55m com pés em painel, cadeira giratória estofada com base de cinco braços e rodas, cadeirão bouclé, aparador estreito na parede nascente, duas prateleiras iluminadas, quadro em relevo, candeeiro de mesa e suspenso linear, tapete com trama geométrica, livros, vasos, taças, canetas e ramagens. Implantação adaptada aos vãos baixos CAD e ao espaço compacto; não reproduz os vãos altos da fotografia. Estudo visual, não produto ou medidas de fabrico aprovadas.

Addon Poliigon usado com seleção limpa: reutilizados materiais7827/7760 e chenille7442 da biblioteca local. Sem compra ou redistribuição de texturas. QA corrigiu rotação das folhas e escala UV da cadeira; guarda de regressão verifica branco nas duas águas da cenaP1. Cinco previews reais Cycles/OptiX1920×1080,64samples, com hashes verificados. Ainda não declarar equivalência perfeita à fotografia ou render final; circulação global P1 e detalhe dos nichos permanecem por validar.

Reprodução: Masterv19 → scripts/blender_office_v20.py → scripts/blender_office_qa_v20.py → scripts/blender_render_v20.py. Materiais externos: C:/Users/DIOGO/Poliigon/Library.
