# Abrir e reproduzir a referência CAD

Abrir no Blender `model/blender/Casa_Palma_CAD_Reference.blend`.
É um ficheiro novo, em vista superior, com um objeto por layer. O original está preservado em `model/blender/source/Casa_Palma_Master.blend` e na pasta local `Casa Alvalade/Plantas`.

Não guardar por cima do master importado. A sessão Blender que já estava aberta não foi modificada; guardar alterações dessa sessão noutro ficheiro antes de as integrar.

No Outliner selecionar `_PAREDES` e usar **View → Frame Selected** (teclado numérico `.`); a vista superior corresponde ao teclado numérico `7`. As linhas representam a planta, não paredes 3D. Não selecionar todos os blocos do master para enquadrar a fração.

## Reprodução

Requisitos usados: Python com `ezdxf==1.4.5`, Blender 5.2.3 LTS Release Candidate instalado localmente. Ajustar o caminho do executável conforme a máquina.

```powershell
python scripts/cad/prepare_reference.py "assets/architecture/cad/2026.10.15 - RCC - Medidas Duplex Alterado.dxf" model/cad-reference
& "E:/Apps/Blender-5.2.3/blender.exe" -b --factory-startup -P scripts/blender_reference.py -- model/cad-reference/reference.json model/blender/Casa_Palma_CAD_Reference_nova.blend
& "E:/Apps/Blender-5.2.3/blender.exe" -b --factory-startup --disable-autoexec model/blender/Casa_Palma_CAD_Reference_nova.blend -P scripts/blender_audit.py -- data/audit/blender-reference-nova.json
```

O gerador recusa sobrescrever um `.blend` existente. O auditor não guarda o ficheiro aberto. Usar `--full` depois do caminho do relatório apenas se necessário: o inventário completo do master ocupa cerca de 59 MB.

## Unidades e limites

Não aplicar automaticamente 0.001 por causa de `$INSUNITS=4`. Também não assumir metros só porque uma dimensão vale 1.11. Conferir duas ou mais cotas identificadas, o fator do estilo de cotagem e os endpoints geométricos.

A referência guarda unidades de desenho e transformação inversível em `reference.json`. Não há alturas inventadas, paredes extrudidas nem pisos alinhados verticalmente. INSERTs e hachuras não foram convertidos na referência; consultar o DXF para qualquer elemento ausente.

## Visita histórica autónoma

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory apps/legacy-site/dist
```

Abrir `http://127.0.0.1:8765`. A visita usa a biblioteca Three.js local. É o modelo histórico de estudo, não a geometria CAD validada.

Verificação lógica portátil: `node scripts/verify_legacy.mjs`. Os scripts originais em `render-work` conservam caminhos Linux históricos; não são ainda uma pipeline portátil de produção.

Para recuperar qualquer revisão sem depender de Sites:

```powershell
git clone history/source/site-history.bundle caminho-novo-fora-do-repositorio
```

A revisão v1.5 corresponde ao commit `c39fb3d0a3f766e465f4f3afbb0d0a2c4820df97`; a v1.6 a `72c4d6dae8e19f86ec94b16407132559f55ed788`. O bundle é o arquivo autoritativo da fonte histórica.
