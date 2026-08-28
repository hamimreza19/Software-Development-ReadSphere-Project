import sys
import os
import random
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

BOOKS_DATA = [
    {
        "title": "The Silent Echo",
        "author": "Sarah Mitchell",
        "category": "Fiction",
        "description": "A haunting tale of a small town where every whisper carries secrets that span generations.",
        "rating": 4.5,
        "total_pages": 320,
    },
    {
        "title": "Quantum Horizons",
        "author": "Dr. James Chen",
        "category": "Science Fiction",
        "description": "When quantum computing achieves consciousness, humanity must decide what it means to be alive.",
        "rating": 4.2,
        "total_pages": 280,
    },
    {
        "title": "Roots of Time",
        "author": "Amara Okafor",
        "category": "History",
        "description": "A sweeping narrative of African civilizations from ancient kingdoms to modern nations.",
        "rating": 4.7,
        "total_pages": 450,
    },
    {
        "title": "The Last Alchemist",
        "author": "Elena Russo",
        "category": "Fantasy",
        "description": "In a world where magic is fading, one young alchemist holds the key to restoring balance.",
        "rating": 4.3,
        "total_pages": 390,
    },
    {
        "title": "Mind Unveiled",
        "author": "Prof. David Park",
        "category": "Psychology",
        "description": "Breaking down the mysteries of the subconscious mind through cutting-edge research.",
        "rating": 4.6,
        "total_pages": 310,
    },
    {
        "title": "Beneath the Stars",
        "author": "Lucia Fernandez",
        "category": "Romance",
        "description": "Two strangers meet at an observatory and discover their connection spans lifetimes.",
        "rating": 4.1,
        "total_pages": 260,
    },
    {
        "title": "Codebreakers",
        "author": "Michael Torres",
        "category": "Mystery",
        "description": "A cryptographer discovers a pattern in unsolved murders that points to someone inside the FBI.",
        "rating": 4.4,
        "total_pages": 340,
    },
    {
        "title": "The Empathy Effect",
        "author": "Dr. Rachel Kim",
        "category": "Non-Fiction",
        "description": "How understanding others transforms our relationships, communities, and world.",
        "rating": 4.8,
        "total_pages": 280,
    },
    {
        "title": "Shadow Protocol",
        "author": "Jake Morrison",
        "category": "Horror",
        "description": "An elite team investigates paranormal events at abandoned military installations.",
        "rating": 3.9,
        "total_pages": 350,
    },
    {
        "title": "Digital Empires",
        "author": "Priya Sharma",
        "category": "Technology",
        "description": "The rise and fall of tech giants and what it means for the future of innovation.",
        "rating": 4.5,
        "total_pages": 300,
    },
    {
        "title": "The Art of Stillness",
        "author": "Thich Minh",
        "category": "Philosophy",
        "description": "Finding peace and clarity through the practice of mindfulness and contemplation.",
        "rating": 4.7,
        "total_pages": 190,
    },
    {
        "title": "Ocean Whispers",
        "author": "Emma Walsh",
        "category": "Fiction",
        "description": "A marine biologist discovers that the ocean holds memories of every creature that ever lived.",
        "rating": 4.3,
        "total_pages": 290,
    },
    {
        "title": "Startup Nations",
        "author": "Alex Rodriguez",
        "category": "Business",
        "description": "Lessons from the world's most innovative companies on building the future.",
        "rating": 4.1,
        "total_pages": 270,
    },
    {
        "title": "Brushstrokes of Soul",
        "author": "Yuki Tanaka",
        "category": "Art & Design",
        "description": "Exploring the intersection of traditional Japanese art and modern digital design.",
        "rating": 4.6,
        "total_pages": 240,
    },
    {
        "title": "Wanderlust Diaries",
        "author": "Marco Bianchi",
        "category": "Travel",
        "description": "A year-long journey through forty countries, finding beauty in every corner of the world.",
        "rating": 4.4,
        "total_pages": 320,
    },
    {
        "title": "Beyond the Algorithm",
        "author": "Nina Patel",
        "category": "Technology",
        "description": "How artificial intelligence is reshaping healthcare, education, and daily life.",
        "rating": 4.5,
        "total_pages": 310,
    },
    {
        "title": "The Dream Weaver",
        "author": "Carlos Mendez",
        "category": "Fantasy",
        "description": "A mysterious weaver creates dreams that blur the line between reality and imagination.",
        "rating": 4.2,
        "total_pages": 360,
    },
    {
        "title": "Letters from the Heart",
        "author": "Amelia Brooks",
        "category": "Romance",
        "description": "A collection of love letters discovered in an attic that tells a timeless love story.",
        "rating": 4.0,
        "total_pages": 220,
    },
    {
        "title": "Cosmic Dust",
        "author": "Dr. Alan Webb",
        "category": "Science",
        "description": "Journey through the universe from quarks to superclusters in this accessible guide.",
        "rating": 4.7,
        "total_pages": 340,
    },
    {
        "title": "The Weight of Silence",
        "author": "Hannah Grey",
        "category": "Mystery",
        "description": "A deaf detective uses unique abilities to solve cases others cannot even see.",
        "rating": 4.5,
        "total_pages": 300,
    },
    {
        "title": "Becoming Unstoppable",
        "author": "Jordan Blake",
        "category": "Self-Help",
        "description": "A step-by-step guide to building resilience and achieving your wildest goals.",
        "rating": 4.3,
        "total_pages": 240,
    },
    {
        "title": "Vermilion Dreams",
        "author": "Rabindranath Legacy",
        "category": "Bangla Literature",
        "description": "A modern interpretation of timeless Bengali poetry exploring love, nature, and longing.",
        "rating": 4.8,
        "total_pages": 180,
    },
    {
        "title": "Parallel Lives",
        "author": "Olivia Grant",
        "category": "Science Fiction",
        "description": "What happens when two versions of the same person from parallel universes meet?",
        "rating": 4.4,
        "total_pages": 330,
    },
    {
        "title": "The Biography of Light",
        "author": "Isabella Martin",
        "category": "Biography",
        "description": "The extraordinary life of a scientist who changed how we understand the universe.",
        "rating": 4.6,
        "total_pages": 400,
    },
    {
        "title": "Midnight Confessions",
        "author": "Ryan Foster",
        "category": "Horror",
        "description": "Twelve strangers trapped in a mansion must share their darkest secrets to survive.",
        "rating": 4.0,
        "total_pages": 280,
    },
    {
        "title": "Echoes of Eternity",
        "author": "Lily Zhang",
        "category": "Philosophy",
        "description": "A meditation on mortality, meaning, and what it means to live a good life.",
        "rating": 4.5,
        "total_pages": 210,
    },
    {
        "title": "The Garden of Words",
        "author": "Kenji Mori",
        "category": "Poetry",
        "description": "Hauntingly beautiful poems that explore the spaces between silence and speech.",
        "rating": 4.7,
        "total_pages": 120,
    },
    {
        "title": "Infinite Loop",
        "author": "Tyler Nash",
        "category": "Science Fiction",
        "description": "A programmer discovers their code is rewriting the fabric of reality itself.",
        "rating": 4.3,
        "total_pages": 310,
    },
    {
        "title": "Forgotten Kingdoms",
        "author": "Diana Cross",
        "category": "History",
        "description": "Uncovering the lost civilizations that once ruled the ancient Silk Road.",
        "rating": 4.4,
        "total_pages": 380,
    },
    {
        "title": "The Courage to Begin",
        "author": "Marcus Hill",
        "category": "Self-Help",
        "description": "Overcoming fear and self-doubt to take the first step toward your dreams.",
        "rating": 4.2,
        "total_pages": 200,
    },
    {
        "title": "Neon Shadows",
        "author": "Zara Phillips",
        "category": "Mystery",
        "description": "In a cyberpunk city, a detective hunts a hacker who can manipulate memories.",
        "rating": 4.6,
        "total_pages": 350,
    },
    {
        "title": "Tiny Adventures",
        "author": "Sophie Lane",
        "category": "Children",
        "description": "Join Pip the field mouse on magical adventures through enchanted forests.",
        "rating": 4.8,
        "total_pages": 80,
    },
    {
        "title": "The Business of Being Human",
        "author": "Robert Chang",
        "category": "Business",
        "description": "Why empathy and emotional intelligence are the most valuable business assets.",
        "rating": 4.1,
        "total_pages": 260,
    },
    {
        "title": "Chromatic Worlds",
        "author": "Ava Roberts",
        "category": "Art & Design",
        "description": "How color theory shapes our emotions, decisions, and creative expressions.",
        "rating": 4.5,
        "total_pages": 220,
    },
    {
        "title": "The Silence Between",
        "author": "Nora Sullivan",
        "category": "Fiction",
        "description": "A pianist loses her hearing and must rediscover music through feeling alone.",
        "rating": 4.7,
        "total_pages": 290,
    },
    {
        "title": "Destiny's Web",
        "author": "Aisha Rahman",
        "category": "Fantasy",
        "description": "In a world woven by fate, one rebel decides to rewrite destiny itself.",
        "rating": 4.3,
        "total_pages": 370,
    },
    {
        "title": "The Hidden Observer",
        "author": "Dr. Paul Simmons",
        "category": "Psychology",
        "description": "How the observer effect in quantum physics mirrors the power of human attention.",
        "rating": 4.4,
        "total_pages": 280,
    },
    {
        "title": "Galaxy's Edge",
        "author": "Nova Sterling",
        "category": "Science Fiction",
        "description": "On the frontier of explored space, a crew must navigate alien politics and ancient dangers.",
        "rating": 4.2,
        "total_pages": 400,
    },
    {
        "title": "Pathways to Peace",
        "author": "Sister Maria",
        "category": "Philosophy",
        "description": "Ancient wisdom traditions meeting modern science in the search for inner peace.",
        "rating": 4.6,
        "total_pages": 230,
    },
    {
        "title": "The Obsidian Mirror",
        "author": "Victor Stone",
        "category": "Horror",
        "description": "An antique mirror shows visions of the future, but every vision demands a price.",
        "rating": 4.1,
        "total_pages": 300,
    },
    {
        "title": "One World Many Stories",
        "author": "Global Voices Collective",
        "category": "Travel",
        "description": "Fifty travelers share their most transformative experiences from around the globe.",
        "rating": 4.3,
        "total_pages": 360,
    },
    {
        "title": "The Grammar of Love",
        "author": "Isabelle Dumont",
        "category": "Poetry",
        "description": "Love poems that transcend language, culture, and time.",
        "rating": 4.5,
        "total_pages": 100,
    },
    {
        "title": "Pixel Perfect",
        "author": "Chris Morgan",
        "category": "Art & Design",
        "description": "Mastering the craft of digital illustration from concept to final masterpiece.",
        "rating": 4.2,
        "total_pages": 250,
    },
    {
        "title": "The Last Lecture",
        "author": "Professor Grant",
        "category": "Biography",
        "description": "A retiring professor shares the life lessons that shaped their extraordinary career.",
        "rating": 4.9,
        "total_pages": 180,
    },
    {
        "title": "Code Red",
        "author": "Samantha Fox",
        "category": "Mystery",
        "description": "A hospital lockdown, a missing patient, and a doctor who knows too much.",
        "rating": 4.4,
        "total_pages": 320,
    },
    {
        "title": "Mountain Songs",
        "author": "Tenzin Dorje",
        "category": "Bangla Literature",
        "description": "Folk tales from the Himalayan foothills, retold with modern sensibility.",
        "rating": 4.6,
        "total_pages": 200,
    },
    {
        "title": "The Infinite Garden",
        "author": "Laura Chen",
        "category": "Science",
        "description": "How fractals and chaos theory reveal hidden patterns in nature.",
        "rating": 4.5,
        "total_pages": 290,
    },
    {
        "title": "Breaking Free",
        "author": "David Kim",
        "category": "Self-Help",
        "description": "A practical guide to escaping the cycle of procrastination and building momentum.",
        "rating": 4.0,
        "total_pages": 210,
    },
    {
        "title": "Starlight Express",
        "author": "Jackie Collins",
        "category": "Children",
        "description": "A bedtime story about a little star who dreams of traveling the universe.",
        "rating": 4.7,
        "total_pages": 60,
    },
]


def generate_content(title, author, total_pages):
    chapters = []
    num_chapters = max(10, total_pages // 10)
    pages_per_chapter = total_pages // num_chapters

    paragraphs_per_chapter = pages_per_chapter * 3

    for i in range(num_chapters):
        chapter_title = f"Chapter {i + 1}: {generate_chapter_title(i)}"
        chapter_text = []
        for _ in range(paragraphs_per_chapter):
            chapter_text.append(generate_paragraph())
        chapters.append(f"{chapter_title}\n\n" + "\n\n".join(chapter_text))

    return "\n\n".join(chapters)


def generate_chapter_title(index):
    titles = [
        "The Beginning", "Awakening", "Crossroads", "Whispers in the Dark", "The Revelation",
        "Convergence", "Shadows and Light", "The Journey", "Breaking Point", "Redemption",
        "The Turning", "Echoes", "Fractures", "New Horizons", "The Storm",
        "Reflections", "Uncharted", "The Descent", "Rising Sun", "Final Breath",
        "Silent Thunder", "The Bridge", "Embers", "Twilight Hour", "The Catalyst",
        "Undertow", "Migration", "The Threshold", "Burning Bright", "Aftermath",
        "The Reckoning", "Transit", "Labyrinth", "The Offering", "Resonance",
        "Undertow", "The Mosaic", "Drift", "Keystone", "The Unraveling",
    ]
    return titles[index % len(titles)]


def generate_paragraph():
    sentences = [
        "The world outside the window had changed in ways she could never have imagined when she first arrived.",
        "Time moved differently here, stretching and compressing like a living thing that breathed with the seasons.",
        "He watched the light play across the surface of the water, each ripple carrying a memory he thought he had forgotten.",
        "There was a certain beauty in the decay, a reminder that even endings could be graceful and meaningful.",
        "The old building stood as a testament to a time when craftsmanship meant something more than efficiency.",
        "She traced the lines on the map, following routes that had been traveled by thousands before her.",
        "Every choice carried weight, every decision a ripple that spread outward in ways both seen and unseen.",
        "The silence between them was not empty but full of all the things they could not bring themselves to say.",
        "Morning came reluctantly, as if the sun itself was hesitant to illuminate what the night had concealed.",
        "He found comfort in routine, in the small repetitions that gave shape and meaning to each passing day.",
        "The garden had grown wild in his absence, tangled vines and unruly flowers creating a beautiful chaos.",
        "Music drifted from somewhere deep within the building, a melody that seemed to carry the weight of years.",
        "She spoke to him about the stars as if they were old friends, each constellation a chapter in an ancient story.",
        "The path ahead was uncertain, but there was courage in walking forward despite the unknown.",
        "Rain fell steadily on the cobblestones, each drop adding its voice to the symphony of the city.",
        "He remembered the smell of old books, that particular mixture of paper and dust and accumulated knowledge.",
        "The marketplace buzzed with energy, vendors calling out their wares in a chorus of commerce and community.",
        "She kept the letter in her pocket, a folded piece of paper that contained both an ending and a beginning.",
        "The mountains stood like ancient sentinels, their peaks lost in clouds that moved like slow rivers of mist.",
        "In the quiet hours of the night, the city revealed its true character, stripped of the noise of daylight.",
        "He understood now that the journey had always been more important than any destination he had imagined.",
        "The old clock tower had not worked in decades, but it remained the heart of the village nonetheless.",
        "Stars appeared one by one, as if someone were carefully placing lights across a vast dark stage.",
        "She realized that courage was not the absence of fear but the decision to move forward despite it.",
        "The forest breathed around them, alive with sounds both familiar and strange in the gathering dusk.",
    ]
    return random.choice(sentences)


def seed_database():
    print("Seeding database...")

    existing = db.query(Category).count()
    if existing > 0:
        print(f"Database already has {existing} categories. Clearing...")
        db.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for table in ["activity_logs", "notifications", "user_achievements", "reading_goals",
                       "notes", "highlights", "reading_sessions", "reading_history",
                       "reviews", "reading_progress", "favorites", "bookmarks", "books",
                       "categories", "users"]:
            db.execute(text(f"TRUNCATE TABLE {table}"))
        db.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        db.commit()
        print("Cleared existing data.")

    print("Creating categories...")
    cat_map = {}
    for name, desc in CATEGORIES:
        cat = Category(name=name, description=desc)
        db.add(cat)
        db.flush()
        cat_map[name] = cat.id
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

    print("Creating books...")
    for i, book_data in enumerate(BOOKS_DATA):
        cat_id = cat_map.get(book_data["category"], 1)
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
        if (i + 1) % 10 == 0:
            print(f"  Created {i + 1}/{len(BOOKS_DATA)} books...")
    db.commit()
    print(f"  Created {len(BOOKS_DATA)} books.")

    total_books = db.query(Book).count()
    total_cats = db.query(Category).count()
    total_users = db.query(User).count()
    print(f"\nSeed complete! {total_users} users, {total_cats} categories, {total_books} books.")
    print("\nLogin credentials:")
    print("  Admin:    admin@readsphere.com / admin123")
    print("  Reader:   reader@readsphere.com / reader123")
    print("  Guest:    guest@readsphere.com / guest123")


if __name__ == "__main__":
    seed_database()
