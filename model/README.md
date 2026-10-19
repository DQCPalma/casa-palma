# Geometria técnica

O repositório possui DWG e PDFs em `assets/architecture/`, mas **não contém ainda** o modelo 3D fidedigno à escala nem o projeto fonte da visita publicada v1.5.

`apps/viewer/public/model/geometry.json` contém uma lista vazia de sólidos. Inserir apenas geometria verificada no CAD. Esta separação é deliberada: não converter um modelo ilustrativo em suposta prova geométrica.

Formato inicial de caixa retangular por elemento: `{ "id": "...", "floor": "p0|p1", "position": [x,y,z], "size": [w,h,d], "material": "wall|wood|stone|glass" }`, unidade metro. Uma caixa não substitui modelos BIM/CAD com aberturas e paredes oblíquas; melhorar o formato após recuperação e validação do CAD.
