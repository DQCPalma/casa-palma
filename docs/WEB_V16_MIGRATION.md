# Migração web v1.6 — 21 outubro 2026

## Marco 1: importação fiel executada

`Casa_Palma_Web_v16_Imported.blend` contém a cena histórica, além das cenas CAD anteriores preservadas. Cenas `WEB_V16_COMPLETE`, `WEB_V16_PISO_0`, `WEB_V16_PISO_1`. Objetos individuais com pais, materiais, UVs, normais, linhas do código fonte e contexto semântico.

- 693 nós, 647 malhas, 44.080 triângulos, 47 materiais, cinco texturas Canvas recuperadas e incorporadas no Blender.
- O exportador histórico foi executado numa cópia temporária, adaptando apenas caminhos e CRLF. Todos os 132.240 vértices mundiais exportados coincidem exatamente com o novo exportador.
- Transformação de eixos: Three `(x,y,z)` → Blender `(x,-z,y)`, determinante +1; sem espelhamento nem escala global.
- Erro máximo dos limites mundiais após importação: 0,000001907 m. Unidades nominais do estudo web; não validação CAD.
- JSON estruturado e texturas em `model/web-v16/`; GLB com 647 malhas, 47 materiais e cinco imagens. O JSON preserva também metadados não normalizados no glTF.
- Imagens de ambos os pisos e interiores verificadas. Capturas do website original executado localmente, sem modificar o seu código, guardadas na mesma pasta.
- Iluminação adaptada entre motores, não equivalência fotométrica. Os objetos de enquadramento exterior abstrato também são preservados na cena completa.

Reproduzir: `npm install --prefix .cache/web-export @napi-rs/canvas@1.0.12`; `node scripts/export_web_v16.mjs`. No Blender com a v02 aberta, executar `scripts/blender_import_web_v16.py`, depois `scripts/blender_render_web_v16.py` via MCP. O importador recusa sobrescrever a referência importada.

O código em `apps/legacy-site` mantém-se byte a byte intacto. A v1.6 continua um estudo com hipóteses; não transforma as suas paredes, piscina ou escada em arquitetura aprovada.
