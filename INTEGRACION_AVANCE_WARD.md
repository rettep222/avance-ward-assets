# Integración de los dos modelos en Avance Ward (Godot 4)

## Estado actual
Esta biblioteca contiene los modelos GLB, pero NO contiene el proyecto Godot Avance Ward. Por eso este repositorio por sí solo no puede modificar la escena principal ni confirmar una integración jugable.

## Modelos disponibles
- `cyberpunk_hero.glb` (aprox. 22,5 MiB): candidato a personaje humano. Por instrucción del proyecto, se destinará a enemigo, no sustituirá a Adam.
- `sci-fi_robotic_hound.glb` (aprox. 6,5 MiB): candidato a enemigo robótico.
- La clasificación definitiva, rigging, animaciones y escala deben comprobarse al importar los modelos en Godot.

## Preparar el proyecto
1. Haz una copia de seguridad de tu proyecto Avance Ward.
2. Copia ambos archivos desde la raíz de este repositorio a una carpeta del proyecto:
   - `res://assets/imported_enemies/cyberpunk_hero.glb`
   - `res://assets/imported_enemies/sci-fi_robotic_hound.glb`
3. Copia `scripts/avw_glb_enemy.gd` a `res://scripts/avw_glb_enemy.gd`.
4. Abre el proyecto en Godot 4 y deja que importe los GLB.
5. Crea una escena de enemigo con raíz `CharacterBody3D`, añade este script, configura `model_scene_path` y asigna el nodo del jugador a `target_path`. Añade una forma de colisión de cápsula que se ajuste al modelo.
6. Ejecuta la escena de prueba antes de conectar los enemigos a la escena principal.

## Qué hace el script
- Carga una escena GLB local en el enemigo.
- Sigue al objetivo a una velocidad configurable.
- Usa gravedad y colisión del CharacterBody3D.
- Expone vida y daño básicos.

## Qué NO hace todavía
No crea esqueletos ni animaciones ausentes; no garantiza ataque, navegación por obstáculos, armas, sincronización de animaciones, hitboxes ni integración con el sistema de misiones existente. Eso requiere inspeccionar el proyecto real y los nodos de cada GLB. No reemplaza ningún archivo de Avance Ward.
