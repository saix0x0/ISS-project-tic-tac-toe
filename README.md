
## Setup & Running

### Database Schemas

**MySQL** (auto-created on startup):
```sql
CREATE TABLE IF NOT EXISTS users (
    uid VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    elo_rating INT DEFAULT 1000,
    is_online BOOLEAN DEFAULT FALSE
);
```

**MongoDB**:
- Database: `arena`
- Collection: `images`
- Document structure: `{ uid: string, image: base64string }`

### Starting the Server

```bash
cd project-meow
uv run uvicorn app.main:app --reload
```

### Assumptions

- MySQL is running locally with host `localhost`, user `testuser`, password `testpass`, database `arena`
- MongoDB Atlas connection is pre-configured in `app/db/mongo.py`
- Face recognition images are pre-loaded into MongoDB before startup
- Python 3.11 or higher is required
- Dependencies are managed using `uv`





























[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/rd3t__9M)
# Introduction to Software Systems S26 
## Course Project: Identity-Verified Multiplayer Arena

The assignment is available [here](https://cs6201.github.io/s26/assets/Project.pdf).

[This](https://hackmd.io/@iss-spring-2026/S1WBWzzoWe) is where you can ask questions about it, for which you will receive answers [here](https://hackmd.io/@iss-spring-2026/ryZ_WGzibx).

Good luck, have fun!

