"""System Design content (spec 067): Foundations - SQL, Python, Git, Docker, Linux."""

from system_content import J, M, S, bilingual, opt, vi

G = "area:foundations"

def P(slug: str) -> str:
    return f"{G}/{slug}"

NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Nền tảng"),
        "summary": bilingual(
            "SQL, Python, Git, Docker, Linux - những kỹ năng cơ bản cho Data Engineer.",
            "SQL, Python, Git, Docker, Linux - foundational skills for Data Engineers."
        ),
        "reading": bilingual(
            "Data Engineer cần viết SQL để query dữ liệu. Cần Python để viết script ETL, transform. Cần Git để version control code. Cần Docker để package ứng dụng. Cần Linux/Bash để quản lý server, cron job.",
            "Data Engineer writes SQL to query data. Uses Python for ETL, transforms. Uses Git for version control. Docker for packaging. Linux/Bash to manage servers, cron jobs."
        ),
        "subgroups": [
            {"label": bilingual("SQL & Query", "SQL & Query"), "items": ["sql-basics", "window-functions", "cte"]},
            {"label": bilingual("Python & Scripting", "Python & Scripting"), "items": ["python-basics", "pandas"]},
            {"label": bilingual("Infrastructure", "Infrastructure"), "items": ["git", "docker", "linux"]},
        ],
        "sources": [
            {"title": "SQL docs", "url": "https://www.postgresql.org/docs/", "note": "Reference"},
            {"title": "Python docs", "url": "https://docs.python.org/3/", "note": "Reference"},
            {"title": "Git docs", "url": "https://git-scm.com/doc", "note": "Reference"},
            {"title": "Docker docs", "url": "https://docs.docker.com/", "note": "Reference"},
            {"title": "Linux man pages", "url": "https://linux.die.net/man/", "note": "Reference"},
        ],
    },
    {
        "id": P("sql-basics"),
        "kind": "pattern",
        "group": G,
        "title": vi("SQL cơ bản"),
        "summary": bilingual("SELECT, WHERE, JOIN, GROUP BY - nền tảng SQL.", "SELECT, WHERE, JOIN, GROUP BY - SQL fundamentals."),
        "reading": bilingual(
            "SQL là ngôn ngữ để query dữ liệu từ database. SELECT <columns> FROM <table> WHERE <condition>. JOIN để nối bảng. GROUP BY để aggregate. ORDER BY để sắp xếp.",
            "SQL queries data from database. SELECT <columns> FROM <table> WHERE <condition>. JOIN to combine tables. GROUP BY to aggregate. ORDER BY to sort."
        ),
        "sources": [
            {"title": "SQL Tutorial", "url": "https://www.w3schools.com/sql/", "note": "Interactive tutorial"},
        ],
    },
    {
        "id": P("window-functions"),
        "kind": "pattern",
        "group": G,
        "title": vi("Window Functions"),
        "summary": bilingual("ROW_NUMBER, RANK, LAG/LEAD, aggregate over window.", "ROW_NUMBER, RANK, LAG/LEAD, aggregates over window."),
        "reading": bilingual(
            "Window function chạy trên một subset của rows (window). ROW_NUMBER() OVER (ORDER BY) để số hóa. RANK() để xếp hạng. LAG/LEAD để so sánh row hiện tại với row trước/sau.",
            "Window function runs over a subset of rows. ROW_NUMBER() OVER (ORDER BY) to number. RANK() to rank. LAG/LEAD to compare with prior/next row."
        ),
        "sources": [
            {"title": "Window Functions", "url": "https://www.postgresql.org/docs/current/functions-window.html", "note": "PostgreSQL"},
        ],
    },
    {
        "id": P("cte"),
        "kind": "pattern",
        "group": G,
        "title": vi("CTE (Common Table Expression)"),
        "summary": bilingual("WITH clause để định nghĩa subquery. Làm query dễ đọc.", "WITH clause to define subquery. Makes queries readable."),
        "reading": bilingual(
            "CTE = WITH <name> AS (SELECT ...). Giống variable tạm cho query. Dùng để break complex query thành nhỏ.",
            "CTE = WITH <name> AS (SELECT ...). Like temp variable for query. Use to break complex query into parts."
        ),
        "sources": [
            {"title": "CTEs in SQL", "url": "https://www.postgresql.org/docs/current/queries-with.html", "note": "PostgreSQL"},
        ],
    },
    {
        "id": P("python-basics"),
        "kind": "pattern",
        "group": G,
        "title": vi("Python cơ bản"),
        "summary": bilingual("Variables, loops, functions, file I/O.", "Variables, loops, functions, file I/O."),
        "reading": bilingual(
            "Python là ngôn ngữ lập trình. Dùng để viết script, automation. Loops (for, while). Functions để tái dùng code. File I/O để đọc/ghi file.",
            "Python is programming language. Write scripts, automation. Loops (for, while). Functions for reuse. File I/O to read/write."
        ),
        "sources": [
            {"title": "Python Tutorial", "url": "https://docs.python.org/3/tutorial/", "note": "Official"},
        ],
    },
    {
        "id": P("pandas"),
        "kind": "pattern",
        "group": G,
        "title": vi("Pandas"),
        "summary": bilingual("DataFrame, groupby, merge, read_csv - data manipulation library.", "DataFrame, groupby, merge, read_csv - data manipulation."),
        "reading": bilingual(
            "Pandas là thư viện Python cho data manipulation. DataFrame ~ table. read_csv để đọc CSV. groupby để aggregate. merge để join.",
            "Pandas is Python library for data manipulation. DataFrame ~ table. read_csv to read CSV. groupby to aggregate. merge to join."
        ),
        "sources": [
            {"title": "Pandas Docs", "url": "https://pandas.pydata.org/docs/", "note": "Official"},
        ],
    },
    {
        "id": P("git"),
        "kind": "pattern",
        "group": G,
        "title": vi("Git"),
        "summary": bilingual("Version control: commit, push, pull, branch.", "Version control: commit, push, pull, branch."),
        "reading": bilingual(
            "Git track changes code. commit để save snapshot. push để gửi lên server. pull để lấy từ server. branch để làm việc độc lập.",
            "Git tracks code changes. commit to save snapshot. push to send to server. pull to fetch. branch for independent work."
        ),
        "sources": [
            {"title": "Git Docs", "url": "https://git-scm.com/doc", "note": "Official"},
        ],
    },
    {
        "id": P("docker"),
        "kind": "pattern",
        "group": G,
        "title": vi("Docker"),
        "summary": bilingual("Containerize app: Dockerfile, image, container.", "Containerize app: Dockerfile, image, container."),
        "reading": bilingual(
            "Docker package ứng dụng. Dockerfile định nghĩa cách build. Image là blueprint. Container là instance. docker run để chạy.",
            "Docker packages app. Dockerfile defines build. Image is blueprint. Container is instance. docker run to execute."
        ),
        "sources": [
            {"title": "Docker Docs", "url": "https://docs.docker.com/", "note": "Official"},
        ],
    },
    {
        "id": P("linux"),
        "kind": "pattern",
        "group": G,
        "title": vi("Linux & Bash"),
        "summary": bilingual("Command line: ls, cd, grep, pipes, cron.", "Command line: ls, cd, grep, pipes, cron."),
        "reading": bilingual(
            "Linux là OS. Bash là shell để command line. ls list file. cd change dir. grep search text. pipes để chain command. cron để schedule job.",
            "Linux is OS. Bash is shell for command line. ls lists files. cd changes dir. grep searches text. Pipes chain commands. Cron schedules jobs."
        ),
        "sources": [
            {"title": "Linux Man Pages", "url": "https://linux.die.net/man/", "note": "Reference"},
        ],
    },
]

QUESTIONS = []
