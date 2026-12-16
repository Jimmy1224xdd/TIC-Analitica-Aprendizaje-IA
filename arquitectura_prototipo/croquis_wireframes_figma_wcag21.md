# Croquis de Interfaz, Wireframes Figma y Validación WCAG 2.1 AA — Componente B

**Proyecto TIC:** Plataforma de Analítica de Aprendizaje para Evaluar el Impacto de la IA Generativa en el Rendimiento Académico y la Motivación Estudiantil (EPN 2026-B)  
**Responsable Componente B:** Sebastián Mateo Correa Defaz (`sebastian.correa@epn.edu.ec`)  
**Contraparte Componente A (API):** Jimmy Damian Arias Morales (`jimmy.arias@epn.edu.ec`)  
**Director:** Dr. Enrique Andrés Larco Ampudia, PhD.  
**Rama:** `componente-b`

---

## 1. Propósito de este Avance (Croquis Interactivo de Baja-Media Fidelidad)

Este paquete entrega el **croquis interactivo navegable** del tablero docente ([`prototipo_croquis_tablero.html`](./prototipo_croquis_tablero.html)), diseñado como puente directo entre:
1. Los **wireframes en Figma** de los 6 módulos de analítica de aprendizaje.
2. El **contrato API REST `/api/v1/`** ya implementado por el Componente A ([`contrato_consumo_api_v1.json`](./contrato_consumo_api_v1.json)).
3. Los criterios obligatorios de accesibilidad **WCAG 2.1 Nivel AA** verificables con `axe-core`.

> **Integración en vivo lista para la demo:**  
> Al abrir [`prototipo_croquis_tablero.html`](./prototipo_croquis_tablero.html) en el navegador mientras corre la API del Componente A en `http://localhost:8000`, el tablero **consume los JSON reales en vivo** (con indicador verde *"Conectado en vivo a API Componente A"*). Si la API no está encendida, utiliza un respaldo sintético idéntico para que el croquis siempre pueda revisarse sin bloqueos.

---

## 2. Arquitectura de Pantallas y Mapeo a Figma (6 Módulos + Reportes)

```mermaid
flowchart TB
    HDR["Barra Superior Institucional EPN\nSkip-to-content · Estado API · Selector de Curso · Modo Sensibilidad"]
    NAV["Navegación por Pestañas (role=tablist, teclado ←/→)"]

    M1["Módulo 1: Resumen General\nGET /api/v1/courses/{id}/summary\n4 KPIs + Control Ético/Calidad LOPDP"]
    M2["Módulo 2: Rendimiento Académico\nGET /api/v1/analytics/comparative\nComparación Con IA vs. Sin IA + Modalidad"]
    M3["Módulo 3: Motivación (MSLQ / IMI)\nGET /api/v1/analytics/comparative\nForest Plot d de Cohen + IC 95 %"]
    M4["Módulo 4: Patrones de Uso de IA\nGET /api/v1/analytics/ai-usage\nFrecuencia, Herramientas, Tareas y Dependencia"]
    M5["Módulo 5: Modelos ML y Perfiles\nGET /api/v1/analytics/ml-patterns\n3 Arquetipos K-Means + Importancia Variables"]
    M6["Módulo 6: Confiabilidad y Reportes\nGET /api/v1/analytics/reliability\nAlfa de Cronbach + Exportación CSV / PDF"]

    HDR --> NAV
    NAV --> M1 & M2 & M3 & M4 & M5 & M6
```

### Inventario de Frames a Replicar en Figma (Sistema de Diseño)

| Frame Figma | Resolución Base | Componentes Clave | Endpoint Consumido |
| :--- | :--- | :--- | :--- |
| `01_Dashboard_Resumen` | `1440×900` (+ breakpoint `375px`) | 4 tarjetas KPI, semáforo ético/calidad LOPDP, resumen de cruce encuesta-Moodle | `GET /api/v1/courses/{id}/summary` |
| `02_Rendimiento_Comparativo` | `1440×900` | Barras comparativas por modalidad pedagógica + tabla con `p-valor FDR`, `d de Cohen` e `IC 95 %` | `GET /api/v1/analytics/comparative` |
| `03_Motivacion_MSLQ_IMI` | `1440×900` | Gráfico de tamaños de efecto (*forest plot* accesible con línea $d = 0$) + vista tabular | `GET /api/v1/analytics/comparative` |
| `04_Patrones_Uso_IA` | `1440×900` | Barras horizontales de herramientas, tareas académicas, frecuencia y alerta de dependencia | `GET /api/v1/analytics/ai-usage` |
| `05_Modelos_ML_Perfiles` | `1440×900` | Tarjetas de arquetipos K-Means (Silhouette) + ranking de importancia predictiva (Random Forest / Ridge) | `GET /api/v1/analytics/ml-patterns` |
| `06_Confiabilidad_Reportes` | `1440×900` | Semáforo $\alpha$ de Cronbach por subescala + modal de exportación PDF/CSV | `GET /api/v1/analytics/reliability` |

---

## 3. Lista de Verificación WCAG 2.1 Nivel AA (Implementada desde el Croquis)

| Criterio WCAG 2.1 | Requisito Técnico | Implementación en el Croquis |
| :--- | :--- | :--- |
| **1.1.1 Contenido no textual** | Alternativa textual/tabular a gráficos | Botón **"Ver como tabla / Ver gráfico"** en cada módulo visual + etiquetas `aria-label` y `<figure>/<figcaption>`. |
| **1.4.1 Uso del color** | No depender solo del color para transmitir significado | Paleta segura para daltonismo **Okabe-Ito** (`#0072B2`, `#D55E00`, `#009E73`, `#CC79A7`) acompañada siempre de etiquetas numéricas, íconos/prefijos y texto explícito. |
| **1.4.3 Contraste (Mínimo)** | Relación $\ge 4.5:1$ texto normal y $\ge 3:1$ texto grande/UI | Fondo `#FFFFFF` / `#F8FAFC` con texto `#0F172A` (contraste `17.4:1`) y acentos institucionales `#003865` (`11.8:1`). |
| **2.1.1 Teclado** | Operable 100 % sin ratón | Navegación completa con `Tab`, pestañas ARIA con flechas `←` / `→`, botones nativos y cierre de modal con `Esc`. |
| **2.4.1 Evitar bloques** | Enlace de salto al contenido principal | Enlace visible al enfocar: **"Saltar al contenido principal"** (`#main-content`). |
| **2.4.7 Foco visible** | Indicador de foco de alto contraste | `outline: 3px solid #D55E00; outline-offset: 2px` en `:focus-visible`. |
| **4.1.3 Mensajes de estado** | Anuncio dinámico a lectores de pantalla | Región `aria-live="polite"` para anunciar cambios de curso, recarga de API y descarga de reportes. |

---

## 4. Próximos Pasos del Componente B (Fase de Implementación)

1. Validar este croquis y la organización de los 6 módulos con el Director de TIC y el Responsable del Componente A.
2. Refinar los componentes visuales en **Figma** reutilizando los tokens de color/tipografía WCAG 2.1 definidos aquí.
3. Inicializar el proyecto **React + TypeScript + Vite** en `frontend/` generando los tipos TypeScript directamente desde [`contrato_consumo_api_v1.json`](./contrato_consumo_api_v1.json).
4. Ejecutar auditoría automatizada con **`axe-core`** y pruebas de usabilidad con $\ge 8$ docentes de la FIS-EPN.
