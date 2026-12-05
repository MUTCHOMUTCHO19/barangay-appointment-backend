
import asyncio
from sqlalchemy import text
from dbEngine import engine

async def test_connection():
    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT DATABASE()"))
            database_name = result.scalar()

            print("DATABASE CONNECTED SUCCESSFULLY!")
            print("Database:", database_name)

    except Exception as error:
        print("DATABASE CONNECTION FAILED!")
        print(error)

    finally:
        await engine.dispose()

asyncio.run(test_connection())
