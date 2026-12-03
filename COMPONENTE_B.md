# Componente B: Plataforma Web y Tablero de Indicadores

**Responsable:** Sebastián Mateo Correa Defaz (`sebastian.correa@epn.edu.ec`)  
**Director:** Dr. Enrique Andrés Larco Ampudia, PhD.  
**Rama:** `componente-b`

## Objetivo General
Implementar el prototipo operativo de la Plataforma de Analítica de Aprendizaje en su componente web para presentar los resultados del uso de IA generativa en un tablero interactivo de indicadores, incluyendo la generación automática de reportes y asegurando la conformidad con los criterios de accesibilidad WCAG 2.1.

## Módulos del Componente B
1. **`arquitectura_prototipo/`**: Diseño de arquitectura (Front-End, Back-End, Base de Datos, integración con API del Componente A) y referencias de prototipado en Figma.
2. **`frontend/`**: Aplicación web interactiva (React / HTML-CSS-JS) accesible (WCAG 2.1) con tablero de mínimo 5 módulos de visualización de indicadores.
3. **`backend/`**: API REST de gestión de usuarios, roles, contenidos, consumo de la API analítica del Componente A y generación automática de reportes descargables.
4. **`evaluacion/`**: Pruebas de usabilidad con mínimo 8 docentes, auditorías de accesibilidad WCAG 2.1 con `axe-core`, despliegue en servidores EPN y manual de administrador.
