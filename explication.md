# Utiliser un fichier JSON comme base de données avec FastAPI

---

## Sommaire

1. [Le problème de la liste en mémoire](#1-le-problème-de-la-liste-en-mémoire)
2. [Le module `json`](#2-le-module-json)
3. [Ouvrir un fichier avec `open()` et `with`](#3-ouvrir-un-fichier-avec-open-et-with)
4. [Lire un fichier JSON avec `json.load()`](#4-lire-un-fichier-json-avec-jsonload)
5. [Écrire dans un fichier JSON avec `json.dump()`](#5-écrire-dans-un-fichier-json-avec-jsondump)
6. [Le décompresseur `**` (double étoile)](#6-le-décompresseur--double-étoile)
7. [La méthode Pydantic `model_dump()`](#7-la-méthode-pydantic-model_dump)
8. [Les list comprehensions](#8-les-list-comprehensions)
9. [Les annotations de type `->` et `:`](#9-les-annotations-de-type---et-)
10. [Les deux fonctions utilitaires complètes](#10-les-deux-fonctions-utilitaires-complètes)
11. [Le cycle complet de la donnée](#11-le-cycle-complet-de-la-donnée)

---

## 1. Le problème de la liste en mémoire

Dans notre `main.py`, les livres sont stockés dans une simple liste Python :

```python
books = []
```

**Problème** : cette liste vit dans la **RAM** (mémoire vive) du serveur.
Dès qu'on redémarre le serveur, tout est perdu.

```
Démarrage  →  books = []           (liste vide)
POST /books  →  books = [livre1]   (livre ajouté)
Redémarrage  →  books = []         (tout perdu !)
```

**Solution** : stocker les données dans un fichier JSON sur le disque dur.
Le disque dur **persiste** même après un redémarrage.

---

## 2. Le module `json`

Python dispose d'un module intégré appelé `json` pour travailler avec le format JSON.
Il suffit de l'importer en haut du fichier :

```python
import json
```

Ce module fournit principalement deux fonctions :

| Fonction | Rôle | Direction |
|---|---|---|
| `json.load(f)` | Lit un fichier JSON → objet Python | Fichier → Python |
| `json.dump(data, f)` | Écrit un objet Python → fichier JSON | Python → Fichier |

> Il existe aussi `json.loads()` et `json.dumps()` (avec un `s`) qui travaillent
> avec des **strings** au lieu de fichiers, mais on ne les utilise pas ici.

---

## 3. Ouvrir un fichier avec `open()` et `with`

Avant de lire ou écrire un fichier, il faut l'**ouvrir**.

### La fonction `open()`

```python
open("books_data.json", "r")
```

Elle prend deux arguments :
- Le **chemin** du fichier : `"books_data.json"`
- Le **mode** d'ouverture :

| Mode | Signification | Comportement |
|---|---|---|
| `"r"` | read (lecture) | Lit le fichier, erreur s'il n'existe pas |
| `"w"` | write (écriture) | Écrase le fichier, le crée s'il n'existe pas |
| `"a"` | append (ajout) | Ajoute à la fin du fichier |

### Le gestionnaire de contexte `with`

```python
with open("books_data.json", "r") as f:
    # on travaille avec f ici
    data = json.load(f)
# ici, f est automatiquement fermé
```

**Pourquoi utiliser `with` ?**

Sans `with`, il faudrait fermer le fichier manuellement :

```python
# Sans with : risqué
f = open("books_data.json", "r")
data = json.load(f)
f.close()  # oublier cette ligne = fuite de ressources
```

Avec `with`, Python **ferme automatiquement** le fichier à la fin du bloc,
même si une erreur se produit à l'intérieur. C'est plus sûr et plus propre.

Le `as f` donne un **nom** au fichier ouvert. `f` est une convention
(comme `i` pour un index de boucle), on aurait pu écrire `as fichier`.

---

## 4. Lire un fichier JSON avec `json.load()`

```python
with open("books_data.json", "r") as f:
    data = json.load(f)
```

`json.load(f)` lit le contenu du fichier et le **convertit en objet Python** :

| JSON | Python |
|---|---|
| `{ }` (objet) | `dict` |
| `[ ]` (tableau) | `list` |
| `"texte"` | `str` |
| `123` | `int` |
| `12.5` | `float` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |

Notre fichier `books_data.json` contient un tableau d'objets, donc `data` devient
une **liste de dicts** Python :

```python
data = [
    {"id": 1, "title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "year": 1925, "is_available": True},
    {"id": 2, "title": "1984", "author": "George Orwell", "year": 1949, "is_available": True},
    # ...
]
```

A ce stade, ce sont de simples dicts Python, **pas encore des objets Book**.

---

## 5. Écrire dans un fichier JSON avec `json.dump()`

```python
with open("books_data.json", "w") as f:
    json.dump(data, f, indent=2)
```

`json.dump()` prend trois arguments :

1. **`data`** : l'objet Python à convertir en JSON (doit être une liste ou un dict)
2. **`f`** : le fichier dans lequel écrire
3. **`indent=2`** : *(optionnel)* indentation de 2 espaces pour rendre le JSON lisible

**Sans `indent`** (tout sur une ligne, difficile à lire) :
```json
[{"id": 1, "title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "year": 1925, "is_available": true}]
```

**Avec `indent=2`** (lisible) :
```json
[
  {
    "id": 1,
    "title": "The Great Gatsby",
    "author": "F. Scott Fitzgerald",
    "year": 1925,
    "is_available": true
  }
]
```

> **Attention au mode `"w"`** : il écrase tout le contenu existant du fichier.
> C'est voulu ici car on réécrit toute la liste à chaque modification.

---

## 6. Le décompresseur `**` (double étoile)

C'est l'un des concepts les plus importants à comprendre ici.

### Qu'est-ce que `**` ?

L'opérateur `**` devant un dict le **décompresse** en arguments nommés.

```python
item = {"id": 1, "title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "year": 1925, "is_available": True}

# Ces deux lignes sont IDENTIQUES :
Book(**item)
Book(id=1, title="The Great Gatsby", author="F. Scott Fitzgerald", year=1925, is_available=True)
```

### Pourquoi c'est utile ?

On ne peut pas passer un dict directement à un modèle Pydantic :

```python
Book(item)        # ERREUR : Book attend des arguments nommés, pas un dict
Book(**item)      # CORRECT : le dict est décompressé en arguments nommés
```

### Le `*` simple (une étoile)

Pour comparaison, `*` fait la même chose mais pour les **listes** (arguments positionnels) :

```python
args = [1, 2, 3]
ma_fonction(*args)      # équivaut à : ma_fonction(1, 2, 3)
ma_fonction(**kwargs)   # équivaut à : ma_fonction(a=1, b=2, c=3)
```

---

## 7. La méthode Pydantic `model_dump()`

C'est **l'inverse** de `Book(**item)`.

```python
book = Book(id=1, title="The Great Gatsby", author="F. Scott Fitzgerald", year=1925, is_available=True)

book.model_dump()
# retourne :
# {"id": 1, "title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "year": 1925, "is_available": True}
```

| Opération | De | Vers |
|---|---|---|
| `Book(**item)` | dict Python | objet Book |
| `book.model_dump()` | objet Book | dict Python |

**Pourquoi en a-t-on besoin ?**

`json.dump()` ne sait pas comment convertir un objet `Book` en JSON directement.
Il sait uniquement travailler avec des types Python natifs (dict, list, str, int...).
Il faut donc d'abord convertir chaque `Book` en dict avec `model_dump()`.

> `model_dump()` est la méthode Pydantic v2. Dans Pydantic v1, elle s'appelait `.dict()`.

---

## 8. Les list comprehensions

C'est une syntaxe Python concise pour **créer une liste à partir d'une autre**.

### Syntaxe

```python
[expression for element in iterable]
```

### Exemple simple

```python
nombres = [1, 2, 3, 4, 5]

# Sans list comprehension
doubles = []
for n in nombres:
    doubles.append(n * 2)
# doubles = [2, 4, 6, 8, 10]

# Avec list comprehension (équivalent)
doubles = [n * 2 for n in nombres]
# doubles = [2, 4, 6, 8, 10]
```

### Dans notre code

```python
# Convertir une liste de dicts en liste d'objets Book
[Book(**item) for item in data]

# Équivalent à :
result = []
for item in data:
    result.append(Book(**item))
```

```python
# Convertir une liste d'objets Book en liste de dicts
[book.model_dump() for book in books]

# Équivalent à :
result = []
for book in books:
    result.append(book.model_dump())
```

---

## 9. Les annotations de type `->` et `:`

Python permet d'annoter les types des variables, paramètres et valeurs de retour.
C'est **purement informatif** pour le développeur et les outils (PyCharm, VSCode, mypy).
Python lui-même ne les vérifie pas à l'exécution.

### Annotation de paramètre `:`

```python
def save_books(books: list[Book]) -> None:
#              ^^^^^^ ^^^^^^^^^^^
#              nom    type attendu
```

`books: list[Book]` dit : "je m'attends à recevoir une liste d'objets Book".

### Annotation de retour `->`

```python
def load_books() -> list[Book]:
#                ^^ ^^^^^^^^^^
#                |  type retourné
#                flèche
```

`-> list[Book]` dit : "cette fonction retourne une liste d'objets Book".

`-> None` dit : "cette fonction ne retourne rien" (comme une procédure).

---

## 10. Les deux fonctions utilitaires complètes

### `load_books()` — décorticage complet

```python
def load_books() -> list[Book]:        # fonction sans argument, retourne list[Book]
    with open("books_data.json", "r") as f:  # ouvre le fichier en lecture, f = fichier ouvert
        data = json.load(f)            # lit le JSON → liste de dicts Python
    return [Book(**item) for item in data]   # convertit chaque dict en objet Book
```

Flux de données :
```
books_data.json (JSON sur disque)
        ↓  open("books_data.json", "r")
        ↓  json.load(f)
[{"id": 1, ...}, {"id": 2, ...}, ...]   (liste de dicts Python)
        ↓  Book(**item) pour chaque item
[Book(id=1, ...), Book(id=2, ...)]      (liste d'objets Book)
```

---

### `save_books()` — décorticage complet

```python
def save_books(books: list[Book]) -> None:   # reçoit une liste de Books, ne retourne rien
    with open("books_data.json", "w") as f:  # ouvre le fichier en écriture (écrase le contenu)
        json.dump(                           # écrit dans le fichier
            [book.model_dump() for book in books],  # convertit chaque Book en dict
            f,                               # dans le fichier f
            indent=2                         # avec une indentation de 2 espaces
        )
```

Flux de données :
```
[Book(id=1, ...), Book(id=2, ...)]      (liste d'objets Book)
        ↓  book.model_dump() pour chaque book
[{"id": 1, ...}, {"id": 2, ...}, ...]   (liste de dicts Python)
        ↓  json.dump(data, f, indent=2)
        ↓  open("books_data.json", "w")
books_data.json (JSON sur disque)
```

---

## 11. Le cycle complet de la donnée

```
┌─────────────────────────────────────────────────────────┐
│                    books_data.json                      │
│  [{"id": 1, "title": "...", ...}, ...]  (sur le disque) │
└───────────────┬─────────────────────────────────────────┘
                │                        ▲
    json.load() │                        │ json.dump()
    Book(**item)│                        │ book.model_dump()
                ▼                        │
┌─────────────────────────────────────────────────────────┐
│                   books (en mémoire)                    │
│  [Book(id=1, ...), Book(id=2, ...), ...]                 │
└─────────────────────────────────────────────────────────┘
                │                        ▲
   GET /books   │                        │ POST /books
                ▼                        │ DELETE /book/{id}
┌─────────────────────────────────────────────────────────┐
│                     Client HTTP                         │
│          (navigateur, Postman, curl...)                  │
└─────────────────────────────────────────────────────────┘
```

### Au démarrage du serveur

```python
books = load_books()  # lit le JSON → liste d'objets Book en mémoire
```

### À chaque ajout (POST /books)

```python
books.append(book)    # ajoute en mémoire
save_books(books)     # sauvegarde tout le fichier JSON
```

### À chaque suppression (DELETE /book/{id})

```python
books.remove(book)    # supprime de la mémoire
save_books(books)     # sauvegarde tout le fichier JSON
```

---

## Résumé des concepts

| Concept | Utilité |
|---|---|
| `import json` | Importe le module pour lire/écrire du JSON |
| `open(fichier, mode)` | Ouvre un fichier en lecture (`"r"`) ou écriture (`"w"`) |
| `with ... as f` | Gestionnaire de contexte : ferme le fichier automatiquement |
| `json.load(f)` | Convertit JSON (fichier) → objet Python |
| `json.dump(data, f)` | Convertit objet Python → JSON (fichier) |
| `Book(**item)` | Crée un objet Book à partir d'un dict (décompression `**`) |
| `book.model_dump()` | Convertit un objet Book en dict Python |
| `[... for x in liste]` | List comprehension : crée une nouvelle liste à partir d'une autre |
| `-> type` | Annotation du type de retour d'une fonction |
| `param: type` | Annotation du type d'un paramètre |
