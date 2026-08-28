import sys; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'D:\ReadSphere-New-Project\ReadSphere\backend')
from app.database import SessionLocal
from app.models.user import User
from app.utils.token import hash_password
db = SessionLocal()

users_to_create = [
    ("Admin", "admin@readsphere.com", "admin123", "super_admin"),
    ("Reader One", "reader@readsphere.com", "reader123", "reader"),
    ("Guest User", "guest@readsphere.com", "guest123", "reader"),
]

for name, email, pwd, role in users_to_create:
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        print(f"  {email} already exists, updating password")
        existing.password_hash = hash_password(pwd)
        existing.role = role
    else:
        user = User(name=name, email=email, password_hash=hash_password(pwd), role=role)
        db.add(user)
        print(f"  Created {email}")

db.commit()

from app.utils.token import verify_password
for email, pwd in [("admin@readsphere.com", "admin123"), ("reader@readsphere.com", "reader123"), ("guest@readsphere.com", "guest123")]:
    u = db.query(User).filter(User.email == email).first()
    if u:
        print(f"  {email}: verify={verify_password(pwd, u.password_hash)}")
    else:
        print(f"  {email}: NOT FOUND")

db.close()
