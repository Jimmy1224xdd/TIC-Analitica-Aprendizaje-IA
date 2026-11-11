# Plataforma de Analítica de Aprendizaje para Evaluar el Impacto de la IA Generativa en el Rendimiento Académico y la Motivación Estudiantil

**Escuela Politécnica Nacional (EPN)**  
**Facultad de Ingeniería de Sistemas — Carrera de Ingeniería de Software**  
**Trabajo de Integración Curricular (TIC) — Período 2026-B**

---

## 1. Equipo de Trabajo

| Rol | Integrante | Correo Institucional | Responsabilidad Principal |
| :--- | :--- | :--- | :--- |
| **Tesista — Componente A** | **Jimmy Damian Arias Morales** | `jimmy.arias@epn.edu.ec` | Instrumentación digital (MSLQ, IMI), anonimización, pipeline de datos, análisis estadístico, modelos ML (`scikit-learn`) y API REST analítica |
| **Tesista — Componente B** | **Sebastián Mateo Correa Defaz** | `sebastian.correa@epn.edu.ec` | Arquitectura web, prototipado Figma, Front-End/Back-End, tablero interactivo (5+ módulos), generación de reportes y accesibilidad WCAG 2.1 |
| **Director de TIC** | **Dr. Enrique Andrés Larco Ampudia, PhD.** | `andres.larco@epn.edu.ec` | Dirección científica, metodológica y académica del proyecto |

---

## 2. Estructura de Ramas del Repositorio

Este repositorio único organiza el desarrollo mediante ramas dedicadas por componente:

- **`main`**: Rama principal de integración y documentación general del proyecto.
- **`componente-a`**: Rama de desarrollo del **Componente A** (*Instrumentación y Motor de Analítica de Aprendizaje* — Jimmy Arias).
- **`componente-b`**: Rama de desarrollo del **Componente B** (*Plataforma Web y Tablero de Indicadores* — Sebastián Correa).

---

## 3. Flujo Integrado del Sistema

```
[Instrumentos Digitales (MSLQ / IMI / Uso IA)]
                    │
                    ▼
[Anonimización, Control de Calidad y Pipeline ETL (Python / pandas)]
                    │
                    ▼
[Motor Analítico: Estadística Comparativa (d de Cohen, IC 95%) + Modelos ML (scikit-learn)]
                    │
                    ▼
[API REST de Resultados e Indicadores (OpenAPI / Swagger)]  ◄── (Frontera Componente A → Componente B)
                    │
                    ▼
[Plataforma Web Institucional + Tablero Interactivo (5+ módulos) + Reportes + WCAG 2.1]
```

---

## 4. Antecedentes y Precedentes Institucionales (Contexto EPN)

Los siguientes trabajos previos de la Facultad de Ingeniería de Sistemas (EPN) sirven como base referencial y antecedente metodológico/técnico para este proyecto (no forman parte del código de este TIC, sino de su línea base de investigación):

1. **01. TIC — Jaime Yerovi**: Antecedente inicial en el estudio de herramientas de IA generativa en contextos educativos.
2. **02. TIC — Collaguazo, Piuri & Rengifo**: Estudios previos sobre adopción, percepción e impacto de herramientas tecnológicas e IA generativa en estudiantes de ingeniería.
3. **03. TIC — Cruz & Pazmiño**: Evaluación de factores motivacionales y desempeño en entornos de aprendizaje asistidos.
4. **04. TIC — Córdova, Pillaga, Sánchez & Ruiz**: Análisis multi-componente del uso de asistentes de IA generativa en actividades académicas universitarias.
5. **2026-A TIC — Data Hub EPN (Caiza, Defaz, Escobar & Rojas)**: Precedente arquitectónico y de centralización de datos académicos e indicadores institucionales en la EPN.
