"""Chalkline's own SQL interview problems (2026-11-27), built by scripts/build_sql_originals.py.

Ideas came from public lists of common interview topics (the owner's crawl, kept locally);
every problem here is written for Chalkline: its wording, tables, data, hidden tests and
answer. Expected outputs are computed by running `solution` on PostgreSQL, never typed.

Each problem: id, difficulty, topic, pattern, title (vi, en), prompt (vi, en),
tables {name: ("col TYPE, ...", rows)}, solution, ordered (default True),
brief {goal, returns [(column, text)], rules}, hints (vi[], en[]), explanation (vi[], en[]),
hidden [(name, {table: rows})] where a table left out keeps the sample's rows.
"""

PROBLEMS: list[dict] = []


def P(**problem):
    PROBLEMS.append(problem)


# ------------------------------------------------------------------------------ Easy

P(
    id="cl-receipt-duplicates",
    difficulty="Easy",
    topic="Data quality",
    pattern="GROUP BY the business key + HAVING COUNT(*) > 1",
    title=("Phiếu nhập kho bị gửi trùng", "Receipts delivered more than once"),
    prompt=(
        "Một mã phiếu (receipt_ref) chỉ được xuất hiện một lần cho mỗi nhà cung cấp. Với mỗi cặp "
        "(supplier_ref, receipt_ref) xuất hiện nhiều hơn một lần, trả về số dòng và số dòng thừa. "
        "Bỏ qua dòng không có receipt_ref.",
        "A receipt number may appear once per supplier. For every (supplier_ref, receipt_ref) "
        "that appears more than once, return how many rows it has and how many are extra. Skip "
        "rows without a receipt_ref.",
    ),
    tables={
        "receipt_feed": (
            "batch_row_id INTEGER, supplier_ref INTEGER, receipt_ref VARCHAR, received_on DATE",
            [
                (1, 10, "R-100", "2025-03-01"),
                (2, 10, "R-101", "2025-03-01"),
                (3, 10, "R-100", "2025-03-02"),
                (4, 20, "R-100", "2025-03-02"),
                (5, 20, "R-200", "2025-03-03"),
                (6, 20, "R-200", "2025-03-03"),
                (7, 20, "R-200", "2025-03-04"),
                (8, 10, None, "2025-03-04"),
                (9, 10, None, "2025-03-05"),
            ],
        )
    },
    solution="""
SELECT supplier_ref, receipt_ref, COUNT(*) AS copies, COUNT(*) - 1 AS extra_rows
FROM receipt_feed
WHERE receipt_ref IS NOT NULL
GROUP BY supplier_ref, receipt_ref
HAVING COUNT(*) > 1
ORDER BY supplier_ref, receipt_ref;
""",
    brief=dict(
        goal=["Find receipt numbers a supplier sent more than once, and how many rows are extra."],
        returns=[
            ("supplier_ref", "The supplier."),
            ("receipt_ref", "The repeated receipt number."),
            ("copies", "How many rows carry this supplier and receipt number."),
            ("extra_rows", "`copies` − 1: the rows a clean feed would not have."),
        ],
        rules=[
            "The same receipt number from two different suppliers is not a duplicate.",
            "Ignore rows whose `receipt_ref` is NULL.",
            "Sort by `supplier_ref`, then `receipt_ref`.",
        ],
    ),
    hints=(
        ["Khóa nghiệp vụ là cặp (supplier_ref, receipt_ref), không phải batch_row_id.",
         "COUNT(*) trong HAVING lọc nhóm sau khi gom."],
        ["The business key is (supplier_ref, receipt_ref), not batch_row_id.",
         "COUNT(*) in HAVING filters groups after grouping."],
    ),
    explanation=(
        ["Gom theo đúng khóa nghiệp vụ; nhóm có hơn một dòng là bị trùng.",
         "GROUP BY xếp mọi NULL vào một nhóm, nên phải lọc receipt_ref IS NOT NULL trước khi gom."],
        ["Group by the business key; a group with more than one row is a duplicate.",
         "GROUP BY puts all NULLs in one group, so filter receipt_ref IS NOT NULL before grouping."],
    ),
    hidden=[
        ("no duplicates", {"receipt_feed": [(1, 10, "A", "2025-01-01"), (2, 20, "A", "2025-01-01")]}),
        ("only missing numbers repeat", {"receipt_feed": [(1, 5, None, "2025-01-01"), (2, 5, None, "2025-01-02"), (3, 5, "B", "2025-01-02"), (4, 5, "B", "2025-01-03")]}),
    ],
)

P(
    id="cl-orphan-payments",
    difficulty="Easy",
    topic="Data quality",
    pattern="LEFT JOIN anti-join, NULL key kept apart from a broken key",
    title=("Thanh toán trỏ tới hóa đơn không tồn tại", "Payments pointing at missing invoices"),
    prompt=(
        "Liệt kê các khoản thanh toán có vấn đề: 'unassigned' khi invoice_ref là NULL, "
        "'unknown invoice' khi invoice_ref không có trong invoice_register.",
        "List the payments with a problem: 'unassigned' when invoice_ref is NULL, 'unknown "
        "invoice' when invoice_ref is not in invoice_register.",
    ),
    tables={
        "cash_events": (
            "cash_event_id INTEGER, invoice_ref INTEGER, amount INTEGER",
            [(1, 501, 120), (2, 502, 80), (3, 999, 40), (4, None, 15), (5, 999, 40), (6, 503, 60), (7, None, 5)],
        ),
        "invoice_register": (
            "invoice_ref INTEGER, customer_ref INTEGER",
            [(501, 1), (502, 2), (503, 1), (504, 3)],
        ),
    },
    solution="""
SELECT c.cash_event_id, c.invoice_ref, c.amount,
       CASE WHEN c.invoice_ref IS NULL THEN 'unassigned' ELSE 'unknown invoice' END AS issue
FROM cash_events c
LEFT JOIN invoice_register i ON i.invoice_ref = c.invoice_ref
WHERE i.invoice_ref IS NULL
ORDER BY c.cash_event_id;
""",
    brief=dict(
        goal=["Finance needs every payment that cannot be matched to a known invoice, and why."],
        returns=[
            ("cash_event_id", "The payment."),
            ("invoice_ref", "The invoice it names (NULL when it names none)."),
            ("amount", "The payment's amount."),
            ("issue", "`'unassigned'` when `invoice_ref` is NULL, else `'unknown invoice'`."),
        ],
        rules=[
            "A payment whose invoice is in `invoice_register` is fine; leave it out.",
            "Invoices without payments are not a problem here.",
            "Sort by `cash_event_id`.",
        ],
    ),
    hints=(
        ["LEFT JOIN rồi giữ dòng không khớp (cột bên phải IS NULL).",
         "Một invoice_ref NULL không bao giờ khớp: hãy tách nó ra bằng CASE."],
        ["LEFT JOIN, then keep the rows that found no match (right side IS NULL).",
         "A NULL invoice_ref never matches: tell it apart with CASE."],
    ),
    explanation=(
        ["Anti-join bằng LEFT JOIN ... WHERE i.invoice_ref IS NULL giữ cả dòng có khóa NULL, khác với NOT IN.",
         "CASE trên khóa của bảng trái phân biệt 'chưa gán' với 'gán sai'."],
        ["The LEFT JOIN ... WHERE i.invoice_ref IS NULL anti-join keeps NULL keys too, unlike NOT IN.",
         "A CASE on the left table's key separates 'never assigned' from 'assigned wrongly'."],
    ),
    hidden=[
        ("all payments match", {"cash_events": [(1, 501, 10), (2, 504, 20)]}),
        ("empty register", {"invoice_register": []}),
    ],
)

P(
    id="cl-shipment-checks",
    difficulty="Easy",
    topic="Data quality",
    pattern="One SELECT per rule, UNION ALL, so a row can fail several",
    title=("Kiểm tra dữ liệu vận đơn", "Validating a shipment feed"),
    prompt=(
        "Mỗi vận đơn phải có parcel_count > 0, charge >= 0 và service_code nằm trong bảng "
        "service_codes. Trả về mỗi lỗi một dòng (row_ref, reason); một vận đơn có thể có nhiều lỗi. "
        "Giá trị NULL cũng là lỗi.",
        "Every shipment needs parcel_count > 0, charge >= 0 and a service_code listed in "
        "service_codes. Return one row per failure (row_ref, reason); a shipment can fail "
        "several rules. A NULL value fails its rule too.",
    ),
    tables={
        "shipment_feed": (
            "row_ref INTEGER, parcel_count INTEGER, charge INTEGER, service_code VARCHAR",
            [
                (1, 2, 15, "STD"),
                (2, 0, 15, "STD"),
                (3, 1, -5, "EXP"),
                (4, 3, 0, "XYZ"),
                (5, -1, -2, None),
                (6, None, 10, "EXP"),
                (7, 1, None, "STD"),
            ],
        ),
        "service_codes": ("service_code VARCHAR", [("STD",), ("EXP",)]),
    },
    solution="""
SELECT row_ref, 'parcel_count' AS reason FROM shipment_feed
WHERE parcel_count IS NULL OR parcel_count <= 0
UNION ALL
SELECT row_ref, 'charge' FROM shipment_feed
WHERE charge IS NULL OR charge < 0
UNION ALL
SELECT f.row_ref, 'service_code' FROM shipment_feed f
WHERE NOT EXISTS (SELECT 1 FROM service_codes s WHERE s.service_code = f.service_code)
ORDER BY row_ref, reason;
""",
    brief=dict(
        goal=["Report every rule each shipment row breaks, so the sender can fix them all at once."],
        returns=[
            ("row_ref", "The shipment row."),
            ("reason", "The rule it breaks: `'parcel_count'`, `'charge'` or `'service_code'`."),
        ],
        rules=[
            "`parcel_count` must be greater than 0; `charge` must be 0 or more (0 is allowed).",
            "`service_code` must appear in `service_codes`.",
            "A NULL in any of the three columns breaks that column's rule.",
            "One row per broken rule; rows breaking nothing are left out.",
            "Sort by `row_ref`, then `reason`.",
        ],
    ),
    hints=(
        ["Viết một truy vấn cho mỗi quy tắc rồi nối bằng UNION ALL.",
         "NULL <= 0 không đúng cũng không sai: phải kiểm tra IS NULL riêng."],
        ["Write one query per rule and stack them with UNION ALL.",
         "NULL <= 0 is neither true nor false: test IS NULL explicitly."],
    ),
    explanation=(
        ["Một CASE chỉ trả được một lý do, nên dòng có hai lỗi sẽ mất một. UNION ALL giữ đủ.",
         "NOT EXISTS với service_code NULL luôn đúng (so sánh với NULL không khớp), nên NULL tự thành lỗi."],
        ["A single CASE can give only one reason, losing the second failure. UNION ALL keeps all.",
         "NOT EXISTS is true for a NULL service_code (nothing equals NULL), so NULL fails by itself."],
    ),
    hidden=[
        ("clean feed", {"shipment_feed": [(1, 1, 0, "STD"), (2, 5, 30, "EXP")]}),
        ("every rule broken", {"shipment_feed": [(9, None, None, None), (3, 0, -1, "std")]}),
    ],
)

P(
    id="cl-import-completeness",
    difficulty="Easy",
    topic="Data quality",
    pattern="Conditional SUM per day; blank text counts as missing",
    title=("Độ đầy đủ của dữ liệu lịch hẹn", "Completeness of appointment imports"),
    prompt=(
        "Với mỗi import_day, đếm số dòng và số dòng thiếu patient_token, clinic_code, "
        "appointment_at. Chuỗi rỗng hoặc chỉ có khoảng trắng cũng tính là thiếu.",
        "For each import_day, count the rows and how many lack patient_token, clinic_code and "
        "appointment_at. An empty or whitespace-only string counts as missing.",
    ),
    tables={
        "appointment_import": (
            "import_row INTEGER, import_day DATE, patient_token VARCHAR, clinic_code VARCHAR, appointment_at TIMESTAMP",
            [
                (1, "2025-02-03", "p1", "HN1", "2025-02-10 09:00:00"),
                (2, "2025-02-03", "", "HN1", "2025-02-10 09:30:00"),
                (3, "2025-02-03", "p3", None, None),
                (4, "2025-02-04", "   ", "  ", "2025-02-11 08:00:00"),
                (5, "2025-02-04", "p5", "SG2", "2025-02-11 08:15:00"),
                (6, "2025-02-06", None, None, None),
            ],
        )
    },
    solution="""
SELECT import_day,
       COUNT(*) AS rows_imported,
       SUM(CASE WHEN patient_token IS NULL OR TRIM(patient_token) = '' THEN 1 ELSE 0 END) AS missing_patient,
       SUM(CASE WHEN clinic_code IS NULL OR TRIM(clinic_code) = '' THEN 1 ELSE 0 END) AS missing_clinic,
       SUM(CASE WHEN appointment_at IS NULL THEN 1 ELSE 0 END) AS missing_time
FROM appointment_import
GROUP BY import_day
ORDER BY import_day;
""",
    brief=dict(
        goal=["A daily report of how complete the required fields of the appointment import are."],
        returns=[
            ("import_day", "The day of the import."),
            ("rows_imported", "Rows imported that day."),
            ("missing_patient", "Rows whose `patient_token` is NULL, empty or only spaces."),
            ("missing_clinic", "Rows whose `clinic_code` is NULL, empty or only spaces."),
            ("missing_time", "Rows whose `appointment_at` is NULL."),
        ],
        rules=[
            "One row per `import_day` that has at least one imported row.",
            "Sort by `import_day`.",
        ],
    ),
    hints=(
        ["SUM(CASE WHEN ... THEN 1 ELSE 0 END) đếm các dòng thỏa một điều kiện.",
         "TRIM(x) = '' bắt cả chuỗi rỗng lẫn chuỗi toàn khoảng trắng."],
        ["SUM(CASE WHEN ... THEN 1 ELSE 0 END) counts the rows meeting a condition.",
         "TRIM(x) = '' catches both empty and whitespace-only strings."],
    ),
    explanation=(
        ["COUNT(col) chỉ bỏ NULL, không bỏ chuỗi rỗng; vì vậy phải tự viết điều kiện thiếu.",
         "Mỗi cột một SUM có điều kiện, tất cả trong một lần GROUP BY."],
        ["COUNT(col) skips NULLs but not empty strings, so the missing test is written by hand.",
         "One conditional SUM per column, all in a single GROUP BY."],
    ),
    hidden=[
        ("all complete", {"appointment_import": [(1, "2025-01-01", "a", "X", "2025-01-02 10:00:00")]}),
        ("nothing imported", {"appointment_import": []}),
    ],
)

P(
    id="cl-email-duplicates",
    difficulty="Easy",
    topic="Data quality",
    pattern="Normalize (LOWER + TRIM) before GROUP BY",
    title=("Email trùng sau khi chuẩn hóa", "Addresses that collide once cleaned"),
    prompt=(
        "Chuẩn hóa raw_address bằng cách bỏ khoảng trắng hai đầu và chuyển chữ thường. Trả về "
        "các địa chỉ chuẩn hóa xuất hiện ở nhiều hơn một contact, kèm số contact và ngày tham gia "
        "sớm nhất. Bỏ địa chỉ NULL hoặc rỗng.",
        "Normalize raw_address by trimming spaces and lower-casing it. Return the normalized "
        "addresses used by more than one contact, with the number of contacts and the earliest "
        "join date. Skip NULL or blank addresses.",
    ),
    tables={
        "newsletter_contacts": (
            "contact_ref INTEGER, raw_address VARCHAR, joined_on DATE",
            [
                (1, "an@mail.vn", "2024-05-01"),
                (2, " An@Mail.vn ", "2024-04-12"),
                (3, "binh@mail.vn", "2024-06-01"),
                (4, "CHI@mail.vn", "2024-06-03"),
                (5, "chi@mail.vn", "2024-06-02"),
                (6, "chi@mail.vn ", "2024-07-01"),
                (7, "   ", "2024-07-02"),
                (8, "", "2024-07-03"),
                (9, None, "2024-07-04"),
            ],
        )
    },
    solution="""
SELECT LOWER(TRIM(raw_address)) AS address, COUNT(*) AS contacts, MIN(joined_on) AS first_joined
FROM newsletter_contacts
WHERE raw_address IS NOT NULL AND TRIM(raw_address) <> ''
GROUP BY LOWER(TRIM(raw_address))
HAVING COUNT(*) > 1
ORDER BY address;
""",
    brief=dict(
        goal=["Find the newsletter addresses that are really the same once spacing and case are ignored."],
        returns=[
            ("address", "The address trimmed and in lower case."),
            ("contacts", "How many contacts use it."),
            ("first_joined", "The earliest `joined_on` among them."),
        ],
        rules=[
            "Leave out NULL addresses and ones that are empty after trimming.",
            "List only addresses used by more than one contact.",
            "Sort by `address`.",
        ],
    ),
    hints=(
        ["Gom theo LOWER(TRIM(raw_address)), không theo raw_address.",
         "Lọc chuỗi rỗng trong WHERE, trước khi gom."],
        ["Group by LOWER(TRIM(raw_address)), not raw_address.",
         "Drop the blank ones in WHERE, before grouping."],
    ),
    explanation=(
        ["Hai cách viết khác nhau của cùng một email chỉ gặp nhau khi đã chuẩn hóa.",
         "Nếu không lọc, mọi địa chỉ rỗng sẽ gom thành một 'địa chỉ trùng' giả."],
        ["Two spellings of one address meet only after normalizing.",
         "Unfiltered, all blank addresses would group into one fake duplicate."],
    ),
    hidden=[
        ("blanks only", {"newsletter_contacts": [(1, " ", "2024-01-01"), (2, "", "2024-01-02"), (3, None, "2024-01-03")]}),
        ("tabs and case", {"newsletter_contacts": [(1, "X@Y.VN", "2024-02-01"), (2, "x@y.vn", "2024-01-15"), (3, "z@y.vn", "2024-01-01")]}),
    ],
)

P(
    id="cl-property-scores",
    difficulty="Easy",
    topic="Aggregation",
    pattern="Half-open date filter, AVG and COUNT(column) ignore NULLs",
    title=("Điểm đánh giá trung bình trong tháng", "Average guest score for a month"),
    prompt=(
        "Cho tháng 3/2025, với mỗi property có phản hồi trong tháng, trả về điểm trung bình "
        "(làm tròn 2 chữ số) và số phản hồi có điểm. Phản hồi không có điểm không tính vào trung bình.",
        "For March 2025, for each property with feedback that month, return the average score "
        "(rounded to 2 decimals) and the number of feedback rows that have a score. Feedback "
        "without a score is not part of the average.",
    ),
    tables={
        "guest_feedback": (
            "feedback_ref INTEGER, property_ref INTEGER, feedback_day DATE, score INTEGER",
            [
                (1, 1, "2025-02-28", 2),
                (2, 1, "2025-03-01", 8),
                (3, 1, "2025-03-15", 9),
                (4, 1, "2025-03-31", None),
                (5, 2, "2025-03-10", 7),
                (6, 2, "2025-04-01", 1),
                (7, 3, "2025-03-20", None),
                (8, 4, "2025-04-02", 10),
                (9, 2, "2025-03-12", 6),
            ],
        )
    },
    solution="""
SELECT property_ref, ROUND(AVG(score), 2) AS avg_score, COUNT(score) AS scored_reviews
FROM guest_feedback
WHERE feedback_day >= '2025-03-01' AND feedback_day < '2025-04-01'
GROUP BY property_ref
ORDER BY property_ref;
""",
    brief=dict(
        goal=["Each property's guest score for March 2025."],
        returns=[
            ("property_ref", "The property."),
            ("avg_score", "Average of the March scores, rounded to 2 decimals; NULL if none has a score."),
            ("scored_reviews", "March feedback rows with a non-NULL `score`."),
        ],
        rules=[
            "Only feedback dated 2025-03-01 to 2025-03-31, both included.",
            "List every property with at least one March feedback row, even if none is scored.",
            "Sort by `property_ref`.",
        ],
    ),
    hints=(
        ["AVG và COUNT(score) tự bỏ qua NULL; COUNT(*) thì không.",
         "Lọc tháng bằng >= ngày đầu tháng và < ngày đầu tháng sau."],
        ["AVG and COUNT(score) skip NULLs on their own; COUNT(*) does not.",
         "Filter the month with >= its first day and < the next month's first day."],
    ),
    explanation=(
        ["Thay NULL bằng 0 sẽ kéo trung bình xuống sai; để AVG bỏ qua NULL là đúng.",
         "Property 3 chỉ có phản hồi không điểm: vẫn xuất hiện, với avg NULL và 0 phản hồi có điểm."],
        ["Turning NULL into 0 would drag the average down; letting AVG skip NULLs is right.",
         "Property 3 has only unscored feedback: it still appears, with a NULL average and 0 scored."],
    ),
    hidden=[
        ("nothing in March", {"guest_feedback": [(1, 1, "2025-02-28", 5), (2, 1, "2025-04-01", 6)]}),
        ("month edges", {"guest_feedback": [(1, 7, "2025-03-01", 4), (2, 7, "2025-03-31", 5), (3, 7, "2025-04-01", 10)]}),
    ],
)

P(
    id="cl-dau-wau-mau",
    difficulty="Easy",
    topic="Product analytics",
    pattern="COUNT(DISTINCT) with CASE over nested date windows",
    title=("DAU, WAU, MAU và độ bám dính", "DAU, WAU, MAU and stickiness"),
    prompt=(
        "Tính cho ngày 2025-04-30: dau (người chơi hoạt động đúng ngày đó), wau (7 ngày đến hết "
        "ngày đó), mau (30 ngày đến hết ngày đó) và stickiness = dau / mau làm tròn 2 chữ số.",
        "For 2025-04-30 compute dau (players active that day), wau (the 7 days ending that "
        "day), mau (the 30 days ending that day) and stickiness = dau / mau rounded to 2 decimals.",
    ),
    tables={
        "player_activity": (
            "activity_ref INTEGER, player_ref INTEGER, activity_day DATE, action_code VARCHAR",
            [
                (1, 1, "2025-04-30", "login"),
                (2, 1, "2025-04-30", "match"),
                (3, 2, "2025-04-30", "login"),
                (4, 3, "2025-04-24", "login"),
                (5, 4, "2025-04-23", "login"),
                (6, 5, "2025-04-01", "login"),
                (7, 6, "2025-03-31", "login"),
                (8, 2, "2025-04-10", "match"),
                (9, 7, "2025-05-01", "login"),
            ],
        )
    },
    solution="""
SELECT COUNT(DISTINCT CASE WHEN activity_day = '2025-04-30' THEN player_ref END) AS dau,
       COUNT(DISTINCT CASE WHEN activity_day >= '2025-04-24' THEN player_ref END) AS wau,
       COUNT(DISTINCT player_ref) AS mau,
       ROUND(1.0 * COUNT(DISTINCT CASE WHEN activity_day = '2025-04-30' THEN player_ref END)
             / NULLIF(COUNT(DISTINCT player_ref), 0), 2) AS stickiness
FROM player_activity
WHERE activity_day >= '2025-04-01' AND activity_day <= '2025-04-30';
""",
    brief=dict(
        goal=["The game's active-player counts for 2025-04-30 and how sticky the game is."],
        returns=[
            ("dau", "Distinct players with activity on 2025-04-30."),
            ("wau", "Distinct players active from 2025-04-24 to 2025-04-30."),
            ("mau", "Distinct players active from 2025-04-01 to 2025-04-30."),
            ("stickiness", "`dau` / `mau` rounded to 2 decimals; NULL when `mau` is 0."),
        ],
        rules=[
            "A player counts once per window however many actions they have.",
            "Activity after 2025-04-30 counts in no window.",
            "Always one row, so row order does not matter.",
        ],
    ),
    hints=(
        ["COUNT(DISTINCT CASE WHEN điều kiện THEN player_ref END) đếm người trong một cửa sổ.",
         "NULLIF(mau, 0) tránh chia cho 0."],
        ["COUNT(DISTINCT CASE WHEN condition THEN player_ref END) counts the players of one window.",
         "NULLIF(mau, 0) avoids dividing by zero."],
    ),
    explanation=(
        ["Ba cửa sổ lồng nhau nên một lần quét đủ: lọc cửa sổ lớn nhất, đếm các cửa sổ nhỏ bằng CASE.",
         "Nhân 1.0 trước khi chia để không bị chia số nguyên."],
        ["The windows nest, so one scan does: filter the widest, count the narrower ones with CASE.",
         "Multiply by 1.0 before dividing to avoid integer division."],
    ),
    hidden=[
        ("no activity", {"player_activity": []}),
        ("window edges", {"player_activity": [(1, 1, "2025-04-24", "x"), (2, 2, "2025-04-23", "x"), (3, 3, "2025-04-01", "x"), (4, 4, "2025-03-31", "x"), (5, 1, "2025-04-30", "x")]}),
    ],
)

P(
    id="cl-ticket-state-pivot",
    difficulty="Easy",
    topic="Pivot",
    pattern="Pivot a fixed list of values with conditional COUNT",
    title=("Bảng tổng hợp ticket theo trạng thái", "Daily ticket states, one column each"),
    prompt=(
        "Mỗi report_day một dòng, với ba cột đếm ticket ở trạng thái 'open', 'resolved' và "
        "'escalated'. Trạng thái khác hoặc NULL không đếm vào cột nào.",
        "One row per report_day with three columns counting tickets in state 'open', "
        "'resolved' and 'escalated'. Other or NULL states count in no column.",
    ),
    tables={
        "ticket_daily_state": (
            "ticket_ref INTEGER, report_day DATE, state_code VARCHAR",
            [
                (1, "2025-01-06", "open"),
                (2, "2025-01-06", "open"),
                (3, "2025-01-06", "resolved"),
                (1, "2025-01-07", "escalated"),
                (2, "2025-01-07", "resolved"),
                (3, "2025-01-07", "resolved"),
                (4, "2025-01-07", None),
                (5, "2025-01-08", "on_hold"),
            ],
        )
    },
    solution="""
SELECT report_day,
       SUM(CASE WHEN state_code = 'open' THEN 1 ELSE 0 END) AS open_tickets,
       SUM(CASE WHEN state_code = 'resolved' THEN 1 ELSE 0 END) AS resolved_tickets,
       SUM(CASE WHEN state_code = 'escalated' THEN 1 ELSE 0 END) AS escalated_tickets
FROM ticket_daily_state
GROUP BY report_day
ORDER BY report_day;
""",
    brief=dict(
        goal=["A support summary with one column per ticket state."],
        returns=[
            ("report_day", "The day."),
            ("open_tickets", "Rows that day with `state_code = 'open'`."),
            ("resolved_tickets", "Rows that day with `state_code = 'resolved'`."),
            ("escalated_tickets", "Rows that day with `state_code = 'escalated'`."),
        ],
        rules=[
            "One row per `report_day` present in the table, even if its counts are all 0.",
            "A state not in the three, or NULL, counts nowhere.",
            "Sort by `report_day`.",
        ],
    ),
    hints=(
        ["Mỗi cột là SUM(CASE WHEN state_code = '...' THEN 1 ELSE 0 END).",
         "Ngày chỉ có trạng thái lạ vẫn có dòng, với các số 0."],
        ["Each column is SUM(CASE WHEN state_code = '...' THEN 1 ELSE 0 END).",
         "A day with only unknown states still gets a row, with zeros."],
    ),
    explanation=(
        ["Pivot với danh sách cố định là gom một lần, mỗi giá trị một biểu thức có điều kiện.",
         "Dùng ELSE 0 để ra 0 thay vì NULL khi không có ticket nào."],
        ["Pivoting a fixed list is one GROUP BY with one conditional expression per value.",
         "ELSE 0 gives 0 rather than NULL when there is no such ticket."],
    ),
    hidden=[
        ("one state only", {"ticket_daily_state": [(1, "2025-02-01", "escalated"), (2, "2025-02-01", "escalated")]}),
        ("mixed case is another state", {"ticket_daily_state": [(1, "2025-02-02", "Open"), (2, "2025-02-02", "open")]}),
    ],
)

P(
    id="cl-wallet-closing",
    difficulty="Easy",
    topic="Aggregation",
    pattern="Aggregate the movements first, LEFT JOIN, COALESCE to 0",
    title=("Số dư cuối kỳ của ví", "Wallet closing balances"),
    prompt=(
        "opening_amount là số dư mỗi ví lúc 2025-05-01 00:00. Tính số dư cuối tháng 5 = opening + "
        "tổng signed_amount của các giao dịch trong tháng 5/2025. Ví không có giao dịch vẫn phải có.",
        "opening_amount is each wallet's balance at 2025-05-01 00:00. Compute the end-of-May "
        "balance = opening + the sum of signed_amount posted in May 2025. Wallets without "
        "movements must still appear.",
    ),
    tables={
        "wallet_openings": ("wallet_ref INTEGER, opening_amount INTEGER", [(1, 100), (2, 0), (3, 50), (4, 20)]),
        "wallet_movements": (
            "movement_ref INTEGER, wallet_ref INTEGER, posted_at TIMESTAMP, signed_amount INTEGER",
            [
                (1, 1, "2025-05-02 10:00:00", 40),
                (2, 1, "2025-05-20 12:00:00", -70),
                (3, 2, "2025-05-31 23:59:59", 15),
                (4, 2, "2025-06-01 00:00:00", 500),
                (5, 3, "2025-04-30 23:00:00", 999),
                (6, 4, "2025-05-05 08:00:00", -30),
            ],
        ),
    },
    solution="""
SELECT o.wallet_ref, o.opening_amount,
       o.opening_amount + COALESCE(m.moved, 0) AS closing_amount
FROM wallet_openings o
LEFT JOIN (
  SELECT wallet_ref, SUM(signed_amount) AS moved
  FROM wallet_movements
  WHERE posted_at >= '2025-05-01 00:00:00' AND posted_at < '2025-06-01 00:00:00'
  GROUP BY wallet_ref
) m ON m.wallet_ref = o.wallet_ref
ORDER BY o.wallet_ref;
""",
    brief=dict(
        goal=["Every wallet's balance at the end of May 2025."],
        returns=[
            ("wallet_ref", "The wallet."),
            ("opening_amount", "Its balance at 2025-05-01 00:00."),
            ("closing_amount", "`opening_amount` plus the `signed_amount` of its May 2025 movements."),
        ],
        rules=[
            "May runs from 2025-05-01 00:00 included to 2025-06-01 00:00 excluded.",
            "Every wallet in `wallet_openings` appears; one with no May movement keeps its opening.",
            "Balances may go negative.",
            "Sort by `wallet_ref`.",
        ],
    ),
    hints=(
        ["Cộng giao dịch theo ví trong một subquery trước, rồi LEFT JOIN vào bảng ví.",
         "Đặt điều kiện thời gian bên trong subquery; đặt ở WHERE ngoài sẽ làm mất ví không có giao dịch."],
        ["Sum the movements per wallet in a subquery first, then LEFT JOIN the wallets to it.",
         "Put the time filter inside the subquery; in the outer WHERE it drops wallets with no movement."],
    ),
    explanation=(
        ["LEFT JOIN giữ mọi ví; COALESCE biến 'không có giao dịch' thành 0.",
         "Khoảng thời gian nửa mở [01/05, 01/06) không bỏ sót giao dịch 23:59:59 ngày 31."],
        ["The LEFT JOIN keeps every wallet; COALESCE turns 'no movement' into 0.",
         "The half-open range [May 1, June 1) misses nothing posted at 23:59:59 on May 31."],
    ),
    hidden=[
        ("no movements", {"wallet_movements": []}),
        ("boundary instants", {"wallet_movements": [(1, 1, "2025-05-01 00:00:00", 5), (2, 1, "2025-06-01 00:00:00", 7), (3, 3, "2025-05-31 23:59:59", -60)]}),
    ],
)

P(
    id="cl-reorder-alert",
    difficulty="Easy",
    topic="Aggregation",
    pattern="Pre-aggregate the child table to avoid fan-out, then compare",
    title=("Mặt hàng cần nhập thêm", "Items that need restocking"),
    prompt=(
        "Hàng khả dụng = on_hand trừ tổng reserved_units của cùng location và item. Trả về các "
        "dòng có hàng khả dụng nhỏ hơn reorder_level.",
        "Available stock = on_hand minus the total reserved_units for the same location and "
        "item. Return the stock rows whose available stock is below reorder_level.",
    ),
    tables={
        "warehouse_stock": (
            "location_ref INTEGER, item_ref INTEGER, on_hand INTEGER, reorder_level INTEGER",
            [(1, 100, 50, 10), (1, 101, 12, 10), (1, 102, 5, 10), (2, 100, 30, 20), (2, 103, 8, 5)],
        ),
        "stock_reservations": (
            "reservation_ref INTEGER, location_ref INTEGER, item_ref INTEGER, reserved_units INTEGER",
            [(1, 1, 100, 20), (2, 1, 100, 25), (3, 1, 101, 2), (4, 2, 100, 10), (5, 2, 103, 12), (6, 2, 101, 4)],
        ),
    },
    solution="""
SELECT s.location_ref, s.item_ref, s.on_hand - COALESCE(r.reserved, 0) AS available, s.reorder_level
FROM warehouse_stock s
LEFT JOIN (
  SELECT location_ref, item_ref, SUM(reserved_units) AS reserved
  FROM stock_reservations
  GROUP BY location_ref, item_ref
) r ON r.location_ref = s.location_ref AND r.item_ref = s.item_ref
WHERE s.on_hand - COALESCE(r.reserved, 0) < s.reorder_level
ORDER BY s.location_ref, s.item_ref;
""",
    brief=dict(
        goal=["The warehouse wants the items to reorder, counting stock already promised as gone."],
        returns=[
            ("location_ref", "The location."),
            ("item_ref", "The item."),
            ("available", "`on_hand` − all `reserved_units` for that location and item (may be negative)."),
            ("reorder_level", "The item's threshold at that location."),
        ],
        rules=[
            "An item with no reservation has `available` = `on_hand`.",
            "Reorder only when `available` is strictly below `reorder_level` (equal is fine).",
            "Reservations for a location and item with no stock row are ignored.",
            "Sort by `location_ref`, then `item_ref`.",
        ],
    ),
    hints=(
        ["Gom reservation theo (location_ref, item_ref) trước khi JOIN.",
         "Một item có thể có nhiều reservation: JOIN thẳng sẽ nhân dòng."],
        ["Total the reservations per (location_ref, item_ref) before joining.",
         "An item can have several reservations: a direct join multiplies rows."],
    ),
    explanation=(
        ["Gom trước giữ mỗi dòng kho đúng một lần; LEFT JOIN giữ item chưa ai đặt.",
         "So sánh < chứ không <=: đúng bằng ngưỡng thì chưa cần nhập."],
        ["Totalling first keeps each stock row once; the LEFT JOIN keeps items nobody reserved.",
         "Compare with <, not <=: exactly at the threshold needs no reorder."],
    ),
    hidden=[
        ("no reservations", {"stock_reservations": []}),
        ("exactly at threshold", {"warehouse_stock": [(1, 1, 15, 10)], "stock_reservations": [(1, 1, 1, 5), (2, 1, 1, 0)]}),
    ],
)

P(
    id="cl-business-days",
    difficulty="Easy",
    topic="Date & time",
    pattern="Range join to a calendar table + COUNT of matches",
    title=("Số ngày làm việc để xử lý hồ sơ", "Business days to process an application"),
    prompt=(
        "Với mỗi hồ sơ đã hoàn tất, đếm số ngày làm việc (business_flag = 1) sau ngày nộp và đến "
        "hết ngày hoàn tất: không tính ngày nộp, có tính ngày hoàn tất.",
        "For each completed application, count the business days (business_flag = 1) after "
        "the submission day up to and including the completion day.",
    ),
    tables={
        "application_runs": (
            "application_ref INTEGER, submitted_on DATE, completed_on DATE",
            [(1, "2025-04-28", "2025-05-02"), (2, "2025-05-02", "2025-05-05"), (3, "2025-05-05", "2025-05-05"), (4, "2025-05-03", None), (5, "2025-04-30", "2025-05-06")],
        ),
        "working_calendar": (
            "calendar_day DATE, business_flag INTEGER",
            [
                ("2025-04-28", 1), ("2025-04-29", 1), ("2025-04-30", 0), ("2025-05-01", 0),
                ("2025-05-02", 1), ("2025-05-03", 0), ("2025-05-04", 0), ("2025-05-05", 1),
                ("2025-05-06", 1),
            ],
        ),
    },
    solution="""
SELECT a.application_ref, COUNT(c.calendar_day) AS business_days
FROM application_runs a
LEFT JOIN working_calendar c
  ON c.calendar_day > a.submitted_on AND c.calendar_day <= a.completed_on AND c.business_flag = 1
WHERE a.completed_on IS NOT NULL
GROUP BY a.application_ref
ORDER BY a.application_ref;
""",
    brief=dict(
        goal=["How many working days each completed insurance application took."],
        returns=[
            ("application_ref", "The application."),
            ("business_days", "Calendar days with `business_flag = 1` after `submitted_on`, up to and including `completed_on`."),
        ],
        rules=[
            "Leave out applications not completed yet (`completed_on` is NULL).",
            "An application completed on its submission day took 0 business days.",
            "Sort by `application_ref`.",
        ],
    ),
    hints=(
        ["JOIN với lịch bằng điều kiện khoảng: calendar_day > submitted_on AND calendar_day <= completed_on.",
         "Dùng LEFT JOIN và COUNT(c.calendar_day) để hồ sơ 0 ngày vẫn còn."],
        ["Join the calendar on a range: calendar_day > submitted_on AND calendar_day <= completed_on.",
         "A LEFT JOIN with COUNT(c.calendar_day) keeps the 0-day applications."],
    ),
    explanation=(
        ["Hiệu hai ngày đếm cả cuối tuần và ngày lễ; bảng lịch mới biết ngày nào là ngày làm việc.",
         "business_flag = 1 phải nằm trong ON, không ở WHERE, để LEFT JOIN không biến thành INNER JOIN."],
        ["Subtracting dates counts weekends and holidays; only the calendar knows working days.",
         "business_flag = 1 goes in ON, not WHERE, so the LEFT JOIN does not become an inner join."],
    ),
    hidden=[
        ("holiday stretch", {"application_runs": [(7, "2025-04-29", "2025-05-04")]}),
        ("weekend submission", {"application_runs": [(8, "2025-05-03", "2025-05-06"), (9, "2025-05-04", "2025-05-04")]}),
    ],
)

P(
    id="cl-missing-clinic-days",
    difficulty="Easy",
    topic="Date & time",
    pattern="CROSS JOIN the expected grid, NOT EXISTS the actual rows",
    title=("Ngày phòng khám quên gửi báo cáo", "Days a clinic sent no report"),
    prompt=(
        "Mỗi phòng khám phải gửi báo cáo cho mọi ngày trong required_dates. Liệt kê các cặp "
        "(clinic_ref, report_day) chưa có báo cáo nào.",
        "Every clinic must send a report for each day in required_dates. List the "
        "(clinic_ref, report_day) pairs with no report.",
    ),
    tables={
        "clinics": ("clinic_ref INTEGER, clinic_name VARCHAR", [(1, "Hoan Kiem"), (2, "Ba Dinh"), (3, "Tay Ho")]),
        "required_dates": ("report_day DATE", [("2025-06-02",), ("2025-06-03",), ("2025-06-04",)]),
        "clinic_submissions": (
            "submission_ref INTEGER, clinic_ref INTEGER, report_day DATE, uploaded_at TIMESTAMP",
            [
                (1, 1, "2025-06-02", "2025-06-02 18:00:00"),
                (2, 1, "2025-06-03", "2025-06-03 18:00:00"),
                (3, 1, "2025-06-03", "2025-06-03 19:00:00"),
                (4, 1, "2025-06-04", "2025-06-05 08:00:00"),
                (5, 2, "2025-06-03", "2025-06-03 17:00:00"),
                (6, 2, "2025-06-05", "2025-06-05 17:00:00"),
            ],
        ),
    },
    solution="""
SELECT c.clinic_ref, d.report_day
FROM clinics c
CROSS JOIN required_dates d
WHERE NOT EXISTS (
  SELECT 1 FROM clinic_submissions s
  WHERE s.clinic_ref = c.clinic_ref AND s.report_day = d.report_day
)
ORDER BY c.clinic_ref, d.report_day;
""",
    brief=dict(
        goal=["Find each clinic's missing daily reports."],
        returns=[
            ("clinic_ref", "The clinic."),
            ("report_day", "A required day it sent no report for."),
        ],
        rules=[
            "A report counts for its `report_day`, however late it was uploaded.",
            "Reports for days outside `required_dates` are ignored.",
            "A clinic that sent nothing misses every required day.",
            "Sort by `clinic_ref`, then `report_day`.",
        ],
    ),
    hints=(
        ["Dựng mọi cặp phải có bằng clinics CROSS JOIN required_dates.",
         "Rồi bỏ các cặp đã có báo cáo bằng NOT EXISTS."],
        ["Build every expected pair with clinics CROSS JOIN required_dates.",
         "Then remove the pairs that have a report with NOT EXISTS."],
    ),
    explanation=(
        ["Không thể tìm dòng 'không có' trong bảng báo cáo; phải dựng lưới cái cần có rồi trừ đi.",
         "Báo cáo gửi hai lần không gây trùng vì NOT EXISTS chỉ hỏi có hay không."],
        ["A missing row cannot be found in the reports; build the grid of what should exist, then subtract.",
         "A report sent twice causes no duplicate: NOT EXISTS only asks whether one exists."],
    ),
    hidden=[
        ("everyone on time", {"clinics": [(1, "A")], "clinic_submissions": [(1, 1, "2025-06-02", "2025-06-02 10:00:00"), (2, 1, "2025-06-03", "2025-06-03 10:00:00"), (3, 1, "2025-06-04", "2025-06-04 10:00:00")]}),
        ("no submissions at all", {"clinic_submissions": []}),
    ],
)

P(
    id="cl-route-revenue-share",
    difficulty="Easy",
    topic="Window functions",
    pattern="GROUP BY, then SUM(SUM()) OVER for the partition and grand totals",
    title=("Tỷ trọng doanh thu của từng tuyến bay", "Each route's share of revenue"),
    prompt=(
        "Với mỗi tuyến bay, trả về doanh thu và tỷ trọng (%) trong vùng của nó và trong toàn bộ, "
        "làm tròn 1 chữ số. Hoàn tiền là số âm.",
        "For each route return its revenue and its share (%) of its region's revenue and of "
        "all revenue, rounded to 1 decimal. Refunds are negative amounts.",
    ),
    tables={
        "route_receipts": (
            "receipt_ref INTEGER, route_code VARCHAR, region_code VARCHAR, net_amount INTEGER",
            [
                (1, "HAN-SGN", "DOM", 300), (2, "HAN-SGN", "DOM", 200), (3, "HAN-DAD", "DOM", 250),
                (4, "SGN-PQC", "DOM", 300), (5, "SGN-PQC", "DOM", -50), (6, "HAN-BKK", "INT", 600),
                (7, "SGN-SIN", "INT", 400), (8, "SGN-SIN", "INT", -100),
            ],
        )
    },
    solution="""
SELECT region_code, route_code, SUM(net_amount) AS revenue,
       ROUND(100.0 * SUM(net_amount) / NULLIF(SUM(SUM(net_amount)) OVER (PARTITION BY region_code), 0), 1) AS pct_of_region,
       ROUND(100.0 * SUM(net_amount) / NULLIF(SUM(SUM(net_amount)) OVER (), 0), 1) AS pct_of_total
FROM route_receipts
GROUP BY region_code, route_code
ORDER BY region_code, revenue DESC, route_code;
""",
    brief=dict(
        goal=["How much each airline route contributes to its region and to the whole network."],
        returns=[
            ("region_code", "The route's region."),
            ("route_code", "The route."),
            ("revenue", "Sum of the route's `net_amount` (refunds included, as negatives)."),
            ("pct_of_region", "100 × `revenue` / the region's revenue, rounded to 1 decimal; NULL if that total is 0."),
            ("pct_of_total", "100 × `revenue` / all revenue, rounded to 1 decimal; NULL if that total is 0."),
        ],
        rules=[
            "Sort by `region_code`, then `revenue` descending, then `route_code`.",
        ],
    ),
    hints=(
        ["Gom theo tuyến trước; tổng của vùng là SUM(SUM(net_amount)) OVER (PARTITION BY region_code).",
         "OVER () rỗng cho tổng toàn bộ."],
        ["Group by route first; the region total is SUM(SUM(net_amount)) OVER (PARTITION BY region_code).",
         "An empty OVER () gives the grand total."],
    ),
    explanation=(
        ["Window function chạy sau GROUP BY, nên có thể lấy tổng của các tổng mà không cần JOIN lại.",
         "NULLIF tránh lỗi chia cho 0 khi hoàn tiền triệt tiêu doanh thu của cả vùng."],
        ["Window functions run after GROUP BY, so they can total the totals without another join.",
         "NULLIF avoids a division by zero when refunds cancel a whole region."],
    ),
    hidden=[
        ("region nets to zero", {"route_receipts": [(1, "A", "R1", 100), (2, "A", "R1", -100), (3, "B", "R2", 50), (4, "C", "R2", 50)]}),
        ("tied routes", {"route_receipts": [(1, "B-1", "X", 70), (2, "A-1", "X", 70), (3, "C-1", "Y", 60)]}),
    ],
)

P(
    id="cl-lab-results-month",
    difficulty="Easy",
    topic="Date & time",
    pattern="Half-open timestamp range [start, next start)",
    title=("Kết quả xét nghiệm nhận trong tháng 12", "Lab results received in December"),
    prompt=(
        "Đếm số kết quả mỗi phòng lab nhận trong tháng 12/2024. Lưu ý received_at có giờ, phút, "
        "giây và cả phần lẻ của giây.",
        "Count the results each lab received in December 2024. received_at has hours, minutes, "
        "seconds and fractions of a second.",
    ),
    tables={
        "lab_arrivals": (
            "result_ref INTEGER, lab_ref INTEGER, received_at TIMESTAMP, result_code VARCHAR",
            [
                (1, 1, "2024-11-30 23:59:59", "A"),
                (2, 1, "2024-12-01 00:00:00", "A"),
                (3, 1, "2024-12-15 10:30:00", "B"),
                (4, 1, "2024-12-31 23:59:59.5", "A"),
                (5, 2, "2024-12-31 18:00:00", "C"),
                (6, 2, "2025-01-01 00:00:00", "C"),
                (7, 3, "2025-01-02 09:00:00", "A"),
                (8, 2, "2024-12-31 00:00:00", "B"),
            ],
        )
    },
    solution="""
SELECT lab_ref, COUNT(*) AS results
FROM lab_arrivals
WHERE received_at >= '2024-12-01 00:00:00' AND received_at < '2025-01-01 00:00:00'
GROUP BY lab_ref
ORDER BY lab_ref;
""",
    brief=dict(
        goal=["How many results each lab delivered during December 2024."],
        returns=[
            ("lab_ref", "The lab."),
            ("results", "Its results received in December 2024."),
        ],
        rules=[
            "December starts at 2024-12-01 00:00:00 (included) and ends before 2025-01-01 00:00:00.",
            "List only labs with at least one December result.",
            "Sort by `lab_ref`.",
        ],
    ),
    hints=(
        ["BETWEEN '2024-12-01' AND '2024-12-31' bỏ mất mọi thứ sau 00:00 ngày 31.",
         "Dùng >= đầu tháng và < đầu tháng sau."],
        ["BETWEEN '2024-12-01' AND '2024-12-31' loses everything after 00:00 on the 31st.",
         "Use >= the month's start and < the next month's start."],
    ),
    explanation=(
        ["Khoảng nửa mở đúng với mọi độ chính xác của thời gian, kể cả phần lẻ giây, và không cần biết tháng có bao nhiêu ngày.",
         "Khoảng đóng '... 23:59:59' vẫn bỏ sót 23:59:59.5."],
        ["A half-open range is right at any time precision, fractions of a second included, and needs no month length.",
         "A closed range ending '... 23:59:59' still misses 23:59:59.5."],
    ),
    hidden=[
        ("only the edges", {"lab_arrivals": [(1, 5, "2024-12-01 00:00:00", "A"), (2, 5, "2025-01-01 00:00:00", "A"), (3, 6, "2024-11-30 23:59:59.999", "A")]}),
        ("nothing in December", {"lab_arrivals": [(1, 1, "2024-11-15 10:00:00", "A")]}),
    ],
)

P(
    id="cl-contact-fallback",
    difficulty="Easy",
    topic="Joins",
    pattern="COALESCE over NULLIF(TRIM(x), '') in order of preference",
    title=("Chọn thông tin liên hệ cho tin đăng", "Choosing a contact for each listing"),
    prompt=(
        "Với mỗi tin đăng, chọn địa chỉ liên hệ: của tin đăng nếu có, nếu không thì của agency, "
        "nếu không nữa thì 'unavailable'. Chuỗi rỗng hoặc toàn khoảng trắng coi như không có. "
        "Trả về địa chỉ đã bỏ khoảng trắng hai đầu.",
        "For each listing choose a contact address: the listing's own if it has one, else its "
        "agency's, else 'unavailable'. Empty or whitespace-only strings count as none. Return "
        "the address trimmed.",
    ),
    tables={
        "property_contacts": (
            "listing_ref INTEGER, agency_ref INTEGER, contact_address VARCHAR",
            [(1, 10, "owner1@nha.vn"), (2, 10, None), (3, 20, "  "), (4, 30, ""), (5, None, None), (6, 20, " sale6@nha.vn ")],
        ),
        "agency_contacts": (
            "agency_ref INTEGER, contact_address VARCHAR",
            [(10, "desk@agency10.vn"), (20, "  info@agency20.vn"), (30, " ")],
        ),
    },
    solution="""
SELECT p.listing_ref,
       COALESCE(NULLIF(TRIM(p.contact_address), ''), NULLIF(TRIM(a.contact_address), ''), 'unavailable') AS contact
FROM property_contacts p
LEFT JOIN agency_contacts a ON a.agency_ref = p.agency_ref
ORDER BY p.listing_ref;
""",
    brief=dict(
        goal=["Give every property listing one usable contact address."],
        returns=[
            ("listing_ref", "The listing."),
            ("contact", "The listing's address, else its agency's, else `'unavailable'`, trimmed."),
        ],
        rules=[
            "An address that is NULL, empty or only spaces is not usable.",
            "A listing with no agency, or an agency missing from `agency_contacts`, falls through to the next choice.",
            "Every listing appears once. Sort by `listing_ref`.",
        ],
    ),
    hints=(
        ["NULLIF(TRIM(x), '') biến chuỗi rỗng thành NULL để COALESCE bỏ qua.",
         "LEFT JOIN agency để tin đăng không có agency vẫn còn."],
        ["NULLIF(TRIM(x), '') turns a blank into NULL, so COALESCE skips it.",
         "LEFT JOIN the agency so listings without one are kept."],
    ),
    explanation=(
        ["COALESCE chỉ bỏ qua NULL; chuỗi '  ' không phải NULL nên phải chuẩn hóa trước.",
         "Thứ tự đối số của COALESCE chính là thứ tự ưu tiên."],
        ["COALESCE skips only NULLs; '  ' is not NULL, so normalize first.",
         "The order of COALESCE's arguments is the order of preference."],
    ),
    hidden=[
        ("no agencies", {"agency_contacts": []}),
        ("listing contact wins", {"property_contacts": [(1, 10, "me@x.vn"), (2, 30, "  ")]}),
    ],
)

P(
    id="cl-milestone-order",
    difficulty="Easy",
    topic="Data quality",
    pattern="CASE over cross-column comparisons, NULL meaning 'not yet'",
    title=("Mốc giao hàng sai thứ tự", "Delivery milestones out of order"),
    prompt=(
        "Mỗi đơn giao có booked_at, dispatched_at, received_at (NULL = chưa xảy ra). Gán "
        "status: 'invalid' nếu mốc sau sớm hơn mốc trước hoặc có received mà chưa dispatched; "
        "'in progress' nếu còn mốc chưa xảy ra; ngược lại 'complete'.",
        "Each delivery has booked_at, dispatched_at, received_at (NULL = not happened yet). "
        "Set status: 'invalid' when a later milestone is earlier than the one before, or it is "
        "received but never dispatched; 'in progress' when a milestone is still to come; else "
        "'complete'.",
    ),
    tables={
        "delivery_milestones": (
            "delivery_ref INTEGER, booked_at TIMESTAMP, dispatched_at TIMESTAMP, received_at TIMESTAMP",
            [
                (1, "2025-03-01 08:00:00", "2025-03-01 12:00:00", "2025-03-02 09:00:00"),
                (2, "2025-03-01 08:00:00", "2025-03-01 07:00:00", "2025-03-02 09:00:00"),
                (3, "2025-03-01 08:00:00", "2025-03-01 12:00:00", "2025-03-01 11:00:00"),
                (4, "2025-03-01 08:00:00", "2025-03-01 12:00:00", None),
                (5, "2025-03-01 08:00:00", None, None),
                (6, "2025-03-01 08:00:00", None, "2025-03-03 10:00:00"),
                (7, "2025-03-01 08:00:00", "2025-03-01 08:00:00", "2025-03-01 08:00:00"),
            ],
        )
    },
    solution="""
SELECT delivery_ref,
       CASE
         WHEN dispatched_at < booked_at OR received_at < dispatched_at
              OR (received_at IS NOT NULL AND dispatched_at IS NULL) THEN 'invalid'
         WHEN dispatched_at IS NULL OR received_at IS NULL THEN 'in progress'
         ELSE 'complete'
       END AS status
FROM delivery_milestones
ORDER BY delivery_ref;
""",
    brief=dict(
        goal=["Separate deliveries with impossible timelines from ones that are simply not finished."],
        returns=[
            ("delivery_ref", "The delivery."),
            ("status", "`'invalid'`, `'in progress'` or `'complete'`, by the rules below."),
        ],
        rules=[
            "`'invalid'`: `dispatched_at` < `booked_at`, or `received_at` < `dispatched_at`, or received with no `dispatched_at`.",
            "Otherwise `'in progress'` when `dispatched_at` or `received_at` is NULL; else `'complete'`.",
            "Two milestones at the same instant are in order.",
            "Sort by `delivery_ref`.",
        ],
    ),
    hints=(
        ["So sánh với NULL cho kết quả không xác định, nên WHEN đầu không bắt được đơn chưa giao.",
         "Thứ tự các WHEN quan trọng: kiểm tra 'invalid' trước."],
        ["A comparison with NULL is unknown, so the first WHEN does not catch undelivered rows.",
         "The order of the WHENs matters: test 'invalid' first."],
    ),
    explanation=(
        ["CASE dừng ở nhánh đúng đầu tiên, nên quy tắc chặt nhất đặt trước.",
         "NULL ở đây nghĩa là 'chưa xảy ra', không phải lỗi; chỉ thiếu mốc giữa mà có mốc cuối mới là lỗi."],
        ["CASE stops at the first true branch, so the strictest rule comes first.",
         "NULL here means 'not yet', not an error; only a missing middle milestone with a final one is."],
    ),
    hidden=[
        ("all complete", {"delivery_milestones": [(1, "2025-01-01 00:00:00", "2025-01-01 01:00:00", "2025-01-01 02:00:00")]}),
        ("received before booking", {"delivery_milestones": [(9, "2025-01-05 00:00:00", "2025-01-04 00:00:00", None), (10, "2025-01-05 00:00:00", None, None)]}),
    ],
)


# ------------------------------------------------------------------------------ Medium

P(
    id="cl-ordered-funnel",
    difficulty="Medium",
    topic="Funnel",
    pattern="ROW_NUMBER as an event sequence, each stage after the previous one",
    title=("Phễu mua hàng theo đúng thứ tự", "A checkout funnel in order"),
    prompt=(
        "Trong tháng 1/2025, một shopper đạt bước 'view' khi có view; đạt 'basket' khi có basket "
        "sau view đầu tiên; đạt 'pay' khi có pay sau basket đó. Trả về số shopper mỗi bước và tỷ "
        "lệ (%) so với bước trước. Hai sự kiện cùng thời điểm xếp theo action_ref.",
        "In January 2025 a shopper reaches 'view' with any view; 'basket' with a basket after "
        "their first view; 'pay' with a pay after that basket. Return the shoppers at each step "
        "and the share (%) of the previous step. Events at the same instant are ordered by "
        "action_ref.",
    ),
    tables={
        "shopping_actions": (
            "action_ref INTEGER, shopper_ref INTEGER, action_at TIMESTAMP, action_code VARCHAR",
            [
                (1, 1, "2025-01-03 10:00:00", "view"),
                (2, 1, "2025-01-03 10:05:00", "basket"),
                (3, 1, "2025-01-03 10:09:00", "pay"),
                (4, 2, "2025-01-04 09:00:00", "pay"),
                (5, 2, "2025-01-04 09:01:00", "view"),
                (6, 2, "2025-01-04 09:02:00", "basket"),
                (7, 3, "2025-01-05 12:00:00", "basket"),
                (8, 3, "2025-01-05 12:00:00", "view"),
                (9, 4, "2025-01-06 08:00:00", "view"),
                (10, 4, "2025-01-06 08:00:00", "basket"),
                (11, 4, "2025-01-06 08:30:00", "pay"),
                (12, 5, "2024-12-31 23:00:00", "view"),
                (13, 5, "2025-01-02 10:00:00", "basket"),
                (14, 6, "2025-01-10 10:00:00", "view"),
                (15, 6, "2025-01-10 10:00:00", "view"),
            ],
        )
    },
    solution="""
WITH a AS (
  SELECT shopper_ref, action_code,
         ROW_NUMBER() OVER (PARTITION BY shopper_ref ORDER BY action_at, action_ref) AS seq
  FROM shopping_actions
  WHERE action_at >= '2025-01-01 00:00:00' AND action_at < '2025-02-01 00:00:00'
), v AS (
  SELECT shopper_ref, MIN(seq) AS s FROM a WHERE action_code = 'view' GROUP BY shopper_ref
), b AS (
  SELECT v.shopper_ref, MIN(a.seq) AS s
  FROM v JOIN a ON a.shopper_ref = v.shopper_ref AND a.action_code = 'basket' AND a.seq > v.s
  GROUP BY v.shopper_ref
), p AS (
  SELECT DISTINCT b.shopper_ref
  FROM b JOIN a ON a.shopper_ref = b.shopper_ref AND a.action_code = 'pay' AND a.seq > b.s
), steps AS (
  SELECT 1 AS step, 'view' AS stage, (SELECT COUNT(*) FROM v) AS shoppers
  UNION ALL SELECT 2, 'basket', (SELECT COUNT(*) FROM b)
  UNION ALL SELECT 3, 'pay', (SELECT COUNT(*) FROM p)
)
SELECT step, stage, shoppers,
       ROUND(100.0 * shoppers / NULLIF(LAG(shoppers) OVER (ORDER BY step), 0), 1) AS pct_of_previous
FROM steps
ORDER BY step;
""",
    brief=dict(
        goal=["How many shoppers went view → basket → pay, in that order, in January 2025."],
        returns=[
            ("step", "1, 2 or 3."),
            ("stage", "`'view'`, `'basket'`, `'pay'`."),
            ("shoppers", "Shoppers who reached this stage in order."),
            ("pct_of_previous", "100 × `shoppers` / the previous step's, rounded to 1 decimal; NULL for step 1 or when the previous is 0."),
        ],
        rules=[
            "Only actions from 2025-01-01 00:00 to before 2025-02-01 00:00 count.",
            "A stage counts only when it comes after the stage before it: after the first view, a basket; after that basket, a pay.",
            "Actions at the same `action_at` are ordered by `action_ref`.",
            "A shopper counts once per stage. Always three rows, sorted by `step`.",
        ],
    ),
    hints=(
        ["Đánh số sự kiện của mỗi shopper: ROW_NUMBER() OVER (PARTITION BY shopper_ref ORDER BY action_at, action_ref).",
         "Bước sau tìm số thứ tự nhỏ nhất lớn hơn số thứ tự của bước trước."],
        ["Number each shopper's events: ROW_NUMBER() OVER (PARTITION BY shopper_ref ORDER BY action_at, action_ref).",
         "Each stage looks for the smallest sequence number above the previous stage's."],
    ),
    explanation=(
        ["Đếm shopper có từng loại sự kiện thì sai: shopper 2 trả tiền trước khi xem, không phải chuyển đổi.",
         "Số thứ tự biến 'sau' thành phép so sánh số nguyên, kể cả khi hai sự kiện cùng giây."],
        ["Counting shoppers with each event type is wrong: shopper 2 paid before viewing, which is no conversion.",
         "A sequence number turns 'after' into an integer comparison, even for events in the same second."],
    ),
    hidden=[
        ("nobody pays", {"shopping_actions": [(1, 1, "2025-01-02 10:00:00", "view"), (2, 1, "2025-01-02 10:01:00", "basket"), (3, 2, "2025-01-03 10:00:00", "view")]}),
        ("no views", {"shopping_actions": [(1, 1, "2025-01-02 10:00:00", "basket"), (2, 1, "2025-01-02 10:01:00", "pay")]}),
        ("tie broken by action_ref", {"shopping_actions": [(2, 1, "2025-01-02 10:00:00", "view"), (1, 1, "2025-01-02 10:00:00", "basket"), (3, 1, "2025-01-02 10:00:00", "pay")]}),
    ],
)

P(
    id="cl-onboarding-time",
    difficulty="Medium",
    topic="Funnel",
    pattern="Pair each start with the first later completion (MIN in a correlated join)",
    title=("Thời gian hoàn tất onboarding theo kênh", "Onboarding completion time by channel"),
    prompt=(
        "Mỗi 'start' ghép với 'complete' đầu tiên xảy ra sau nó trong cùng session. Theo từng "
        "kênh, trả về số start, số start đã hoàn tất và thời gian hoàn tất trung bình (phút, làm "
        "tròn 1 chữ số).",
        "Pair each 'start' with the first 'complete' after it in the same session. Per channel, "
        "return the starts, how many were completed and the average minutes to complete "
        "(rounded to 1 decimal).",
    ),
    tables={
        "onboarding_steps": (
            "step_ref INTEGER, session_ref INTEGER, step_at TIMESTAMP, step_code VARCHAR",
            [
                (1, 100, "2025-02-01 10:00:00", "start"),
                (2, 100, "2025-02-01 10:12:00", "complete"),
                (3, 100, "2025-02-01 10:20:00", "complete"),
                (4, 101, "2025-02-01 11:00:00", "start"),
                (5, 101, "2025-02-01 11:30:00", "start"),
                (6, 101, "2025-02-01 11:40:00", "complete"),
                (7, 102, "2025-02-02 09:00:00", "start"),
                (8, 103, "2025-02-02 09:00:00", "complete"),
                (9, 103, "2025-02-02 09:05:00", "start"),
                (10, 104, "2025-02-03 15:00:00", "start"),
                (11, 104, "2025-02-03 15:06:00", "complete"),
            ],
        ),
        "acquisition_sessions": (
            "session_ref INTEGER, channel_code VARCHAR",
            [(100, "ads"), (101, "ads"), (102, "email"), (103, "email"), (104, "organic")],
        ),
    },
    solution="""
WITH pairs AS (
  SELECT s.step_ref, s.session_ref, s.step_at AS started_at,
         (SELECT MIN(c.step_at) FROM onboarding_steps c
          WHERE c.session_ref = s.session_ref AND c.step_code = 'complete' AND c.step_at > s.step_at) AS completed_at
  FROM onboarding_steps s
  WHERE s.step_code = 'start'
)
SELECT a.channel_code, COUNT(*) AS starts, COUNT(p.completed_at) AS completed,
       ROUND(AVG(EXTRACT(EPOCH FROM (p.completed_at - p.started_at)) / 60), 1) AS avg_minutes
FROM pairs p
JOIN acquisition_sessions a ON a.session_ref = p.session_ref
GROUP BY a.channel_code
ORDER BY a.channel_code;
""",
    brief=dict(
        goal=["How quickly onboarding gets finished, by the channel that brought the session."],
        returns=[
            ("channel_code", "The session's channel."),
            ("starts", "The channel's `'start'` steps."),
            ("completed", "Starts followed by a `'complete'` later in the same session."),
            ("avg_minutes", "Average minutes from a start to its first later completion, rounded to 1 decimal; NULL if none completed."),
        ],
        rules=[
            "A start pairs with the first `'complete'` strictly after it in its session; two starts may share one completion.",
            "A completion before every start in its session pairs with nothing.",
            "List channels with at least one start. Sort by `channel_code`.",
        ],
    ),
    hints=(
        ["Với mỗi start, MIN(step_at) của các complete sau nó trong cùng session là lần hoàn tất đầu tiên.",
         "AVG bỏ qua start không hoàn tất (NULL)."],
        ["For each start, MIN(step_at) over the later completes of its session is its first completion.",
         "AVG skips starts that never completed (NULL)."],
    ),
    explanation=(
        ["JOIN start với mọi complete rồi gom sẽ đếm cả lần hoàn tất thứ hai; MIN chỉ giữ lần đầu.",
         "Khoảng cách tính bằng giây (EXTRACT EPOCH trên PostgreSQL) chia 60 ra phút."],
        ["Joining every start to every complete counts the second completion too; MIN keeps the first.",
         "The gap in seconds (EXTRACT EPOCH on PostgreSQL) divided by 60 is minutes."],
    ),
    hidden=[
        ("never completed", {"onboarding_steps": [(1, 100, "2025-02-01 10:00:00", "start"), (2, 102, "2025-02-01 10:00:00", "start")]}),
        ("completion at the same instant", {"onboarding_steps": [(1, 104, "2025-02-01 10:00:00", "start"), (2, 104, "2025-02-01 10:00:00", "complete"), (3, 104, "2025-02-01 10:03:00", "complete")]}),
    ],
)

P(
    id="cl-workspace-activation",
    difficulty="Medium",
    topic="Product analytics",
    pattern="COUNT(DISTINCT action) = 3 inside each workspace's own 7-day window",
    title=("Tỷ lệ kích hoạt workspace theo tuần đăng ký", "Workspace activation by signup week"),
    prompt=(
        "Một workspace được kích hoạt khi làm đủ ba việc 'invite', 'connect', 'dashboard' trong 7 "
        "ngày đầu (từ signup_at, chưa tới signup_at + 7 ngày). Dữ liệu có tới 2025-04-01 00:00; "
        "bỏ các workspace chưa đủ 7 ngày quan sát. Theo tuần đăng ký (thứ Hai), trả về tỷ lệ kích hoạt.",
        "A workspace activates when it does all of 'invite', 'connect' and 'dashboard' in its "
        "first 7 days (from signup_at to before signup_at + 7 days). Data runs to 2025-04-01 "
        "00:00; leave out workspaces not yet observed for 7 days. Per signup week (Monday), "
        "return the activation rate.",
    ),
    tables={
        "workspace_signups": (
            "workspace_ref INTEGER, signup_at TIMESTAMP",
            [(1, "2025-03-03 09:00:00"), (2, "2025-03-04 10:00:00"), (3, "2025-03-09 23:00:00"), (4, "2025-03-10 08:00:00"), (5, "2025-03-12 12:00:00"), (6, "2025-03-26 10:00:00")],
        ),
        "setup_actions": (
            "action_ref INTEGER, workspace_ref INTEGER, action_code VARCHAR, action_at TIMESTAMP",
            [
                (1, 1, "invite", "2025-03-03 10:00:00"), (2, 1, "connect", "2025-03-04 10:00:00"), (3, 1, "dashboard", "2025-03-09 08:00:00"),
                (4, 2, "invite", "2025-03-04 11:00:00"), (5, 2, "invite", "2025-03-05 11:00:00"), (6, 2, "connect", "2025-03-05 12:00:00"),
                (7, 3, "invite", "2025-03-09 23:30:00"), (8, 3, "connect", "2025-03-10 09:00:00"), (9, 3, "dashboard", "2025-03-16 22:59:00"),
                (10, 4, "invite", "2025-03-10 09:00:00"), (11, 4, "connect", "2025-03-11 09:00:00"), (12, 4, "dashboard", "2025-03-17 08:00:00"),
                (13, 5, "invite", "2025-03-12 13:00:00"), (14, 5, "connect", "2025-03-12 14:00:00"), (15, 5, "dashboard", "2025-03-13 09:00:00"),
                (16, 6, "invite", "2025-03-26 11:00:00"), (17, 6, "connect", "2025-03-26 12:00:00"), (18, 6, "dashboard", "2025-03-26 13:00:00"),
            ],
        ),
    },
    solution="""
WITH eligible AS (
  SELECT workspace_ref, signup_at, CAST(DATE_TRUNC('week', signup_at) AS DATE) AS cohort_week
  FROM workspace_signups
  WHERE signup_at + INTERVAL '7 days' <= '2025-04-01 00:00:00'
), done AS (
  SELECT e.workspace_ref
  FROM eligible e
  JOIN setup_actions a
    ON a.workspace_ref = e.workspace_ref
   AND a.action_code IN ('invite', 'connect', 'dashboard')
   AND a.action_at >= e.signup_at AND a.action_at < e.signup_at + INTERVAL '7 days'
  GROUP BY e.workspace_ref
  HAVING COUNT(DISTINCT a.action_code) = 3
)
SELECT e.cohort_week, COUNT(*) AS workspaces, COUNT(d.workspace_ref) AS activated,
       ROUND(1.0 * COUNT(d.workspace_ref) / COUNT(*), 2) AS activation_rate
FROM eligible e
LEFT JOIN done d ON d.workspace_ref = e.workspace_ref
GROUP BY e.cohort_week
ORDER BY e.cohort_week;
""",
    brief=dict(
        goal=["What share of new workspaces finish setup in their first week, by signup week."],
        returns=[
            ("cohort_week", "The Monday of the week of `signup_at`."),
            ("workspaces", "Workspaces of that week whose first 7 days are fully observed."),
            ("activated", "Of those, the ones that did `'invite'`, `'connect'` and `'dashboard'` in their first 7 days."),
            ("activation_rate", "`activated` / `workspaces`, rounded to 2 decimals."),
        ],
        rules=[
            "A workspace's window is `signup_at` included to `signup_at` + 7 days excluded; actions outside it do not count.",
            "Observed means `signup_at` + 7 days is on or before 2025-04-01 00:00; others are left out entirely.",
            "Doing one action twice does not replace a missing one.",
            "Sort by `cohort_week`.",
        ],
    ),
    hints=(
        ["Cửa sổ là của từng workspace: điều kiện JOIN dùng chính signup_at của nó.",
         "HAVING COUNT(DISTINCT action_code) = 3 kiểm tra đủ ba việc."],
        ["The window belongs to each workspace: the join condition uses its own signup_at.",
         "HAVING COUNT(DISTINCT action_code) = 3 checks all three were done."],
    ),
    explanation=(
        ["Workspace 3 làm việc cuối lúc 22:59 ngày thứ 7, còn trong cửa sổ; workspace 4 làm sau 7 ngày nên không tính.",
         "Bỏ workspace chưa đủ 7 ngày quan sát; giữ chúng sẽ kéo tỷ lệ xuống chỉ vì chưa kịp làm."],
        ["Workspace 3's last action at 22:59 on day 7 is inside its window; workspace 4's comes after 7 days.",
         "Workspaces not observed for 7 days are left out; keeping them would lower the rate only because they had no time yet."],
    ),
    hidden=[
        ("duplicates do not activate", {"workspace_signups": [(1, "2025-03-03 09:00:00")], "setup_actions": [(1, 1, "invite", "2025-03-03 10:00:00"), (2, 1, "invite", "2025-03-03 11:00:00"), (3, 1, "connect", "2025-03-04 10:00:00"), (4, 1, "connect", "2025-03-04 11:00:00")]}),
        ("actions before signup", {"workspace_signups": [(1, "2025-03-12 09:00:00")], "setup_actions": [(1, 1, "invite", "2025-03-12 08:00:00"), (2, 1, "connect", "2025-03-12 10:00:00"), (3, 1, "dashboard", "2025-03-12 11:00:00")]}),
        ("nothing observed long enough", {"workspace_signups": [(1, "2025-03-28 09:00:00")]}),
    ],
)

P(
    id="cl-freight-mom",
    difficulty="Medium",
    topic="Date & time",
    pattern="Month spine LEFT JOIN, COALESCE to 0, then LAG",
    title=("Tăng trưởng doanh thu vận tải theo tháng", "Month-over-month freight revenue"),
    prompt=(
        "Với mỗi tháng trong reporting_months, tính doanh thu (0 nếu không có), doanh thu tháng "
        "trước và tăng trưởng (%) làm tròn 1 chữ số. Tháng trước có doanh thu 0 thì tăng trưởng NULL.",
        "For each month in reporting_months compute revenue (0 when none), the previous month's "
        "revenue and growth (%) rounded to 1 decimal. Growth is NULL when the previous month "
        "has 0 revenue.",
    ),
    tables={
        "freight_charges": (
            "charge_ref INTEGER, charge_day DATE, net_amount INTEGER",
            [
                (1, "2025-01-05", 400), (2, "2025-01-31", 600), (3, "2025-02-10", 1500),
                (4, "2025-04-02", 300), (5, "2025-04-20", -100), (6, "2025-05-01", 50),
                (7, "2025-05-15", -50), (8, "2025-06-30", 400),
            ],
        ),
        "reporting_months": (
            "month_start DATE, next_month_start DATE, month_sequence INTEGER",
            [
                ("2025-01-01", "2025-02-01", 1), ("2025-02-01", "2025-03-01", 2), ("2025-03-01", "2025-04-01", 3),
                ("2025-04-01", "2025-05-01", 4), ("2025-05-01", "2025-06-01", 5), ("2025-06-01", "2025-07-01", 6),
            ],
        ),
    },
    solution="""
WITH monthly AS (
  SELECT m.month_start, m.month_sequence, COALESCE(SUM(f.net_amount), 0) AS revenue
  FROM reporting_months m
  LEFT JOIN freight_charges f ON f.charge_day >= m.month_start AND f.charge_day < m.next_month_start
  GROUP BY m.month_start, m.month_sequence
), compared AS (
  SELECT month_start, month_sequence, revenue,
         LAG(revenue) OVER (ORDER BY month_sequence) AS previous_revenue
  FROM monthly
)
SELECT month_start, revenue, previous_revenue,
       ROUND(100.0 * (revenue - previous_revenue) / NULLIF(previous_revenue, 0), 1) AS growth_pct
FROM compared
ORDER BY month_sequence;
""",
    brief=dict(
        goal=["Freight revenue growth from each month to the next, empty months included."],
        returns=[
            ("month_start", "The month."),
            ("revenue", "Sum of `net_amount` charged that month; 0 if none."),
            ("previous_revenue", "The previous reporting month's `revenue`; NULL for the first month."),
            ("growth_pct", "100 × (`revenue` − `previous_revenue`) / `previous_revenue`, rounded to 1 decimal; NULL when there is no previous month or it is 0."),
        ],
        rules=[
            "A month is `month_start` included to `next_month_start` excluded.",
            "Every row of `reporting_months` appears, with or without charges.",
            "Sort by `month_sequence` (the calendar order).",
        ],
    ),
    hints=(
        ["Bắt đầu từ reporting_months và LEFT JOIN các khoản phí: tháng trống vẫn còn.",
         "LAG chỉ đúng khi mọi tháng đều có dòng; nếu thiếu tháng 3, tháng 4 sẽ so với tháng 2."],
        ["Start from reporting_months and LEFT JOIN the charges: empty months stay.",
         "LAG is right only when every month has a row; without March, April would compare with February."],
    ),
    explanation=(
        ["Dựng đủ các tháng trước rồi mới LAG, để 'tháng trước' đúng là tháng liền trước.",
         "NULLIF(previous_revenue, 0) tránh chia cho 0 sau một tháng trống."],
        ["Build every month first, then LAG, so the previous month really is the one before.",
         "NULLIF(previous_revenue, 0) avoids dividing by zero after an empty month."],
    ),
    hidden=[
        ("no charges", {"freight_charges": []}),
        ("refund-only month", {"freight_charges": [(1, "2025-01-10", 200), (2, "2025-02-10", -50), (3, "2025-03-10", 100)]}),
    ],
)

P(
    id="cl-local-day-rides",
    difficulty="Medium",
    topic="Date & time",
    pattern="Range join of UTC instants to each city's local-day window",
    title=("Số chuyến theo ngày giờ địa phương", "Ride requests per local day"),
    prompt=(
        "Thời điểm requested_utc là giờ UTC. city_day_windows cho biết mỗi ngày địa phương của "
        "từng thành phố bắt đầu và kết thúc lúc nào theo UTC (có ngày 23 giờ hoặc 25 giờ do đổi "
        "giờ). Đếm số chuyến theo thành phố và ngày địa phương, kể cả ngày không có chuyến.",
        "requested_utc is in UTC. city_day_windows says when each city's local day starts and "
        "ends in UTC (some days last 23 or 25 hours because of daylight saving). Count the "
        "requests per city and local day, including days with none.",
    ),
    tables={
        "ride_requests": (
            "request_ref INTEGER, city_ref INTEGER, requested_utc TIMESTAMP",
            [
                (1, 1, "2025-03-08 07:59:59"), (2, 1, "2025-03-08 08:00:00"), (3, 1, "2025-03-09 07:30:00"),
                (4, 1, "2025-03-09 08:30:00"), (5, 1, "2025-03-10 06:59:00"), (6, 1, "2025-03-10 07:00:00"),
                (7, 2, "2025-03-08 17:00:00"), (8, 2, "2025-03-09 16:59:59"), (9, 2, "2025-03-09 17:00:00"),
            ],
        ),
        "city_day_windows": (
            "city_ref INTEGER, local_day DATE, starts_utc TIMESTAMP, ends_utc TIMESTAMP",
            [
                (1, "2025-03-08", "2025-03-08 08:00:00", "2025-03-09 08:00:00"),
                (1, "2025-03-09", "2025-03-09 08:00:00", "2025-03-10 07:00:00"),
                (1, "2025-03-10", "2025-03-10 07:00:00", "2025-03-11 07:00:00"),
                (2, "2025-03-09", "2025-03-08 17:00:00", "2025-03-09 17:00:00"),
                (2, "2025-03-10", "2025-03-09 17:00:00", "2025-03-10 17:00:00"),
                (2, "2025-03-11", "2025-03-10 17:00:00", "2025-03-11 17:00:00"),
            ],
        ),
    },
    solution="""
SELECT w.city_ref, w.local_day, COUNT(r.request_ref) AS requests
FROM city_day_windows w
LEFT JOIN ride_requests r
  ON r.city_ref = w.city_ref AND r.requested_utc >= w.starts_utc AND r.requested_utc < w.ends_utc
GROUP BY w.city_ref, w.local_day
ORDER BY w.city_ref, w.local_day;
""",
    brief=dict(
        goal=["Daily ride demand as each city's riders see their own calendar."],
        returns=[
            ("city_ref", "The city."),
            ("local_day", "The local date."),
            ("requests", "Requests whose `requested_utc` falls in that local day; 0 if none."),
        ],
        rules=[
            "A local day runs from `starts_utc` included to `ends_utc` excluded.",
            "Every row of `city_day_windows` appears; requests outside every window are ignored.",
            "Sort by `city_ref`, then `local_day`.",
        ],
    ),
    hints=(
        ["Không đổi múi giờ bằng hàm: JOIN theo khoảng starts_utc <= t < ends_utc.",
         "Bắt đầu từ bảng khung ngày để giữ ngày 0 chuyến."],
        ["No time-zone function needed: join on the range starts_utc <= t < ends_utc.",
         "Start from the windows table to keep the days with 0 requests."],
    ),
    explanation=(
        ["Cắt ngày theo UTC rồi cộng một độ lệch cố định sẽ sai đúng vào ngày đổi giờ; bảng khung ngày đã tính sẵn chuyện đó.",
         "Điều kiện nửa mở đặt mỗi thời điểm vào đúng một ngày, kể cả thời điểm nằm trên ranh giới."],
        ["Cutting days in UTC and adding a fixed offset goes wrong on the day the clocks change; the windows already account for it.",
         "The half-open condition puts each instant in exactly one day, boundary instants included."],
    ),
    hidden=[
        ("no rides", {"ride_requests": []}),
        ("only boundary instants", {"ride_requests": [(1, 1, "2025-03-09 08:00:00"), (2, 1, "2025-03-10 07:00:00"), (3, 2, "2025-03-11 17:00:00")]}),
    ],
)

P(
    id="cl-third-business-day",
    difficulty="Medium",
    topic="Date & time",
    pattern="Number the business days, then look up position + 3",
    title=("Hạn xử lý: ngày làm việc thứ ba", "Deadline on the third business day"),
    prompt=(
        "Hạn xử lý mỗi khiếu nại là ngày làm việc thứ ba sau ngày nộp (không tính ngày nộp). "
        "Dùng service_calendar (business_flag = 1 là ngày làm việc). Nếu lịch không đủ dài, hạn là NULL.",
        "Each claim is due on the third business day after it was filed (the filing day does "
        "not count). Use service_calendar (business_flag = 1 is a business day). When the "
        "calendar ends too early, the deadline is NULL.",
    ),
    tables={
        "supplier_claims": (
            "claim_ref INTEGER, filed_on DATE",
            [(1, "2025-04-25"), (2, "2025-04-29"), (3, "2025-04-30"), (4, "2025-05-03"), (5, "2025-05-07")],
        ),
        "service_calendar": (
            "calendar_day DATE, business_flag INTEGER",
            [
                ("2025-04-25", 1), ("2025-04-26", 0), ("2025-04-27", 0), ("2025-04-28", 1), ("2025-04-29", 1),
                ("2025-04-30", 0), ("2025-05-01", 0), ("2025-05-02", 1), ("2025-05-03", 0), ("2025-05-04", 0),
                ("2025-05-05", 1), ("2025-05-06", 1), ("2025-05-07", 1), ("2025-05-08", 1),
            ],
        ),
    },
    solution="""
WITH bd AS (
  SELECT calendar_day, ROW_NUMBER() OVER (ORDER BY calendar_day) AS n
  FROM service_calendar
  WHERE business_flag = 1
), placed AS (
  SELECT c.claim_ref, c.filed_on,
         (SELECT COUNT(*) FROM bd WHERE bd.calendar_day <= c.filed_on) AS done
  FROM supplier_claims c
)
SELECT p.claim_ref, p.filed_on, bd.calendar_day AS deadline
FROM placed p
LEFT JOIN bd ON bd.n = p.done + 3
ORDER BY p.claim_ref;
""",
    brief=dict(
        goal=["When each supplier claim is due, counting only business days."],
        returns=[
            ("claim_ref", "The claim."),
            ("filed_on", "Its filing day."),
            ("deadline", "The third business day strictly after `filed_on`; NULL when the calendar does not reach it."),
        ],
        rules=[
            "Business days are the calendar days with `business_flag = 1`.",
            "A claim filed on a weekend or holiday counts from the next business day on.",
            "Sort by `claim_ref`.",
        ],
    ),
    hints=(
        ["Đánh số các ngày làm việc 1, 2, 3...; hạn là ngày có số = (số ngày làm việc đến hết ngày nộp) + 3.",
         "LEFT JOIN để giữ khiếu nại có hạn vượt quá lịch."],
        ["Number the business days 1, 2, 3...; the deadline has number = (business days up to the filing day) + 3.",
         "A LEFT JOIN keeps the claims whose deadline lies beyond the calendar."],
    ),
    explanation=(
        ["Cộng 3 ngày rồi dời qua cuối tuần không xử lý được ngày lễ liền nhau; đánh số ngày làm việc thì xử lý được.",
         "Đếm số ngày làm việc <= ngày nộp cho biết đang đứng ở vị trí nào, kể cả khi ngày nộp là ngày nghỉ."],
        ["Adding 3 days and skipping weekends cannot handle consecutive holidays; numbering the business days can.",
         "Counting business days up to the filing day gives its position, even when it was a day off."],
    ),
    hidden=[
        ("calendar ends early", {"supplier_claims": [(1, "2025-05-06"), (2, "2025-05-08")]}),
        ("filed before the calendar", {"supplier_claims": [(1, "2025-04-20")]}),
    ],
)

P(
    id="cl-last-touch",
    difficulty="Medium",
    topic="Attribution",
    pattern="Latest earlier event in a window: ROW_NUMBER over a range join",
    title=("Gán đơn mua cho chiến dịch chạm cuối", "Last-touch attribution"),
    prompt=(
        "Mỗi giao dịch được gán cho lần tiếp cận chiến dịch gần nhất của cùng người trong 7 ngày "
        "trước đó (tính cả đúng lúc mua và đúng 7 ngày trước). Hai lần tiếp cận cùng lúc: lấy "
        "contact_ref lớn hơn. Không có thì campaign_ref là NULL.",
        "Credit each sale to the same person's latest campaign contact in the 7 days before it "
        "(the purchase instant and exactly 7 days before both count). Two contacts at the same "
        "instant: take the larger contact_ref. With none, campaign_ref is NULL.",
    ),
    tables={
        "campaign_contacts": (
            "contact_ref INTEGER, person_ref INTEGER, campaign_ref INTEGER, contact_at TIMESTAMP",
            [
                (1, 1, 10, "2025-03-01 09:00:00"), (2, 1, 11, "2025-03-05 09:00:00"), (3, 2, 10, "2025-03-01 09:00:00"),
                (4, 3, 12, "2025-03-10 12:00:00"), (5, 3, 13, "2025-03-10 12:00:00"), (6, 4, 11, "2025-03-20 08:00:00"),
                (7, 1, 12, "2025-03-06 09:00:00"),
            ],
        ),
        "subscription_sales": (
            "sale_ref INTEGER, person_ref INTEGER, purchased_at TIMESTAMP, amount INTEGER",
            [
                (100, 1, "2025-03-06 08:00:00", 30), (101, 2, "2025-03-08 09:00:00", 30), (102, 2, "2025-03-08 09:00:01", 30),
                (103, 3, "2025-03-11 00:00:00", 50), (104, 4, "2025-03-20 08:00:00", 20), (105, 5, "2025-03-21 10:00:00", 20),
            ],
        ),
    },
    solution="""
WITH ranked AS (
  SELECT s.sale_ref, c.campaign_ref,
         ROW_NUMBER() OVER (PARTITION BY s.sale_ref ORDER BY c.contact_at DESC, c.contact_ref DESC) AS rn
  FROM subscription_sales s
  JOIN campaign_contacts c
    ON c.person_ref = s.person_ref
   AND c.contact_at <= s.purchased_at
   AND c.contact_at >= s.purchased_at - INTERVAL '7 days'
)
SELECT s.sale_ref, s.amount, r.campaign_ref
FROM subscription_sales s
LEFT JOIN ranked r ON r.sale_ref = s.sale_ref AND r.rn = 1
ORDER BY s.sale_ref;
""",
    brief=dict(
        goal=["Which campaign gets the credit for each subscription sale, by last touch."],
        returns=[
            ("sale_ref", "The sale."),
            ("amount", "Its amount."),
            ("campaign_ref", "The campaign of the latest eligible contact; NULL if none."),
        ],
        rules=[
            "Eligible: same `person_ref`, `contact_at` from `purchased_at` − 7 days to `purchased_at`, both ends included.",
            "Among contacts at the same latest instant, the larger `contact_ref` wins.",
            "Every sale appears once. Sort by `sale_ref`.",
        ],
    ),
    hints=(
        ["JOIN theo người và khoảng thời gian, rồi ROW_NUMBER() theo sale, contact_at giảm dần.",
         "LEFT JOIN kết quả rn = 1 vào bảng sales để giữ giao dịch không có tiếp cận nào."],
        ["Join on person and time range, then ROW_NUMBER() per sale by contact_at descending.",
         "LEFT JOIN the rn = 1 rows back to the sales to keep sales with no contact."],
    ),
    explanation=(
        ["Lọc rn = 1 ngay trong JOIN đầu (INNER) sẽ làm mất giao dịch không có tiếp cận; tách hai bước.",
         "Thêm contact_ref vào ORDER BY làm kết quả xác định khi hai lần tiếp cận trùng thời điểm."],
        ["Filtering rn = 1 on the first (inner) join drops sales with no contact; keep the two steps apart.",
         "Adding contact_ref to ORDER BY makes the result deterministic when two contacts share an instant."],
    ),
    hidden=[
        ("exactly seven days", {"campaign_contacts": [(1, 1, 10, "2025-03-01 08:00:00"), (2, 1, 11, "2025-02-27 08:00:00")], "subscription_sales": [(1, 1, "2025-03-08 08:00:00", 10), (2, 1, "2025-03-08 08:00:01", 10)]}),
        ("no contacts", {"campaign_contacts": []}),
    ],
)

P(
    id="cl-linear-attribution",
    difficulty="Medium",
    topic="Attribution",
    pattern="Distinct campaigns per booking, revenue / COUNT, unmatched as its own bucket",
    title=("Chia đều doanh thu cho các chiến dịch", "Splitting revenue across campaigns"),
    prompt=(
        "Doanh thu của mỗi booking chia đều cho các chiến dịch khác nhau đã chạm khách trong 14 "
        "ngày trước khi đặt (không tính đúng lúc đặt). Booking không có chiến dịch nào thì doanh "
        "thu vào 'unattributed'. Trả về tổng doanh thu được gán cho mỗi chiến dịch.",
        "Split each booking's revenue equally across the distinct campaigns that touched the "
        "customer in the 14 days before booking (the booking instant excluded). A booking with "
        "no campaign goes to 'unattributed'. Return the revenue credited to each campaign.",
    ),
    tables={
        "marketing_touches": (
            "touch_ref INTEGER, customer_ref INTEGER, campaign_code VARCHAR, touched_at TIMESTAMP",
            [
                (1, 1, "search", "2025-06-01 10:00:00"), (2, 1, "search", "2025-06-03 10:00:00"), (3, 1, "social", "2025-06-05 10:00:00"),
                (4, 2, "email", "2025-06-02 10:00:00"), (5, 3, "social", "2025-05-01 10:00:00"), (6, 4, "email", "2025-06-10 09:00:00"),
                (7, 4, "search", "2025-06-10 09:00:00"), (8, 4, "social", "2025-06-12 09:00:00"),
            ],
        ),
        "travel_bookings": (
            "booking_ref INTEGER, customer_ref INTEGER, booked_at TIMESTAMP, revenue INTEGER",
            [(1, 1, "2025-06-06 10:00:00", 300), (2, 2, "2025-06-02 10:00:00", 100), (3, 3, "2025-06-01 10:00:00", 200), (4, 4, "2025-06-15 09:00:00", 600), (5, 1, "2025-06-20 10:00:00", 50)],
        ),
    },
    solution="""
WITH credited AS (
  SELECT DISTINCT b.booking_ref, t.campaign_code
  FROM travel_bookings b
  JOIN marketing_touches t
    ON t.customer_ref = b.customer_ref
   AND t.touched_at < b.booked_at
   AND t.touched_at >= b.booked_at - INTERVAL '14 days'
), shares AS (
  SELECT c.campaign_code, 1.0 * b.revenue / COUNT(*) OVER (PARTITION BY c.booking_ref) AS credit
  FROM credited c JOIN travel_bookings b ON b.booking_ref = c.booking_ref
  UNION ALL
  SELECT 'unattributed', b.revenue
  FROM travel_bookings b
  WHERE NOT EXISTS (SELECT 1 FROM credited c WHERE c.booking_ref = b.booking_ref)
)
SELECT campaign_code, ROUND(SUM(credit), 2) AS credited_revenue
FROM shares
GROUP BY campaign_code
ORDER BY credited_revenue DESC, campaign_code;
""",
    brief=dict(
        goal=["Linear attribution: every campaign that touched a customer before a booking shares its revenue equally."],
        returns=[
            ("campaign_code", "A campaign, or `'unattributed'`."),
            ("credited_revenue", "Revenue credited to it, rounded to 2 decimals."),
        ],
        rules=[
            "A campaign is eligible for a booking when it touched the same customer from `booked_at` − 14 days (included) to `booked_at` (excluded).",
            "A campaign counts once per booking however many times it touched; the booking's revenue is split equally among its eligible campaigns.",
            "Bookings with no eligible campaign go entirely to `'unattributed'` (left out if there are none).",
            "Sort by `credited_revenue` descending, then `campaign_code`.",
        ],
    ),
    hints=(
        ["SELECT DISTINCT booking_ref, campaign_code trước, để chiến dịch chạm hai lần không được chia hai phần.",
         "COUNT(*) OVER (PARTITION BY booking_ref) là số chiến dịch của booking."],
        ["SELECT DISTINCT booking_ref, campaign_code first, so a campaign touching twice does not get two shares.",
         "COUNT(*) OVER (PARTITION BY booking_ref) is the number of campaigns of the booking."],
    ),
    explanation=(
        ["Tổng credited_revenue bằng đúng tổng doanh thu: mỗi booking chia hết, booking không ai chạm nằm ở 'unattributed'.",
         "Chia đều theo số lần chạm thay vì số chiến dịch sẽ thiên vị chiến dịch gửi nhiều tin."],
        ["The credited revenue adds up to total revenue: each booking is shared out fully, untouched bookings sit in 'unattributed'.",
         "Splitting by touches instead of campaigns would favour the campaign that sends the most messages."],
    ),
    hidden=[
        ("all unattributed", {"marketing_touches": []}),
        ("one campaign many touches", {"marketing_touches": [(1, 1, "email", "2025-06-01 10:00:00"), (2, 1, "email", "2025-06-02 10:00:00"), (3, 1, "email", "2025-06-06 10:00:00")]}),
    ],
)

P(
    id="cl-ab-conversion",
    difficulty="Medium",
    topic="A/B testing",
    pattern="First exposure per user, then EXISTS a purchase in the follow-up window",
    title=("Tỷ lệ chuyển đổi của thí nghiệm checkout", "Checkout experiment conversion"),
    prompt=(
        "Mỗi visitor thuộc variant của lần exposure đầu tiên. Visitor chuyển đổi nếu mua trong 7 "
        "ngày kể từ lần exposure đầu (mua trước exposure không tính). Dữ liệu có đến 2025-03-15 "
        "00:00: bỏ visitor chưa đủ 7 ngày theo dõi. Trả về số visitor, số chuyển đổi và tỷ lệ theo variant.",
        "Each visitor belongs to the variant of their first exposure. They convert with a "
        "purchase within 7 days of that first exposure (purchases before it do not count). Data "
        "runs to 2025-03-15 00:00: leave out visitors with less than 7 days of follow-up. Return "
        "visitors, converters and the rate per variant.",
    ),
    tables={
        "checkout_exposures": (
            "exposure_ref INTEGER, visitor_ref INTEGER, variant_code VARCHAR, exposed_at TIMESTAMP",
            [
                (1, 1, "A", "2025-03-01 10:00:00"), (2, 1, "B", "2025-03-02 10:00:00"), (3, 2, "A", "2025-03-01 11:00:00"),
                (4, 3, "B", "2025-03-02 09:00:00"), (5, 4, "B", "2025-03-03 09:00:00"), (6, 4, "B", "2025-03-04 09:00:00"),
                (7, 5, "A", "2025-03-10 09:00:00"), (8, 6, "B", "2025-03-05 12:00:00"),
            ],
        ),
        "checkout_purchases": (
            "purchase_ref INTEGER, visitor_ref INTEGER, purchased_at TIMESTAMP",
            [
                (1, 1, "2025-03-03 10:00:00"), (2, 2, "2025-02-28 10:00:00"), (3, 3, "2025-03-09 08:59:59"),
                (4, 3, "2025-03-09 10:00:00"), (5, 4, "2025-03-10 09:00:00"), (6, 5, "2025-03-11 09:00:00"),
            ],
        ),
    },
    solution="""
WITH firsts AS (
  SELECT visitor_ref, variant_code, exposed_at
  FROM (
    SELECT visitor_ref, variant_code, exposed_at,
           ROW_NUMBER() OVER (PARTITION BY visitor_ref ORDER BY exposed_at, exposure_ref) AS rn
    FROM checkout_exposures
  ) e
  WHERE rn = 1 AND exposed_at + INTERVAL '7 days' <= '2025-03-15 00:00:00'
)
SELECT f.variant_code, COUNT(*) AS visitors,
       SUM(CASE WHEN EXISTS (
         SELECT 1 FROM checkout_purchases p
         WHERE p.visitor_ref = f.visitor_ref
           AND p.purchased_at >= f.exposed_at AND p.purchased_at < f.exposed_at + INTERVAL '7 days'
       ) THEN 1 ELSE 0 END) AS converters,
       ROUND(1.0 * SUM(CASE WHEN EXISTS (
         SELECT 1 FROM checkout_purchases p
         WHERE p.visitor_ref = f.visitor_ref
           AND p.purchased_at >= f.exposed_at AND p.purchased_at < f.exposed_at + INTERVAL '7 days'
       ) THEN 1 ELSE 0 END) / COUNT(*), 3) AS conversion_rate
FROM firsts f
GROUP BY f.variant_code
ORDER BY f.variant_code;
""",
    brief=dict(
        goal=["Compare the checkout conversion of the experiment's variants, per visitor."],
        returns=[
            ("variant_code", "The variant."),
            ("visitors", "Visitors whose first exposure was to this variant and who have 7 full days of follow-up."),
            ("converters", "Of those, the ones with a purchase from their first exposure to 7 days later."),
            ("conversion_rate", "`converters` / `visitors`, rounded to 3 decimals."),
        ],
        rules=[
            "A visitor's variant and start time come from their earliest exposure (ties: smaller `exposure_ref`); later exposures are ignored.",
            "The follow-up window is `exposed_at` included to `exposed_at` + 7 days excluded.",
            "Leave out visitors whose first exposure + 7 days is after 2025-03-15 00:00.",
            "A visitor with several purchases converts once. Sort by `variant_code`.",
        ],
    ),
    hints=(
        ["Lấy exposure đầu tiên bằng ROW_NUMBER, rồi mới hỏi visitor có mua trong cửa sổ không.",
         "Dùng EXISTS để một visitor mua ba lần vẫn chỉ tính một."],
        ["Take the first exposure with ROW_NUMBER, then ask whether the visitor bought in the window.",
         "EXISTS makes a visitor with three purchases count once."],
    ),
    explanation=(
        ["Đơn vị phân tích là visitor, không phải exposure hay đơn hàng; nếu không, visitor thấy hai variant sẽ bị tính hai lần.",
         "Cửa sổ theo dõi phải trọn vẹn với mọi visitor, nếu không variant có nhiều visitor mới sẽ trông kém hơn."],
        ["The unit is the visitor, not the exposure or the order; otherwise a visitor who saw two variants counts twice.",
         "Every visitor needs a full follow-up window, or the variant with more recent visitors looks worse."],
    ),
    hidden=[
        ("nobody buys", {"checkout_purchases": []}),
        ("purchase at the window edge", {"checkout_exposures": [(1, 1, "A", "2025-03-01 10:00:00"), (2, 2, "A", "2025-03-01 10:00:00")], "checkout_purchases": [(1, 1, "2025-03-08 10:00:00"), (2, 2, "2025-03-08 09:59:59")]}),
    ],
)

P(
    id="cl-ab-revenue-stats",
    difficulty="Medium",
    topic="A/B testing",
    pattern="Aggregate per user first (zeros included), then per variant",
    title=("Thống kê doanh thu theo người dùng cho thí nghiệm giá", "Per-user revenue statistics of a pricing test"),
    prompt=(
        "Cho mỗi variant: số account, tổng doanh thu và tổng bình phương doanh thu của từng "
        "account (để tính phương sai). Doanh thu của account = tổng net_amount ghi nhận từ lần "
        "exposure đầu tiên trở đi; account không mua có doanh thu 0. Log exposure có thể bị lặp.",
        "Per variant: the number of accounts, the total revenue and the sum of each account's "
        "revenue squared (for a variance). An account's revenue = the sum of net_amount "
        "recorded from its first exposure on; accounts that bought nothing have 0. Exposure "
        "logs may repeat.",
    ),
    tables={
        "pricing_exposures": (
            "exposure_ref INTEGER, account_ref INTEGER, variant_code VARCHAR, first_exposed_at TIMESTAMP",
            [
                (1, 1, "control", "2025-05-01 10:00:00"), (2, 1, "control", "2025-05-02 10:00:00"), (3, 2, "control", "2025-05-01 12:00:00"),
                (4, 3, "control", "2025-05-03 08:00:00"), (5, 4, "higher", "2025-05-01 09:00:00"), (6, 5, "higher", "2025-05-02 09:00:00"),
            ],
        ),
        "revenue_events": (
            "revenue_ref INTEGER, account_ref INTEGER, recorded_at TIMESTAMP, net_amount INTEGER",
            [
                (1, 1, "2025-05-01 11:00:00", 10), (2, 1, "2025-05-04 11:00:00", 20), (3, 2, "2025-04-30 11:00:00", 50),
                (4, 2, "2025-05-02 11:00:00", 5), (5, 4, "2025-05-02 11:00:00", 40), (6, 4, "2025-05-05 11:00:00", -10),
                (7, 6, "2025-05-05 11:00:00", 99),
            ],
        ),
    },
    solution="""
WITH users AS (
  SELECT account_ref, MIN(variant_code) AS variant_code, MIN(first_exposed_at) AS exposed_at
  FROM pricing_exposures
  GROUP BY account_ref
), per_user AS (
  SELECT u.variant_code, u.account_ref, COALESCE(SUM(r.net_amount), 0) AS revenue
  FROM users u
  LEFT JOIN revenue_events r ON r.account_ref = u.account_ref AND r.recorded_at >= u.exposed_at
  GROUP BY u.variant_code, u.account_ref
)
SELECT variant_code, COUNT(*) AS accounts, SUM(revenue) AS total_revenue,
       SUM(revenue * revenue) AS sum_sq_revenue
FROM per_user
GROUP BY variant_code
ORDER BY variant_code;
""",
    brief=dict(
        goal=["The sums a statistician needs to compare per-account revenue between the pricing variants."],
        returns=[
            ("variant_code", "The variant."),
            ("accounts", "Distinct exposed accounts in it."),
            ("total_revenue", "Sum over its accounts of their revenue."),
            ("sum_sq_revenue", "Sum over its accounts of their revenue squared."),
        ],
        rules=[
            "An account's revenue is the sum of its `net_amount` (refunds negative) with `recorded_at` at or after its earliest `first_exposed_at`.",
            "An account never in `pricing_exposures` is ignored; an exposed account without revenue counts with 0.",
            "Each account belongs to one variant; repeated exposure rows are the same account.",
            "Sort by `variant_code`.",
        ],
    ),
    hints=(
        ["Gom theo account trước (doanh thu của một người), rồi mới gom theo variant.",
         "Bình phương phải lấy trên tổng của account, không phải trên từng giao dịch."],
        ["Group per account first (one person's revenue), then per variant.",
         "Square the account's total, not each transaction."],
    ),
    explanation=(
        ["Phép thử thống kê so sánh người dùng; tính trên giao dịch sẽ cho số mẫu và phương sai sai.",
         "LEFT JOIN và COALESCE giữ những account doanh thu 0: bỏ họ đi sẽ thổi phồng doanh thu trung bình."],
        ["The statistical test compares users; working per transaction gives the wrong sample size and variance.",
         "LEFT JOIN and COALESCE keep the zero-revenue accounts: dropping them would inflate the mean."],
    ),
    hidden=[
        ("no revenue at all", {"revenue_events": []}),
        ("revenue before exposure only", {"revenue_events": [(1, 3, "2025-05-01 08:00:00", 30), (2, 5, "2025-05-01 08:00:00", 7), (3, 3, "2025-05-04 08:00:00", 12)]}),
    ],
)

P(
    id="cl-experiment-contamination",
    difficulty="Medium",
    topic="A/B testing",
    pattern="COUNT(DISTINCT variant) > 1 per participant, then a share per experiment",
    title=("Người tham gia bị gán vào nhiều nhóm", "Participants assigned to several variants"),
    prompt=(
        "Một người tham gia bị 'nhiễm' nếu trong cùng một thí nghiệm có từ hai variant khác nhau "
        "(không tính NULL). Theo từng thí nghiệm: số người tham gia, số người bị nhiễm và tỷ lệ (%) "
        "làm tròn 1 chữ số.",
        "A participant is contaminated when one experiment logged them in two or more different "
        "variants (NULL not counted). Per experiment: participants, contaminated participants "
        "and their share (%) rounded to 1 decimal.",
    ),
    tables={
        "experiment_assignments": (
            "assignment_ref INTEGER, experiment_ref INTEGER, participant_ref INTEGER, variant_code VARCHAR, assigned_at TIMESTAMP",
            [
                (1, 1, 1, "A", "2025-01-01 10:00:00"), (2, 1, 1, "A", "2025-01-02 10:00:00"), (3, 1, 2, "A", "2025-01-01 10:00:00"),
                (4, 1, 2, "B", "2025-01-03 10:00:00"), (5, 1, 3, "B", "2025-01-01 10:00:00"), (6, 1, 4, None, "2025-01-01 10:00:00"),
                (7, 1, 4, "B", "2025-01-02 10:00:00"), (8, 2, 2, "control", "2025-01-05 10:00:00"), (9, 2, 5, "control", "2025-01-05 10:00:00"),
                (10, 2, 5, "treat", "2025-01-06 10:00:00"), (11, 2, 5, "treat", "2025-01-07 10:00:00"),
            ],
        )
    },
    solution="""
WITH per_participant AS (
  SELECT experiment_ref, participant_ref, COUNT(DISTINCT variant_code) AS variants
  FROM experiment_assignments
  GROUP BY experiment_ref, participant_ref
)
SELECT experiment_ref, COUNT(*) AS participants,
       SUM(CASE WHEN variants > 1 THEN 1 ELSE 0 END) AS contaminated,
       ROUND(100.0 * SUM(CASE WHEN variants > 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS contaminated_pct
FROM per_participant
GROUP BY experiment_ref
ORDER BY experiment_ref;
""",
    brief=dict(
        goal=["Measure how much of each experiment's population saw more than one variant."],
        returns=[
            ("experiment_ref", "The experiment."),
            ("participants", "Distinct participants logged in it."),
            ("contaminated", "Participants logged in two or more different non-NULL variants of it."),
            ("contaminated_pct", "100 × `contaminated` / `participants`, rounded to 1 decimal."),
        ],
        rules=[
            "The same variant logged twice is not contamination; a NULL variant is not a variant.",
            "Being in two different experiments is fine.",
            "Sort by `experiment_ref`.",
        ],
    ),
    hints=(
        ["COUNT(DISTINCT variant_code) bỏ NULL và bỏ lặp: đúng thứ cần đếm.",
         "Gom theo (experiment, participant) trước, rồi theo experiment."],
        ["COUNT(DISTINCT variant_code) skips NULLs and repeats: exactly what to count.",
         "Group by (experiment, participant) first, then by experiment."],
    ),
    explanation=(
        ["Đếm dòng thay vì variant khác nhau sẽ coi log lặp là nhiễm.",
         "Người tham gia chỉ có NULL vẫn được đếm vào participants, với 0 variant."],
        ["Counting rows instead of distinct variants would call a repeated log contamination.",
         "A participant with only NULL variants still counts as a participant, with 0 variants."],
    ),
    hidden=[
        ("clean experiment", {"experiment_assignments": [(1, 7, 1, "A", "2025-01-01 10:00:00"), (2, 7, 1, "A", "2025-01-02 10:00:00"), (3, 7, 2, "B", "2025-01-01 10:00:00")]}),
        ("everyone switched", {"experiment_assignments": [(1, 8, 1, "A", "2025-01-01 10:00:00"), (2, 8, 1, "B", "2025-01-02 10:00:00")]}),
    ],
)

P(
    id="cl-first-overdraft",
    difficulty="Medium",
    topic="Window functions",
    pattern="Running SUM with ROWS frame + opening balance, first row below zero",
    title=("Giao dịch đầu tiên làm tài khoản âm", "The entry that first overdraws an account"),
    prompt=(
        "Số dư sau mỗi giao dịch = opening_balance + tổng signed_amount tính đến giao dịch đó, theo "
        "thứ tự posted_at rồi entry_sequence. Với mỗi tài khoản, trả về giao dịch đầu tiên làm số "
        "dư sau nó nhỏ hơn 0.",
        "The balance after an entry = opening_balance + the sum of signed_amount up to that "
        "entry, ordered by posted_at then entry_sequence. For each account return the first "
        "entry after which the balance is below 0.",
    ),
    tables={
        "prepaid_accounts": ("account_ref INTEGER, opening_balance INTEGER", [(1, 100), (2, 50), (3, -10), (4, 0)]),
        "prepaid_ledger": (
            "entry_ref INTEGER, account_ref INTEGER, posted_at TIMESTAMP, entry_sequence INTEGER, signed_amount INTEGER",
            [
                (1, 1, "2025-02-01 10:00:00", 1, -60), (2, 1, "2025-02-02 10:00:00", 1, -30), (3, 1, "2025-02-03 10:00:00", 2, -20),
                (4, 1, "2025-02-03 10:00:00", 1, 25), (5, 1, "2025-02-04 10:00:00", 1, -40), (6, 2, "2025-02-01 10:00:00", 1, -50),
                (7, 2, "2025-02-02 10:00:00", 1, 10), (8, 3, "2025-02-01 10:00:00", 1, 5), (9, 3, "2025-02-02 10:00:00", 1, 10),
                (10, 4, "2025-02-01 10:00:00", 2, -5), (11, 4, "2025-02-01 10:00:00", 1, 3),
            ],
        ),
    },
    solution="""
WITH running AS (
  SELECT l.account_ref, l.entry_ref, l.posted_at,
         a.opening_balance + SUM(l.signed_amount) OVER (
           PARTITION BY l.account_ref ORDER BY l.posted_at, l.entry_sequence
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS balance_after,
         ROW_NUMBER() OVER (PARTITION BY l.account_ref ORDER BY l.posted_at, l.entry_sequence) AS n
  FROM prepaid_ledger l
  JOIN prepaid_accounts a ON a.account_ref = l.account_ref
), firsts AS (
  SELECT account_ref, MIN(n) AS n FROM running WHERE balance_after < 0 GROUP BY account_ref
)
SELECT r.account_ref, r.entry_ref, r.posted_at, r.balance_after
FROM running r
JOIN firsts f ON f.account_ref = r.account_ref AND f.n = r.n
ORDER BY r.account_ref;
""",
    brief=dict(
        goal=["Find, for each prepaid account, the ledger entry that first left it below zero."],
        returns=[
            ("account_ref", "The account."),
            ("entry_ref", "The first entry after which the balance is negative."),
            ("posted_at", "That entry's time."),
            ("balance_after", "The balance right after it."),
        ],
        rules=[
            "Entries apply in order of `posted_at`, then `entry_sequence`.",
            "A balance of exactly 0 is not negative.",
            "An account that opens negative and stays negative is caught at its first entry.",
            "Accounts never negative after an entry are left out. Sort by `account_ref`.",
        ],
    ),
    hints=(
        ["SUM(...) OVER (... ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) cộng dồn từng dòng một.",
         "Cộng opening_balance vào tổng cộng dồn, rồi lấy dòng đầu tiên < 0."],
        ["SUM(...) OVER (... ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) adds one row at a time.",
         "Add opening_balance to the running sum, then take the first row below 0."],
    ),
    explanation=(
        ["Khung mặc định RANGE gộp các dòng cùng posted_at; khi thứ tự có entry_sequence thì ROWS mới cho số dư sau từng dòng.",
         "Tài khoản 1: ngày 03/02 giao dịch 4 (thứ tự 1, +25) chạy trước giao dịch 3 (−20), nên số dư còn 15 và chỉ âm ở giao dịch 5. Xếp theo entry_ref sẽ báo sai là giao dịch 3."],
        ["With ties, the default RANGE frame lumps rows together; ROWS gives the balance after each single entry.",
         "Account 1: on Feb 3 entry 4 (sequence 1, +25) applies before entry 3 (−20), so the balance stays at 15 and first goes negative with entry 5. Ordering by entry_ref would wrongly blame entry 3."],
    ),
    hidden=[
        ("never negative", {"prepaid_ledger": [(1, 1, "2025-02-01 10:00:00", 1, -100), (2, 2, "2025-02-01 10:00:00", 1, 5)]}),
        ("same instant ordered by sequence", {"prepaid_accounts": [(9, 10)], "prepaid_ledger": [(2, 9, "2025-02-01 10:00:00", 2, -20), (1, 9, "2025-02-01 10:00:00", 1, -15), (3, 9, "2025-02-01 10:00:00", 3, 50)]}),
    ],
)

P(
    id="cl-stockout-stretches",
    difficulty="Medium",
    topic="Islands",
    pattern="Latest import per day, then day_sequence − ROW_NUMBER islands",
    title=("Những chuỗi ngày hết hàng", "Stretches of days out of stock"),
    prompt=(
        "Mỗi ngày có thể được import nhiều lần: dùng bản có imported_at muộn nhất. Tìm các chuỗi "
        "ngày liên tiếp mà closing_units = 0 cho từng item. Ngày không có snapshot thì chưa biết, "
        "nên cắt đứt chuỗi.",
        "A day may be imported several times: use the one with the latest imported_at. Find "
        "the runs of consecutive days with closing_units = 0 for each item. A day without a "
        "snapshot is unknown, so it breaks a run.",
    ),
    tables={
        "stock_daily_import": (
            "import_ref INTEGER, item_ref INTEGER, snapshot_day DATE, closing_units INTEGER, imported_at TIMESTAMP",
            [
                (1, 1, "2025-07-01", 5, "2025-07-02 01:00:00"), (2, 1, "2025-07-02", 0, "2025-07-03 01:00:00"),
                (3, 1, "2025-07-03", 0, "2025-07-04 01:00:00"), (4, 1, "2025-07-04", 0, "2025-07-05 01:00:00"),
                (5, 1, "2025-07-04", 3, "2025-07-05 06:00:00"), (6, 1, "2025-07-05", 0, "2025-07-06 01:00:00"),
                (7, 1, "2025-07-07", 0, "2025-07-08 01:00:00"), (8, 2, "2025-07-01", 0, "2025-07-02 01:00:00"),
                (9, 2, "2025-07-02", 2, "2025-07-03 01:00:00"), (10, 2, "2025-07-02", 0, "2025-07-03 00:30:00"),
                (11, 2, "2025-07-03", 0, "2025-07-04 01:00:00"),
            ],
        ),
        "day_index": (
            "calendar_day DATE, day_sequence INTEGER",
            [("2025-07-01", 1), ("2025-07-02", 2), ("2025-07-03", 3), ("2025-07-04", 4), ("2025-07-05", 5), ("2025-07-06", 6), ("2025-07-07", 7)],
        ),
    },
    solution="""
WITH latest AS (
  SELECT item_ref, snapshot_day, closing_units,
         ROW_NUMBER() OVER (PARTITION BY item_ref, snapshot_day ORDER BY imported_at DESC, import_ref DESC) AS rn
  FROM stock_daily_import
), zero AS (
  SELECT l.item_ref, l.snapshot_day, d.day_sequence
         - ROW_NUMBER() OVER (PARTITION BY l.item_ref ORDER BY d.day_sequence) AS island
  FROM latest l
  JOIN day_index d ON d.calendar_day = l.snapshot_day
  WHERE l.rn = 1 AND l.closing_units = 0
)
SELECT item_ref, MIN(snapshot_day) AS first_day, MAX(snapshot_day) AS last_day, COUNT(*) AS days
FROM zero
GROUP BY item_ref, island
ORDER BY item_ref, first_day;
""",
    brief=dict(
        goal=["Each item's stockouts as continuous runs of days."],
        returns=[
            ("item_ref", "The item."),
            ("first_day", "First day of the run."),
            ("last_day", "Last day of the run."),
            ("days", "Days in the run."),
        ],
        rules=[
            "For a day imported more than once, only the import with the latest `imported_at` counts.",
            "A run is consecutive calendar days (by `day_index`) whose counted `closing_units` is 0.",
            "A day without any snapshot ends a run; a one-day stockout is a run of 1.",
            "Sort by `item_ref`, then `first_day`.",
        ],
    ),
    hints=(
        ["Bước 1: ROW_NUMBER theo (item, ngày), imported_at giảm dần, giữ rn = 1.",
         "Bước 2: day_sequence − ROW_NUMBER() không đổi trong một chuỗi liên tiếp."],
        ["Step 1: ROW_NUMBER per (item, day) by imported_at descending, keep rn = 1.",
         "Step 2: day_sequence − ROW_NUMBER() stays constant within a consecutive run."],
    ),
    explanation=(
        ["Phải bỏ bản import cũ trước khi tìm chuỗi: ngày 04/07 của item 1 được sửa thành 3, nên chuỗi dừng ở 03/07.",
         "Dùng day_sequence chứ không trừ ngày trực tiếp, để cách làm chạy được trên mọi engine."],
        ["Drop the stale imports before finding runs: item 1's July 4 was corrected to 3, so its run ends on July 3.",
         "Using day_sequence rather than date subtraction keeps the method the same on every engine."],
    ),
    hidden=[
        ("never out of stock", {"stock_daily_import": [(1, 1, "2025-07-01", 4, "2025-07-02 01:00:00"), (2, 1, "2025-07-02", 1, "2025-07-03 01:00:00")]}),
        ("whole calendar empty", {"stock_daily_import": [(i, 3, f"2025-07-0{i}", 0, f"2025-07-0{i} 23:00:00") for i in range(1, 8)]}),
    ],
)

P(
    id="cl-balance-reconciliation",
    difficulty="Medium",
    topic="Data quality",
    pattern="Recompute from the parts, compare with the reported total, keep missing reports",
    title=("Đối soát số dư cuối ngày", "Reconciling reported closing balances"),
    prompt=(
        "Số dư cuối ngày tính được = opening_amount + tổng signed_amount trong ngày (đơn vị: xu). "
        "So với closing_amount được báo cáo; trả về các ngày lệch quá 5 xu hoặc không có báo cáo.",
        "The computed closing = opening_amount + that day's signed_amount (in cents). Compare "
        "it with the reported closing_amount; return the days off by more than 5 cents or with "
        "no report.",
    ),
    tables={
        "account_openings": (
            "account_ref INTEGER, balance_day DATE, opening_amount INTEGER",
            [(1, "2025-08-01", 10000), (1, "2025-08-02", 12000), (2, "2025-08-01", 5000), (2, "2025-08-02", 5000), (3, "2025-08-01", 0)],
        ),
        "account_entries": (
            "entry_ref INTEGER, account_ref INTEGER, balance_day DATE, signed_amount INTEGER",
            [(1, 1, "2025-08-01", 2500), (2, 1, "2025-08-01", -500), (3, 1, "2025-08-02", -1999), (4, 2, "2025-08-01", 300), (5, 3, "2025-08-01", 100)],
        ),
        "reported_closings": (
            "account_ref INTEGER, balance_day DATE, closing_amount INTEGER",
            [(1, "2025-08-01", 12000), (1, "2025-08-02", 10005), (2, "2025-08-01", 5310), (3, "2025-08-01", 103)],
        ),
    },
    solution="""
WITH computed AS (
  SELECT o.account_ref, o.balance_day,
         o.opening_amount + COALESCE((
           SELECT SUM(e.signed_amount) FROM account_entries e
           WHERE e.account_ref = o.account_ref AND e.balance_day = o.balance_day), 0) AS computed_closing
  FROM account_openings o
)
SELECT c.account_ref, c.balance_day, c.computed_closing, r.closing_amount AS reported_closing,
       r.closing_amount - c.computed_closing AS difference
FROM computed c
LEFT JOIN reported_closings r ON r.account_ref = c.account_ref AND r.balance_day = c.balance_day
WHERE r.closing_amount IS NULL OR ABS(r.closing_amount - c.computed_closing) > 5
ORDER BY c.account_ref, c.balance_day;
""",
    brief=dict(
        goal=["Check the bank's reported closing balances against the ledger, day by day."],
        returns=[
            ("account_ref", "The account."),
            ("balance_day", "The day."),
            ("computed_closing", "`opening_amount` + that day's `signed_amount` entries (0 if none)."),
            ("reported_closing", "The reported `closing_amount`; NULL when there is no report."),
            ("difference", "`reported_closing` − `computed_closing`; NULL when there is no report."),
        ],
        rules=[
            "One check per row of `account_openings`.",
            "Keep a day when its report is missing or differs by more than 5 (cents) either way; 5 or less is rounding.",
            "Sort by `account_ref`, then `balance_day`.",
        ],
    ),
    hints=(
        ["Tính số dư từ opening và giao dịch trước, rồi LEFT JOIN báo cáo.",
         "ABS(chênh lệch) > 5 bắt lệch theo cả hai chiều."],
        ["Compute the balance from the opening and the entries first, then LEFT JOIN the reports.",
         "ABS(difference) > 5 catches a gap in either direction."],
    ),
    explanation=(
        ["Một ngày không có giao dịch vẫn phải đối soát: tổng là 0 chứ không phải NULL.",
         "Thiếu báo cáo là lỗi riêng; INNER JOIN sẽ giấu nó đi."],
        ["A day without entries is still reconciled: its sum is 0, not NULL.",
         "A missing report is a failure of its own; an inner join would hide it."],
    ),
    hidden=[
        ("all within tolerance", {"reported_closings": [(1, "2025-08-01", 12005), (1, "2025-08-02", 9996), (2, "2025-08-01", 5300), (2, "2025-08-02", 5000), (3, "2025-08-01", 100)]}),
        ("no reports", {"reported_closings": []}),
    ],
)

P(
    id="cl-cdc-current-catalog",
    difficulty="Medium",
    topic="Data quality",
    pattern="Latest change per key (version, then arrival), drop tombstones",
    title=("Dựng lại danh mục hiện tại từ CDC", "The current catalog from change events"),
    prompt=(
        "Mỗi sự kiện mang toàn bộ ảnh của sản phẩm. Sự kiện mới nhất của một sản phẩm là sự kiện có "
        "source_version lớn nhất, hòa thì arrival_sequence lớn nhất. Nếu sự kiện đó là 'delete' "
        "thì sản phẩm không còn. Trả về danh mục hiện tại.",
        "Each event carries the product's full image. A product's latest event has the largest "
        "source_version, then the largest arrival_sequence. If that event is a 'delete', the "
        "product is gone. Return the current catalog.",
    ),
    tables={
        "catalog_changes": (
            "change_ref INTEGER, product_ref INTEGER, source_version INTEGER, arrival_sequence INTEGER, operation_code VARCHAR, product_label VARCHAR, list_price INTEGER",
            [
                (1, 1, 1, 1, "create", "Ao thun", 150), (2, 1, 2, 3, "update", "Ao thun basic", 140),
                (3, 1, 3, 2, "update", "Ao thun basic", 120), (4, 2, 1, 1, "create", "Quan jean", 400),
                (5, 2, 2, 4, "delete", None, None), (6, 3, 1, 2, "create", "Mu", 90),
                (7, 3, 2, 5, "delete", None, None), (8, 3, 3, 6, "create", "Mu luoi trai", 95),
                (9, 4, 1, 1, "create", "Tat", 30), (10, 4, 1, 7, "create", "Tat", 30),
            ],
        )
    },
    solution="""
WITH ranked AS (
  SELECT product_ref, operation_code, product_label, list_price,
         ROW_NUMBER() OVER (PARTITION BY product_ref ORDER BY source_version DESC, arrival_sequence DESC) AS rn
  FROM catalog_changes
)
SELECT product_ref, product_label, list_price
FROM ranked
WHERE rn = 1 AND operation_code <> 'delete'
ORDER BY product_ref;
""",
    brief=dict(
        goal=["Rebuild the product catalog as it stands now from its stream of changes."],
        returns=[
            ("product_ref", "A product that currently exists."),
            ("product_label", "Its label in its latest event."),
            ("list_price", "Its price in its latest event."),
        ],
        rules=[
            "A product's latest event: largest `source_version`; for the same version, largest `arrival_sequence` (a redelivery).",
            "Events may arrive out of order: `arrival_sequence` does not decide between versions.",
            "Leave out products whose latest event is a `'delete'`; a create after a delete brings it back.",
            "Sort by `product_ref`.",
        ],
    ),
    hints=(
        ["ROW_NUMBER() OVER (PARTITION BY product_ref ORDER BY source_version DESC, arrival_sequence DESC).",
         "Lọc 'delete' sau khi đã chọn sự kiện mới nhất, không phải trước."],
        ["ROW_NUMBER() OVER (PARTITION BY product_ref ORDER BY source_version DESC, arrival_sequence DESC).",
         "Filter out 'delete' after choosing the latest event, not before."],
    ),
    explanation=(
        ["Bỏ delete trước khi xếp hạng sẽ làm sản phẩm đã xóa sống lại với ảnh cũ.",
         "Sản phẩm 1: version 3 đến trước version 2 nhưng vẫn là mới nhất, giá 120."],
        ["Dropping deletes before ranking would bring deleted products back with an old image.",
         "Product 1: version 3 arrived before version 2 but is still the latest, at 120."],
    ),
    hidden=[
        ("everything deleted", {"catalog_changes": [(1, 1, 1, 1, "create", "A", 10), (2, 1, 2, 2, "delete", None, None)]}),
        ("late redelivery of an old version", {"catalog_changes": [(1, 5, 2, 1, "update", "New", 20), (2, 5, 1, 9, "create", "Old", 10)]}),
    ],
)


# ------------------------------------------------------------------------------ Hard

P(
    id="cl-org-closure",
    difficulty="Hard",
    topic="Recursive CTE",
    pattern="Recursive CTE carrying (ancestor, descendant, distance)",
    title=("Mọi cấp dưới trực tiếp và gián tiếp", "Every direct and indirect report"),
    prompt=(
        "Với mỗi người quản lý, liệt kê mọi người dưới quyền (trực tiếp hoặc gián tiếp) và khoảng "
        "cách cấp bậc (1 = trực tiếp). Sơ đồ không có vòng lặp; supervisor_ref trỏ tới người không "
        "có trong bảng thì coi như không có cấp trên.",
        "For each supervisor list everyone below them, directly or indirectly, with the "
        "distance (1 = direct). The chart has no cycles; a supervisor_ref pointing at nobody in "
        "the table counts as no supervisor.",
    ),
    tables={
        "organization_people": (
            "person_ref INTEGER, supervisor_ref INTEGER, unit_code VARCHAR",
            [(1, None, "CEO"), (2, 1, "ENG"), (3, 1, "OPS"), (4, 2, "ENG"), (5, 2, "ENG"), (6, 4, "ENG"), (7, 99, "SALES"), (8, 7, "SALES")],
        )
    },
    solution="""
WITH RECURSIVE chain AS (
  SELECT p.supervisor_ref, p.person_ref AS report_ref, 1 AS distance
  FROM organization_people p
  WHERE p.supervisor_ref IN (SELECT person_ref FROM organization_people)
  UNION ALL
  SELECT c.supervisor_ref, p.person_ref, c.distance + 1
  FROM chain c
  JOIN organization_people p ON p.supervisor_ref = c.report_ref
)
SELECT supervisor_ref, report_ref, distance
FROM chain
ORDER BY supervisor_ref, distance, report_ref;
""",
    brief=dict(
        goal=["The full reporting closure of the organization: who is above whom, and how far."],
        returns=[
            ("supervisor_ref", "A person with at least one report."),
            ("report_ref", "Someone below them."),
            ("distance", "Levels between them: 1 for a direct report, 2 for a report's report…"),
        ],
        rules=[
            "Only people in the table are supervisors; a `supervisor_ref` to a missing person is ignored.",
            "One row per (supervisor, report) pair.",
            "Sort by `supervisor_ref`, then `distance`, then `report_ref`.",
        ],
    ),
    hints=(
        ["Phần neo: các cặp trực tiếp (supervisor_ref, person_ref) với distance 1.",
         "Phần đệ quy: nối cấp dưới của report_ref, giữ nguyên supervisor_ref, distance + 1."],
        ["Anchor: the direct pairs (supervisor_ref, person_ref) with distance 1.",
         "Recursive step: join the reports of report_ref, keeping supervisor_ref, distance + 1."],
    ),
    explanation=(
        ["Mỗi dòng của CTE là một cặp tổ tiên–hậu duệ; bước đệ quy kéo dài cặp xuống thêm một cấp.",
         "Lọc supervisor_ref IN (...) ở phần neo bỏ người quản lý không tồn tại (99) nhưng vẫn giữ quan hệ 7 → 8."],
        ["Each CTE row is an ancestor–descendant pair; the recursive step extends it one level down.",
         "Filtering supervisor_ref IN (...) in the anchor drops the missing supervisor (99) but keeps 7 → 8."],
    ),
    hidden=[
        ("everyone a root", {"organization_people": [(1, None, "A"), (2, None, "B")]}),
        ("a long chain", {"organization_people": [(1, None, "A"), (2, 1, "A"), (3, 2, "A"), (4, 3, "A")]}),
    ],
)

P(
    id="cl-bom-explosion",
    difficulty="Hard",
    topic="Recursive CTE",
    pattern="Recursive expansion multiplying quantities, SUM at the leaves",
    title=("Tính nguyên liệu cho đơn sản xuất", "Raw materials for a production order"),
    prompt=(
        "assembly_edges cho biết mỗi đơn vị assembly cần bao nhiêu đơn vị component. Một item "
        "không có component là nguyên liệu thô. Với mỗi yêu cầu sản xuất, tính tổng số đơn vị "
        "mỗi nguyên liệu thô cần dùng, cộng qua mọi đường đi.",
        "assembly_edges says how many units of each component one unit of an assembly needs. "
        "An item with no components is a raw material. For each production request, compute "
        "the total units of each raw material needed, added over every path.",
    ),
    tables={
        "assembly_edges": (
            "assembly_ref VARCHAR, component_ref VARCHAR, units_required INTEGER",
            [
                ("bike", "frame", 1), ("bike", "wheel", 2), ("bike", "bolt", 4), ("wheel", "spoke", 32),
                ("wheel", "rim", 1), ("wheel", "bolt", 2), ("frame", "tube", 3), ("frame", "bolt", 6),
                ("scooter", "wheel", 2), ("scooter", "deck", 1),
            ],
        ),
        "production_requests": (
            "request_ref INTEGER, assembly_ref VARCHAR, requested_units INTEGER",
            [(1, "bike", 10), (2, "wheel", 5), (3, "bolt", 100)],
        ),
    },
    solution="""
WITH RECURSIVE need AS (
  SELECT request_ref, assembly_ref AS item_ref, requested_units AS units
  FROM production_requests
  UNION ALL
  SELECT n.request_ref, e.component_ref, n.units * e.units_required
  FROM need n
  JOIN assembly_edges e ON e.assembly_ref = n.item_ref
)
SELECT request_ref, item_ref AS component_ref, SUM(units) AS units_needed
FROM need n
WHERE NOT EXISTS (SELECT 1 FROM assembly_edges e WHERE e.assembly_ref = n.item_ref)
GROUP BY request_ref, item_ref
ORDER BY request_ref, component_ref;
""",
    brief=dict(
        goal=["Explode each production request into the raw materials it consumes."],
        returns=[
            ("request_ref", "The request."),
            ("component_ref", "A raw material (an item that has no components)."),
            ("units_needed", "Units of it the request needs, over every path through the recipe."),
        ],
        rules=[
            "Quantities multiply down a path: 10 bikes × 2 wheels × 32 spokes = 640 spokes.",
            "A material reached by several paths adds them up (bolts go into the bike, its frame and its wheels).",
            "A request for a raw material needs that material itself.",
            "The recipe has no cycles. Sort by `request_ref`, then `component_ref`.",
        ],
    ),
    hints=(
        ["Neo: chính item được yêu cầu với số lượng yêu cầu.",
         "Đệ quy: component của item hiện tại, số lượng = units × units_required; cuối cùng chỉ giữ item không có component."],
        ["Anchor: the requested item with the requested units.",
         "Recursive: the current item's components with units × units_required; at the end keep only items without components."],
    ),
    explanation=(
        ["Mỗi dòng của CTE là một đường đi trong công thức; nhân số lượng dọc đường đi, cộng các đường đi ở cuối.",
         "Lọc nguyên liệu thô sau khi đệ quy xong, vì cụm trung gian (wheel, frame) không phải thứ cần mua."],
        ["Each CTE row is one path through the recipe; multiply along the path, add the paths at the end.",
         "Filter to raw materials after recursing: the intermediate assemblies (wheel, frame) are not what gets bought."],
    ),
    hidden=[
        ("single level", {"production_requests": [(1, "scooter", 3)], "assembly_edges": [("scooter", "deck", 1), ("scooter", "wheel", 2)]}),
        ("shared part through many paths", {"production_requests": [(7, "frame", 2), (8, "scooter", 1)]}),
    ],
)

P(
    id="cl-folder-cycles",
    difficulty="Hard",
    topic="Recursive CTE",
    pattern="Bounded recursive walk up the parents, back to the start = on a cycle",
    title=("Thư mục nằm trong vòng lặp cha–con", "Folders caught in a parent cycle"),
    prompt=(
        "Dữ liệu thư mục bị lỗi: có thư mục là tổ tiên của chính nó. Tìm các thư mục nằm trên một "
        "vòng lặp (đi theo parent_folder_ref sẽ quay lại chính nó) và độ dài vòng. Thư mục chỉ dẫn "
        "vào vòng mà không nằm trên vòng thì không tính.",
        "The folder data is broken: some folders are their own ancestors. Find the folders on a "
        "cycle (following parent_folder_ref leads back to them) and the cycle's length. A folder "
        "that only leads into a cycle is not on it.",
    ),
    tables={
        "folder_links": (
            "folder_ref INTEGER, parent_folder_ref INTEGER",
            [(1, None), (2, 1), (3, 2), (4, 5), (5, 6), (6, 4), (7, 4), (8, 8), (9, 42), (10, 11), (11, 10), (12, 7)],
        )
    },
    solution="""
WITH RECURSIVE walk AS (
  SELECT folder_ref AS start_ref, parent_folder_ref AS current_ref, 1 AS steps
  FROM folder_links
  WHERE parent_folder_ref IS NOT NULL
  UNION ALL
  SELECT w.start_ref, f.parent_folder_ref, w.steps + 1
  FROM walk w
  JOIN folder_links f ON f.folder_ref = w.current_ref
  WHERE f.parent_folder_ref IS NOT NULL
    AND w.current_ref <> w.start_ref
    AND w.steps < (SELECT COUNT(*) FROM folder_links)
)
SELECT start_ref AS folder_ref, MIN(steps) AS cycle_length
FROM walk
WHERE current_ref = start_ref
GROUP BY start_ref
ORDER BY folder_ref;
""",
    brief=dict(
        goal=["Find the folders whose parent chain loops back to themselves, before a migration fails on them."],
        returns=[
            ("folder_ref", "A folder on a cycle."),
            ("cycle_length", "How many parent steps lead back to it (1 for a folder that is its own parent)."),
        ],
        rules=[
            "A folder is on a cycle when following `parent_folder_ref` from it returns to it.",
            "Folders that lead into a cycle without being on it, roots, and folders whose parent is missing are left out.",
            "Sort by `folder_ref`.",
        ],
    ),
    hints=(
        ["Đi lên từ mỗi thư mục, mang theo thư mục xuất phát; gặp lại nó là có vòng.",
         "Đệ quy phải có điểm dừng: không đi quá số thư mục trong bảng, và dừng khi đã về điểm xuất phát."],
        ["Walk up from each folder carrying where it started; meeting it again means a cycle.",
         "The recursion needs a stop: never more steps than there are folders, and stop once back at the start."],
    ),
    explanation=(
        ["Thư mục 7 dẫn vào vòng 4 → 5 → 6 → 4 nhưng không bao giờ quay lại 7, nên không nằm trên vòng.",
         "Giới hạn số bước bằng số thư mục bảo đảm đệ quy dừng, kể cả khi đi vào vòng không chứa điểm xuất phát."],
        ["Folder 7 leads into the cycle 4 → 5 → 6 → 4 but never returns to 7, so it is not on it.",
         "Bounding the steps by the number of folders makes the recursion stop, even when it enters a cycle without its start."],
    ),
    hidden=[
        ("clean tree", {"folder_links": [(1, None), (2, 1), (3, 1), (4, 3)]}),
        ("two loops and a tail", {"folder_links": [(1, 2), (2, 1), (3, 4), (4, 5), (5, 3), (6, 1)]}),
    ],
)

P(
    id="cl-alert-clusters",
    difficulty="Hard",
    topic="Sessions",
    pattern="LAG gap > threshold starts a cluster, running SUM numbers them",
    title=("Gom cảnh báo lặp của thiết bị", "Collapsing repeated device alerts"),
    prompt=(
        "Cảnh báo cùng thiết bị, cùng alert_code thuộc một cụm khi cách cảnh báo trước đó không "
        "quá 10 phút (cụm có thể kéo dài hơn 10 phút nếu cảnh báo nối nhau). Với mỗi cụm trả về "
        "cảnh báo đầu tiên, thời điểm đầu, cuối và số cảnh báo.",
        "Alerts with the same device and alert_code form one cluster while each is at most 10 "
        "minutes after the previous one (a chained cluster can last longer than 10 minutes). "
        "Per cluster return its first alert, its first and last time and its number of alerts.",
    ),
    tables={
        "device_alerts": (
            "alert_ref INTEGER, device_ref INTEGER, alert_code VARCHAR, emitted_at TIMESTAMP",
            [
                (1, 1, "TEMP", "2025-10-01 08:00:00"), (2, 1, "TEMP", "2025-10-01 08:06:00"), (3, 1, "TEMP", "2025-10-01 08:14:00"),
                (4, 1, "TEMP", "2025-10-01 08:24:00"), (5, 1, "TEMP", "2025-10-01 08:34:01"), (6, 1, "DOOR", "2025-10-01 08:05:00"),
                (7, 2, "TEMP", "2025-10-01 08:00:00"), (8, 2, "TEMP", "2025-10-01 08:00:00"), (9, 2, "TEMP", "2025-10-01 09:00:00"),
            ],
        )
    },
    solution="""
WITH gaps AS (
  SELECT alert_ref, device_ref, alert_code, emitted_at,
         CASE WHEN LAG(emitted_at) OVER w IS NULL
                OR emitted_at - LAG(emitted_at) OVER w > INTERVAL '10 minutes' THEN 1 ELSE 0 END AS starts
  FROM device_alerts
  WINDOW w AS (PARTITION BY device_ref, alert_code ORDER BY emitted_at, alert_ref)
), numbered AS (
  SELECT *, SUM(starts) OVER (PARTITION BY device_ref, alert_code ORDER BY emitted_at, alert_ref
                              ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cluster
  FROM gaps
), ranked AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY device_ref, alert_code, cluster ORDER BY emitted_at, alert_ref) AS rn
  FROM numbered
)
SELECT device_ref, alert_code,
       MAX(CASE WHEN rn = 1 THEN alert_ref END) AS first_alert_ref,
       MIN(emitted_at) AS first_at, MAX(emitted_at) AS last_at, COUNT(*) AS alerts
FROM ranked
GROUP BY device_ref, alert_code, cluster
ORDER BY device_ref, alert_code, first_at;
""",
    brief=dict(
        goal=["Turn noisy repeated alerts into one incident each, keeping the alert that started it."],
        returns=[
            ("device_ref", "The device."),
            ("alert_code", "The kind of alert."),
            ("first_alert_ref", "The earliest alert of the cluster (ties: smaller `alert_ref`)."),
            ("first_at", "Its time."),
            ("last_at", "The time of the cluster's last alert."),
            ("alerts", "Alerts in the cluster."),
        ],
        rules=[
            "Alerts of one device and `alert_code` are taken in order of `emitted_at`, then `alert_ref`.",
            "An alert joins the current cluster when it is at most 10 minutes after the previous alert (exactly 10 minutes joins); otherwise it starts a new one.",
            "Different alert codes never share a cluster.",
            "Sort by `device_ref`, `alert_code`, then `first_at`.",
        ],
    ),
    hints=(
        ["Đánh dấu 1 khi khoảng cách tới cảnh báo trước > 10 phút (hoặc là cảnh báo đầu), 0 nếu không.",
         "Tổng cộng dồn của cờ đó là số thứ tự cụm."],
        ["Flag 1 when the gap to the previous alert exceeds 10 minutes (or it is the first), else 0.",
         "The running sum of that flag is the cluster number."],
    ),
    explanation=(
        ["So mỗi cảnh báo với cảnh báo đầu cụm (thay vì với cảnh báo liền trước) sẽ cắt chuỗi 08:00–08:24 sai chỗ.",
         "08:34:01 cách 08:24 hơn 10 phút một giây nên mở cụm mới."],
        ["Comparing each alert with the cluster's first (instead of the previous one) would cut the 08:00–08:24 chain in the wrong place.",
         "08:34:01 is one second more than 10 minutes after 08:24, so it opens a new cluster."],
    ),
    hidden=[
        ("all far apart", {"device_alerts": [(1, 1, "A", "2025-10-01 08:00:00"), (2, 1, "A", "2025-10-01 08:10:01"), (3, 1, "A", "2025-10-01 08:20:02")]}),
        ("gap exactly ten minutes", {"device_alerts": [(1, 1, "A", "2025-10-01 08:00:00"), (2, 1, "A", "2025-10-01 08:10:00"), (3, 1, "A", "2025-10-01 08:20:00")]}),
    ],
)

P(
    id="cl-tier-history",
    difficulty="Hard",
    topic="Islands",
    pattern="Number completed snapshot runs, islands per (member, tier), end at the next run",
    title=("Lịch sử hạng thành viên từ snapshot hằng ngày", "Membership tier history from daily snapshots"),
    prompt=(
        "Mỗi lần chạy hoàn tất (completed_flag = 1) chụp lại toàn bộ thành viên và hạng của họ. "
        "Nén thành các khoảng hiệu lực (SCD loại 2): một khoảng kết thúc khi hạng đổi hoặc thành "
        "viên vắng mặt trong một lần chụp; valid_to là ngày của lần chụp kế tiếp (không tính), "
        "NULL nếu còn hiệu lực. Hạng NULL coi là 'none'.",
        "Each completed run (completed_flag = 1) captures every member and their tier. Compress "
        "them into validity intervals (SCD type 2): an interval ends when the tier changes or "
        "the member is missing from a run; valid_to is the next run's day (excluded), NULL while "
        "current. A NULL tier reads as 'none'.",
    ),
    tables={
        "snapshot_runs": (
            "run_day DATE, completed_flag INTEGER",
            [("2025-11-01", 1), ("2025-11-02", 1), ("2025-11-03", 0), ("2025-11-04", 1), ("2025-11-05", 1), ("2025-11-06", 1)],
        ),
        "membership_snapshots": (
            "run_day DATE, member_ref INTEGER, tier_code VARCHAR",
            [
                ("2025-11-01", 1, "silver"), ("2025-11-02", 1, "silver"), ("2025-11-03", 1, "gold"), ("2025-11-04", 1, "silver"),
                ("2025-11-05", 1, "gold"), ("2025-11-06", 1, "silver"), ("2025-11-01", 2, "gold"), ("2025-11-02", 2, "gold"),
                ("2025-11-05", 2, "gold"), ("2025-11-06", 2, "gold"), ("2025-11-04", 3, None), ("2025-11-05", 3, "silver"),
                ("2025-11-06", 3, "silver"),
            ],
        ),
    },
    solution="""
WITH runs AS (
  SELECT run_day, ROW_NUMBER() OVER (ORDER BY run_day) AS seq
  FROM snapshot_runs
  WHERE completed_flag = 1
), seen AS (
  SELECT m.member_ref, COALESCE(m.tier_code, 'none') AS tier_code, r.run_day, r.seq
  FROM membership_snapshots m
  JOIN runs r ON r.run_day = m.run_day
), grouped AS (
  SELECT *, seq - ROW_NUMBER() OVER (PARTITION BY member_ref, tier_code ORDER BY seq) AS island
  FROM seen
), intervals AS (
  SELECT member_ref, tier_code, MIN(run_day) AS valid_from, MAX(seq) AS last_seq
  FROM grouped
  GROUP BY member_ref, tier_code, island
)
SELECT i.member_ref, i.tier_code, i.valid_from, n.run_day AS valid_to
FROM intervals i
LEFT JOIN runs n ON n.seq = i.last_seq + 1
ORDER BY i.member_ref, i.valid_from;
""",
    brief=dict(
        goal=["Turn complete daily membership snapshots into a slowly changing dimension of tier intervals."],
        returns=[
            ("member_ref", "The member."),
            ("tier_code", "The tier during the interval (`'none'` for a NULL tier)."),
            ("valid_from", "Day of the first run in the interval."),
            ("valid_to", "Day of the next completed run after the interval's last one (excluded); NULL when the interval is still current."),
        ],
        rules=[
            "Only runs with `completed_flag = 1` count; snapshots of other runs are ignored.",
            "An interval is consecutive completed runs with the same tier; a change, or a run the member is missing from, ends it.",
            "A tier that comes back after a change starts a new interval.",
            "Sort by `member_ref`, then `valid_from`.",
        ],
    ),
    hints=(
        ["Đánh số các lần chạy hoàn tất 1, 2, 3...; ngày 03/11 không hoàn tất nên bị bỏ qua.",
         "seq − ROW_NUMBER() theo (member, tier) không đổi trong một chuỗi lần chạy liên tiếp cùng hạng."],
        ["Number the completed runs 1, 2, 3...; Nov 3 is not completed, so it is skipped.",
         "seq − ROW_NUMBER() per (member, tier) stays constant over consecutive runs with that tier."],
    ),
    explanation=(
        ["Vắng mặt ở một lần chụp làm seq nhảy cóc, nên khoảng tự tách ra: thành viên 2 có hai khoảng gold.",
         "valid_to lấy từ lần chạy kế tiếp, nên khoảng [from, to) nối liền nhau và khoảng cuối để NULL."],
        ["Missing from a run makes seq jump, so the interval splits by itself: member 2 has two gold intervals.",
         "valid_to comes from the next run, so the [from, to) intervals meet and the last one stays NULL."],
    ),
    hidden=[
        ("one stable member", {"membership_snapshots": [(d, 5, "bronze") for d in ("2025-11-01", "2025-11-02", "2025-11-04", "2025-11-05", "2025-11-06")]}),
        ("gone and back", {"membership_snapshots": [("2025-11-01", 6, "gold"), ("2025-11-04", 6, "gold"), ("2025-11-03", 6, "gold")]}),
    ],
)

P(
    id="cl-status-durations",
    difficulty="Hard",
    topic="Intervals",
    pattern="LEAD for each status's end, clip to the report window with GREATEST/LEAST",
    title=("Thời gian ở mỗi trạng thái trong tuần báo cáo", "Time in each status during the report week"),
    prompt=(
        "Mỗi trạng thái kéo dài từ changed_at tới lần chuyển kế tiếp của cùng case (thứ tự "
        "changed_at rồi transition_ref), hoặc tới cuối kỳ. Kỳ báo cáo từ 2025-09-01 00:00 tới "
        "trước 2025-09-08 00:00. Trạng thái có từ trước kỳ được tính từ đầu kỳ. Trả về số giờ "
        "mỗi case ở mỗi trạng thái trong kỳ.",
        "A status lasts from its changed_at to the case's next transition (ordered by "
        "changed_at, then transition_ref), or to the end of the period. The report period runs "
        "from 2025-09-01 00:00 to before 2025-09-08 00:00. A status set before the period counts "
        "from the period's start. Return the hours each case spent in each status in the period.",
    ),
    tables={
        "maintenance_transitions": (
            "transition_ref INTEGER, case_ref INTEGER, changed_at TIMESTAMP, status_code VARCHAR",
            [
                (1, 1, "2025-08-30 12:00:00", "open"), (2, 1, "2025-09-01 06:00:00", "in_progress"), (3, 1, "2025-09-02 06:00:00", "waiting"),
                (4, 1, "2025-09-02 18:00:00", "in_progress"), (5, 1, "2025-09-03 06:00:00", "closed"), (6, 2, "2025-09-05 00:00:00", "open"),
                (7, 2, "2025-09-05 00:00:00", "in_progress"), (8, 2, "2025-09-07 12:00:00", "in_progress"), (9, 3, "2025-09-09 00:00:00", "open"),
                (10, 4, "2025-08-01 00:00:00", "waiting"),
            ],
        )
    },
    solution="""
WITH spans AS (
  SELECT case_ref, status_code, changed_at,
         LEAD(changed_at) OVER (PARTITION BY case_ref ORDER BY changed_at, transition_ref) AS next_at
  FROM maintenance_transitions
), clipped AS (
  SELECT case_ref, status_code,
         GREATEST(changed_at, '2025-09-01 00:00:00') AS from_at,
         LEAST(COALESCE(next_at, '2025-09-08 00:00:00'), '2025-09-08 00:00:00') AS to_at
  FROM spans
)
SELECT case_ref, status_code, ROUND(SUM(EXTRACT(EPOCH FROM (to_at - from_at))) / 3600, 1) AS hours
FROM clipped
WHERE to_at > from_at
GROUP BY case_ref, status_code
ORDER BY case_ref, status_code;
""",
    brief=dict(
        goal=["How long each maintenance case spent in each status during the week of 2025-09-01."],
        returns=[
            ("case_ref", "The case."),
            ("status_code", "A status it was in during the period."),
            ("hours", "Hours in that status inside the period, rounded to 1 decimal."),
        ],
        rules=[
            "A status runs from its `changed_at` to the case's next transition; the last one runs until the period ends (2025-09-08 00:00).",
            "Only the part inside [2025-09-01 00:00, 2025-09-08 00:00) counts; a status set before the period counts from its start.",
            "Repeated transitions to the same status add up; a transition followed by another at the same instant lasts 0 hours.",
            "Leave out statuses with no time in the period. Sort by `case_ref`, then `status_code`.",
        ],
    ),
    hints=(
        ["LEAD(changed_at) cho thời điểm kết thúc của mỗi trạng thái.",
         "Cắt vào kỳ: GREATEST(bắt đầu, đầu kỳ) và LEAST(kết thúc, cuối kỳ); bỏ đoạn có độ dài <= 0."],
        ["LEAD(changed_at) gives each status's end.",
         "Clip to the period: GREATEST(start, period start) and LEAST(end, period end); drop spans of length <= 0."],
    ),
    explanation=(
        ["Case 4 chuyển sang 'waiting' từ tháng 8 và không đổi: cả 168 giờ của kỳ là 'waiting'. Chỉ lọc changed_at trong kỳ sẽ làm mất nó.",
         "Cắt sau khi đã có LEAD; lọc theo kỳ trước LEAD sẽ làm mất mốc kết thúc thật."],
        ["Case 4 went to 'waiting' in August and never changed: all 168 hours of the period are 'waiting'. Filtering changed_at to the period would lose it.",
         "Clip after LEAD; filtering to the period before LEAD loses the real end times."],
    ),
    hidden=[
        ("all before the period", {"maintenance_transitions": [(1, 1, "2025-08-01 00:00:00", "open"), (2, 1, "2025-08-02 00:00:00", "closed")]}),
        ("all after the period", {"maintenance_transitions": [(1, 1, "2025-09-08 00:00:00", "open")]}),
        ("crossing both edges", {"maintenance_transitions": [(1, 7, "2025-08-31 18:00:00", "open"), (2, 7, "2025-09-08 06:00:00", "closed")]}),
    ],
)

P(
    id="cl-p95-nearest-rank",
    difficulty="Hard",
    topic="Median",
    pattern="ROW_NUMBER + COUNT OVER, pick position ceil(0.95 × n)",
    title=("Phân vị 95 theo nearest-rank", "The 95th percentile by nearest rank"),
    prompt=(
        "Với mỗi hàng đợi, tính phân vị 95 của elapsed_ms theo phương pháp nearest-rank: sắp các "
        "giá trị khác NULL tăng dần, lấy giá trị ở vị trí ceil(0,95 × n). Không dùng hàm percentile.",
        "For each queue compute the 95th percentile of elapsed_ms by the nearest-rank method: "
        "sort the non-NULL values ascending and take the one at position ceil(0.95 × n). Do not "
        "use a percentile function.",
    ),
    tables={
        "document_timings": (
            "job_ref INTEGER, queue_code VARCHAR, elapsed_ms INTEGER",
            [(i, "ocr", ms) for i, ms in enumerate([120, 80, 95, 300, 110, 105, 99, 2000, 130, 101, 97, 115, 140, 88, 92, 450, 125, 133, 90, 118, 860], start=1)]
            + [(30, "sign", 40), (31, "sign", 55), (32, "sign", 55), (33, "sign", None), (40, "fax", 900)],
        )
    },
    solution="""
WITH ranked AS (
  SELECT queue_code, elapsed_ms,
         ROW_NUMBER() OVER (PARTITION BY queue_code ORDER BY elapsed_ms) AS position,
         COUNT(*) OVER (PARTITION BY queue_code) AS n
  FROM document_timings
  WHERE elapsed_ms IS NOT NULL
)
SELECT queue_code, n AS jobs, elapsed_ms AS p95_ms
FROM ranked
WHERE position >= 0.95 * n AND position - 1 < 0.95 * n
ORDER BY queue_code;
""",
    brief=dict(
        goal=["Each document queue's 95th-percentile processing time, computed by hand."],
        returns=[
            ("queue_code", "The queue."),
            ("jobs", "Its jobs with a non-NULL `elapsed_ms`."),
            ("p95_ms", "The value at position ceil(0.95 × `jobs`) of its sorted times."),
        ],
        rules=[
            "Ignore NULL times; a queue with only NULLs is left out.",
            "Positions start at 1; tied values each take a position.",
            "Sort by `queue_code`.",
        ],
    ),
    hints=(
        ["ROW_NUMBER() cho vị trí, COUNT(*) OVER cho n trong cùng một bước.",
         "Vị trí ceil(0,95n) là số nguyên p với p >= 0,95n và p − 1 < 0,95n: không phụ thuộc engine chia nguyên hay chia thực."],
        ["ROW_NUMBER() gives the position and COUNT(*) OVER gives n, in one step.",
         "Position ceil(0.95n) is the integer p with p >= 0.95n and p − 1 < 0.95n: it does not depend on whether the engine divides integers exactly."],
    ),
    explanation=(
        ["Nearest-rank luôn trả về một giá trị có thật trong dữ liệu, khác với PERCENTILE_CONT nội suy giữa hai giá trị.",
         "Với 21 giá trị, ceil(19,95) = 20: giá trị lớn thứ hai, không phải lớn nhất."],
        ["Nearest rank always returns a value that is in the data, unlike PERCENTILE_CONT, which interpolates.",
         "With 21 values, ceil(19.95) = 20: the second largest, not the maximum."],
    ),
    hidden=[
        ("one job each", {"document_timings": [(1, "a", 5), (2, "b", 7), (3, "c", None)]}),
        ("twenty values exactly", {"document_timings": [(i, "q", i * 10) for i in range(1, 21)]}),
    ],
)

P(
    id="cl-category-pairs",
    difficulty="Hard",
    topic="Self-join",
    pattern="DISTINCT (basket, category), self-join with a.cat < b.cat, DENSE_RANK",
    title=("Cặp ngành hàng hay được mua cùng nhau", "Category pairs bought together"),
    prompt=(
        "Xếp hạng các cặp ngành hàng theo số giỏ hàng chứa cả hai. Mỗi ngành chỉ tính một lần "
        "trong một giỏ; cặp (a, b) và (b, a) là một, ghi với a < b.",
        "Rank category pairs by the number of baskets containing both. A category counts once "
        "per basket; (a, b) and (b, a) are one pair, written with a < b.",
    ),
    tables={
        "basket_lines": (
            "line_ref INTEGER, basket_ref INTEGER, category_code VARCHAR, item_units INTEGER",
            [
                (1, 1, "dairy", 2), (2, 1, "bakery", 1), (3, 1, "dairy", 1), (4, 1, "fruit", 3), (5, 2, "bakery", 1),
                (6, 2, "dairy", 1), (7, 3, "fruit", 2), (8, 3, "dairy", 1), (9, 4, "snacks", 5), (10, 5, "bakery", 2),
                (11, 5, "snacks", 1), (12, 5, "snacks", 1), (13, 6, "dairy", 1), (14, 6, "bakery", 1), (15, 6, "fruit", 1),
            ],
        )
    },
    solution="""
WITH present AS (
  SELECT DISTINCT basket_ref, category_code FROM basket_lines
), pairs AS (
  SELECT a.category_code AS category_a, b.category_code AS category_b, COUNT(*) AS baskets
  FROM present a
  JOIN present b ON b.basket_ref = a.basket_ref AND a.category_code < b.category_code
  GROUP BY a.category_code, b.category_code
)
SELECT DENSE_RANK() OVER (ORDER BY baskets DESC) AS pair_rank, category_a, category_b, baskets
FROM pairs
ORDER BY pair_rank, category_a, category_b;
""",
    brief=dict(
        goal=["Which grocery categories end up in the same basket most often."],
        returns=[
            ("pair_rank", "1 for the pairs in the most baskets; equal counts share a rank, with no gaps."),
            ("category_a", "The pair's alphabetically first category."),
            ("category_b", "The other category."),
            ("baskets", "Distinct baskets containing both."),
        ],
        rules=[
            "Several lines of one category in a basket count once.",
            "A basket with one category forms no pair. Pairs in no basket are not listed.",
            "Sort by `pair_rank`, then `category_a`, then `category_b`.",
        ],
    ),
    hints=(
        ["SELECT DISTINCT basket_ref, category_code trước khi tự JOIN.",
         "Điều kiện a.category_code < b.category_code vừa bỏ cặp với chính nó vừa bỏ cặp đảo."],
        ["SELECT DISTINCT basket_ref, category_code before the self-join.",
         "a.category_code < b.category_code removes both self-pairs and reversed pairs."],
    ),
    explanation=(
        ["Không DISTINCT trước, giỏ 1 có hai dòng dairy sẽ đếm cặp bakery–dairy hai lần.",
         "Dùng < thay vì <> để mỗi cặp không thứ tự chỉ xuất hiện một lần."],
        ["Without DISTINCT first, basket 1's two dairy lines would count bakery–dairy twice.",
         "Using < rather than <> makes each unordered pair appear once."],
    ),
    hidden=[
        ("single-category baskets", {"basket_lines": [(1, 1, "a", 1), (2, 1, "a", 2), (3, 2, "b", 1)]}),
        ("all tied", {"basket_lines": [(1, 1, "x", 1), (2, 1, "y", 1), (3, 2, "y", 1), (4, 2, "z", 1)]}),
    ],
)

P(
    id="cl-forward-fill",
    difficulty="Hard",
    topic="Window functions",
    pattern="Running COUNT(value) as a group id, then MAX(value) over the group",
    title=("Điền nhiệt độ còn thiếu bằng giá trị trước đó", "Forward-filling missing temperatures"),
    prompt=(
        "Mỗi container có các lần đo nhiệt độ, có lần bị thiếu (NULL). Điền giá trị thiếu bằng giá "
        "trị đo được gần nhất trước đó của cùng container (thứ tự measured_at rồi reading_ref). "
        "Các lần thiếu ở đầu, trước mọi giá trị, giữ NULL. 0 là một giá trị đo hợp lệ.",
        "Each container has temperature readings, some missing (NULL). Fill a missing value "
        "with the same container's latest earlier reading (ordered by measured_at, then "
        "reading_ref). Missing readings before any value stay NULL. 0 is a valid reading.",
    ),
    tables={
        "container_readings": (
            "reading_ref INTEGER, container_ref INTEGER, measured_at TIMESTAMP, temperature DOUBLE",
            [
                (1, 1, "2025-12-01 00:00:00", None), (2, 1, "2025-12-01 01:00:00", -18.5), (3, 1, "2025-12-01 02:00:00", None),
                (4, 1, "2025-12-01 03:00:00", None), (5, 1, "2025-12-01 04:00:00", 0.0), (6, 1, "2025-12-01 05:00:00", None),
                (7, 2, "2025-12-01 00:00:00", 4.0), (8, 2, "2025-12-01 01:00:00", None), (10, 2, "2025-12-01 02:00:00", 5.5),
                (9, 2, "2025-12-01 02:00:00", None), (11, 3, "2025-12-01 00:00:00", None),
            ],
        )
    },
    solution="""
WITH grouped AS (
  SELECT reading_ref, container_ref, measured_at, temperature,
         COUNT(temperature) OVER (PARTITION BY container_ref ORDER BY measured_at, reading_ref
                                  ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS grp
  FROM container_readings
)
SELECT reading_ref, container_ref, measured_at, temperature,
       MAX(temperature) OVER (PARTITION BY container_ref, grp) AS filled_temperature
FROM grouped
ORDER BY container_ref, measured_at, reading_ref;
""",
    brief=dict(
        goal=["A continuous temperature series per refrigerated container, gaps filled by the last known reading."],
        returns=[
            ("reading_ref", "The reading."),
            ("container_ref", "The container."),
            ("measured_at", "When it was taken."),
            ("temperature", "The raw value (may be NULL)."),
            ("filled_temperature", "`temperature`, or when NULL the container's latest earlier non-NULL reading; NULL if there is none yet."),
        ],
        rules=[
            "Readings are ordered by `measured_at`, then `reading_ref`.",
            "0 is a real reading and is kept, not filled.",
            "Every reading appears. Sort by `container_ref`, `measured_at`, then `reading_ref`.",
        ],
    ),
    hints=(
        ["COUNT(temperature) cộng dồn chỉ tăng ở dòng có giá trị: mọi dòng NULL theo sau chung một số.",
         "Trong mỗi nhóm đó chỉ có một giá trị khác NULL, nên MAX lấy được nó."],
        ["A running COUNT(temperature) only grows on rows with a value: the NULL rows after it share its number.",
         "Each such group holds exactly one non-NULL value, so MAX picks it."],
    ),
    explanation=(
        ["PostgreSQL không có LAST_VALUE ... IGNORE NULLS; mẹo nhóm theo COUNT chạy được trên mọi engine.",
         "COALESCE(temperature, 0) sẽ phá giá trị 0 hợp lệ và điền sai các lần thiếu ở đầu."],
        ["PostgreSQL has no LAST_VALUE ... IGNORE NULLS; the COUNT grouping trick works on every engine.",
         "COALESCE(temperature, 0) would confuse the real 0 with a gap and fill the leading ones wrongly."],
    ),
    hidden=[
        ("no gaps", {"container_readings": [(1, 1, "2025-12-01 00:00:00", 2.0), (2, 1, "2025-12-01 01:00:00", 3.0)]}),
        ("all missing", {"container_readings": [(1, 4, "2025-12-01 00:00:00", None), (2, 4, "2025-12-01 01:00:00", None)]}),
    ],
)

P(
    id="cl-exponential-smoothing",
    difficulty="Hard",
    topic="Recursive CTE",
    pattern="Number the rows, then a recursive CTE carrying the previous smoothed value",
    title=("Làm mượt nhu cầu theo hàm mũ", "Exponentially smoothed demand"),
    prompt=(
        "Làm mượt demand_units của mỗi cửa hàng với hệ số 0,5: giá trị đầu tiên bằng chính nó, sau "
        "đó smoothed = 0,5 × demand + 0,5 × smoothed trước đó. Thứ tự theo observation_day rồi "
        "observation_ref. Làm tròn 2 chữ số khi trả về.",
        "Smooth each store's demand_units with factor 0.5: the first value is itself, then "
        "smoothed = 0.5 × demand + 0.5 × previous smoothed. Order by observation_day, then "
        "observation_ref. Round to 2 decimals in the output.",
    ),
    tables={
        "store_demand": (
            "observation_ref INTEGER, store_ref INTEGER, observation_day DATE, demand_units INTEGER",
            [
                (1, 1, "2025-01-01", 100), (2, 1, "2025-01-02", 120), (3, 1, "2025-01-05", 80), (4, 1, "2025-01-06", 110),
                (6, 2, "2025-01-01", 50), (5, 2, "2025-01-01", 30), (7, 2, "2025-01-03", 70), (8, 3, "2025-01-02", 9),
            ],
        )
    },
    solution="""
WITH RECURSIVE numbered AS (
  SELECT store_ref, observation_day, observation_ref, demand_units,
         ROW_NUMBER() OVER (PARTITION BY store_ref ORDER BY observation_day, observation_ref) AS n
  FROM store_demand
), smooth AS (
  SELECT store_ref, n, observation_day, observation_ref, demand_units, 1.0 * demand_units AS smoothed
  FROM numbered
  WHERE n = 1
  UNION ALL
  SELECT x.store_ref, x.n, x.observation_day, x.observation_ref, x.demand_units,
         0.5 * x.demand_units + 0.5 * s.smoothed
  FROM smooth s
  JOIN numbered x ON x.store_ref = s.store_ref AND x.n = s.n + 1
)
SELECT store_ref, observation_day, observation_ref, demand_units, ROUND(smoothed, 2) AS smoothed
FROM smooth
ORDER BY store_ref, n;
""",
    brief=dict(
        goal=["A smoothed demand series per store, for a simple forecast."],
        returns=[
            ("store_ref", "The store."),
            ("observation_day", "The day."),
            ("observation_ref", "The observation."),
            ("demand_units", "The raw demand."),
            ("smoothed", "The first observation's demand; after that 0.5 × `demand_units` + 0.5 × the previous `smoothed`. Rounded to 2 decimals."),
        ],
        rules=[
            "Observations are taken in order of `observation_day`, then `observation_ref`; gaps between days do not matter.",
            "Round only the output: the next step uses the unrounded value.",
            "Sort by `store_ref`, then the same observation order.",
        ],
    ),
    hints=(
        ["Đánh số các quan sát của mỗi cửa hàng bằng ROW_NUMBER trước.",
         "CTE đệ quy: neo ở n = 1, mỗi bước nối n + 1 và dùng smoothed của bước trước."],
        ["Number each store's observations with ROW_NUMBER first.",
         "Recursive CTE: anchor at n = 1, each step joins n + 1 and uses the previous step's smoothed."],
    ),
    explanation=(
        ["Mỗi giá trị phụ thuộc giá trị vừa tính, nên window function không làm được; đệ quy mang giá trị đó theo từng bước.",
         "Hai quan sát cùng ngày của cửa hàng 2 xếp theo observation_ref: 30 trước, 50 sau."],
        ["Each value depends on the one just computed, which no window function can do; recursion carries it step by step.",
         "Store 2's two observations on the same day go by observation_ref: 30 first, then 50."],
    ),
    hidden=[
        ("one observation", {"store_demand": [(1, 9, "2025-01-01", 42)]}),
        ("constant demand", {"store_demand": [(1, 1, "2025-01-01", 10), (2, 1, "2025-01-02", 10), (3, 1, "2025-01-03", 10)]}),
    ],
)
