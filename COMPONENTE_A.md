# Componente A: Instrumentación y Motor de Analítica de Aprendizaje

**Responsable:** Jimmy Damian Arias Morales (`jimmy.arias@epn.edu.ec`)  
**Director:** Dr. Enrique Andrés Larco Ampudia, PhD.  
**Rama:** `componente-a`

## Objetivo General
Desarrollar el componente de instrumentación y motor de analítica de aprendizaje que recolecte datos académicos y motivacionales con instrumentos digitales validados (MSLQ, IMI), estime el efecto del uso de herramientas de IA generativa sobre el rendimiento académico y la motivación estudiantil mediante métodos estadísticos y de aprendizaje automático (`Python`, `pandas`, `scikit-learn`), y exponga los resultados a través de una API REST documentada.

## Módulos del Componente A
1. **`instrumentos/`**: Encuestas digitales validadas (MSLQ, IMI), cuestionario de uso de IA generativa y protocolo de consentimiento informado.
2. **`anonimizacion_calidad/`**: Procesos de seudonimización/anonimización y control de calidad de datos (mínimo 2 cursos piloto, >= 120 estudiantes).
3. **`pipeline_etl/`**: Pipeline reproducible de limpieza, transformación y consolidación de la base de datos estructurada.
4. **`motor_analitico/`**: Análisis estadístico comparativo (tamaños de efecto $d$ de Cohen e intervalos de confianza al 95%), validación de confiabilidad psicométrica y modelos de Machine Learning con `scikit-learn`.
5. **`api_rest/`**: API REST documentada (OpenAPI/Swagger) para exponer los indicadores y resultados al Componente B.
