import random
import time
import textwrap

# ------------------------------------------------------------
# THE CLOCKWORK MENAGERIE
# A tiny terminal adventure about improbable creatures.
# ------------------------------------------------------------

NAMES = [
    "Aster", "Bramble", "Cinder", "Drift", "Echo", "Flume", "Glim", "Hush",
    "Ivy", "Jinx", "Kite", "Lumen", "Morrow", "Nettle", "Orbit", "Pebble",
    "Quill", "Rook", "Sable", "Tansy", "Umbra", "Vesper", "Wisp", "Xeno",
]

TRAITS = [
    "whispers to magnets", "sleeps sideways", "collects lost Tuesdays",
    "glows when someone lies", "hates the number seven", "grows tiny umbrellas",
    "purrs in hexadecimal", "casts shadows in the wrong direction",
    "remembers tomorrow", "wears a coat made of static", "sings to spoons",
    "barks at ghosts", "refuses to walk uphill", "smells like rainbows",
]

HABITATS = [
    "Cloud Conservatory", "Moonlit Aquarium", "Clockwork Orchard",
    "Teacup Desert", "Underground Library", "Pixel Swamp",
    "Glasshouse of Echoes", "Pocket Volcano", "Velvet Observatory",
    "Gravity Greenhouse", "Ink Lagoon", "Carousel Cemetery",
    "Whispering Attic", "Mirror Mine", "Upside-Down Bakery",
    "Thunder Tapestry", "Subway to Somewhere", "Secret Garden",
]

ITEMS = [
    "brass acorn", "silver crumb", "bent key", "warm pebble", "paper moon",
    "tiny storm", "invisible sock", "glass noodle", "clockwork beetle",
    "smiling seed", "philosophical bubble", "folded horizon",
    "cursed button", "lightning marble", "map fragment", "oak wand",
    "tin star", "sleeping coin", "velvet thorn", "pocket thunder",
]

CREATURE_NAMES = [
    "Fizzlehorn", "Moonbadger", "Snugglewyrm", "Nebuloon",
    "Pocket Kraken", "Socktopus", "Lantern Fox", "Cloudmoth",
    "Grumblegriff", "Moss Jester", "Iron Bunny", "Void Finch",
    "Cogcrawler", "Riddle Boar", "Star Sloth", "Thunder Toad",
]

ROOM_DESCRIPTIONS = [
    "Every doorway is exactly slightly too tall.",
    "The walls hum at a frequency that makes decisions difficult.",
    "Someone has wallpapered the ceiling with maps of imaginary oceans.",
    "A blue wind carefully rearranges the furniture.",
    "You see your footsteps arrive before you take them.",
    "The floor is patient, though the ceiling seems nervous.",
    "Tiny brass birds have built a nest inside the weather.",
    "A soft bell rings when nobody expects it.",
]

COLORS = ["amber", "violet", "sea-green", "cobalt", "coral", "silver", "indigo"]


class Creature:
    def __init__(self, species=None):
        self.name = random.choice(NAMES)
        self.species = species or random.choice(CREATURE_NAMES)
        self.trait = random.choice(TRAITS)
        self.habitat = random.choice(HABITATS)
        self.color = random.choice(COLORS)
        self.mood = random.choice(["curious", "sleepy", "irritated", "enchanted", "hungry"])
        self.friendliness = random.randint(1, 10)
        self.curiosity = random.randint(1, 10)
        self.energy = random.randint(3, 10)
        self.max_health = random.randint(8, 15)
        self.health = self.max_health
        self.strength = random.randint(2, 6)
        self.defeated = False
        self.inventory = []

    def describe(self):
        return (
            f"A {self.color} {self.species} named {self.name}. "
            f"It {self.trait}, looks {self.mood}, and prefers {self.habitat}."
        )

    def examine(self):
        print("\n" + self.describe())
        print(f"Friendliness: {self.friendliness}/10")
        print(f"Curiosity: {self.curiosity}/10")
        print(f"Energy: {self.energy}/10")
        print(f"Health: {self.health}/{self.max_health}")
        print(f"Strength: {self.strength}")
        if self.inventory:
            print("Possessions: " + ", ".join(self.inventory))
        else:
            print("Possessions: absolutely nothing, suspiciously.")


class Room:
    def __init__(self, number):
        self.number = number
        self.name = random.choice(HABITATS)
        self.description = random.choice(ROOM_DESCRIPTIONS)
        self.color = random.choice(COLORS)
        self.creatures = []
        self.items = []
        self.exit = random.choice(["north", "south", "east", "west"])

    def populate(self, creature_count=2):
        for _ in range(random.randint(0, creature_count)):
            self.creatures.append(Creature())
        for _ in range(random.randint(0, 3)):
            self.items.append(random.choice(ITEMS))

    def show(self):
        print(f"\n=== Room {self.number}: {self.name} ===")
        print(self.description)
        print(f"The exit is to the {self.exit}.")
        if self.creatures:
            print("Creatures here:")
            for creature in self.creatures:
                print("  - " + creature.describe())
        else:
            print("No creature can be seen. This is probably a good sign.")
        if self.items:
            print("Objects here: " + ", ".join(self.items))
        else:
            print("Objects here: none worth itemizing.")


class Menagerie:
    def __init__(self, seed=None):
        self.seed = seed or random.randrange(1, 999999)
        random.seed(self.seed)
        self.rooms = [Room(i) for i in range(1, 17)]
        for room in self.rooms:
            room.populate()
        self.current = 0
        self.backpack = []
        self.visited = {0}
        self.energy = 20
        self.health = 20
        self.max_health = 20
        self.strength = 5
        self.oddities_collected = 0
        self.creatures_defeated = 0

    def total_creatures(self):
        return sum(len(room.creatures) for room in self.rooms)

    def room(self):
        return self.rooms[self.current]

    def move(self):
        if self.energy <= 0:
            print("You are too tired to travel. Try to rest.")
            return
        old = self.current
        choices = [i for i in range(len(self.rooms)) if i != old]
        self.current = random.choice(choices)
        self.visited.add(self.current)
        self.energy -= 1
        print(f"You travel {self.room().exit}, taking a shortcut through a dream.")

    def take(self):
        room = self.room()
        if not room.items:
            print("There is nothing here that can be responsibly carried.")
            return
        item = room.items.pop()
        self.backpack.append(item)
        self.oddities_collected += 1
        print(f"You pocket the {item}.")

    def rest(self):
        room = self.room()
        recovered = random.randint(2, 5)
        self.energy = min(20, self.energy + recovered)
        recovered_health = random.randint(1, 4)
        self.health = min(self.max_health, self.health + recovered_health)
        print(f"You nap for three unreliable minutes. Energy restores to {self.energy}; health to {self.health}.")
        for creature in room.creatures:
            if creature.mood in ("sleepy", "hungry"):
                creature.energy = min(10, creature.energy + 2)

    def greet(self):
        room = self.room()
        if not room.creatures:
            print("You greet the silence. The silence files a report.")
            return
        creature = random.choice(room.creatures)
        creature.friendliness = min(10, creature.friendliness + random.randint(0, 2))
        print(f"You greet {creature.name}.")
        if creature.friendliness >= 7:
            print(f"{creature.name} gifts you a {random.choice(ITEMS)}!")
            self.backpack.append(random.choice(ITEMS))
        else:
            print(f"{creature.name} accepts the greeting cautiously.")

    def feed(self):
        room = self.room()
        if not room.creatures:
            print("No one asks for snacks.")
            return
        creature = random.choice(room.creatures)
        creature.mood = "enchanted"
        creature.friendliness = min(10, creature.friendliness + 3)
        creature.energy = min(10, creature.energy + 2)
        print(f"You feed {creature.name} a perfectly square sandwich.")

    def throw_item(self):
        if not self.backpack:
            print("Your backpack contains only your future plans.")
            return
        item = random.choice(self.backpack)
        self.backpack.remove(item)
        target = random.choice(["moon", "floor", "clock", "silence", "custodian"])
        print(f"You toss the {item} at the {target}. It refuses to return.")

    def fight(self, name=None):
        room = self.room()
        alive = [creature for creature in room.creatures if not creature.defeated]
        if not alive:
            print("There is nothing here spoiling for a fight.")
            return

        creature = None
        if name:
            matches = [c for c in alive if c.name.lower().startswith(name.lower())]
            creature = matches[0] if matches else None
        else:
            creature = random.choice(alive)
        if creature is None:
            print("No matching creature will accept combat in the name of sense.")
            return

        weapon_bonus = 0
        if self.backpack:
            weapon_items = [item for item in self.backpack if item in ("oak wand", "cursed button", "lightning marble", "clockwork beetle")]
            if weapon_items:
                weapon_bonus = random.randint(1, 3)

        player_damage = random.randint(2, 5) + self.strength // 2 + weapon_bonus
        creature.health -= player_damage
        print(f"You strike {creature.name} for {player_damage} damage!")

        if creature.health <= 0:
            creature.health = 0
            creature.defeated = True
            self.creatures_defeated += 1
            reward = random.choice(ITEMS)
            self.backpack.append(reward)
            print(f"{creature.name} tumbles into the prize dimension and drops a {reward}.")
            return

        creature_damage = max(1, random.randint(1, creature.strength))
        self.health -= creature_damage
        print(f"{creature.name} retaliates for {creature_damage} damage. Your health: {self.health}/{self.max_health}")
        if self.health <= 0:
            self.health = 0
            print("You are defeated, but the Menagerie is polite enough to keep you unconscious under the exit sign.")

    def status(self):
        print("\n=== Curator Status ===")
        print(f"Seed: {self.seed}")
        print(f"Health: {self.health}/{self.max_health}")
        print(f"Strength: {self.strength}")
        print(f"Energy: {self.energy}/20")
        print(f"Rooms visited: {len(self.visited)}/16")
        print(f"Oddities collected: {self.oddities_collected}")
        print(f"Creatures defeated: {self.creatures_defeated}")
        print("Backpack: " + (", ".join(self.backpack) if self.backpack else "empty"))

    def random_event(self):
        events = [
            "A staircase unfolds itself from a loaf of bread.",
            "Three ghosts ask whether you have seen their Tuesday.",
            "The lights blink in semaphore. It may mean 'cake.'",
            "A small cloud follows you for six steps, then reconsiders.",
            "A door apologizes for existing on the wrong side.",
            "Every clock in the room begins counting backward.",
            "A map sneezes and reveals a hidden corridor.",
            "The carpet develops a tactical interest in your shoes.",
            "An invisible referee blows a whistle and declares a duel.",
            "A family portrait challenges you to arm-wrestling.",
            "The exit signs form a tiny, disapproving crowd.",
        ]
        print("  * " + random.choice(events))


def type_text(text, delay=0.012):
    wrapped = textwrap.fill(text, width=72)
    for line in wrapped.splitlines():
        print(line)
        time.sleep(delay)


def print_help():
    print("\nCommands:")
    print("  look  - examine the current room")
    print("  move  - travel somewhere new")
    print("  take  - pocket an object")
    print("  greet - say hello to a random creature")
    print("  feed  - offer a square sandwich")
    print("  throw - throw away a backpack item")
    print("  rest  - recover energy and health")
    print("  fight [creature] - fight a creature (e.g. 'fight Aster')")
    print("  bag   - inspect your status")
    print("  help  - show this list")
    print("  quit  - leave the menagerie")


def intro():
    print("==========================================")
    print("       THE CLOCKWORK MENAGERIE")
    print("==========================================")
    type_text("You are the night curator of an impossible natural history museum.")
    type_text("Sixteen rooms exist behind the main door. Most of them contain animals.")
    type_text("A few contain documentation for animals that refuse to exist.")


def parse_command(command, menagerie):
    command = command.lower().strip()
    if command in ("look", "l"):
        menagerie.room().show()
    elif command in ("move", "m", "walk"):
        menagerie.move()
        menagerie.random_event()
        menagerie.room().show()
    elif command in ("take", "get", "grab"):
        menagerie.take()
    elif command in ("greet", "hello"):
        menagerie.greet()
    elif command in ("feed", "snack"):
        menagerie.feed()
    elif command in ("throw", "discard"):
        menagerie.throw_item()
    elif command in ("rest", "sleep"):
        menagerie.rest()
    elif command == "fight" or command.startswith("fight "):
        name = command[6:].strip() if command.startswith("fight ") else None
        menagerie.fight(name)
    elif command in ("bag", "status", "inventory"):
        menagerie.status()
    elif command in ("help", "?"):
        print_help()
    elif command in ("quit", "exit", "leave"):
        print("The exit asks you to sign out in pencil.")
        return False
    elif command == "dance":
        print("You perform a dance that is 34% jazz and 66% local ordinance.")
    elif command == "sing":
        print("The room listens, despite not being invited.")
    elif command == "collect them all":
        menagerie.oddities_collected += 1
        print("You have found a sentence hiding in the code.")
    elif command.startswith("examine "):
        name = command[8:].lower()
        matches = [c for c in menagerie.room().creatures if c.name.lower().startswith(name)]
        if matches:
            matches[0].examine()
        else:
            print("No creature answers to that name.")
    else:
        print("The Menagerie does not recognize that instruction.")
    return True


def ending(menagerie):
    print("\n==========================================")
    print("             DAWN CATALOGUE")
    print("==========================================")
    print(f"Rooms visited: {len(menagerie.visited)}")
    print(f"Creatures encountered: {menagerie.total_creatures()}")
    print(f"Collected oddities: {menagerie.oddities_collected}")
    print(f"Creatures defeated: {menagerie.creatures_defeated}")
    if len(menagerie.visited) >= 16:
        print("You have completed the Grand Circular Absurdity.")
    elif menagerie.oddities_collected >= 5:
        print("The museum will be noisy with your finds.")
    else:
        print("You leave less than you arrived with. This may count as success.")


def main():
    intro()
    menagerie = Menagerie()
    print(f"\nTonight's configuration seed: {menagerie.seed}")
    print_help()
    menagerie.room().show()

    while True:
        try:
            command = input("\ncurator> ")
        except (EOFError, KeyboardInterrupt):
            print("\nThe Menagerie closes itself politely.")
            ending(menagerie)
            break

        if not parse_command(command, menagerie):
            ending(menagerie)
            break

        if menagerie.health <= 0:
            print("\nThe final bell tolls for the night curator.")
            ending(menagerie)
            break
        if len(menagerie.visited) >= 16 and menagerie.energy < 4:
            print("\nA final bell rings: the museum has accepted your service.")
            ending(menagerie)
            break


if __name__ == "__main__":
    main()
