extends CharacterBody3D
class_name AVWGLBEnemy

## Adaptador de prueba para enemigos importados como GLB en Godot 4.
## Añade este script a una escena cuya raíz sea CharacterBody3D.
## Configura model_scene_path y target_path en el Inspector.

@export_file("*.glb", "*.tscn") var model_scene_path: String = "res://assets/imported_enemies/cyberpunk_hero.glb"
@export_node_path("Node3D") var target_path: NodePath
@export var move_speed: float = 3.5
@export var turn_speed: float = 5.0
@export var max_health: float = 100.0
@export var gravity: float = 24.0
@export var stop_distance: float = 1.8
@export var model_scale: Vector3 = Vector3.ONE

var health: float
var target: Node3D
var model_root: Node3D

func _ready() -> void:
    health = max_health
    if not target_path.is_empty():
        target = get_node_or_null(target_path) as Node3D
    _load_model()

func _load_model() -> void:
    if not ResourceLoader.exists(model_scene_path):
        push_warning("AVWGLBEnemy: no existe el modelo: " + model_scene_path)
        return
    var packed := load(model_scene_path) as PackedScene
    if packed == null:
        push_warning("AVWGLBEnemy: no se pudo cargar el modelo: " + model_scene_path)
        return
    model_root = packed.instantiate() as Node3D
    if model_root == null:
        push_warning("AVWGLBEnemy: la raíz importada no es Node3D.")
        return
    add_child(model_root)
    model_root.position = Vector3.ZERO
    model_root.scale = model_scale

func _physics_process(delta: float) -> void:
    if not is_on_floor():
        velocity.y -= gravity * delta
    else:
        velocity.y = 0.0

    if is_instance_valid(target):
        var offset := target.global_position - global_position
        offset.y = 0.0
        var distance := offset.length()
        if distance > stop_distance:
            var direction := offset.normalized()
            velocity.x = direction.x * move_speed
            velocity.z = direction.z * move_speed
            var desired_yaw := atan2(direction.x, direction.z)
            rotation.y = lerp_angle(rotation.y, desired_yaw, clamp(turn_speed * delta, 0.0, 1.0))
        else:
            velocity.x = move_toward(velocity.x, 0.0, move_speed * 4.0 * delta)
            velocity.z = move_toward(velocity.z, 0.0, move_speed * 4.0 * delta)
    else:
        velocity.x = move_toward(velocity.x, 0.0, move_speed * 2.0 * delta)
        velocity.z = move_toward(velocity.z, 0.0, move_speed * 2.0 * delta)

    move_and_slide()

func apply_damage(amount: float) -> void:
    if amount <= 0.0:
        return
    health = maxf(health - amount, 0.0)
    if health <= 0.0:
        queue_free()
