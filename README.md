# 3rd Feb 2026
## 20:53
- I am now gonna build a diary sort of software and the initial plan is for desktop
- Since its desktop ill be using pyQt6 and then we move to something for mobile
- The base idea is to have 3 sections 1. Diary 2. Projects 3. Miscellanious
- Alright lets start.

## 22:07
- I successfully created the db script for creating the tables 
```
 cur.execute("""
            CREATE TABLE IF NOT EXISTS diary ( id INTEGER PRIMARY KEY, title TEXT,content TEXT, date TEXT, time TEXT)
            """)
            cur.execute("""
            CREATE TABLE IF NOT EXISTS projects (id INTEGER PRIMARY KEY, name TEXT UNIQUE, description TEXT, start_date TEXT, end_date TEXT)
            """)
            cur.execute("""
            CREATE TABLE PROJECT_ENTRIES (id INTEGER PRIMARY KEY, project_id INTEGER REFERENCES Pprojects(id) ON DELETE CASCADE, title TEXT, content TEXT, timestamp TEXT)
            """)
            cur.execute("""
            CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, title TEXT, content TEXT, is_temp INTEGER, created_at TEXT)
            """)
            cur.execute("""
            CREATE TABLE IF NOT EXISTS list (id INTEGER PRIMARY KEY, title TEXT, items TEXT, is_temp INTEGER, created_at TEXT)
            """)
```
- I could have done an `executescript()` but chose not to because I just had single DDL queries per execute.
- The choice of using sqlite stemmed from the idea that a single user only uses this(essentially me), plus easier code.
- I also implemented the basic window outline through `QMainWindow()` and `QTabWidgets()`.
- Ill proceed to work on the insert/delete content scripts.


## 00:13
- I had made the diary entry tab, then I realised that I needed to make the view tab first.
- The stackedwidget allows me to make a stack view of the entries.
- The refactored code will now be pushed.
- Next is the capability to click and view entry and to be able to edit and delete entry also

# 4th Feb 2026

## 21:37
- I have now implemented the view by date month and year where view entries button will nabvigate to these
- The mvp for diary has now been completed.
- I will now move onto project, this should go faster as I now have the diary code to work as frame.

## 22:01
- Before I moved to projects tavb, I implemented a caching mechanism which allows for fast retrievals if the data was ever to exceed say 300 entries.

## 22:38
- The mvp for projects has been implemented
- This gave me a valuable insight into how there are different ways of using context to open and close connections.
- It gave me an idea on how opening a connection every time for a request can be for worse or better than connection pooling.

## 23:39
- The misc tab has now been finished, it has a list option and in that I saved the content as json and then as TEXT in db but the then when fetched is converted back to json and then to a python list.
- Well thats it for the mvp.
