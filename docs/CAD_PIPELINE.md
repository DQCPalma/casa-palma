# Atualização de 20-10-2026

O DXF integral já foi integrado e verificado no manifesto. O master Blender foi preservado e existe uma referência 2D filtrada. Consultar `BLENDER_QUICKSTART.md` e `AUDIT_2026-10-20.md`. As notas abaixo documentam o diagnóstico anterior; o upload deixou de estar pendente.

# Casa Palma — pipeline CAD → Blender

## Fonte geométrica

- **DWG original já no repositório:** `assets/architecture/cad/2026.10.15 - RCC - Medidas Duplex Alterado.dwg`.
- **DXF 2D recebido no chat em 20-10-2026:** `2026.10.15 - RCC - Medidas Duplex Alterado.dxf`; o ficheiro completo **ainda não foi carregado neste repositório**. O diagnóstico foi registado em `data/cad/2026-10-15-inspection.json`.
- O DXF não é modelo 3D: contém entidades 2D que precisam de classificação por piso, espessuras, aberturas e altimetria.

## Inspeção efetuada

- 1.003 entidades no modelspace, 101 layers, 35 entidades DIMENSION.
- Layers relevantes: `_PAREDES`, `VÃOS`, `_COTAS`, `_HATCH_PAV`, `_MOBILIÁRIO`.
- Atenção: `$INSUNITS=4` indica milímetros, mas as cotas numéricas incluem `1.11001`, compatível com o corredor nominal de 1,11 m. **Escala por validar**. A presença desse valor não prova, por si, a identificação do corredor.
- Ainda não foram separados os pisos nem validadas paredes, portas, janelas, WC ou escadas a partir de coordenadas.

## Repetir o diagnóstico

```powershell
python -m pip install ezdxf
python scripts/cad/inspect_dxf.py "assets/architecture/cad/2026.10.15 - RCC - Medidas Duplex Alterado.dxf" "data/cad/2026-10-15-inspection.json"
```

## Próximas fases (não concluídas)

1. Colocar a versão DXF integral na pasta `assets/architecture/cad/`, preservando a revisão, e atualizar `assets/MANIFEST.json` com tamanho e SHA-256; executar `python scripts/verify_assets.py`.
2. Comparar a escala com cotas verificadas; identificar separadamente piso 0 e piso 1; filtrar referências e blocos CAD relevantes.
3. Construir/validar geometria Blender em metros, com aberturas, escada reta e cobertura inclinada. Verificar a largura livre do corredor e as decisões em `docs/DECISION_LOG.md`.
4. Só depois avançar para materiais, mobiliário, iluminação, renders 4K, vídeo e modelo navegável web.
5. A geometria gerada nunca substitui o desenho original nem dispensa compatibilização com arquitetura.

**Não confundir:** relatório DXF integrado ≠ DXF integral no GitHub ≠ modelo 3D concluído.
