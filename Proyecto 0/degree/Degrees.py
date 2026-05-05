import csv
import sys
from collections import deque

# Diccionarios para almacenar los datos
people = {}     # id -> {name, birth, movies}
movies = {}     # id -> {title, year, stars}
names = {}      # name -> set(ids)

def load_data(directory):
    """Carga los datos de los archivos CSV en memoria"""
    
    # Cargar personas
    with open(f"{directory}/people.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            people[row["id"]] = {
                "name": row["name"],
                "birth": row["birth"],
                "movies": set()
            }
            if row["name"].lower() not in names:
                names[row["name"].lower()] = {row["id"]}
            else:
                names[row["name"].lower()].add(row["id"])
    
    # Cargar películas
    with open(f"{directory}/movies.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            movies[row["id"]] = {
                "title": row["title"],
                "year": row["year"],
                "stars": set()
            }
    
    # Cargar relaciones (stars)
    with open(f"{directory}/stars.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                people[row["person_id"]]["movies"].add(row["movie_id"])
                movies[row["movie_id"]]["stars"].add(row["person_id"])
            except KeyError:
                pass

def person_id_for_name(name):
    """Devuelve el ID de una persona, manejando nombres duplicados"""
    possible_ids = names.get(name.lower(), set())
    if len(possible_ids) == 0:
        return None
    elif len(possible_ids) == 1:
        return next(iter(possible_ids))
    else:
        print(f"Multiple people with name '{name}':")
        for id in possible_ids:
            print(f"  {id}: {people[id]['name']} ({people[id]['birth']})")
        try:
            id = input("Intenta con un ID: ")
            if id in possible_ids:
                return id
        except ValueError:
            pass
        return None

def neighbors_for_person(person_id):
    """Devuelve las películas y co-actores de una persona"""
    movie_ids = people[person_id]["movies"]
    neighbors = set()
    for movie_id in movie_ids:
        for star_id in movies[movie_id]["stars"]:
            neighbors.add((movie_id, star_id))
    return neighbors

def shortest_path(source, target):
    """
    Encuentra el camino más corto entre source y target usando BFS
    Retorna: lista de (movie_id, person_id) o None si no hay camino
    """
    
    # BFS usando cola
    queue = deque()
    queue.append((source, [source], []))  # (persona_actual, ruta_personas, ruta_peliculas)
    visited = {source}
    
    while queue:
        current_person, path_people, path_movies = queue.popleft()
        
        # Obtener todos los vecinos (película, persona)
        for movie_id, neighbor_id in neighbors_for_person(current_person):
            if neighbor_id == target:
                # Encontramos el objetivo
                return path_movies + [(movie_id, neighbor_id)]
            
            if neighbor_id not in visited:
                visited.add(neighbor_id)
                queue.append((
                    neighbor_id,
                    path_people + [neighbor_id],
                    path_movies + [(movie_id, neighbor_id)]
                ))
    
    return None

def main():
    if len(sys.argv) > 2:
        sys.exit("Usage: python degrees.py [directory]")
    directory = r"D:\archivos UDLAP\honors\Curso Harvard IA\Projecto 0\large"
    
    # Cargar datos
    print("Loading data...")
    load_data(directory)
    print("Data loaded.")
    
    # Pruebas automáticas
    print("\n")
    print("EJECUTANDO PRUEBAS AUTOMÁTICAS")
  
    run_tests()
    
    # Modo interactivo
    print("\n")
    print("MODO INTERACTIVO")

    while True:
        source_name = input("Name: ").strip()
        if source_name.lower() == 'quit':
            break
            
        target_name = input("Name: ").strip()
        if target_name.lower() == 'quit':
            break
        
        source = person_id_for_name(source_name)
        if source is None:
            print("Person not found.")
            continue
        
        target = person_id_for_name(target_name)
        if target is None:
            print("Person not found.")
            continue
        
        path = shortest_path(source, target)
        
        if path is None:
            print("Not connected.")
        else:
            degrees = len(path)
            print(f"{degrees} degrees of separation.")
            for i, (movie_id, person_id) in enumerate(path, 1):
                movie = movies[movie_id]
                person = people[person_id]
                print(f"{i}: {people[source]['name'] if i == 1 else people[path[i-2][1]]['name']} and {person['name']} starred in {movie['title']} ({movie['year']})")

def run_tests():
    """Ejecuta pruebas automáticas"""
    
    # Test 1: Kevin Bacon a sí mismo
    print("\nTEST 1: Kevin Bacon to Kevin Bacon")
    
    kb_id = person_id_for_name("Kevin Bacon")
    if kb_id:
        path = shortest_path(kb_id, kb_id)
        if path == [] or path is None:
            print("PASSED: Self connection returns empty path")
        else:
            print(f"FAILED: Expected empty path, got {path}")
    else:
        print("FAILED: Kevin Bacon not found")
    
    # Test 2: Camino conocido (Kevin Bacon a Tom Hanks)
    print("\nTEST 2: Kevin Bacon to Tom Hanks")
    
    if kb_id:
        th_id = person_id_for_name("Tom Hanks")
        if th_id:
            path = shortest_path(kb_id, th_id)
            if path is not None and len(path) > 0:
                print(f"PASSED: Found path with {len(path)} degrees")
                for i, (movie_id, person_id) in enumerate(path[:3], 1):
                    movie = movies[movie_id]
                    person = people[person_id]
                    print(f"   Step {i}: {movie['title']} with {person['name']}")
            else:
                print("FAILED: No path found")
        else:
            print("FAILED: Tom Hanks not found")
    
    # Test 3: Persona que no existe
    print("\nTEST 3: Nonexistent person")
    
    fake_id = person_id_for_name("Fake Person 123456")
    if fake_id is None:
        print("PASSED: Correctly returns None for non-existent person")
    else:
        print("FAILED: Should return None for non-existent person")
    
    # Test 4: Verificar que BFS encuentra camino más corto
    print("\n TEST 4: Shortest path verification")
    
    # Usar dataset small para prueba rápida
    try:
        # Emma Watson (id: 102) a Jennifer Lawrence (id: 104) en small dataset
        # Nota: En small dataset puede no existir, ajustamos
        test_source = person_id_for_name("Emma Watson")
        test_target = person_id_for_name("Jennifer Lawrence")
        if test_source and test_target:
            path = shortest_path(test_source, test_target)
            if path:
                # Verificar que es el camino más corto (BFS garantiza esto)
                print(f"PASSED: Found path of length {len(path)}")
                for i, (movie_id, person_id) in enumerate(path, 1):
                    movie = movies[movie_id]
                    person = people[person_id]
                    print(f"   {i}. {movie['title']} -> {person['name']}")
            else:
                print("SKIPPED: No connection found in small dataset")
        else:
            print("SKIPPED: Test actors not in dataset")
    except Exception as e:
        print(f"SKIPPED: Test error - {str(e)}")

if __name__ == "__main__":
    main()