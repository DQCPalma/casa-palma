# Landing page de scroll — publicação com palavra-passe

O utilizador quis mostrar a visita à arquiteta de interiores e perguntou se abre no Galaxy Fold.
Escolheu publicar na Cloudflare com palavra-passe, entre três opções (link temporário do PC, só o
vídeo).

Publicada em https://casa-palma.duplex-scroll.workers.dev. Um Worker (`apps/duplex-scroll/deploy/worker.js`) exige nome e
palavra-passe (HTTP Basic) para qualquer ficheiro e marca tudo como noindex. As credenciais são
segredos do Worker, fora do repositório. `tools/deploy.py` publica só os 76 ficheiros da página a
partir de uma pasta temporária.

Incidente: o primeiro comando do wrangler (4.168) publicou em vez de só criar o projeto e enviou a
pasta inteira da app, incluindo `tools/` e README. Falhou por falta de email verificado e nada ficou
visível. Os ficheiros que criou na pasta foram apagados.

Verificado de fora: 401 sem credenciais ou com palavra-passe errada, 200 com credenciais, `tools/`
e README 404. Num Chrome real, com credenciais, abre em 9,4 s (49,7 MB) com a GPU. O enquadramento
foi verificado nos formatos dos ecrãs do Fold; o desempenho num telemóvel real ficou por testar.
