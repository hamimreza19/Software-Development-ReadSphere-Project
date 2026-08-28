import sys; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'D:\ReadSphere-New-Project\ReadSphere\backend')
from app.database import SessionLocal
from app.models.user import User
from app.utils.token import verify_password
db = SessionLocal()
u = db.query(User).filter(User.email=='admin@readsphere.com').first()
if u:
    print('User:', u.email, 'role:', u.role)
    print('Verify admin123:', verify_password('admin123', u.password_hash))
else:
    print('admin@readsphere.com not found')
users = db.query(User).all()
for u in users:
    print(u.email, '-', u.role, '- verify admin123:', verify_password('admin123', u.password_hash))
db.close()
