import sys
import os
import random
import string
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models.user import User
from app.models.category import Category
from app.models.book import Book
from app.utils.token import hash_password

DATABASE_URL = "mysql+pymysql://root:@localhost:3306/readsphere_db"
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
Session = sessionmaker(bind=engine)
db = Session()

CATEGORIES = [
    ("Fiction", "Classic and contemporary fiction"),
    ("Non-Fiction", "Informative and factual writing"),
    ("Science Fiction", "Speculative fiction exploring futuristic concepts"),
    ("Fantasy", "Magical and supernatural worlds"),
    ("Mystery", "Thrilling whodunits and suspense"),
    ("Romance", "Love stories and relationships"),
    ("Horror", "Scary and disturbing tales"),
    ("Biography", "Life stories of real people"),
    ("History", "Historical events and analysis"),
    ("Philosophy", "Philosophical thoughts and ideas"),
    ("Science", "Scientific discoveries and explanations"),
    ("Technology", "Tech innovation and digital world"),
    ("Self-Help", "Personal development and growth"),
    ("Poetry", "Verses and lyrical expressions"),
    ("Children", "Stories for young readers"),
    ("Bangla Literature", "Classic and modern Bangla writing"),
    ("Travel", "Travelogues and adventure"),
    ("Psychology", "Understanding the human mind"),
    ("Business", "Entrepreneurship and management"),
    ("Art & Design", "Creative arts and visual design"),
]

USERS = [
    ("Admin", "admin@readsphere.com", "admin123", "admin"),
    ("Reader One", "reader@readsphere.com", "reader123", "reader"),
    ("Guest User", "guest@readsphere.com", "guest123", "reader"),
]

FIRST_WORDS = [
    "The", "A", "Beyond", "Echoes of", "Whispers of", "Chronicles of", "Tales from",
    "Secrets of", "Dreams of", "Journey to", "The Last", "The Hidden", "The Silent",
    "The Eternal", "The Infinite", "Pathways to", "Visions of", "Memories of",
    "Shadows of", "Light and", "Darkness and", "Between", "Within", "Above",
    "Below", "Before", "After", "Through", "Against", "Across", "Into",
    "Return to", "Escape from", "Legacy of", "Triumph of", "The Art of",
    "The Science of", "On the Edge of", "Dawn of", "Twilight of",
]

SECOND_WORDS = [
    "Light", "Darkness", "Time", "Space", "Love", "War", "Peace", "Hope",
    "Silence", "Thunder", "Destiny", "Fate", "Dreams", "Shadows", "Stars",
    "Oceans", "Mountains", "Forests", "Rivers", "Skies", "Horizons",
    "Kingdoms", "Empires", "Worlds", "Universe", "Mind", "Soul", "Heart",
    "Winds", "Storms", "Fire", "Ice", "Rain", "Snow", "Dust", "Gold",
    "Silver", "Crystal", "Obsidian", "Velvet", "Iron", "Steel",
    "Wolves", "Eagles", "Dragons", "Phoenix", "Lions", "Serpents",
    "Courage", "Honor", "Glory", "Mystery", "Secrets", "Truth",
    "Lies", "Betrayal", "Redemption", "Vengeance", "Forgiveness",
    "Memory", "Forgotten", "Ancient", "Eternal", "Forgotten", "Lost",
    "Hidden", "Burning", "Frozen", "Rising", "Falling", "Broken",
    "Mended", "Shattered", "Bound", "Free", "Boundless", "Endless",
    "Beginning", "Ending", "Journey", "Quest", "Adventure", "Legacy",
]

AUTHOR_FIRST = [
    "James", "Sarah", "Michael", "Emma", "David", "Olivia", "Robert", "Isabella",
    "Daniel", "Sophia", "William", "Mia", "John", "Charlotte", "Thomas", "Amelia",
    "Alexander", "Harper", "Benjamin", "Evelyn", "Ethan", "Abigail", "Lucas",
    "Emily", "Mason", "Ella", "Logan", "Avery", "Henry", "Scarlett", "Sebastian",
    "Grace", "Jack", "Chloe", "Owen", "Victoria", "Samuel", "Riley", "Ryan",
    "Aria", "Nathan", "Lily", "Caleb", "Zoey", "Christian", "Penelope", "Andrew",
    "Layla", "Joshua", "Nora", "Marcus", "Hannah", "Adrian", "Eleanor", "Hunter",
    "Hazel", "Charles", "Violet", "Aaron", "Aurora", "Elena", "Rosa", "Yuki",
    "Kenji", "Priya", "Amara", "Carlos", "Nina", "Aisha", "Marco", "Chen",
    "Lucia", "Rabindranath", "Thich", "Tenzin", "Isla", "Fiona", "Declan",
]

AUTHOR_LAST = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
    "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
    "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill",
    "Flores", "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell",
    "Mitchell", "Carter", "Roberts", "Gomez", "Phillips", "Evans", "Turner",
    "Diaz", "Parker", "Cruz", "Edwards", "Collins", "Reyes", "Stewart", "Morris",
    "Morales", "Murphy", "Cook", "Rogers", "Morgan", "Peterson", "Cooper",
    "Reed", "Bailey", "Bell", "Gomez", "Kelly", "Howard", "Ward", "Cox",
    "Richardson", "Wood", "Watson", "Brooks", "Bennett", "Gray", "James",
    "Mitchell", "Mitchell", "Ross", "Foster", "Price", "Cross", "Stone",
    "Martin", "Grant", "Chen", "Park", "Kim", "Zhang", "Tanaka", "Patel",
    "Sharma", "Russo", "Fernandez", "Bianchi", "Dumont", "Phillips", "Sterling",
    "Morrison", "Grant", "Collins", "Fox", "Hill", "Lane", "Chang", "Roberts",
    "Sullivan", "Rahman", "Simmons", "Mendez", "Brooks", "Okafor", "Walsh",
    "Torres", "Park", "Min", "Dorje", "Webb", "Grey", "Blake", "Legacy",
    "Martin", "Nash", "Cruz", "Edwards", "Zara", "Sophie", "Ava", "Nora",
    "Victor", "Nova", "Sister", "Professor", "Samantha", "Jackie",
]

DESC_TEMPLATES = [
    "A gripping {cat_lower} masterpiece that explores the depths of human {emotion} and the resilience of the human spirit.",
    "Set in a world where {concept}, this {cat_lower} story weaves a tale of {emotion} and discovery.",
    "An unforgettable journey through {concept}, challenging everything we thought we knew about {theme}.",
    "With stunning prose and unforgettable characters, this {cat_lower} work explores {concept} and {theme}.",
    "A tour de force that blends {concept} with raw {emotion}, creating a narrative that lingers long after the final page.",
    "In this {cat_lower} tour de force, the author masterfully examines {concept} through the lens of {theme}.",
    "Bold, inventive, and deeply moving, this {cat_lower} work redefines what it means to explore {concept}.",
    "An intimate exploration of {theme} that challenges readers to reconsider their understanding of {concept}.",
    "Compelling and thought-provoking, this {cat_lower} narrative dives deep into {concept} with unflinching honesty.",
    "A masterful meditation on {theme}, weaving together {concept} in ways that are both surprising and inevitable.",
    "This {cat_lower} work peels back the layers of {theme}, revealing truths about {concept} that are hard to ignore.",
    "Boldly tackling {concept}, this {cat_lower} narrative is both a warning and a celebration of {theme}.",
    "An immersive experience that transports readers through {concept}, illuminating the darkest corners of {theme}.",
    "With the precision of a surgeon and the heart of a poet, this {cat_lower} work examines {concept}.",
    "A sweeping {cat_lower} epic that spans {concept}, ultimately arriving at profound truths about {theme}.",
]

EMOTIONS = ["love", "loss", "resilience", "courage", "hope", "despair", "redemption", "wonder", "curiosity", "grief", "joy", "fear", "loneliness", "connection"]
CONCEPTS = ["the passage of time", "the nature of consciousness", "the boundaries of reality", "the power of memory", "the meaning of identity", "the cost of ambition", "the weight of the past", "the fragility of trust", "the beauty of impermanence", "the search for truth"]
THEMES = ["love and loss", "power and corruption", "truth and deception", "nature and civilization", "individual and society", "tradition and innovation", "freedom and fate", "knowledge and ignorance", "creation and destruction", "past and future"]
CAT_LOWERS = ["fiction", "science fiction", "fantasy", "mystery", "romance", "horror", "non-fiction", "poetry", "philosophy", "thriller"]

CHAPTER_TITLES = [
    "The Beginning", "Awakening", "Crossroads", "Whispers in the Dark", "The Revelation",
    "Convergence", "Shadows and Light", "The Journey", "Breaking Point", "Redemption",
    "The Turning", "Echoes", "Fractures", "New Horizons", "The Storm",
    "Reflections", "Uncharted", "The Descent", "Rising Sun", "Final Breath",
    "Silent Thunder", "The Bridge", "Embers", "Twilight Hour", "The Catalyst",
    "Undertow", "Migration", "The Threshold", "Burning Bright", "Aftermath",
    "The Reckoning", "Transit", "Labyrinth", "The Offering", "Resonance",
    "The Mosaic", "Drift", "Keystone", "The Unraveling", "Meridian",
    "Tides", "The Compass", "Fragments", "The Anchor", "HORIZONS",
    "The Crucible", "Inheritance", "The Summit", "Ebb and Flow", "The Passage",
]

PARAGRAPHS = [
    "The world outside the window had changed in ways she could never have imagined when she first arrived here all those years ago. The trees had grown taller, the streets wider, and the people carried themselves differently, as if the very air had shifted beneath their feet.",
    "Time moved differently here, stretching and compressing like a living thing that breathed with the seasons. What felt like moments to some stretched into years for others, and the truth of it lay somewhere in the space between heartbeats.",
    "He watched the light play across the surface of the water, each ripple carrying a memory he thought he had forgotten. The lake was a mirror of the past, reflecting not what was but what could have been in another life, under different stars.",
    "There was a certain beauty in the decay, a reminder that even endings could be graceful and meaningful. The old house stood with quiet dignity, its weathered walls holding stories that no living person remembered but that the stones themselves seemed to whisper about on cold nights.",
    "She traced the lines on the map, following routes that had been traveled by thousands before her. Each path told a story, each destination was a chapter in the long book of human wandering and the eternal search for something more.",
    "Every choice carried weight, every decision a ripple that spread outward in ways both seen and unseen. The consequences of a single moment could echo across decades, shaping the lives of people who would never know the name of the one who set events in motion.",
    "The silence between them was not empty but full of all the things they could not bring themselves to say. Words had failed them long ago, and now they communicated in glances and gestures, a language written in the spaces between breaths.",
    "Morning came reluctantly, as if the sun itself was hesitant to illuminate what the night had concealed. Shadows lingered in corners and doorways, holding secrets that daylight would eventually expose but that still had a few precious hours of privacy.",
    "He found comfort in routine, in the small repetitions that gave shape and meaning to each passing day. The coffee cup in the same position, the newspaper folded the same way, the walk through the garden at the same hour each morning—these were the anchors of his existence.",
    "The garden had grown wild in his absence, tangled vines and unruly flowers creating a beautiful chaos that seemed to mock the neat rows he had once so carefully maintained. Nature, it seemed, preferred freedom to order.",
    "Music drifted from somewhere deep within the building, a melody that seemed to carry the weight of years and the lightness of forgotten joy. It was the kind of music that made you stop whatever you were doing and simply listen, letting the notes wash over you like warm rain.",
    "She spoke to him about the stars as if they were old friends, each constellation a chapter in an ancient story that had been told since the first humans looked up at the night sky and wondered what lay beyond their small corner of the world.",
    "The path ahead was uncertain, but there was courage in walking forward despite the unknown. She had learned that the bravest thing one could do was not to stand still in the face of fear but to take one step, then another, then another.",
    "Rain fell steadily on the cobblestones, each drop adding its voice to the symphony of the city. The streets glistened like rivers of light, and the world seemed to slow down, as if the rain had pressed a pause button on the usual chaos.",
    "He remembered the smell of old books, that particular mixture of paper and dust and accumulated knowledge that no digital replica could ever hope to capture. The library was a sanctuary, a place where time held its breath and the past was always present.",
    "The marketplace buzzed with energy, vendors calling out their wares in a chorus of commerce and community. Colors exploded from every stall—spices in ochre and crimson, fabrics in every shade imaginable, fresh fruits glistening with morning dew.",
    "She kept the letter in her pocket, a folded piece of paper that contained both an ending and a beginning. She had read it so many times that the words were beginning to fade, but she knew them by heart, and they lived inside her like a second heartbeat.",
    "The mountains stood like ancient sentinels, their peaks lost in clouds that moved like slow rivers of mist. They had watched civilizations rise and fall, had seen forests grow and retreat, had felt the footsteps of countless travelers on their ancient slopes.",
    "In the quiet hours of the night, the city revealed its true character, stripped of the noise and pretense of daylight. Neon signs flickered their lonely messages into empty streets, and the occasional footstep echoed like a heartbeat in the urban silence.",
    "He understood now that the journey had always been more important than any destination he had imagined. The moments of struggle, the periods of doubt, the times when he could see no path forward—all of it had been necessary, all of it had been the point.",
    "Stars appeared one by one, as if someone were carefully placing lights across a vast dark stage. The Milky Way stretched overhead like a river of diamonds, and for a moment, the smallness of human existence felt less like a limitation and more like a privilege.",
    "She realized that courage was not the absence of fear but the decision to move forward despite it. The trembling hands, the racing heart, the voice that wanted to scream—all of these were simply the body's way of saying that what mattered most lay just beyond the threshold of comfort.",
    "The forest breathed around them, alive with sounds both familiar and strange in the gathering dusk. Birds settled into their evening roosts, insects began their nightly chorus, and somewhere in the deep woods, a stream murmured its endless song to the stones.",
    "The old clock tower had not worked in decades, but it remained the heart of the village nonetheless. Children played in its shadow, lovers met beneath its archway, and on market days, its weathered stones bore witness to the joyous commerce of generations.",
    "Letters arrived irregularly, sometimes three in a week, sometimes not for months. Each one was a small miracle, a message from across the world that had traveled through countless hands and machines to arrive at this doorstep, bearing words that were both impossibly distant and intimately close.",
]


def generate_content(title, author, total_pages):
    chapters = []
    num_chapters = max(10, total_pages // 10)
    pages_per_chapter = total_pages // num_chapters
    paragraphs_per_chapter = max(3, pages_per_chapter * 3)

    for i in range(num_chapters):
        chapter_title = f"Chapter {i + 1}: {CHAPTER_TITLES[i % len(CHAPTER_TITLES)]}"
        chapter_paragraphs = [random.choice(PARAGRAPHS) for _ in range(paragraphs_per_chapter)]
        chapters.append(f"{chapter_title}\n\n" + "\n\n".join(chapter_paragraphs))

    return "\n\n".join(chapters)


def generate_book_title():
    title = random.choice(FIRST_WORDS) + " " + random.choice(SECOND_WORDS)
    if random.random() > 0.5:
        title += ": " + random.choice(SECOND_WORDS) + " " + random.choice(SECOND_WORDS)
    return title


def generate_book():
    cat_name = random.choice(CATEGORIES)
    cat_lower = cat_name[0].lower()
    title = generate_book_title()
    author = random.choice(AUTHOR_FIRST) + " " + random.choice(AUTHOR_LAST)
    total_pages = random.randint(80, 500)
    rating = round(random.uniform(2.5, 5.0), 1)
    desc = random.choice(DESC_TEMPLATES).format(
        cat_lower=random.choice(CAT_LOWERS),
        emotion=random.choice(EMOTIONS),
        concept=random.choice(CONCEPTS),
        theme=random.choice(THEMES),
    )
    return {
        "title": title,
        "author": author,
        "category": cat_name[0],
        "category_id_offset": CATEGORIES.index(cat_name),
        "description": desc,
        "rating": rating,
        "total_pages": total_pages,
    }


def seed_big():
    print("Seeding 500 books database...")

    existing = db.query(Category).count()
    if existing > 0:
        print(f"Database already has {existing} categories. Clearing all data...")
        db.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for table in ["activity_logs", "notifications", "user_achievements", "reading_goals",
                       "notes", "highlights", "reading_sessions", "reading_history",
                       "reviews", "reading_progress", "favorites", "bookmarks", "books",
                       "categories", "users"]:
            db.execute(text(f"TRUNCATE TABLE {table}"))
        db.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        db.commit()
        print("Cleared all data.")

    print("Creating categories...")
    cat_ids = {}
    for name, desc in CATEGORIES:
        cat = Category(name=name, description=desc)
        db.add(cat)
        db.flush()
        cat_ids[name] = cat.id
    db.commit()
    print(f"  Created {len(CATEGORIES)} categories.")

    print("Creating users...")
    for name, email, password, role in USERS:
        user = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role=role,
        )
        db.add(user)
    db.commit()
    print(f"  Created {len(USERS)} users.")

    print("Creating 500 books...")
    books = []
    seen_titles = set()
    for i in range(500):
        book_data = generate_book()
        while book_data["title"] in seen_titles:
            book_data = generate_book()
        seen_titles.add(book_data["title"])

        cat_id = cat_ids.get(book_data["category"], 1)
        content = generate_content(book_data["title"], book_data["author"], book_data["total_pages"])
        book = Book(
            title=book_data["title"],
            author=book_data["author"],
            category_id=cat_id,
            description=book_data["description"],
            content=content,
            price=round(random.uniform(2.99, 19.99), 2),
            rating=book_data["rating"],
            total_pages=book_data["total_pages"],
            estimated_reading_time=max(1, book_data["total_pages"] // 2),
            status="active",
        )
        db.add(book)
        books.append(book)

        if (i + 1) % 50 == 0:
            db.commit()
            print(f"  Created {i + 1}/500 books...")

    db.commit()
    total_books = db.query(Book).count()
    total_cats = db.query(Category).count()
    total_users = db.query(User).count()

    print(f"\nSeed complete! {total_users} users, {total_cats} categories, {total_books} books.")
    print("\nLogin credentials:")
    print("  Admin:    admin@readsphere.com / admin123")
    print("  Reader:   reader@readsphere.com / reader123")
    print("  Guest:    guest@readsphere.com / guest123")


if __name__ == "__main__":
    seed_big()
