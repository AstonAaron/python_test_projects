import random


class Room:
    def __init__(self, description, exits, items=None, enemy=None):
        self.description = description
        self.exits = exits
        self.items = list(items or [])
        self.enemy = enemy

    def __getitem__(self, key):
        return getattr(self, key)

    def __setitem__(self, key, value):
        setattr(self, key, value)


class Enemy:
    def __init__(self, name, health, attack_power, intro, death_message=None, player_death_message=None):
        self.name = name
        self.health = health
        self.max_health = health
        self.attack_power = attack_power
        self.intro = intro  # flavor text shown while the enemy is alive
        self.death_message = death_message  # optional custom text shown when the enemy is defeated
        self.player_death_message = player_death_message  # optional custom text shown if the enemy kills the player

    def is_alive(self):
        return self.health > 0


rooms = {
    "outside": Room(
        "You are outside the mannor. The door is unlocked. \nA path leads away from the house, where you came from.",
        {"north": "foyer", "south": "pathway"},
        []
    ),
    "pathway": Room(
        "You are on a pathway leading away from the house. \nWhy are we here again?",
        {"north": "outside"},
        []
    ),
    "foyer": Room(
        "You are in the foyer. Dust covers the floor. Doors lead east and west.",
        {"south": "outside", "east": "library", "west": "kitchen"},
        ["key"]
    ),
    "library": Room(
        "Tall bookshelves surround you. One book seems oddly out of place.",
        {"west": "foyer", "east": "Garden"},
        ["book", "sword"]
    ),
    "Garden": Room(
        "You are in a beautiful Garden. it is peaceful. \nApples are on the trees. They are irelevent. \nI just wanted to mention them so Tomas can get annoyed i wont let him pick them.",
        {"west": "library"},
        ["potion"]
    ),
    "kitchen": Room(
        "You are in an old kitchen. A locked trapdoor is on the floor, and a door leads to the outback.",
        {"east": "foyer", "outback": "outback", "down": "cellar"},
        ["lantern"]
    ),
    "outback": Room(
        "You are in the outback. you hear sturring in the bushes.",
        {"south": "kitchen", "investigate": "bushes"},
        ["potion"]
    ),
    "bushes": Room(
        "You investigate the bushes and find a.. JESUS CHRIST WHAT IS THAT THING! \nYou really messed up this time!",
        {"back": "outback"},
        [],
        enemy=Enemy("Killer Bear", health=100, attack_power=25,
                    intro="A massive bear with bloodshot eyes and sharp claws charges at you!",
                    death_message=(
                        "With a final, desperate swing, you land the killing blow. \n"
                        "The Killer Bear lets out a earth-shaking roar and collapses onto the ground, \n"
                        "the bushes falling silent around you. Your hands are shaking, but you're alive.\n"
                        "You need new pants after that."
                    ),
                    player_death_message=(
                        "The Killer Bear swats you aside like a ragdoll. \n"
                        "You fucking idiot, you thought fighting a bear was a good idea. \n"
                        "You are dead. Your blood line deserves to be forgotten, Goodbye."
                    ))
    ),
    "secret room": Room(
        "You found a secret room filled with ancient markings ooo wonder if that will be relevent. "
        "However it's too dark in here to see much.",
        {"south": "library"},
        [],
        enemy=Enemy("goblin", health=30, attack_power=8,
                    intro="A screaming goblin guards the room! \nHe claims we broke into his house!")
    ),
    "cellar": Room(
        "The cellar is dark and cold. You can barely make out the corners of the room.",
        {"up": "kitchen"},
        [],
        enemy=Enemy("giant rat", health=18, attack_power=5,
                    intro="A giant rat hisses at you from the shadows!")
    ),
    "vault": Room(
        "A hidden vault behind the cellar wall. Something shiny rests in the corner.",
        {"up": "cellar"},
        ["ruby"]
    )
}

# --- combat / player config ---
WEAPONS = {"sword": 15}       # item -> damage
FISTS_DAMAGE = 5              # damage with no weapon
HEALING_ITEMS = {"potion": 30}  # item -> HP restored

PLAYER_MAX_HEALTH = 100
player_health = PLAYER_MAX_HEALTH

current_room = "outside"
previous_room = None
inventory = []
game_running = True

# --- puzzle state ---
secret_room_unlocked = False   # book used in the library
treasure_revealed = False      # lantern used in the secret room
vault_code_found = False       # the wall code has been read
vault_passage_revealed = False  # lantern used in the cellar (finds the keypad door)
vault_unlocked = False         # correct code entered on the keypad
trapdoor_unlocked = False      # key used on the trapdoor in the kitchen

VAULT_CODE = "python"


def show_room():
    room = rooms[current_room]
    print("\n" + room["description"])

    enemy = room["enemy"]
    if enemy and enemy.is_alive():
        print(enemy.intro)
        print(f"({enemy.name} HP: {enemy.health}/{enemy.max_health})")

    if room["items"]:
        print("You see:", ", ".join(room["items"]))

    print("Exits:", ", ".join(room["exits"].keys()))


def show_help():
    print("""
Commands:
  go north/east/south/west/up/down
  take item
  drop item
  attack (or fight)
  flee (or run)
  use item
  code XXXX
  inventory
  status
  look
  help
  quit
""")


def move(direction):
    global current_room, previous_room

    room = rooms[current_room]

    enemy = room["enemy"]
    if enemy and enemy.is_alive():
        print(f"The {enemy.name} blocks your way! You must fight or flee first.")
        return

    if direction not in room["exits"]:
        print("You cannot go that way.")
        return

    # Locked cellar rule
    if current_room == "kitchen" and direction == "down":
        if not trapdoor_unlocked:
            print("The trapdoor is locked. Maybe try using the key on it.")
            return

    previous_room = current_room
    current_room = room["exits"][direction]
    show_room()


def take_item(item):
    room = rooms[current_room]

    enemy = room["enemy"]
    if enemy and enemy.is_alive():
        print(f"You can't grab anything while the {enemy.name} is attacking you!")
        return

    if item not in room["items"]:
        print("That item is not here.")
        return

    room["items"].remove(item)
    inventory.append(item)
    print(f"You picked up the {item}.")

    check_win()


def drop_item(item):
    if item not in inventory:
        print("You do not have that item.")
        return

    inventory.remove(item)
    rooms[current_room]["items"].append(item)
    print(f"You dropped the {item}.")


def get_player_damage():
    best = FISTS_DAMAGE
    for weapon, dmg in WEAPONS.items():
        if weapon in inventory and dmg > best:
            best = dmg
    variance = random.randint(-2, 3)
    return max(1, best + variance)


def attack():
    global player_health

    room = rooms[current_room]
    enemy = room["enemy"]

    if not enemy or not enemy.is_alive():
        print("There is nothing here to fight.")
        return

    damage = get_player_damage()
    enemy.health -= damage
    print(f"You attack the {enemy.name} for {damage} damage!")

    if not enemy.is_alive():
        if enemy.death_message:
            print(enemy.death_message)
        else:
            print(f"You defeated the {enemy.name}!")
        return

    incoming = enemy.attack_power + random.randint(-1, 2)
    incoming = max(1, incoming)
    player_health -= incoming
    print(f"The {enemy.name} attacks you for {incoming} damage!")
    print(f"Your health: {player_health}/{PLAYER_MAX_HEALTH}")

    check_death(enemy)


def flee():
    global current_room, player_health

    room = rooms[current_room]
    enemy = room["enemy"]

    if not enemy or not enemy.is_alive():
        print("There is nothing to flee from.")
        return

    if previous_room is None:
        print("There's nowhere to flee to!")
        return

    print(f"You flee from the {enemy.name}!")
    hit = max(1, enemy.attack_power // 2)
    player_health -= hit
    print(f"The {enemy.name} gets a hit in as you run! You take {hit} damage.")
    print(f"Your health: {player_health}/{PLAYER_MAX_HEALTH}")

    check_death(enemy)
    if game_running:
        current_room = previous_room
        show_room()


def try_special_use(item):
    """Handle context-specific item uses (puzzles). Returns True if handled."""
    global secret_room_unlocked, treasure_revealed, vault_code_found, vault_passage_revealed
    global trapdoor_unlocked

    if item == "key" and current_room == "kitchen":
        if trapdoor_unlocked:
            print("The trapdoor is already unlocked.")
        else:
            trapdoor_unlocked = True
            print("You fit the key into the trapdoor lock. It clicks open!")
        return True

    if item == "book" and current_room == "library":
        if secret_room_unlocked:
            print("You've already unlocked the passage to the north.")
        else:
            secret_room_unlocked = True
            rooms["library"]["exits"]["north"] = "secret room"
            print("Flipping through the odd book, you trigger a hidden mechanism.")
            print("A passage opens to the north!")
        return True

    if item == "lantern" and current_room == "secret room":
        if treasure_revealed:
            print("The lantern light already revealed everything in here.")
        else:
            treasure_revealed = True
            vault_code_found = True
            rooms["secret room"]["items"].append("treasure")
            print("You hold up the lantern. Its light glints off something in the corner - treasure!")
            print(f'The ancient markings on the wall resolve into a single word: "{VAULT_CODE}"')
            print("You should remember that.")
        return True

    if item == "lantern" and current_room == "cellar":
        if vault_passage_revealed:
            print("The lantern light already revealed the hidden door.")
        else:
            vault_passage_revealed = True
            print("The lantern light reveals a hidden door set into the wall, sealed with a keypad.")
            print("It looks like it needs a code. (try: code XXXX)")
        return True

    return False


def use_item(item):
    global player_health

    if item not in inventory:
        print("You do not have that item.")
        return

    if try_special_use(item):
        return

    if item in HEALING_ITEMS:
        heal = HEALING_ITEMS[item]
        player_health = min(PLAYER_MAX_HEALTH, player_health + heal)
        inventory.remove(item)
        print(f"You use the {item} and restore {heal} health.")
        print(f"Health: {player_health}/{PLAYER_MAX_HEALTH}")
    else:
        print(f"You can't use the {item} right now.")


def enter_code(code):
    global vault_unlocked

    if current_room != "cellar":
        print("There is no keypad here.")
        return

    if not vault_passage_revealed:
        print("You don't see anything to enter a code into here.")
        return

    if vault_unlocked:
        print("The vault door is already open.")
        return

    if code == VAULT_CODE:
        vault_unlocked = True
        rooms["cellar"]["exits"]["down"] = "vault"
        print("The keypad beeps green. The hidden door slides open, revealing a passage down!")
    else:
        print("The keypad flashes red. Incorrect code.")


def check_death(enemy=None):
    global game_running
    if player_health <= 0:
        if enemy and enemy.player_death_message:
            print("\n" + enemy.player_death_message)
        else:
            print("\nYou have died. Game over.")
        game_running = False


def check_win():
    if "treasure" in inventory and "ruby" in inventory:
        print("\nYou collected the treasure and the ruby!")
        print("You won the game!")
        quit()


def handle_command(command):
    if command == "":
        print("Please enter a command.")
        return

    words = command.lower().split()

    if words[0] == "go":
        if len(words) < 2:
            print("Go where?")
        else:
            move(words[1])

    elif words[0] == "take":
        if len(words) < 2:
            print("Take what?")
        else:
            item = " ".join(words[1:])
            take_item(item)

    elif words[0] == "drop":
        if len(words) < 2:
            print("Drop what?")
        else:
            item = " ".join(words[1:])
            drop_item(item)

    elif words[0] in ("attack", "fight"):
        attack()

    elif words[0] in ("flee", "run"):
        flee()

    elif words[0] == "use":
        if len(words) < 2:
            print("Use what?")
        else:
            item = " ".join(words[1:])
            use_item(item)

    elif words[0] == "code":
        if len(words) < 2:
            print("Enter what code?")
        else:
            enter_code(words[1])

    elif words[0] == "inventory":
        if inventory:
            print("Inventory:", ", ".join(inventory))
        else:
            print("Your inventory is empty.")

    elif words[0] == "status":
        print(f"Health: {player_health}/{PLAYER_MAX_HEALTH}")

    elif words[0] == "look":
        show_room()

    elif words[0] == "help":
        show_help()

    elif words[0] == "quit":
        print("Thanks for playing!")
        quit()

    else:
        print("I do not understand that command.")


print("Welcome to The Adventure Game!")
print("Type 'help' to see commands.")
show_room()

while game_running:
    user_input = input("\n> ")
    handle_command(user_input)

if not game_running:
    print("\nGame over. Thanks for playing!")
