# v33 — Correções de carpintaria, cozinha, duche e terraço

Master v32 preservado; novo Casa_Palma_Master_v33.blend gravado pela ligação Blender MCP.

## Alterações executadas
- Cinco folhas de porta CAD do Piso 0 em lacado branco, com novas maçanetas pretas dos dois lados. Material de lacado existente reutilizado.
- Roupeiro anterior do corredor arquivado. Novo conjunto com portas voltadas ao hall, 1,975 m de comprimento, de X=5,175 a 7,150 m; quatro portas brancas e puxadores pretos. Abertura na divisória feita com modificador booleano reversível. Profundidade do nicho/modelo 0,920 m e topo 2,500 m: dimensões da proposta, não levantamento de obra. Roupeiro da entrada do quarto infantil preservado.
- Portas superiores centrais da cabeceira avançadas 12 cm; as do conjunto TV avançadas 29 cm, alinhadas com os planos frontais laterais. Caixas ajustadas.
- Vidro e perfil do duche do WC principal invertidos no eixo longitudinal da base, após identificação explícita pelo utilizador. Base e restantes equipamentos preservados.
- Móvel TV da sala alargado a 2,689 m, entre Y=-0,048 e 2,641 m, de poste a poste.
- Bancos do balcão junto à janela avançados 43 cm: cerca de 20,8 cm do assento ficam sob o tampo. Mantidos os componentes e materiais existentes.
- Lacuna de 24,88 cm entre o término do conjunto dos eletrodomésticos e o fim da parede do WC preenchida com módulo de arrumação e remate superior ajustado ao teto. Forno e microondas mantêm dimensões.
- Lanterna do chão deslocada para junto do fim do banco em L, entre banco e piscina; centro aproximado X=5,44, Y=-4,04 m. Piscina preservada.

## Processo e evidência
Geometria à medida criada/editada em bpy. Addon Poliigon executado com material já disponível 7760, sem compra; não é autor da geometria. Dez previews Cycles/OptiX Full HD, 64 samples, denoise, com ficheiros e SHA256 em render-log.json. São renders do modelo, não fotografias reais nem aprovação final de qualidade fotográfica.

Reprodução sobre v32: blender_corrections_v33.py, blender_qa_v33.py, blender_shower_v33.py, blender_lantern_v33.py e blender_render_v33.py, por esta ordem. Scripts de alteração destinam-se a uma execução sobre a versão indicada, não são cumulativamente idempotentes.

Ferragens, aberturas de portas, profundidade útil dos armários e solução construtiva da divisória requerem validação para fabrico. Não se alterou a classificação técnica das hipóteses anteriores.
