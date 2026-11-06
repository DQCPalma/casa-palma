# Visita v35 — 38 vistas Full HD do Master v34

Produção nativa Blender concluída em 6 novembro 2026: Cycles, GPU OptiX NVIDIA RTX 4090, 1920 × 1080, 64 samples e denoise. Não são fotografias reais ou imagens geradas por IA. Todas as imagens foram renderizadas novamente do Master v34; não se copiaram os JPEG da visita v32.

Quatro enquadramentos por espaço: hall/escadas, suíte principal, quarto das crianças, sala, cozinha, jantar, escritório e terraço (32). Duas vistas por WC: principal, crianças e social (6). Total 38. Uma vista do hall substituída pela câmara do corredor para mostrar o roupeiro da revisão v33.

Correções v33–v34 presentes: portas brancas, roupeiro do hall, alinhamentos da suíte, duche principal invertido, bancos junto ao balcão, TV centrada no móvel entre postes e quadro no mesmo eixo, varandas CAD, floreira da cozinha, lanterna junto à piscina e ligação em pedra do terraço. Galeria de detalhes exteriores preservada em visual-v34.

## Evidência e limites
Galeria local visual-v35/index.html; ficheiros JPEG originais em previews; render-log.json com resolução, motor, dispositivo, duração e SHA256 por imagem; source.json identifica o master por hash. Cinco folhas de contacto para verificação visual, geradas dos renders. Scripts de renderização e verificação versionados.

O lote representa o estado atual do modelo. Mantêm-se as hipóteses geométricas e construtivas documentadas em CHANGES_V34.md e revisões anteriores, incluindo guardas e alturas exteriores, alinhamento vertical dos pisos e acesso ao terraço. O cenário exterior é simplificado e a iluminação/interiores ainda têm qualidade de estudo. Não se declara aprovação final fotográfica, técnica ou para fabrico.

A câmara dining-4 foi reposicionada para eliminar uma obstrução; a configuração V35_CAM_dining-4 é recriada pelo script de renderização, sem sobrescrever o Master v34.


## 2026-11-06 — Cinco câmaras adicionais do terraço
Vistas terrace-5 a terrace-9, nativas Blender Cycles/OptiX, 1920 × 1080, 96 samples e denoise. Sofá com piscina ao fundo; piscina em direção à sala; piscina/patamar próximo; canto lounge; bancada e ligação à sala. Cinco imagens verificadas visualmente e por hash. Galeria agora com 43 imagens, nove do terraço. Geometria e materiais preservados. Câmaras exportadas em model/visual-v35/terrace-cameras.blend e reproduzíveis por scripts/blender_terrace_views_v35.py. Mantêm-se as limitações de estudo do Master v34.
