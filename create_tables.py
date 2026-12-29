from database import Base, engine
import models  # noqa: F401  (importing registers the tables with Base)

Base.metadata.create_all(engine)
print("Tables created.")