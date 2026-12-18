import json
from datetime import date, timedelta
from pathlib import Path

DATA_FILE = Path("habits.json")
VALID_STATUSES = {"current": "Actual", "building": "En proceso", "future": "Futuro"}


def load_data(data_file: Path = DATA_FILE) -> dict:
    if not data_file.exists():
        return {"habits": []}
    with data_file.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data: dict, data_file: Path = DATA_FILE) -> None:
    with data_file.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def add_habit(name: str, status: str) -> None:
    if status not in VALID_STATUSES:
        raise ValueError("Estado inválido. Usa: current, building o future.")
    data = load_data()
    next_id = max((h["id"] for h in data["habits"]), default=0) + 1
    data["habits"].append({
        "id": next_id,
        "name": name.strip(),
        "status": status,
        "streak_days": 0,
        "last_completed": None,
    })
    save_data(data)


def complete_building_habit(habit_id: int) -> str:
    data = load_data()
    today = date.today()
    yesterday = today - timedelta(days=1)

    for habit in data["habits"]:
        if habit["id"] == habit_id:
            if habit["status"] != "building":
                return "Solo los hábitos en proceso ('building') llevan contador de días."
            if habit["last_completed"] == today.isoformat():
                return f"Ya registraste '{habit['name']}' hoy. Racha: {habit['streak_days']} días."

            if habit["last_completed"] == yesterday.isoformat():
                habit["streak_days"] += 1
            else:
                habit["streak_days"] = 1

            habit["last_completed"] = today.isoformat()
            save_data(data)
            return f"¡Listo! '{habit['name']}' lleva {habit['streak_days']} días."

    return "No se encontró un hábito con ese ID."


def show_habits() -> None:
    data = load_data()
    for status_key, label in VALID_STATUSES.items():
        print(f"\n=== {label} ===")
        items = [h for h in data["habits"] if h["status"] == status_key]
        if not items:
            print("  (Sin hábitos)")
            continue
        for h in items:
            extra = f" | Contador: {h['streak_days']} días" if status_key == "building" else ""
            print(f"  [{h['id']}] {h['name']}{extra}")



def menu() -> None:
    while True:
        print("\n--- RASTREADOR DE HÁBITOS ---")
        print("1. Ver hábitos")
        print("2. Agregar hábito")
        print("3. Marcar hábito 'en proceso' completado hoy")
        print("4. Salir")

        opcion = input("Elige una opción: ").strip()

        if opcion == "1":
            show_habits()
        elif opcion == "2":
            name = input("Nombre del hábito: ")
            status = input("Estado (current / building / future): ").strip()
            try:
                add_habit(name, status)
                print("Hábito guardado.")
            except ValueError as e:
                print(f"Error: {e}")
        elif opcion == "3":
            raw_id = input("ID del hábito: ").strip()
            if raw_id.isdigit():
                print(complete_building_habit(int(raw_id)))
            else:
                print("Escribe un número de ID válido.")
        elif opcion == "4":
            print("¡Hasta luego!")
            break
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    menu()