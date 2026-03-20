from app.db.database import engine
from app.models.qb_grammar import Base as GrammarBase
from app.models.qb_comprehension import Base as ComprehensionBase

print("Creating tables...")
GrammarBase.metadata.create_all(bind=engine)
ComprehensionBase.metadata.create_all(bind=engine)
print("Tables created successfully.")
