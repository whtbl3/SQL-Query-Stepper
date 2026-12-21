"""Chalkline's own data modeling exercises (2026-11-27), built by
scripts/build_modeling_originals.py. Ideas came from the owner's list of common modeling
interview topics (kept locally); every scenario, rule, reference schema and solution here is
written for Chalkline, in Vietnamese and English.

Pairs are (vi, en). Rows of the lists:
  questions     (id, vi, en, ["table.column", ...])      concepts the schema must hold
  alternatives  (name vi, name en, description vi, en, trade-off vi, en, valid)
  entities      (role = reference table, description vi, en, name hints, required columns
                 ("a|b" accepts either), minimum foreign keys)
  relationships (from table, to table, cardinality, description vi, en)
  anti / bonus  (id, vi, en, severity | points)   missing keys and orphan tables are added
  tables        (name, "column TYPE [pk] [> table.column]", ...)
"""

EXERCISES: list[dict] = []


def M(**exercise):
    EXERCISES.append(exercise)


# ------------------------------------------------------------------------------ Easy

M(
    slug="dim-flight-legs",
    level="Easy",
    topic="Dimensional",
    domain="airlines",
    tags=["star-schema", "role-playing-dimension", "airlines"],
    title=("Chặng bay và sân bay đóng nhiều vai", "Flight Legs with Role-Playing Airports"),
    summary=(
        "Star schema cho vận hành bay: fact theo từng chặng bay thực tế, một dimension sân bay dùng cho cả nơi đi lẫn nơi đến.",
        "A flight-operations star: one fact per operated leg, one airport dimension used for both departure and arrival.",
    ),
    points=[
        "Phân biệt chuyến bay theo lịch với chặng bay thực tế",
        "Dùng một dimension cho hai vai (đi, đến)",
        "Giữ cả chặng bị hủy trong fact",
    ],
    intro=(
        "Một hãng bay nội địa muốn phân tích độ đúng giờ. Mỗi số hiệu chuyến (VN123) bay theo lịch nhiều ngày; "
        "mỗi ngày nó có thể gồm một hoặc nhiều chặng (HAN → DAD → SGN). Đội vận hành cần biết từng chặng của "
        "từng ngày đã cất cánh, hạ cánh trễ bao nhiêu phút, dùng tàu bay nào, và chặng nào bị hủy.\n\n"
        "Sân bay vừa là nơi đi vừa là nơi đến của các chặng. Báo cáo thường lọc theo cả hai: 'các chặng rời "
        "Hà Nội và đến Phú Quốc'.",
        "A domestic airline wants to analyse punctuality. Each flight number (VN123) flies on a schedule over "
        "many days; each day it may have one or more legs (HAN → DAD → SGN). Operations need, for each leg of "
        "each day, the departure and arrival delay in minutes, the aircraft used, and whether the leg was "
        "cancelled.\n\nAn airport is both where legs depart and where they arrive. Reports often filter on "
        "both: 'legs leaving Hanoi and arriving in Phu Quoc'.",
    ),
    requirements=[
        ("Một bảng **fact** có grain là một chặng bay của một ngày, kể cả chặng bị hủy", "A **fact** table whose grain is one leg on one day, cancelled legs included"),
        ("Một dimension **sân bay** duy nhất, được fact tham chiếu hai lần (đi và đến)", "A single **airport** dimension, referenced twice by the fact (departure and arrival)"),
        ("Dimension cho ngày, tàu bay và chuyến bay theo lịch", "Dimensions for the date, the aircraft and the scheduled flight"),
        ("Độ trễ đo bằng phút, là measure cộng được", "Delays measured in minutes, as additive measures"),
    ],
    questions=[
        ("bq1", "Độ trễ cất cánh trung bình theo sân bay đi và tháng", "Average departure delay by departure airport and month", ["fact_flight_leg.departure_delay_min", "fact_flight_leg.departure_airport_key", "dim_date.month"]),
        ("bq2", "Số chặng bị hủy theo cặp sân bay đi – đến", "Cancelled legs by departure–arrival airport pair", ["fact_flight_leg.is_cancelled", "fact_flight_leg.arrival_airport_key"]),
        ("bq3", "Tỷ lệ đến đúng giờ theo loại tàu bay", "On-time arrival rate by aircraft type", ["fact_flight_leg.arrival_delay_min", "dim_aircraft.aircraft_type"]),
        ("bq4", "Các chặng của một số hiệu chuyến trong một ngày, theo thứ tự", "The legs of one flight number on one day, in order", ["dim_flight.flight_number", "fact_flight_leg.leg_sequence"]),
    ],
    constraints=[
        ("Grain của fact: một chặng của một ngày bay", "Fact grain: one leg on one flight day"),
        ("Không tạo hai bảng sân bay riêng cho đi và đến", "Do not create separate departure and arrival airport tables"),
        ("Chặng bị hủy vẫn là một dòng fact, có cờ hủy", "A cancelled leg is still a fact row, with a cancelled flag"),
    ],
    hints=[
        ("Hỏi 'một dòng fact là gì?' trước: ở đây là chặng HAN → DAD của VN123 ngày 2025-03-01.", "Ask 'what is one fact row?' first: here, the HAN → DAD leg of VN123 on 2025-03-01."),
        ("Role-playing dimension: một bảng dim_airport, fact có departure_airport_key và arrival_airport_key cùng trỏ vào nó.", "Role-playing dimension: one dim_airport table; the fact has departure_airport_key and arrival_airport_key both pointing at it."),
        ("Chuyến bay theo lịch (số hiệu, hãng) là dimension; mỗi ngày bay là một dòng fact.", "The scheduled flight (number, carrier) is a dimension; each day it flies is a fact row."),
        ("Lưu độ trễ bằng số phút để cộng và lấy trung bình được; tính 'đúng giờ' từ đó.", "Store delays as minutes so they can be summed and averaged; derive 'on time' from them."),
    ],
    alternatives=[
        ("Hai dimension sân bay", "Two airport dimensions", "Tạo dim_departure_airport và dim_arrival_airport", "Create dim_departure_airport and dim_arrival_airport", "Truy vấn dễ đọc nhưng dữ liệu sân bay bị lặp và phải cập nhật hai nơi; view đổi tên trên một bảng cho cùng lợi ích", "Queries read easily but airport data is duplicated and updated twice; renamed views over one table give the same benefit", False),
        ("Fact theo chuyến bay cả ngày", "One fact per flight-day", "Một dòng cho cả số hiệu chuyến trong ngày, các chặng gộp lại", "One row per flight number per day, legs rolled up", "Ít dòng hơn nhưng mất độ trễ từng chặng và không trả lời được câu hỏi theo cặp sân bay", "Fewer rows but loses per-leg delay and cannot answer airport-pair questions", False),
    ],
    editorial=(
        "Grain là **một chặng của một ngày bay**. Mọi câu hỏi (độ trễ theo sân bay, hủy theo cặp sân bay, đúng giờ "
        "theo tàu bay) đều cộng từ grain này lên.\n\n### Sân bay đóng hai vai\n\n`dim_airport` có một dòng mỗi sân bay. "
        "`fact_flight_leg` trỏ vào nó hai lần: `departure_airport_key` và `arrival_airport_key`. Khi truy vấn, join "
        "`dim_airport` hai lần với hai alias (hoặc tạo hai view `departure_airport`, `arrival_airport`).\n\n"
        "### Chặng bị hủy\n\nChặng bị hủy vẫn là một dòng với `is_cancelled = true` và độ trễ NULL. Bỏ nó đi thì tỷ lệ "
        "hủy không tính được.\n\n### Chuyến theo lịch\n\n`dim_flight` giữ số hiệu và hãng; `leg_sequence` trên fact cho "
        "thứ tự các chặng trong ngày.",
        "The grain is **one leg on one flight day**. Every question (delay by airport, cancellations by airport "
        "pair, punctuality by aircraft) rolls up from it.\n\n### Airports in two roles\n\n`dim_airport` has one row "
        "per airport. `fact_flight_leg` points at it twice: `departure_airport_key` and `arrival_airport_key`. Query "
        "it by joining `dim_airport` twice under two aliases (or two views, `departure_airport` and "
        "`arrival_airport`).\n\n### Cancelled legs\n\nA cancelled leg is still a row, with `is_cancelled = true` and "
        "NULL delays. Dropping it would make the cancellation rate impossible to compute.\n\n### The scheduled "
        "flight\n\n`dim_flight` holds the number and the carrier; `leg_sequence` on the fact orders the legs of a day.",
    ),
    entities=[
        ("fact_flight_leg", "Fact: một chặng của một ngày bay", "Fact: one leg on one flight day", ["fact_leg", "flight_legs", "fact_flight_legs", "leg_facts"], ["departure_delay_min", "arrival_delay_min", "is_cancelled", "leg_sequence"], 4),
        ("dim_airport", "Dimension sân bay, dùng cho cả nơi đi và nơi đến", "Airport dimension, used for both departure and arrival", ["airports", "airport", "dim_airports"], ["iata_code", "city"], 0),
        ("dim_flight", "Chuyến bay theo lịch: số hiệu và hãng", "The scheduled flight: number and carrier", ["flights", "flight", "dim_flights", "scheduled_flights"], ["flight_number"], 0),
        ("dim_aircraft", "Tàu bay và loại tàu bay", "Aircraft and aircraft type", ["aircraft", "aircrafts", "planes"], ["aircraft_type"], 0),
        ("dim_date", "Dimension ngày bay", "Flight date dimension", ["dates", "date", "calendar"], ["month"], 0),
    ],
    relationships=[
        ("fact_flight_leg", "dim_airport", "N:1", "Mỗi chặng có sân bay đi và sân bay đến trong cùng dim_airport", "Each leg has a departure and an arrival airport in the same dim_airport"),
        ("fact_flight_leg", "dim_flight", "N:1", "Mỗi chặng thuộc một chuyến bay theo lịch", "Each leg belongs to one scheduled flight"),
        ("fact_flight_leg", "dim_aircraft", "N:1", "Mỗi chặng do một tàu bay thực hiện", "Each leg is flown by one aircraft"),
        ("fact_flight_leg", "dim_date", "N:1", "Mỗi chặng thuộc một ngày bay", "Each leg belongs to one flight date"),
    ],
    anti=[
        ("two_airport_tables", "Không tạo hai bảng sân bay riêng cho đi và đến", "No separate departure and arrival airport tables", "warning"),
        ("drop_cancelled", "Chặng bị hủy không được bỏ khỏi fact", "Cancelled legs must not be left out of the fact", "error"),
    ],
    bonus=[
        ("scheduled_times", "Fact giữ giờ đi/đến theo lịch và thực tế", "The fact keeps scheduled and actual departure/arrival times", 5),
        ("delay_reason", "Có dimension lý do trễ", "A delay-reason dimension", 5),
    ],
    tables=[
        ("dim_date", "date_key INT pk", "full_date DATE", "month INT", "year INT", "day_of_week STRING"),
        ("dim_airport", "airport_key INT pk", "iata_code STRING", "airport_name STRING", "city STRING", "country STRING"),
        ("dim_flight", "flight_key INT pk", "flight_number STRING", "carrier_code STRING"),
        ("dim_aircraft", "aircraft_key INT pk", "registration STRING", "aircraft_type STRING", "seat_count INT"),
        (
            "fact_flight_leg",
            "leg_id INT pk",
            "date_key INT > dim_date.date_key",
            "flight_key INT > dim_flight.flight_key",
            "aircraft_key INT > dim_aircraft.aircraft_key",
            "departure_airport_key INT > dim_airport.airport_key",
            "arrival_airport_key INT > dim_airport.airport_key",
            "leg_sequence INT",
            "scheduled_departure TIMESTAMP",
            "actual_departure TIMESTAMP",
            "departure_delay_min INT",
            "arrival_delay_min INT",
            "is_cancelled BOOLEAN",
        ),
    ],
)

M(
    slug="dim-school-attendance",
    level="Easy",
    topic="Dimensional",
    domain="education",
    tags=["factless-fact", "snowflake", "education"],
    title=("Điểm danh trong mạng lưới trường học", "Attendance Across a School Network"),
    summary=(
        "Factless fact cho điểm danh: mỗi học sinh ở mỗi buổi học một dòng, so với danh sách ghi danh có ngày hiệu lực.",
        "A factless fact for attendance: one row per learner and class meeting, checked against dated enrollments.",
    ),
    points=[
        "Fact không có measure (factless)",
        "Biết ai lẽ ra phải có mặt từ ghi danh có ngày",
        "So sánh dimension trường phẳng với snowflake",
    ],
    intro=(
        "Một sở giáo dục quản lý nhiều quận, mỗi quận có nhiều trường. Mỗi buổi học (lớp 10A1, Toán, sáng thứ "
        "Hai) giáo viên điểm danh từng học sinh: có mặt, vắng có phép, vắng không phép, đi trễ.\n\n"
        "Học sinh chuyển lớp giữa năm, nên 'ai lẽ ra phải có mặt' tùy vào ghi danh đang hiệu lực ngày đó. Dữ "
        "liệu quận do sở quản lý, dữ liệu trường do từng trường cập nhật.",
        "An education office runs several districts, each with many schools. At each class meeting (class "
        "10A1, maths, Monday morning) the teacher records every learner: present, excused, absent, late.\n\n"
        "Learners change class during the year, so 'who should have been there' depends on the enrollment in "
        "effect that day. The office maintains districts; each school maintains its own data.",
    ),
    requirements=[
        ("Một **fact điểm danh** với grain là một học sinh ở một buổi học", "An **attendance fact** whose grain is one learner at one class meeting"),
        ("Ghi danh có **ngày bắt đầu và kết thúc** để biết sĩ số dự kiến", "Enrollments with **start and end dates** to know the expected roster"),
        ("Dimension trường và quận; giải thích chọn bảng phẳng hay snowflake", "School and district dimensions; explain the choice of flat or snowflaked"),
        ("Buổi học gắn với lớp và ngày", "Class meetings tied to a class and a date"),
    ],
    questions=[
        ("bq1", "Tỷ lệ vắng không phép theo trường và tháng", "Unexcused absence rate by school and month", ["fact_attendance.status", "dim_school.school_name", "dim_date.month"]),
        ("bq2", "Học sinh vắng từ 3 buổi trở lên trong một tuần", "Learners absent from 3 or more meetings in a week", ["fact_attendance.learner_id", "dim_date.week_of_year"]),
        ("bq3", "Sĩ số dự kiến của một buổi học", "The expected roster of a class meeting", ["enrollment.valid_from", "enrollment.valid_to", "enrollment.class_id"]),
        ("bq4", "So sánh chuyên cần giữa các quận", "Attendance compared across districts", ["dim_district.district_name"]),
    ],
    constraints=[
        ("Một dòng fact cho mỗi học sinh ở mỗi buổi học, kể cả khi vắng", "One fact row per learner per meeting, absences included"),
        ("Ghi danh có hiệu lực theo khoảng ngày, không ghi đè khi chuyển lớp", "Enrollments are valid over date ranges, not overwritten when a learner moves"),
        ("Quận và trường do hai đơn vị khác nhau cập nhật", "Districts and schools are maintained by different owners"),
    ],
    hints=[
        ("Fact không cần measure: sự kiện 'học sinh X ở buổi Y với trạng thái Z' tự nó là thông tin; đếm dòng là đủ.", "The fact needs no measure: 'learner X at meeting Y with status Z' is the information; counting rows is enough."),
        ("Sĩ số dự kiến lấy từ enrollment có valid_from <= ngày buổi học < valid_to.", "The expected roster comes from enrollments with valid_from <= meeting date < valid_to."),
        ("Quận đổi tên ít nhưng do sở quản lý riêng: một bảng dim_district tách ra (snowflake) giữ một nguồn sự thật.", "Districts change rarely but have their own owner: a separate dim_district (snowflake) keeps one source of truth."),
    ],
    alternatives=[
        ("Dimension trường phẳng", "Flat school dimension", "Chép tên quận vào từng dòng dim_school", "Copy the district name onto every dim_school row", "Truy vấn ít join hơn nhưng đổi tên quận phải sửa mọi trường của quận đó", "Fewer joins, but renaming a district means updating all of its schools", True),
        ("Chỉ lưu buổi vắng", "Store absences only", "Fact chỉ có dòng khi học sinh vắng", "The fact only has rows for absences", "Nhỏ hơn nhưng không phân biệt 'có mặt' với 'không có dữ liệu', và tỷ lệ phải dựa hoàn toàn vào ghi danh", "Smaller, but cannot tell 'present' from 'no data', and every rate depends entirely on enrollments", False),
    ],
    editorial=(
        "`fact_attendance` là **factless fact**: grain một học sinh ở một buổi học, cột chính là `status`. Tỷ lệ "
        "vắng là đếm dòng theo trạng thái chia cho tổng dòng.\n\n### Ai lẽ ra phải có mặt\n\n`enrollment` giữ "
        "(học sinh, lớp, valid_from, valid_to). Khi học sinh chuyển lớp, dòng cũ được đóng và dòng mới mở, nên sĩ "
        "số dự kiến của bất kỳ ngày nào cũng tính được, và học sinh không bị điểm danh thiếu ở lớp cũ.\n\n"
        "### Trường và quận\n\nQuận do sở quản lý nên tách thành `dim_district`, `dim_school` trỏ tới nó. Nếu báo "
        "cáo cần nhanh hơn, có thể làm một view phẳng trên hai bảng này.",
        "`fact_attendance` is a **factless fact**: the grain is one learner at one class meeting, and its main "
        "column is `status`. An absence rate is a count of rows by status over all rows.\n\n### Who should have "
        "been there\n\n`enrollment` holds (learner, class, valid_from, valid_to). When a learner moves class, the "
        "old row is closed and a new one opened, so the expected roster of any day can be computed and nobody is "
        "marked missing from their old class.\n\n### Schools and districts\n\nThe office owns districts, so they "
        "get their own `dim_district`, which `dim_school` points to. If reports need speed, a flat view over the two "
        "tables gives that.",
    ),
    entities=[
        ("fact_attendance", "Fact điểm danh: một học sinh ở một buổi học", "Attendance fact: one learner at one meeting", ["attendance", "attendances", "fact_attendances", "attendance_records"], ["status"], 3),
        ("class_meeting", "Một buổi học của một lớp vào một ngày", "One meeting of a class on a date", ["class_meetings", "meetings", "sessions", "dim_class_meeting"], ["starts_at|meeting_date"], 2),
        ("enrollment", "Ghi danh của học sinh vào lớp, có ngày hiệu lực", "A learner's enrollment in a class, with validity dates", ["enrollments", "class_enrollments", "roster"], ["valid_from", "valid_to"], 2),
        ("dim_learner", "Học sinh", "Learner", ["learners", "students", "dim_student", "learner"], ["full_name"], 0),
        ("dim_school", "Trường, trỏ tới quận", "School, pointing at its district", ["schools", "school"], ["school_name"], 1),
        ("dim_district", "Quận, do sở quản lý", "District, owned by the office", ["districts", "district"], ["district_name"], 0),
    ],
    relationships=[
        ("fact_attendance", "class_meeting", "N:1", "Mỗi dòng điểm danh thuộc một buổi học", "Each attendance row belongs to one meeting"),
        ("fact_attendance", "dim_learner", "N:1", "Mỗi dòng điểm danh là của một học sinh", "Each attendance row is for one learner"),
        ("enrollment", "dim_learner", "N:1", "Một học sinh có nhiều ghi danh theo thời gian", "A learner has many enrollments over time"),
        ("dim_school", "dim_district", "N:1", "Mỗi trường thuộc một quận", "Each school belongs to one district"),
    ],
    anti=[
        ("overwrite_enrollment", "Chuyển lớp không được ghi đè ghi danh cũ", "Moving class must not overwrite the old enrollment", "error"),
        ("absences_only", "Không chỉ lưu buổi vắng", "Do not store absences only", "warning"),
    ],
    bonus=[
        ("minutes_late", "Ghi số phút đi trễ", "Records the minutes late", 5),
        ("excuse_reason", "Có lý do vắng có phép", "Keeps the reason for an excused absence", 5),
    ],
    tables=[
        ("dim_district", "district_id INT pk", "district_name STRING"),
        ("dim_school", "school_id INT pk", "district_id INT > dim_district.district_id", "school_name STRING"),
        ("dim_learner", "learner_id INT pk", "full_name STRING", "birth_year INT"),
        ("dim_date", "date_key INT pk", "full_date DATE", "week_of_year INT", "month INT", "school_year STRING"),
        ("school_class", "class_id INT pk", "school_id INT > dim_school.school_id", "class_name STRING", "subject STRING"),
        ("class_meeting", "meeting_id INT pk", "class_id INT > school_class.class_id", "date_key INT > dim_date.date_key", "starts_at TIMESTAMP"),
        ("enrollment", "enrollment_id INT pk", "learner_id INT > dim_learner.learner_id", "class_id INT > school_class.class_id", "valid_from DATE", "valid_to DATE"),
        (
            "fact_attendance",
            "attendance_id INT pk",
            "meeting_id INT > class_meeting.meeting_id",
            "learner_id INT > dim_learner.learner_id",
            "date_key INT > dim_date.date_key",
            "status STRING",
            "minutes_late INT",
        ),
    ],
)

M(
    slug="norm-clinic-appointments",
    level="Easy",
    topic="Normalization",
    domain="healthcare",
    tags=["3nf", "transitive-dependency", "healthcare"],
    title=("Lịch hẹn phòng khám theo 3NF", "Clinic Appointments in 3NF"),
    summary=(
        "Tách một bảng lịch hẹn chép lại thông tin bệnh nhân và phòng khám thành các bảng 3NF.",
        "Split an appointments table that repeats patient and clinic details into 3NF tables.",
    ),
    points=[
        "Nhận ra phụ thuộc bắc cầu",
        "Mỗi sự thật được lưu ở đúng một nơi",
        "Sửa thông tin bệnh nhân không đụng tới lịch hẹn",
    ],
    intro=(
        "Một chuỗi phòng khám đang dùng một bảng `appointments` duy nhất: mỗi dòng có mã lịch hẹn, giờ hẹn, tên và "
        "số điện thoại bệnh nhân, tên bác sĩ, chuyên khoa của bác sĩ, tên phòng khám và địa chỉ phòng khám.\n\n"
        "Khi bệnh nhân đổi số điện thoại, nhân viên phải sửa mọi lịch hẹn cũ; khi phòng khám chuyển địa chỉ, có dòng "
        "được sửa, có dòng không. Hãy thiết kế lại theo dạng chuẩn 3.",
        "A clinic chain uses a single `appointments` table: each row has the appointment id and time, the "
        "patient's name and phone, the clinician's name and specialty, and the clinic's name and address.\n\n"
        "When a patient changes phone number, staff must edit every past appointment; when a clinic moves, some "
        "rows get updated and some do not. Redesign it in third normal form.",
    ),
    requirements=[
        ("Bảng riêng cho **bệnh nhân**, **bác sĩ**, **phòng khám**", "Separate tables for **patients**, **clinicians** and **clinics**"),
        ("Bảng **lịch hẹn** chỉ giữ khóa ngoại và thông tin của chính lịch hẹn", "An **appointments** table holding only foreign keys and facts about the appointment itself"),
        ("Không cột không khóa nào phụ thuộc vào một cột không khóa khác", "No non-key column depends on another non-key column"),
    ],
    questions=[
        ("bq1", "Lịch hẹn của một bệnh nhân, kèm số điện thoại hiện tại", "A patient's appointments with their current phone number", ["appointments.patient_id", "patients.phone"]),
        ("bq2", "Số lịch hẹn theo chuyên khoa và tháng", "Appointments by specialty and month", ["clinicians.specialty", "appointments.scheduled_at"]),
        ("bq3", "Lịch làm việc trong ngày của một phòng khám", "A clinic's schedule for a day", ["appointments.clinic_id", "clinics.address"]),
        ("bq4", "Tỷ lệ bệnh nhân không đến theo phòng khám", "No-show rate by clinic", ["appointments.status", "clinics.clinic_name"]),
    ],
    constraints=[
        ("Sửa số điện thoại bệnh nhân chỉ được đụng tới một dòng", "Changing a patient's phone must touch one row"),
        ("Chuyên khoa thuộc về bác sĩ, không thuộc về lịch hẹn", "Specialty belongs to the clinician, not the appointment"),
        ("Địa chỉ thuộc về phòng khám", "The address belongs to the clinic"),
    ],
    hints=[
        ("Hỏi với từng cột: nó phụ thuộc vào appointment_id, hay vào một thứ khác như patient hoặc clinic?", "For each column ask: does it depend on appointment_id, or on something else such as the patient or the clinic?"),
        ("appointment_id → clinic_name → clinic_address là phụ thuộc bắc cầu: địa chỉ thuộc phòng khám.", "appointment_id → clinic_name → clinic_address is a transitive dependency: the address belongs to the clinic."),
        ("Sau khi tách, lịch hẹn chỉ còn khóa ngoại, thời điểm và trạng thái.", "After splitting, the appointment keeps only foreign keys, the time and the status."),
    ],
    alternatives=[
        ("Giữ bảng rộng và thêm view", "Keep the wide table and add views", "Không tách, chỉ tạo view theo bệnh nhân", "Do not split; add per-patient views", "Không giải quyết bất thường cập nhật: dữ liệu vẫn lặp và vẫn lệch nhau", "Does not remove the update anomalies: data is still repeated and drifts apart", False),
        ("Lưu ảnh chụp thông tin khi đặt hẹn", "Snapshot details at booking", "Giữ thêm số điện thoại lúc đặt hẹn trên lịch hẹn", "Also keep the phone at booking time on the appointment", "Hợp lệ khi cần biết đã liên lạc số nào; khi đó đó là thông tin của lịch hẹn, không phải bản sao", "Valid when you need to know which number was called; then it is a fact about the appointment, not a copy", True),
    ],
    editorial=(
        "Bảng gốc có ba phụ thuộc bắc cầu: thông tin bệnh nhân phụ thuộc vào bệnh nhân, chuyên khoa phụ thuộc vào "
        "bác sĩ, địa chỉ phụ thuộc vào phòng khám. 3NF đưa mỗi nhóm về bảng của chính nó.\n\n### Kết quả\n\n"
        "- `patients(patient_id, full_name, phone)`\n- `clinicians(clinician_id, full_name, specialty)`\n"
        "- `clinics(clinic_id, clinic_name, address)`\n- `appointments(appointment_id, patient_id, clinician_id, "
        "clinic_id, scheduled_at, status)`\n\nĐổi số điện thoại giờ chỉ sửa một dòng, và mọi lịch hẹn cũ tự thấy số "
        "mới qua join. Nếu cần lưu số đã gọi lúc nhắc hẹn, đó là một cột riêng của lịch hẹn với ý nghĩa riêng.",
        "The original table has three transitive dependencies: patient details depend on the patient, the "
        "specialty on the clinician, the address on the clinic. 3NF moves each group into its own table.\n\n### "
        "The result\n\n- `patients(patient_id, full_name, phone)`\n- `clinicians(clinician_id, full_name, "
        "specialty)`\n- `clinics(clinic_id, clinic_name, address)`\n- `appointments(appointment_id, patient_id, "
        "clinician_id, clinic_id, scheduled_at, status)`\n\nA phone change now edits one row, and every past "
        "appointment sees the new number through the join. If the number called for a reminder must be kept, "
        "that is a separate column of the appointment, with its own meaning.",
    ),
    entities=[
        ("appointments", "Lịch hẹn: chỉ khóa ngoại, thời điểm và trạng thái", "Appointments: foreign keys, time and status only", ["appointment", "bookings", "visits"], ["scheduled_at", "status"], 3),
        ("patients", "Bệnh nhân và thông tin liên lạc", "Patients and their contact details", ["patient"], ["full_name", "phone"], 0),
        ("clinicians", "Bác sĩ và chuyên khoa", "Clinicians and their specialty", ["clinician", "doctors", "doctor", "providers"], ["specialty"], 0),
        ("clinics", "Phòng khám và địa chỉ", "Clinics and their address", ["clinic", "locations", "branches"], ["clinic_name", "address"], 0),
    ],
    relationships=[
        ("appointments", "patients", "N:1", "Mỗi lịch hẹn của một bệnh nhân", "Each appointment is for one patient"),
        ("appointments", "clinicians", "N:1", "Mỗi lịch hẹn với một bác sĩ", "Each appointment is with one clinician"),
        ("appointments", "clinics", "N:1", "Mỗi lịch hẹn ở một phòng khám", "Each appointment is at one clinic"),
    ],
    anti=[
        ("patient_details_on_appointment", "Thông tin bệnh nhân không được chép vào lịch hẹn", "Patient details must not be copied onto appointments", "error"),
        ("specialty_on_appointment", "Chuyên khoa không nằm trên lịch hẹn", "The specialty is not on the appointment", "error"),
    ],
    bonus=[
        ("clinician_clinic", "Bảng nối bác sĩ làm việc ở những phòng khám nào", "A junction of which clinicians work at which clinics", 5),
        ("status_values", "Trạng thái lịch hẹn có tập giá trị rõ ràng (booked, done, no_show, cancelled)", "Appointment status has a defined value set (booked, done, no_show, cancelled)", 5),
    ],
    tables=[
        ("patients", "patient_id INT pk", "full_name STRING", "phone STRING", "birth_date DATE"),
        ("clinicians", "clinician_id INT pk", "full_name STRING", "specialty STRING"),
        ("clinics", "clinic_id INT pk", "clinic_name STRING", "address STRING", "city STRING"),
        (
            "appointments",
            "appointment_id INT pk",
            "patient_id INT > patients.patient_id",
            "clinician_id INT > clinicians.clinician_id",
            "clinic_id INT > clinics.clinic_id",
            "scheduled_at TIMESTAMP",
            "status STRING",
        ),
    ],
)

M(
    slug="norm-rental-leases",
    level="Easy",
    topic="Normalization",
    domain="real-estate",
    tags=["1nf", "repeating-groups", "real-estate"],
    title=("Sổ cho thuê nhà có cột lặp", "A Rental Register with Repeating Columns"),
    summary=(
        "Đưa bảng hợp đồng thuê có tenant1, tenant2, tenant3 và danh sách số điện thoại phân cách bằng dấu phẩy về 1NF.",
        "Bring a lease table with tenant1, tenant2, tenant3 columns and comma-separated phone lists into 1NF.",
    ),
    points=[
        "Bỏ nhóm cột lặp",
        "Mỗi ô một giá trị",
        "Bảng nối người thuê – hợp đồng có ngày hiệu lực",
    ],
    intro=(
        "Một công ty quản lý căn hộ lưu hợp đồng thuê trong một bảng: căn hộ, ngày bắt đầu, tiền thuê, rồi "
        "`tenant1_name`, `tenant2_name`, `tenant3_name` và cột `phones` kiểu \"0901..., 0912...\".\n\n"
        "Có hợp đồng bốn người ở thì không có chỗ ghi; người thuê dọn ra giữa chừng thì bị xóa tên, mất lịch sử. "
        "Tìm 'mọi hợp đồng của chị Lan' phải dò ba cột.",
        "A flat-management company stores leases in one table: the flat, the start date, the rent, then "
        "`tenant1_name`, `tenant2_name`, `tenant3_name` and a `phones` column like \"0901..., 0912...\".\n\n"
        "A lease with four occupants has nowhere to go; a tenant who moves out mid-lease is erased, losing "
        "history. Finding 'every lease of Ms Lan' means searching three columns.",
    ),
    requirements=[
        ("Bỏ các cột tenant1..3: mỗi người thuê là một dòng trong bảng **người thuê**", "Remove tenant1..3: each tenant is one row in a **tenants** table"),
        ("Bảng **tham gia hợp đồng** nối người thuê với hợp đồng, có ngày vào và ngày ra", "A **lease participation** table linking tenants to leases, with move-in and move-out dates"),
        ("Số điện thoại thành bảng **phương thức liên lạc**, mỗi dòng một số", "Phone numbers become a **contact methods** table, one number per row"),
    ],
    questions=[
        ("bq1", "Mọi hợp đồng một người từng tham gia", "Every lease a person has been part of", ["lease_participants.tenant_id", "lease_participants.lease_id"]),
        ("bq2", "Ai đang ở trong một căn hộ hôm nay", "Who lives in a flat today", ["lease_participants.moved_in", "lease_participants.moved_out", "leases.property_id"]),
        ("bq3", "Mọi số điện thoại của một người thuê", "All phone numbers of a tenant", ["contact_methods.tenant_id", "contact_methods.value"]),
        ("bq4", "Tiền thuê theo căn hộ", "Rent by property", ["leases.monthly_rent", "properties.address"]),
    ],
    constraints=[
        ("Một hợp đồng có thể có bất kỳ số người thuê nào", "A lease may have any number of tenants"),
        ("Người dọn ra vẫn được giữ trong lịch sử hợp đồng", "Tenants who move out stay in the lease history"),
        ("Mỗi ô chứa một giá trị duy nhất", "Every cell holds a single value"),
    ],
    hints=[
        ("tenant1, tenant2, tenant3 là một nhóm lặp: chuyển thành dòng.", "tenant1, tenant2, tenant3 is a repeating group: turn it into rows."),
        ("Quan hệ hợp đồng – người thuê là nhiều–nhiều; bảng nối giữ ngày vào/ra.", "Lease–tenant is many-to-many; the junction keeps move-in and move-out dates."),
        ("\"0901, 0912\" trong một ô vi phạm 1NF: mỗi số một dòng.", "\"0901, 0912\" in one cell breaks 1NF: one number per row."),
    ],
    alternatives=[
        ("Thêm cột tenant4, tenant5", "Add tenant4, tenant5 columns", "Mở rộng bảng cũ", "Widen the old table", "Chỉ dời giới hạn đi xa hơn; truy vấn và lịch sử vẫn khó như cũ", "Only moves the limit; queries and history stay as hard as before", False),
        ("Mảng JSON người thuê", "A JSON array of tenants", "Lưu danh sách người thuê trong một cột JSON", "Store the tenants in one JSON column", "Linh hoạt nhưng không có khóa ngoại, không tìm theo người hiệu quả và không giữ ngày vào/ra rõ ràng", "Flexible but no foreign keys, no efficient search by person and no clear move-in/out dates", False),
    ],
    editorial=(
        "1NF yêu cầu mỗi ô một giá trị và không có nhóm cột lặp. Tách thành:\n\n- `properties`: căn hộ\n"
        "- `leases`: hợp đồng (căn hộ, ngày bắt đầu, ngày kết thúc, tiền thuê)\n- `tenants`: con người\n"
        "- `lease_participants`: ai ở trong hợp đồng nào, từ `moved_in` đến `moved_out`\n- `contact_methods`: mỗi "
        "số điện thoại hoặc email một dòng\n\n### Vì sao có ngày trên bảng nối\n\nNgười dọn ra giữa hợp đồng chỉ cần "
        "điền `moved_out`; không xóa gì cả. 'Ai đang ở hôm nay' là các dòng có `moved_out` NULL hoặc sau hôm nay.",
        "1NF requires one value per cell and no repeating groups of columns. Split into:\n\n- `properties`: the "
        "flats\n- `leases`: the contracts (property, start, end, rent)\n- `tenants`: the people\n- "
        "`lease_participants`: who is on which lease, from `moved_in` to `moved_out`\n- `contact_methods`: one "
        "phone or email per row\n\n### Why the junction has dates\n\nA tenant leaving mid-lease just gets a "
        "`moved_out`; nothing is deleted. 'Who lives there today' is the rows whose `moved_out` is NULL or after "
        "today.",
    ),
    entities=[
        ("leases", "Hợp đồng thuê", "The lease contract", ["lease", "rental_agreements", "contracts"], ["start_date", "monthly_rent"], 1),
        ("tenants", "Người thuê", "Tenants", ["tenant", "people", "renters", "occupants"], ["full_name"], 0),
        ("lease_participants", "Bảng nối người thuê – hợp đồng có ngày vào/ra", "Tenant–lease junction with move-in/out dates", ["lease_tenants", "lease_participation", "tenancies", "lease_members"], ["moved_in", "moved_out"], 2),
        ("contact_methods", "Mỗi số điện thoại/email một dòng", "One phone or email per row", ["contacts", "tenant_contacts", "phones", "contact_details"], ["kind|type", "value"], 1),
        ("properties", "Căn hộ", "The flats", ["property", "flats", "units", "apartments"], ["address"], 0),
    ],
    relationships=[
        ("lease_participants", "leases", "N:1", "Một hợp đồng có nhiều người tham gia", "A lease has many participants"),
        ("lease_participants", "tenants", "N:1", "Một người có thể tham gia nhiều hợp đồng", "A tenant can be on many leases"),
        ("contact_methods", "tenants", "N:1", "Một người thuê có nhiều phương thức liên lạc", "A tenant has many contact methods"),
        ("leases", "properties", "N:1", "Mỗi hợp đồng cho một căn hộ", "Each lease is for one property"),
    ],
    anti=[
        ("repeating_tenant_columns", "Không có cột tenant1, tenant2, tenant3...", "No tenant1, tenant2, tenant3... columns", "error"),
        ("comma_lists", "Không lưu nhiều số điện thoại trong một ô", "No list of phone numbers in one cell", "error"),
    ],
    bonus=[
        ("primary_tenant", "Đánh dấu người đứng tên chính của hợp đồng", "Marks the lease's primary tenant", 5),
        ("contact_verified", "Ghi nhận số điện thoại đã xác minh", "Records whether a contact was verified", 5),
    ],
    tables=[
        ("properties", "property_id INT pk", "address STRING", "bedrooms INT"),
        ("leases", "lease_id INT pk", "property_id INT > properties.property_id", "start_date DATE", "end_date DATE", "monthly_rent INT"),
        ("tenants", "tenant_id INT pk", "full_name STRING", "id_number STRING"),
        ("lease_participants", "participation_id INT pk", "lease_id INT > leases.lease_id", "tenant_id INT > tenants.tenant_id", "moved_in DATE", "moved_out DATE", "is_primary BOOLEAN"),
        ("contact_methods", "contact_id INT pk", "tenant_id INT > tenants.tenant_id", "kind STRING", "value STRING", "verified BOOLEAN"),
    ],
)

M(
    slug="rel-marketplace-offers",
    level="Easy",
    topic="Relationships",
    domain="marketplace",
    tags=["associative-entity", "many-to-many", "marketplace"],
    title=("Nhiều người bán cùng một sản phẩm", "Many Sellers, One Product"),
    summary=(
        "Tách danh tính sản phẩm khỏi lời chào bán của từng người bán: giá, tồn kho và mã riêng nằm trên offer.",
        "Separate a product's identity from each seller's offer: price, stock and seller codes live on the offer.",
    ),
    points=[
        "Thực thể kết hợp (associative entity) có thuộc tính riêng",
        "Một sản phẩm, nhiều offer",
        "Lịch sử giá theo offer",
    ],
    intro=(
        "Một sàn thương mại điện tử có một danh mục sản phẩm chung (\"Tai nghe X200, màu đen\"). Nhiều người bán "
        "cùng bán sản phẩm đó với giá khác nhau, số lượng tồn khác nhau và mã SKU riêng của họ.\n\n"
        "Hiện tại giá và tồn kho nằm trên bảng sản phẩm, nên mỗi lần có người bán mới, nhóm vận hành lại tạo một "
        "sản phẩm trùng.",
        "A marketplace has one shared product catalog (\"X200 headphones, black\"). Many sellers sell that product "
        "at different prices, with different stock and their own SKUs.\n\nToday price and stock sit on the product "
        "table, so every new seller makes the operations team create a duplicate product.",
    ),
    requirements=[
        ("Bảng **sản phẩm** chỉ giữ danh tính và mô tả chung", "A **products** table holding only identity and shared description"),
        ("Bảng **offer** nối người bán với sản phẩm, có giá, tồn kho và SKU của người bán", "An **offers** table linking a seller to a product, with price, stock and the seller's SKU"),
        ("Giữ **lịch sử giá** của từng offer", "Keep each offer's **price history**"),
    ],
    questions=[
        ("bq1", "Giá thấp nhất hiện có của một sản phẩm", "The lowest current price of a product", ["offers.product_id", "offers.price"]),
        ("bq2", "Mọi sản phẩm một người bán đang bán", "Every product a seller offers", ["offers.seller_id"]),
        ("bq3", "Giá của một offer thay đổi thế nào theo thời gian", "How an offer's price changed over time", ["offer_prices.offer_id", "offer_prices.valid_from"]),
        ("bq4", "Sản phẩm hết hàng ở mọi người bán", "Products out of stock at every seller", ["offers.stock_qty"]),
    ],
    constraints=[
        ("Một sản phẩm có nhiều offer; một người bán có nhiều offer", "One product has many offers; one seller has many offers"),
        ("Một người bán chỉ có một offer cho mỗi sản phẩm", "A seller has at most one offer per product"),
        ("SKU là mã của người bán, không phải của sàn", "The SKU is the seller's code, not the marketplace's"),
    ],
    hints=[
        ("Giá thuộc về cặp (người bán, sản phẩm), không thuộc về sản phẩm.", "Price belongs to the (seller, product) pair, not to the product."),
        ("Bảng nối có thuộc tính riêng thì đặt cho nó một tên nghiệp vụ: offer.", "A junction with its own attributes deserves a business name: offer."),
        ("Ràng buộc unique (seller_id, product_id) chặn offer trùng.", "A unique constraint on (seller_id, product_id) blocks duplicate offers."),
    ],
    alternatives=[
        ("Giá trên sản phẩm", "Price on the product", "Mỗi người bán một bản sao sản phẩm", "One product copy per seller", "Danh mục phình ra, tìm kiếm trả kết quả trùng, không so được giá", "The catalog bloats, search returns duplicates, prices cannot be compared", False),
        ("Bảng nối không thuộc tính + bảng giá riêng", "Plain junction + separate price table", "seller_products chỉ có hai khóa; giá ở bảng khác", "seller_products with only the two keys; price elsewhere", "Chạy được nhưng thêm một bước join cho thông tin luôn đi cùng nhau", "Works, but adds a join for information that always travels together", True),
    ],
    editorial=(
        "Đây là quan hệ nhiều–nhiều giữa `sellers` và `products`, nhưng bảng nối có dữ liệu riêng (giá, tồn kho, "
        "SKU, trạng thái). Bảng nối như vậy là một **thực thể kết hợp**: `offers`.\n\n### Lịch sử giá\n\n`offers.price` "
        "là giá hiện tại để đọc nhanh; `offer_prices(offer_id, price, valid_from, valid_to)` giữ mọi lần đổi giá để "
        "phân tích.\n\n### Khóa\n\n`offers` có khóa riêng `offer_id` (các bảng khác như đơn hàng sẽ trỏ vào nó) và "
        "ràng buộc unique (seller_id, product_id).",
        "This is a many-to-many between `sellers` and `products`, but the junction has data of its own (price, "
        "stock, SKU, status). Such a junction is an **associative entity**: `offers`.\n\n### Price history\n\n"
        "`offers.price` is the current price for fast reads; `offer_prices(offer_id, price, valid_from, valid_to)` "
        "keeps every change for analysis.\n\n### Keys\n\n`offers` has its own `offer_id` (other tables, such as "
        "orders, will point at it) and a unique constraint on (seller_id, product_id).",
    ),
    entities=[
        ("offers", "Lời chào bán: người bán × sản phẩm, có giá và tồn kho", "Offer: seller × product, with price and stock", ["offer", "listings", "seller_products", "product_offers"], ["price", "stock_qty", "seller_sku"], 2),
        ("products", "Danh tính sản phẩm chung", "Shared product identity", ["product", "catalog_products", "items"], ["product_name"], 0),
        ("sellers", "Người bán", "Sellers", ["seller", "merchants", "vendors", "shops"], ["seller_name"], 0),
        ("offer_prices", "Lịch sử giá theo offer", "Price history per offer", ["offer_price_history", "price_history", "prices"], ["price", "valid_from"], 1),
    ],
    relationships=[
        ("offers", "products", "N:1", "Một sản phẩm có nhiều offer", "A product has many offers"),
        ("offers", "sellers", "N:1", "Một người bán có nhiều offer", "A seller has many offers"),
        ("offer_prices", "offers", "N:1", "Một offer có nhiều mức giá theo thời gian", "An offer has many prices over time"),
    ],
    anti=[
        ("price_on_product", "Giá và tồn kho không nằm trên bảng sản phẩm", "Price and stock are not on the products table", "error"),
        ("duplicate_products", "Không tạo một sản phẩm mới cho mỗi người bán", "No new product per seller", "error"),
    ],
    bonus=[
        ("unique_offer", "Unique (seller_id, product_id) trên offers", "Unique (seller_id, product_id) on offers", 5),
        ("condition", "Offer có tình trạng hàng (mới, đã qua sử dụng)", "Offers carry an item condition (new, used)", 5),
    ],
    tables=[
        ("sellers", "seller_id INT pk", "seller_name STRING", "joined_at TIMESTAMP"),
        ("products", "product_id INT pk", "product_name STRING", "brand STRING", "category STRING"),
        ("offers", "offer_id INT pk", "seller_id INT > sellers.seller_id", "product_id INT > products.product_id", "seller_sku STRING", "price INT", "stock_qty INT", "condition STRING"),
        ("offer_prices", "offer_price_id INT pk", "offer_id INT > offers.offer_id", "price INT", "valid_from TIMESTAMP", "valid_to TIMESTAMP"),
    ],
)

M(
    slug="scd-directory-corrections",
    level="Easy",
    topic="Temporal",
    domain="hr",
    tags=["scd-type-1", "audit", "hr"],
    title=("Danh bạ nhân viên: sửa là thay ngay", "Employee Directory: Corrections Overwrite"),
    summary=(
        "SCD loại 1 cho danh bạ: lỗi chính tả và liên lạc được ghi đè ngay, còn ai sửa gì được ghi vào một bảng audit riêng.",
        "SCD type 1 for a directory: typos and contacts are overwritten at once, while who changed what goes to a separate audit table.",
    ),
    points=[
        "Khi nào ghi đè là đúng (SCD Type 1)",
        "Tách audit vận hành khỏi dữ liệu nghiệp vụ",
        "Một dòng hiện tại cho mỗi nhân viên",
    ],
    intro=(
        "Danh bạ nội bộ của một công ty có tên hiển thị, email, số máy lẻ và phòng ban. Khi ai đó sửa tên bị gõ sai "
        "(\"Nguyen Van Aan\" → \"Nguyen Van An\") hoặc đổi số máy lẻ, mọi màn hình phải thấy giá trị mới ngay; không "
        "ai cần xem tên sai cũ trong báo cáo.\n\nTuy vậy, phòng nhân sự muốn biết ai đã sửa gì và lúc nào.",
        "A company's internal directory has a display name, email, extension and department. When someone fixes "
        "a misspelt name (\"Nguyen Van Aan\" → \"Nguyen Van An\") or changes an extension, every screen must show "
        "the new value at once; nobody needs the old typo in reports.\n\nStill, HR wants to know who changed what, "
        "and when.",
    ),
    requirements=[
        ("Bảng **hồ sơ danh bạ**: một dòng hiện tại cho mỗi nhân viên, sửa là ghi đè", "A **directory profile** table: one current row per employee, corrections overwrite"),
        ("Bảng **audit sửa đổi**: mỗi lần sửa một dòng, có giá trị cũ, mới, người sửa và thời điểm", "A **correction audit** table: one row per change, with old and new value, editor and time"),
        ("Nhân viên và phòng ban là bảng riêng", "Employees and departments are separate tables"),
    ],
    questions=[
        ("bq1", "Thông tin liên lạc hiện tại của một nhân viên", "An employee's current contact details", ["directory_profiles.display_name", "directory_profiles.extension"]),
        ("bq2", "Ai đã sửa hồ sơ của một nhân viên và sửa gì", "Who edited an employee's profile and what they changed", ["profile_audit.field_name", "profile_audit.old_value", "profile_audit.changed_by"]),
        ("bq3", "Số lần sửa theo tháng", "Corrections per month", ["profile_audit.changed_at"]),
        ("bq4", "Danh bạ theo phòng ban", "The directory by department", ["directory_profiles.department_id", "departments.department_name"]),
    ],
    constraints=[
        ("Báo cáo luôn dùng giá trị hiện tại; không có phiên bản lịch sử trên bảng chính", "Reports always use current values; no historical versions on the main table"),
        ("Audit không được ảnh hưởng tới truy vấn danh bạ", "The audit must not affect directory queries"),
    ],
    hints=[
        ("SCD loại 1: thuộc tính đổi thì UPDATE tại chỗ, không thêm dòng.", "SCD type 1: when an attribute changes, UPDATE it in place; no new row."),
        ("Lịch sử 'ai sửa gì' là audit vận hành, không phải lịch sử nghiệp vụ: để ở bảng riêng.", "'Who changed what' is an operational audit, not business history: keep it in its own table."),
        ("Mỗi dòng audit một trường đã đổi: field_name, old_value, new_value.", "One audit row per changed field: field_name, old_value, new_value."),
    ],
    alternatives=[
        ("SCD loại 2 cho danh bạ", "SCD type 2 for the directory", "Mỗi lần sửa thêm một phiên bản có effective_from/to", "Add a version with effective_from/to on every edit", "Giữ cả lỗi chính tả như lịch sử thật và buộc mọi truy vấn lọc phiên bản hiện tại", "Keeps typos as if they were real history and forces every query to filter for the current version", False),
        ("Cột last_modified_by trên hồ sơ", "A last_modified_by column on the profile", "Chỉ ghi người sửa cuối cùng", "Record only the last editor", "Đơn giản nhưng mất mọi lần sửa trước và không biết giá trị cũ", "Simple, but loses every earlier edit and the old values", True),
    ],
    editorial=(
        "Sửa lỗi chính tả và số máy lẻ không phải là thay đổi nghiệp vụ cần phân tích theo thời gian, nên **SCD "
        "loại 1** (ghi đè) là đúng: `directory_profiles` luôn có đúng một dòng hiện tại cho mỗi nhân viên.\n\n"
        "### Audit tách riêng\n\n`profile_audit(audit_id, employee_id, field_name, old_value, new_value, changed_by, "
        "changed_at)` nhận một dòng mỗi trường bị sửa. Danh bạ không bao giờ đọc bảng này, nên ghi đè vẫn đơn giản, "
        "còn nhân sự vẫn trả lời được 'ai sửa gì'.",
        "Fixing typos and extensions is not a business change to analyse over time, so **SCD type 1** "
        "(overwrite) is right: `directory_profiles` always has exactly one current row per employee.\n\n### A "
        "separate audit\n\n`profile_audit(audit_id, employee_id, field_name, old_value, new_value, changed_by, "
        "changed_at)` gets one row per edited field. The directory never reads it, so overwriting stays simple, "
        "and HR can still answer 'who changed what'.",
    ),
    entities=[
        ("directory_profiles", "Hồ sơ danh bạ hiện tại, một dòng mỗi nhân viên", "Current directory profile, one row per employee", ["directory", "profiles", "employee_profiles", "directory_profile"], ["display_name", "email", "extension"], 2),
        ("profile_audit", "Mỗi lần sửa một trường: giá trị cũ, mới, người sửa, thời điểm", "One row per field edit: old, new, editor, time", ["audit_log", "profile_changes", "correction_audit", "directory_audit"], ["field_name", "old_value", "new_value", "changed_by", "changed_at"], 1),
        ("employees", "Nhân viên", "Employees", ["employee", "staff", "people"], ["employee_code"], 0),
        ("departments", "Phòng ban", "Departments", ["department", "teams", "units"], ["department_name"], 0),
    ],
    relationships=[
        ("directory_profiles", "employees", "1:1", "Mỗi nhân viên có một hồ sơ hiện tại", "Each employee has one current profile"),
        ("profile_audit", "employees", "N:1", "Một nhân viên có nhiều lần sửa", "An employee has many edits"),
        ("directory_profiles", "departments", "N:1", "Hồ sơ thuộc một phòng ban", "A profile belongs to one department"),
    ],
    anti=[
        ("versions_on_profile", "Không thêm effective_from/effective_to vào hồ sơ danh bạ", "No effective_from/effective_to on the directory profile", "warning"),
        ("audit_in_profile", "Lịch sử sửa không được nhét vào cột của hồ sơ", "Edit history must not be stuffed into profile columns", "error"),
    ],
    bonus=[
        ("change_reason", "Audit có lý do sửa", "The audit keeps a reason for the change", 5),
        ("unique_email", "Email unique trên hồ sơ", "Email is unique on the profile", 5),
    ],
    tables=[
        ("departments", "department_id INT pk", "department_name STRING"),
        ("employees", "employee_id INT pk", "employee_code STRING", "hired_on DATE"),
        ("directory_profiles", "employee_id INT pk > employees.employee_id", "department_id INT > departments.department_id", "display_name STRING", "email STRING", "extension STRING", "updated_at TIMESTAMP"),
        ("profile_audit", "audit_id INT pk", "employee_id INT > employees.employee_id", "field_name STRING", "old_value STRING", "new_value STRING", "changed_by STRING", "changed_at TIMESTAMP", "reason STRING"),
    ],
)

M(
    slug="evolve-session-region",
    level="Easy",
    topic="Schema Evolution",
    domain="gaming",
    tags=["additive-change", "schema-version", "gaming"],
    title=("Thêm vùng ghép trận vào sự kiện game", "Adding a Matchmaking Region to Game Events"),
    summary=(
        "Thêm một trường tùy chọn vào sự kiện phiên chơi mà client cũ vẫn chạy và báo cáo lịch sử vẫn đúng.",
        "Add an optional field to game-session events while old clients keep working and historical reports stay correct.",
    ),
    points=[
        "Thay đổi chỉ thêm (additive), tương thích ngược",
        "Phân biệt 'không biết' với 'không có'",
        "Ghi phiên bản schema trên từng sự kiện",
    ],
    intro=(
        "Một game mobile ghi sự kiện `session_started` và `session_ended` từ client. Đội ghép trận muốn thêm "
        "vùng ghép trận (`asia-se`, `asia-ne`...) để xem độ trễ theo vùng. Bản client mới sẽ gửi trường này; bản "
        "cũ vẫn còn được dùng nhiều tháng và không gửi.\n\nDữ liệu hai năm trước đó cũng không có vùng.",
        "A mobile game records `session_started` and `session_ended` events from clients. The matchmaking team "
        "wants to add the matchmaking region (`asia-se`, `asia-ne`...) to study latency by region. New clients "
        "will send it; old clients stay in use for months and will not.\n\nThe previous two years of data have "
        "no region either.",
    ),
    requirements=[
        ("Thêm vùng như một cột **cho phép NULL**: client cũ và dữ liệu cũ không bị lỗi", "Add the region as a **nullable** column: old clients and old data do not break"),
        ("Bảng **vùng** làm danh mục giá trị hợp lệ", "A **regions** table as the list of valid values"),
        ("Mỗi sự kiện ghi **phiên bản schema** và **phiên bản client**", "Every event records its **schema version** and **client version**"),
        ("Grain và khóa của sự kiện giữ nguyên", "The event's grain and key stay the same"),
    ],
    questions=[
        ("bq1", "Thời lượng phiên trung bình theo vùng", "Average session length by region", ["session_events.region_code", "session_events.duration_sec"]),
        ("bq2", "Tỷ lệ sự kiện chưa có vùng theo phiên bản client", "Share of events without a region by client version", ["session_events.client_version", "session_events.region_code"]),
        ("bq3", "Từ khi nào dữ liệu bắt đầu có vùng", "Since when the data has regions", ["session_events.schema_version", "schema_versions.released_at"]),
    ],
    constraints=[
        ("Không sửa hay điền giá trị đoán cho dữ liệu cũ", "Do not edit or back-fill guessed values into old data"),
        ("Client cũ vẫn ghi được sự kiện như trước", "Old clients can still write events as before"),
        ("NULL nghĩa là 'không được ghi nhận', không phải một vùng", "NULL means 'not recorded', not a region"),
    ],
    hints=[
        ("Cột mới cho phép NULL là thay đổi an toàn nhất: không ai phải đổi gì.", "A new nullable column is the safest change: nobody else has to change anything."),
        ("Đừng điền 'unknown' vào cột vùng: báo cáo theo vùng sẽ có một 'vùng' giả.", "Do not fill 'unknown' into the region column: reports by region would show a fake region."),
        ("schema_version trên sự kiện cho biết trường nào được kỳ vọng có mặt.", "schema_version on the event says which fields are expected to be present."),
    ],
    alternatives=[
        ("Bảng sự kiện mới cho phiên bản mới", "A new event table for the new version", "session_events_v2 có vùng, bảng cũ giữ nguyên", "session_events_v2 has the region; the old table stays", "Mọi báo cáo phải UNION hai bảng; mỗi lần thêm trường lại thêm một bảng", "Every report must UNION two tables; each new field adds another table", False),
        ("Thuộc tính dạng JSON", "Properties as JSON", "Đưa vùng vào cột JSON properties", "Put the region in a JSON properties column", "Linh hoạt cho trường thử nghiệm, nhưng mất kiểu, khóa ngoại và khó lọc", "Flexible for experimental fields, but loses types, foreign keys and easy filtering", True),
    ],
    editorial=(
        "Thay đổi chỉ thêm, cho phép NULL là thay đổi **tương thích ngược**: client cũ vẫn ghi được, dữ liệu cũ vẫn "
        "đọc được, khóa và grain không đổi.\n\n### NULL có nghĩa\n\n`region_code` NULL nghĩa là 'không được ghi "
        "nhận'. Báo cáo theo vùng lọc `region_code IS NOT NULL` và nói rõ độ phủ; không điền giá trị đoán.\n\n### "
        "Phiên bản\n\n`schema_version` (trỏ tới `schema_versions`) và `client_version` trên mỗi sự kiện cho biết lúc "
        "nào trường được kỳ vọng có mặt, nên 'thiếu vùng' của client mới là lỗi, còn của client cũ là bình thường.",
        "An additive, nullable change is **backward compatible**: old clients still write, old data still reads, "
        "and the key and grain do not change.\n\n### NULL has a meaning\n\nA NULL `region_code` means 'not "
        "recorded'. Reports by region filter `region_code IS NOT NULL` and state the coverage; nothing is "
        "back-filled with guesses.\n\n### Versions\n\n`schema_version` (pointing at `schema_versions`) and "
        "`client_version` on every event say when the field is expected, so a missing region from a new client is "
        "a bug while one from an old client is normal.",
    ),
    entities=[
        ("session_events", "Sự kiện phiên chơi, có vùng tùy chọn", "Game-session events, with an optional region", ["events", "game_events", "session_event", "sessions"], ["event_type", "client_version", "region_code", "schema_version"], 2),
        ("regions", "Danh mục vùng ghép trận", "The matchmaking regions", ["region", "matchmaking_regions"], ["region_name"], 0),
        ("schema_versions", "Các phiên bản schema sự kiện và ngày phát hành", "Event schema versions and release dates", ["event_schema_versions", "versions"], ["released_at"], 0),
        ("players", "Người chơi", "Players", ["player", "users", "accounts"], ["player_handle"], 0),
    ],
    relationships=[
        ("session_events", "regions", "N:1", "Sự kiện có thể trỏ tới một vùng (tùy chọn)", "An event may point at one region (optional)"),
        ("session_events", "schema_versions", "N:1", "Mỗi sự kiện theo một phiên bản schema", "Each event follows one schema version"),
        ("session_events", "players", "N:1", "Mỗi sự kiện của một người chơi", "Each event is from one player"),
    ],
    anti=[
        ("backfill_guess", "Không điền giá trị đoán cho vùng của dữ liệu cũ", "No guessed region back-filled into old data", "error"),
        ("not_null_region", "Cột vùng không được NOT NULL", "The region column must not be NOT NULL", "error"),
    ],
    bonus=[
        ("received_at", "Sự kiện có cả thời điểm xảy ra và thời điểm nhận", "Events have both occurred_at and received_at", 5),
        ("event_id", "Khóa sự kiện ổn định để khử trùng lặp", "A stable event id for deduplication", 5),
    ],
    tables=[
        ("players", "player_id INT pk", "player_handle STRING", "created_at TIMESTAMP"),
        ("regions", "region_code STRING pk", "region_name STRING"),
        ("schema_versions", "schema_version INT pk", "released_at TIMESTAMP", "notes STRING"),
        (
            "session_events",
            "event_id STRING pk",
            "player_id INT > players.player_id",
            "event_type STRING",
            "occurred_at TIMESTAMP",
            "received_at TIMESTAMP",
            "duration_sec INT",
            "client_version STRING",
            "schema_version INT > schema_versions.schema_version",
            "region_code STRING > regions.region_code",
        ),
    ],
)

# ------------------------------------------------------------------------------ Medium

M(
    slug="dim-inventory-snapshots",
    level="Medium",
    topic="Dimensional",
    domain="logistics",
    tags=["periodic-snapshot", "transaction-fact", "inventory"],
    title=("Tồn kho: ảnh chụp hằng ngày và các lần biến động", "Inventory: Daily Snapshots and Movements"),
    summary=(
        "Hai fact bổ sung nhau: fact biến động kho theo từng sự kiện và fact ảnh chụp tồn kho theo ngày (semi-additive).",
        "Two complementary facts: one per stock movement and a daily stock snapshot (semi-additive).",
    ),
    points=[
        "Transaction fact và periodic snapshot fact",
        "Measure bán cộng (semi-additive) theo thời gian",
        "Đối chiếu tồn kho với biến động",
    ],
    intro=(
        "Một công ty logistics có nhiều kho. Mỗi lần nhập, xuất, điều chuyển hay kiểm kê điều chỉnh đều làm tồn kho "
        "thay đổi. Quản lý muốn hai loại câu hỏi: 'cuối mỗi ngày mỗi kho còn bao nhiêu' và 'vì sao tồn kho tháng "
        "này giảm'.\n\nTính tồn kho cuối ngày bằng cách cộng mọi biến động từ đầu là quá chậm với hàng chục triệu "
        "dòng.",
        "A logistics company has many warehouses. Every receipt, shipment, transfer or count adjustment changes "
        "stock. Managers ask two kinds of question: 'how much did each warehouse hold at the end of each day' and "
        "'why did stock fall this month'.\n\nComputing end-of-day stock by adding every movement since the "
        "beginning is too slow over tens of millions of rows.",
    ),
    requirements=[
        ("Một **fact biến động**: grain là một sự kiện làm thay đổi tồn kho", "A **movement fact**: the grain is one event that changes stock"),
        ("Một **fact ảnh chụp ngày**: grain là một mặt hàng ở một kho trong một ngày", "A **daily snapshot fact**: the grain is one item in one warehouse on one day"),
        ("Dimension kho, mặt hàng, ngày và loại biến động", "Dimensions for warehouse, item, date and movement type"),
        ("Nêu rõ measure nào cộng được theo thời gian, measure nào không", "State which measures add up over time and which do not"),
    ],
    questions=[
        ("bq1", "Tồn kho cuối ngày theo kho", "End-of-day stock by warehouse", ["fact_stock_daily.on_hand_qty", "fact_stock_daily.warehouse_key", "dim_date.full_date"]),
        ("bq2", "Tổng nhập, xuất theo loại biến động trong tháng", "Total in and out by movement type in a month", ["fact_stock_movement.qty_change", "dim_movement_type.movement_type"]),
        ("bq3", "Tồn kho trung bình của một mặt hàng trong tháng", "An item's average stock over a month", ["fact_stock_daily.on_hand_qty", "dim_item.sku"]),
        ("bq4", "Ngày nào một mặt hàng hết hàng ở một kho", "Days an item was out of stock in a warehouse", ["fact_stock_daily.on_hand_qty", "fact_stock_daily.date_key"]),
    ],
    constraints=[
        ("Fact biến động: qty_change có dấu, cộng được theo mọi chiều", "Movement fact: signed qty_change, additive across every dimension"),
        ("Fact ảnh chụp: on_hand_qty không cộng theo thời gian (chỉ trung bình hoặc lấy cuối kỳ)", "Snapshot fact: on_hand_qty does not add up over time (average it or take the period end)"),
        ("Ngày không có biến động vẫn có dòng ảnh chụp", "Days without movements still have snapshot rows"),
    ],
    hints=[
        ("Hai câu hỏi khác grain: 'còn bao nhiêu' là trạng thái, 'vì sao thay đổi' là sự kiện. Hai fact.", "The two questions have different grains: 'how much is left' is a state, 'why did it change' is an event. Two facts."),
        ("Cộng on_hand_qty của 30 ngày cho một con số vô nghĩa; hãy lấy AVG hoặc giá trị ngày cuối.", "Summing on_hand_qty over 30 days gives a meaningless number; take the AVG or the last day's value."),
        ("Ảnh chụp ngày D = ảnh chụp ngày D−1 + tổng biến động ngày D: đó cũng là phép kiểm tra đối chiếu.", "Snapshot of day D = snapshot of D−1 + day D's movements: that is also the reconciliation check."),
    ],
    alternatives=[
        ("Chỉ có fact biến động", "Movement fact only", "Tính tồn kho bằng tổng cộng dồn khi truy vấn", "Compute stock as a running sum at query time", "Đúng về nguyên tắc nhưng chậm và mọi báo cáo phải lặp lại phép cộng dồn", "Correct in principle but slow, and every report repeats the running sum", True),
        ("Chỉ có ảnh chụp", "Snapshots only", "Bỏ fact biến động", "Drop the movement fact", "Biết tồn bao nhiêu nhưng không giải thích được vì sao thay đổi", "Knows how much is held but cannot explain why it changed", False),
    ],
    editorial=(
        "Đây là cặp kinh điển: **transaction fact** và **periodic snapshot fact** trên cùng các dimension.\n\n"
        "- `fact_stock_movement`: một dòng mỗi biến động, `qty_change` có dấu (+ nhập, − xuất). Cộng được theo "
        "mọi chiều.\n- `fact_stock_daily`: một dòng mỗi (mặt hàng, kho, ngày), `on_hand_qty` cuối ngày. Đây là measure "
        "**semi-additive**: cộng theo kho hoặc mặt hàng thì được, theo ngày thì không.\n\n### Đối chiếu\n\n"
        "Ảnh chụp ngày D phải bằng ngày D−1 cộng biến động ngày D. Chạy kiểm tra này mỗi đêm sẽ bắt được biến động "
        "bị mất hay nạp trùng.",
        "This is the classic pair: a **transaction fact** and a **periodic snapshot fact** over the same "
        "dimensions.\n\n- `fact_stock_movement`: one row per movement, signed `qty_change` (+ in, − out). Additive "
        "across every dimension.\n- `fact_stock_daily`: one row per (item, warehouse, day), the end-of-day "
        "`on_hand_qty`. This measure is **semi-additive**: it sums across warehouses or items, not across days.\n\n"
        "### Reconciliation\n\nDay D's snapshot must equal day D−1's plus day D's movements. Running that check "
        "nightly catches lost or double-loaded movements.",
    ),
    entities=[
        ("fact_stock_movement", "Fact biến động: một sự kiện thay đổi tồn kho", "Movement fact: one stock-changing event", ["stock_movements", "inventory_movements", "fact_movements", "movements"], ["qty_change", "moved_at"], 4),
        ("fact_stock_daily", "Ảnh chụp tồn kho cuối ngày theo mặt hàng và kho", "End-of-day stock snapshot by item and warehouse", ["stock_snapshots", "daily_stock", "inventory_snapshots", "fact_inventory_daily"], ["on_hand_qty"], 3),
        ("dim_item", "Mặt hàng", "Items", ["items", "products", "dim_product"], ["sku"], 0),
        ("dim_warehouse", "Kho", "Warehouses", ["warehouses", "warehouse", "locations"], ["warehouse_name"], 0),
        ("dim_movement_type", "Loại biến động: nhập, xuất, điều chuyển, điều chỉnh", "Movement type: receipt, shipment, transfer, adjustment", ["movement_types", "movement_type"], ["movement_type"], 0),
        ("dim_date", "Ngày", "Date", ["dates", "calendar"], ["full_date"], 0),
    ],
    relationships=[
        ("fact_stock_movement", "dim_item", "N:1", "Mỗi biến động của một mặt hàng", "Each movement is for one item"),
        ("fact_stock_movement", "dim_warehouse", "N:1", "Mỗi biến động ở một kho", "Each movement is in one warehouse"),
        ("fact_stock_movement", "dim_movement_type", "N:1", "Mỗi biến động có một loại", "Each movement has one type"),
        ("fact_stock_daily", "dim_item", "N:1", "Ảnh chụp theo mặt hàng", "Snapshots are per item"),
        ("fact_stock_daily", "dim_date", "N:1", "Ảnh chụp theo ngày", "Snapshots are per day"),
    ],
    anti=[
        ("sum_snapshots_over_time", "Không cộng on_hand_qty qua nhiều ngày", "Do not sum on_hand_qty across days", "error"),
        ("one_mixed_fact", "Không trộn biến động và ảnh chụp vào một bảng fact", "Do not mix movements and snapshots in one fact table", "error"),
    ],
    bonus=[
        ("reserved_qty", "Ảnh chụp có cả số lượng đã giữ chỗ", "Snapshots also hold the reserved quantity", 5),
        ("stock_value", "Ảnh chụp có giá trị tồn kho", "Snapshots hold the stock value", 5),
    ],
    tables=[
        ("dim_date", "date_key INT pk", "full_date DATE", "month INT", "year INT"),
        ("dim_item", "item_key INT pk", "sku STRING", "item_name STRING", "category STRING"),
        ("dim_warehouse", "warehouse_key INT pk", "warehouse_name STRING", "region STRING"),
        ("dim_movement_type", "movement_type_key INT pk", "movement_type STRING", "direction STRING"),
        (
            "fact_stock_movement",
            "movement_id INT pk",
            "date_key INT > dim_date.date_key",
            "item_key INT > dim_item.item_key",
            "warehouse_key INT > dim_warehouse.warehouse_key",
            "movement_type_key INT > dim_movement_type.movement_type_key",
            "moved_at TIMESTAMP",
            "qty_change INT",
        ),
        (
            "fact_stock_daily",
            "snapshot_id INT pk",
            "date_key INT > dim_date.date_key",
            "item_key INT > dim_item.item_key",
            "warehouse_key INT > dim_warehouse.warehouse_key",
            "on_hand_qty INT",
            "reserved_qty INT",
            "stock_value INT",
        ),
    ],
)

M(
    slug="norm-training-bcnf",
    level="Medium",
    topic="Normalization",
    domain="education",
    tags=["bcnf", "functional-dependency", "education"],
    title=("Phân công giảng dạy và BCNF", "Training Assignments and BCNF"),
    summary=(
        "Một bảng 3NF vẫn còn bất thường vì 'mỗi giảng viên dạy một môn': phân tích phụ thuộc hàm và tách về BCNF.",
        "A 3NF table that still has anomalies because 'each instructor teaches one subject': analyse the dependencies and decompose to BCNF.",
    ),
    points=["Tìm mọi phụ thuộc hàm", "3NF khác BCNF ở đâu", "Đánh đổi: ràng buộc nào mất khi tách"],
    intro=(
        "Một trung tâm đào tạo lưu `assignments(learner_id, subject, instructor_id)`. Quy tắc: mỗi học viên có đúng "
        "một giảng viên cho mỗi môn; mỗi giảng viên chỉ dạy một môn; một môn có nhiều giảng viên.\n\nKhóa là "
        "(learner_id, subject). Bảng đã ở 3NF, nhưng khi một giảng viên mới chưa có học viên nào thì không có chỗ ghi "
        "'giảng viên này dạy môn gì', và đổi môn của một giảng viên phải sửa nhiều dòng.",
        "A training centre stores `assignments(learner_id, subject, instructor_id)`. Rules: each learner has "
        "exactly one instructor per subject; each instructor teaches only one subject; a subject has many "
        "instructors.\n\nThe key is (learner_id, subject). The table is in 3NF, yet a new instructor with no "
        "learners has nowhere to record their subject, and changing an instructor's subject edits many rows.",
    ),
    requirements=[
        ("Liệt kê các phụ thuộc hàm và chỉ ra cái vi phạm BCNF", "List the functional dependencies and point out the one that breaks BCNF"),
        ("Tách thành bảng **giảng viên** (giảng viên → môn) và bảng **phân công** (học viên, giảng viên)", "Decompose into an **instructors** table (instructor → subject) and an **assignments** table (learner, instructor)"),
        ("Nói rõ ràng buộc nào không còn được khóa bảo đảm sau khi tách", "State which rule is no longer enforced by a key after the split"),
    ],
    questions=[
        ("bq1", "Môn mà một giảng viên dạy, kể cả khi chưa có học viên", "The subject an instructor teaches, even with no learners", ["instructors.subject_id"]),
        ("bq2", "Giảng viên của một học viên cho từng môn", "A learner's instructor for each subject", ["learner_assignments.learner_id", "learner_assignments.instructor_id"]),
        ("bq3", "Số học viên của mỗi giảng viên", "Learners per instructor", ["learner_assignments.instructor_id"]),
    ],
    constraints=[
        ("instructor_id → subject", "instructor_id → subject"),
        ("(learner_id, subject) → instructor_id", "(learner_id, subject) → instructor_id"),
        ("Sau khi tách, mọi phụ thuộc phải có vế trái là khóa của bảng chứa nó", "After the split, every dependency's left side must be a key of its table"),
    ],
    hints=[
        ("BCNF: với mọi X → Y, X phải là siêu khóa. instructor_id → subject có instructor_id không phải khóa.", "BCNF: for every X → Y, X must be a superkey. In instructor_id → subject, instructor_id is not a key."),
        ("Tách theo phụ thuộc vi phạm: (instructor_id, subject) và (learner_id, instructor_id). Phép tách này không mất dữ liệu.", "Split on the violating dependency: (instructor_id, subject) and (learner_id, instructor_id). The decomposition is lossless."),
        ("Cái giá: 'một giảng viên cho mỗi môn của học viên' giờ trải trên hai bảng; cần trigger hoặc kiểm tra ở ứng dụng.", "The cost: 'one instructor per subject per learner' now spans two tables; it needs a trigger or an application check."),
    ],
    alternatives=[
        ("Giữ 3NF", "Stay in 3NF", "Giữ bảng ba cột với khóa (learner_id, subject)", "Keep the three-column table keyed on (learner_id, subject)", "Khóa bảo đảm 'một giảng viên mỗi môn', đổi lại có lặp dữ liệu và bất thường chèn/sửa", "The key enforces 'one instructor per subject', at the cost of repetition and insert/update anomalies", True),
        ("BCNF kèm kiểm tra", "BCNF with a check", "Tách về BCNF và thêm ràng buộc kiểm tra qua join", "Decompose to BCNF and add a check across the join", "Không còn lặp; ràng buộc liên bảng phải được viết và kiểm thử riêng", "No repetition; the cross-table rule must be written and tested separately", True),
    ],
    editorial=(
        "Phụ thuộc hàm: (learner_id, subject) → instructor_id và instructor_id → subject. Bảng ở 3NF vì subject là "
        "một phần của khóa (thuộc tính nguyên tố), nhưng **không** ở BCNF vì instructor_id không phải siêu khóa.\n\n"
        "### Tách\n\n- `instructors(instructor_id, subject_id)`: mỗi giảng viên một môn, ghi được cả khi chưa có học viên.\n"
        "- `learner_assignments(learner_id, instructor_id)`: môn suy ra qua giảng viên.\n\nPhép tách không mất dữ liệu "
        "(join lại ra đúng bảng cũ) nhưng **không bảo toàn phụ thuộc**: (learner_id, subject) → instructor_id không còn "
        "là khóa của bảng nào. Đây là đánh đổi thật giữa 3NF và BCNF; phỏng vấn muốn nghe bạn nói ra điều này.",
        "Dependencies: (learner_id, subject) → instructor_id and instructor_id → subject. The table is in 3NF "
        "because subject is part of a key (a prime attribute), but **not** in BCNF because instructor_id is not a "
        "superkey.\n\n### The split\n\n- `instructors(instructor_id, subject_id)`: one subject per instructor, "
        "recordable before they have learners.\n- `learner_assignments(learner_id, instructor_id)`: the subject "
        "follows from the instructor.\n\nThe decomposition is lossless (joining gives back the old table) but **not "
        "dependency-preserving**: (learner_id, subject) → instructor_id is no longer a key of any table. That is "
        "the real trade-off between 3NF and BCNF, and interviewers want to hear you say it.",
    ),
    entities=[
        ("instructors", "Giảng viên và môn duy nhất họ dạy", "Instructors and the one subject they teach", ["instructor", "teachers", "trainers"], ["subject_id"], 1),
        ("learner_assignments", "Học viên được phân cho giảng viên", "Learners assigned to instructors", ["assignments", "teaching_assignments", "learner_instructors"], ["learner_id", "instructor_id"], 2),
        ("subjects", "Môn học", "Subjects", ["subject", "courses"], ["subject_name"], 0),
        ("learners", "Học viên", "Learners", ["learner", "students", "trainees"], ["full_name"], 0),
    ],
    relationships=[
        ("instructors", "subjects", "N:1", "Mỗi giảng viên dạy một môn", "Each instructor teaches one subject"),
        ("learner_assignments", "instructors", "N:1", "Nhiều học viên với một giảng viên", "Many learners with one instructor"),
        ("learner_assignments", "learners", "N:1", "Một học viên có nhiều phân công", "A learner has many assignments"),
    ],
    anti=[("subject_on_assignment", "Môn không lặp lại trên bảng phân công", "The subject is not repeated on the assignments table", "warning")],
    bonus=[("rule_check", "Ghi rõ cách kiểm tra 'một giảng viên mỗi môn' sau khi tách", "States how 'one instructor per subject' is checked after the split", 5)],
    tables=[
        ("subjects", "subject_id INT pk", "subject_name STRING"),
        ("learners", "learner_id INT pk", "full_name STRING"),
        ("instructors", "instructor_id INT pk", "subject_id INT > subjects.subject_id", "full_name STRING"),
        ("learner_assignments", "learner_id INT pk > learners.learner_id", "instructor_id INT pk > instructors.instructor_id", "assigned_on DATE"),
    ],
)

M(
    slug="rel-joint-accounts",
    level="Medium",
    topic="Relationships",
    domain="banking",
    tags=["bridge-table", "effective-dating", "banking"],
    title=("Tài khoản đồng sở hữu theo thời gian", "Joint Account Ownership over Time"),
    summary=(
        "Bảng cầu nối người – tài khoản có ngày hiệu lực, để phân tích số dư theo chủ sở hữu mà không nhân đôi tổng.",
        "A person–account bridge with validity dates, so balances can be analysed by holder without doubling totals.",
    ),
    points=["Quan hệ nhiều–nhiều có thời gian", "Tránh đếm trùng qua bảng cầu nối", "Tỷ lệ sở hữu"],
    intro=(
        "Một ngân hàng có tài khoản đứng tên một người và tài khoản đồng sở hữu (vợ chồng, đối tác). Chủ sở hữu "
        "có thể được thêm hoặc rút tên khỏi tài khoản theo thời gian. Số dư được chụp cuối mỗi ngày theo tài khoản.\n\n"
        "Báo cáo cần cả 'tổng tiền gửi toàn ngân hàng' (không được đếm trùng tài khoản chung) và 'tiền gửi của một "
        "khách hàng' (gồm phần của họ trong tài khoản chung).",
        "A bank has single-holder accounts and joint accounts (spouses, partners). Holders can be added to or "
        "removed from an account over time. Balances are captured at the end of each day per account.\n\nReports "
        "need both 'total bank deposits' (joint accounts must not be counted twice) and 'one customer's deposits' "
        "(including their share of joint accounts).",
    ),
    requirements=[
        ("Bảng **tham gia tài khoản** (người, tài khoản, vai trò, tỷ lệ, valid_from, valid_to)", "An **account participation** table (person, account, role, share, valid_from, valid_to)"),
        ("**Ảnh chụp số dư** theo tài khoản và ngày, không theo người", "**Balance snapshots** per account and day, not per person"),
        ("Các khoảng hiệu lực của cùng một cặp người – tài khoản không chồng nhau", "Validity ranges of one person–account pair do not overlap"),
    ],
    questions=[
        ("bq1", "Tổng số dư toàn ngân hàng ngày cuối tháng", "Total bank balance at month end", ["balance_snapshots.balance", "balance_snapshots.balance_date"]),
        ("bq2", "Số dư thuộc về một khách hàng theo tỷ lệ sở hữu tại một ngày", "A customer's share of balances on a date", ["account_holders.share_pct", "account_holders.valid_from", "account_holders.valid_to"]),
        ("bq3", "Những ai là chủ sở hữu của một tài khoản vào ngày đã cho", "Who held an account on a given date", ["account_holders.person_id", "account_holders.account_id"]),
        ("bq4", "Số tài khoản chung đang hoạt động", "Active joint accounts", ["account_holders.role", "accounts.opened_on"]),
    ],
    constraints=[
        ("Số dư thuộc tài khoản; tỷ lệ sở hữu thuộc bảng cầu nối", "The balance belongs to the account; the share belongs to the bridge"),
        ("Tổng tỷ lệ của các chủ tại một thời điểm là 100%", "Holders' shares at any moment add up to 100%"),
        ("Rút tên thì đóng khoảng hiệu lực, không xóa dòng", "Removing a holder closes the validity range; the row is not deleted"),
    ],
    hints=[
        ("Join số dư với bảng cầu nối rồi SUM sẽ đếm tài khoản chung hai lần; tổng toàn ngân hàng tính trên balance_snapshots một mình.", "Joining balances to the bridge and summing counts a joint account twice; the bank total is computed on balance_snapshots alone."),
        ("Phần của một người = balance × share_pct, với dòng cầu nối có hiệu lực vào ngày của ảnh chụp.", "A person's part = balance × share_pct, using the bridge row valid on the snapshot date."),
        ("Khoảng nửa mở [valid_from, valid_to) giúp kiểm tra không chồng nhau dễ hơn.", "Half-open [valid_from, valid_to) ranges make the no-overlap check easier."),
    ],
    alternatives=[
        ("Cột holder1, holder2 trên tài khoản", "holder1, holder2 on the account", "Lưu tối đa hai chủ ngay trên bảng tài khoản", "Store up to two holders on the account", "Không có lịch sử, không có tỷ lệ, và tài khoản ba chủ không vừa", "No history, no shares, and a three-holder account does not fit", False),
        ("Số dư chia sẵn theo người", "Balances pre-split per person", "Lưu ảnh chụp theo (người, tài khoản)", "Snapshot per (person, account)", "Đọc phần của từng người nhanh, nhưng tổng ngân hàng phải khử trùng và tỷ lệ đổi thì phải tính lại lịch sử", "Fast per-person reads, but bank totals need deduplication and a share change forces history to be recomputed", True),
    ],
    editorial=(
        "Quan hệ người – tài khoản là nhiều–nhiều **có thời gian**: `account_holders(person_id, account_id, role, "
        "share_pct, valid_from, valid_to)`.\n\n### Đặt measure ở đúng grain\n\n`balance_snapshots` giữ số dư theo "
        "(tài khoản, ngày). Tổng ngân hàng cộng thẳng bảng này. Câu hỏi theo khách hàng đi qua bảng cầu nối và nhân "
        "với `share_pct` (bridge có trọng số), nên tổng phần của mọi chủ bằng đúng số dư tài khoản.\n\n### Lịch sử\n\n"
        "Thêm hay rút tên là đóng/mở khoảng hiệu lực; chọn dòng cầu nối bằng `valid_from <= ngày < valid_to`.",
        "Person–account is a many-to-many **with time**: `account_holders(person_id, account_id, role, "
        "share_pct, valid_from, valid_to)`.\n\n### Measures at the right grain\n\n`balance_snapshots` holds the "
        "balance per (account, day). The bank total sums this table directly. Per-customer questions go through "
        "the bridge and multiply by `share_pct` (a weighted bridge), so all holders' parts add up to exactly the "
        "account balance.\n\n### History\n\nAdding or removing a holder closes or opens a validity range; pick "
        "bridge rows with `valid_from <= day < valid_to`.",
    ),
    entities=[
        ("account_holders", "Cầu nối người – tài khoản có vai trò, tỷ lệ và ngày hiệu lực", "Person–account bridge with role, share and validity", ["account_participation", "account_owners", "holders", "account_parties"], ["share_pct", "valid_from", "valid_to", "role"], 2),
        ("balance_snapshots", "Số dư cuối ngày theo tài khoản", "End-of-day balance per account", ["balances", "daily_balances", "account_balances"], ["balance", "balance_date"], 1),
        ("accounts", "Tài khoản", "Accounts", ["account", "bank_accounts"], ["account_number"], 0),
        ("persons", "Khách hàng (người)", "Customers (people)", ["people", "customers", "person", "parties"], ["full_name"], 0),
    ],
    relationships=[
        ("account_holders", "accounts", "N:1", "Một tài khoản có nhiều chủ theo thời gian", "An account has many holders over time"),
        ("account_holders", "persons", "N:1", "Một người có thể là chủ nhiều tài khoản", "A person can hold many accounts"),
        ("balance_snapshots", "accounts", "N:1", "Số dư theo tài khoản", "Balances are per account"),
    ],
    anti=[
        ("sum_through_bridge", "Không cộng số dư qua bảng cầu nối khi tính tổng ngân hàng", "Do not sum balances through the bridge for bank totals", "error"),
        ("delete_on_removal", "Rút tên không được xóa dòng tham gia", "Removing a holder must not delete the participation row", "error"),
    ],
    bonus=[("share_check", "Có kiểm tra tổng tỷ lệ = 100% tại mọi thời điểm", "Checks that shares add up to 100% at every moment", 5)],
    tables=[
        ("persons", "person_id INT pk", "full_name STRING", "id_number STRING"),
        ("accounts", "account_id INT pk", "account_number STRING", "product STRING", "opened_on DATE"),
        ("account_holders", "holder_id INT pk", "person_id INT > persons.person_id", "account_id INT > accounts.account_id", "role STRING", "share_pct DOUBLE", "valid_from DATE", "valid_to DATE"),
        ("balance_snapshots", "snapshot_id INT pk", "account_id INT > accounts.account_id", "balance_date DATE", "balance DOUBLE"),
    ],
)

M(
    slug="rel-care-teams",
    level="Medium",
    topic="Relationships",
    domain="healthcare",
    tags=["association-entity", "roles", "healthcare"],
    title=("Nhóm chăm sóc trong một đợt điều trị", "Care Teams within an Encounter"),
    summary=(
        "Nhiều bác sĩ, điều dưỡng với các vai trò khác nhau trong một đợt nằm viện, và vai trò thay đổi trong lúc điều trị.",
        "Several clinicians in different roles during one hospital stay, with roles changing during the stay.",
    ),
    points=["Bảng kết hợp có vai trò", "Khoảng tham gia trong một đợt điều trị", "Danh mục vai trò"],
    intro=(
        "Mỗi đợt điều trị nội trú (encounter) của bệnh nhân có một nhóm chăm sóc: bác sĩ điều trị chính, bác sĩ hội "
        "chẩn, điều dưỡng phụ trách... Một người có thể giữ hai vai trò; bác sĩ chính có thể được thay giữa chừng.\n\n"
        "Bệnh viện cần biết ai chịu trách nhiệm chính tại bất kỳ thời điểm nào và khối lượng công việc của mỗi người.",
        "Each inpatient stay (encounter) has a care team: attending physician, consultants, the responsible "
        "nurse... One person may hold two roles; the attending may be replaced midway.\n\nThe hospital needs to "
        "know who was responsible at any moment and each clinician's workload.",
    ),
    requirements=[
        ("Bảng **tham gia nhóm** (encounter, nhân viên y tế, vai trò, từ lúc, đến lúc)", "A **team participation** table (encounter, clinician, role, from, to)"),
        ("Danh mục **vai trò chăm sóc**", "A **care roles** list"),
        ("Encounter thuộc về bệnh nhân", "Encounters belong to patients"),
    ],
    questions=[
        ("bq1", "Bác sĩ điều trị chính của một encounter tại một thời điểm", "An encounter's attending at a given moment", ["care_team_members.role_id", "care_team_members.started_at", "care_team_members.ended_at"]),
        ("bq2", "Số encounter mỗi bác sĩ tham gia theo vai trò trong tháng", "Encounters per clinician by role in a month", ["care_team_members.clinician_id", "care_roles.role_name"]),
        ("bq3", "Toàn bộ nhóm chăm sóc của một đợt điều trị", "The whole care team of a stay", ["care_team_members.encounter_id"]),
    ],
    constraints=[
        ("Một người có thể có nhiều vai trò trong cùng encounter", "One person may hold several roles in the same encounter"),
        ("Thay người là đóng một dòng và mở dòng mới", "A replacement closes one row and opens another"),
    ],
    hints=[
        ("Quan hệ ba chiều encounter × clinician × role: bảng kết hợp có ba khóa ngoại.", "A three-way relationship encounter × clinician × role: the association has three foreign keys."),
        ("Thời gian tham gia nằm trong encounter, nên ended_at có thể NULL khi còn đang điều trị.", "Participation time lies inside the encounter; ended_at may be NULL while the stay continues."),
    ],
    alternatives=[
        ("Cột attending_id trên encounter", "attending_id on the encounter", "Lưu bác sĩ chính ngay trên encounter", "Store the attending on the encounter", "Đơn giản nhưng mất lịch sử thay người và không có các vai trò khác", "Simple, but loses replacements and every other role", False),
    ],
    editorial=(
        "`care_team_members(member_id, encounter_id, clinician_id, role_id, started_at, ended_at)` là một thực thể "
        "kết hợp ba chiều. Vai trò là một bảng danh mục (`care_roles`) để báo cáo và quy tắc (mỗi encounter một bác sĩ "
        "chính tại mỗi thời điểm) dùng chung một tập giá trị.\n\nThay bác sĩ chính: đóng `ended_at` dòng cũ, thêm dòng "
        "mới. 'Ai phụ trách lúc 3 giờ sáng' là dòng có vai trò attending và `started_at <= t < COALESCE(ended_at, ∞)`.",
        "`care_team_members(member_id, encounter_id, clinician_id, role_id, started_at, ended_at)` is a three-way "
        "associative entity. The role is a lookup table (`care_roles`) so that reports and rules (one attending per "
        "encounter at any moment) share one value set.\n\nReplacing the attending closes the old row's `ended_at` "
        "and adds a new row. 'Who was in charge at 3 a.m.' is the attending row with `started_at <= t < "
        "COALESCE(ended_at, ∞)`.",
    ),
    entities=[
        ("care_team_members", "Một người, một vai trò, một khoảng thời gian trong encounter", "One clinician, one role, one time span in an encounter", ["care_team", "team_participation", "encounter_staff", "team_members"], ["started_at", "ended_at"], 3),
        ("encounters", "Đợt điều trị", "Hospital stays", ["encounter", "admissions", "stays", "visits"], ["admitted_at"], 1),
        ("clinicians", "Nhân viên y tế", "Clinicians", ["clinician", "staff", "providers", "doctors"], ["full_name"], 0),
        ("care_roles", "Danh mục vai trò chăm sóc", "Care role lookup", ["roles", "care_role", "team_roles"], ["role_name"], 0),
        ("patients", "Bệnh nhân", "Patients", ["patient"], ["full_name"], 0),
    ],
    relationships=[
        ("care_team_members", "encounters", "N:1", "Một encounter có nhiều thành viên nhóm", "An encounter has many team members"),
        ("care_team_members", "clinicians", "N:1", "Một người tham gia nhiều nhóm", "A clinician joins many teams"),
        ("care_team_members", "care_roles", "N:1", "Mỗi dòng có một vai trò", "Each row has one role"),
        ("encounters", "patients", "N:1", "Mỗi encounter của một bệnh nhân", "Each encounter is for one patient"),
    ],
    anti=[("role_columns", "Không có cột attending_id, nurse_id... trên encounter", "No attending_id, nurse_id... columns on the encounter", "warning")],
    bonus=[("handover_note", "Ghi chú bàn giao khi đổi người", "A handover note when someone is replaced", 5)],
    tables=[
        ("patients", "patient_id INT pk", "full_name STRING"),
        ("encounters", "encounter_id INT pk", "patient_id INT > patients.patient_id", "admitted_at TIMESTAMP", "discharged_at TIMESTAMP", "ward STRING"),
        ("clinicians", "clinician_id INT pk", "full_name STRING", "profession STRING"),
        ("care_roles", "role_id INT pk", "role_name STRING"),
        ("care_team_members", "member_id INT pk", "encounter_id INT > encounters.encounter_id", "clinician_id INT > clinicians.clinician_id", "role_id INT > care_roles.role_id", "started_at TIMESTAMP", "ended_at TIMESTAMP", "handover_note STRING"),
    ],
)

M(
    slug="rel-moderation-targets",
    level="Medium",
    topic="Relationships",
    domain="gaming",
    tags=["polymorphic", "supertype", "gaming"],
    title=("Báo cáo vi phạm nhắm vào nhiều loại đối tượng", "Moderation Cases with Many Target Types"),
    summary=(
        "Một vụ kiểm duyệt có thể nhắm vào người chơi, guild hoặc trận đấu: dùng supertype chung để khóa ngoại vẫn được kiểm tra.",
        "A moderation case may target a player, a guild or a match: use a shared supertype so foreign keys are still enforced.",
    ),
    points=["Liên kết đa hình có kiểm tra khóa ngoại", "Supertype/subtype", "Giữ danh tính tối thiểu khi đối tượng bị xóa"],
    intro=(
        "Đội kiểm duyệt của một game nhận báo cáo về người chơi gian lận, guild có tên phản cảm, hay trận đấu bị "
        "dàn xếp. Một vụ việc có thể liên quan nhiều đối tượng (hai người chơi và trận đấu của họ).\n\nCách "
        "`target_type + target_id` hiện tại không có khóa ngoại: id rác lọt vào, và khi một guild bị xóa thì vụ việc "
        "trỏ vào hư không.",
        "A game's moderation team gets reports about cheating players, guilds with offensive names, or fixed "
        "matches. One case may involve several targets (two players and their match).\n\nThe current `target_type "
        "+ target_id` design has no foreign key: garbage ids get in, and when a guild is deleted, its cases point "
        "at nothing.",
    ),
    requirements=[
        ("Bảng **supertype** `moderation_targets` có một dòng cho mỗi đối tượng có thể bị báo cáo", "A **supertype** table `moderation_targets` with one row per reportable object"),
        ("Người chơi, guild, trận đấu trỏ tới supertype của chúng", "Players, guilds and matches point at their supertype row"),
        ("Bảng nối **vụ việc – đối tượng** có khóa ngoại thật", "A **case–target** junction with real foreign keys"),
        ("Đối tượng bị xóa vẫn giữ một danh tính tối thiểu để audit", "Deleted objects keep a minimal identity for audit"),
    ],
    questions=[
        ("bq1", "Mọi vụ việc liên quan một người chơi", "Every case involving a player", ["case_targets.target_id", "players.target_id"]),
        ("bq2", "Số vụ việc theo loại đối tượng", "Cases by target type", ["moderation_targets.target_type"]),
        ("bq3", "Vụ việc về đối tượng đã bị xóa", "Cases about deleted objects", ["moderation_targets.deleted_at"]),
        ("bq4", "Thời gian xử lý trung bình theo người kiểm duyệt", "Average handling time by moderator", ["moderation_cases.opened_at", "moderation_cases.closed_at", "moderation_cases.moderator_id"]),
    ],
    constraints=[
        ("Không dùng cặp target_type/target_id không khóa ngoại", "No target_type/target_id pair without a foreign key"),
        ("Một vụ việc có một hoặc nhiều đối tượng", "A case has one or more targets"),
    ],
    hints=[
        ("Supertype: mỗi player/guild/match có một dòng moderation_targets; khóa chính của chúng đồng thời là khóa ngoại tới đó.", "Supertype: every player/guild/match has a moderation_targets row; their primary key is also a foreign key to it."),
        ("case_targets(case_id, target_id) giờ trỏ vào một bảng duy nhất, nên khóa ngoại được kiểm tra.", "case_targets(case_id, target_id) now points at one table, so the foreign key is enforced."),
        ("Xóa mềm: giữ dòng supertype với deleted_at và tên hiển thị cuối cùng.", "Soft delete: keep the supertype row with deleted_at and the last display name."),
    ],
    alternatives=[
        ("Bảng nối theo từng loại", "One junction per type", "case_players, case_guilds, case_matches", "case_players, case_guilds, case_matches", "Có khóa ngoại thật, nhưng truy vấn 'mọi đối tượng của vụ việc' phải UNION và thêm loại mới phải thêm bảng", "Real foreign keys, but 'all targets of a case' needs a UNION and a new type needs a new table", True),
        ("Đa hình không khóa ngoại", "Polymorphic without foreign keys", "target_type + target_id", "target_type + target_id", "Linh hoạt nhưng không bảo đảm toàn vẹn", "Flexible but without integrity", False),
    ],
    editorial=(
        "Liên kết đa hình kiểu `target_type + target_id` không kiểm tra được khóa ngoại. Cách khắc phục là một "
        "**supertype**: `moderation_targets(target_id, target_type, display_name, deleted_at)`. `players`, `guilds`, "
        "`matches` dùng `target_id` làm khóa chính và cũng là khóa ngoại tới supertype.\n\n`case_targets(case_id, "
        "target_id)` trỏ vào một bảng duy nhất, nên database bảo đảm mọi vụ việc nhắm vào thứ có thật. Khi xóa một "
        "guild, dòng supertype được giữ với `deleted_at`, nên audit vẫn đọc được tên.",
        "A `target_type + target_id` polymorphic link cannot enforce a foreign key. The fix is a **supertype**: "
        "`moderation_targets(target_id, target_type, display_name, deleted_at)`. `players`, `guilds` and `matches` "
        "use `target_id` as their primary key, which is also a foreign key to the supertype.\n\n`case_targets(case_id, "
        "target_id)` points at a single table, so the database guarantees every case targets something real. When "
        "a guild is deleted, its supertype row stays with `deleted_at`, so the audit can still read its name.",
    ),
    entities=[
        ("moderation_targets", "Supertype: mọi đối tượng có thể bị báo cáo", "Supertype: every reportable object", ["targets", "reportable_entities", "moderation_target"], ["target_type", "deleted_at"], 0),
        ("case_targets", "Nối vụ việc với đối tượng", "Links cases to targets", ["case_target", "moderation_case_targets"], ["case_id", "target_id"], 2),
        ("moderation_cases", "Vụ việc kiểm duyệt", "Moderation cases", ["cases", "reports", "moderation_case"], ["opened_at", "status"], 0),
        ("players", "Người chơi (subtype)", "Players (subtype)", ["player", "users"], ["target_id"], 1),
        ("guilds", "Guild (subtype)", "Guilds (subtype)", ["guild", "clans", "teams"], ["target_id"], 1),
        ("matches", "Trận đấu (subtype)", "Matches (subtype)", ["match", "games"], ["target_id"], 1),
    ],
    relationships=[
        ("case_targets", "moderation_cases", "N:1", "Một vụ việc có nhiều đối tượng", "A case has many targets"),
        ("case_targets", "moderation_targets", "N:1", "Mỗi dòng nối trỏ tới một đối tượng có thật", "Each link points at a real target"),
        ("players", "moderation_targets", "1:1", "Người chơi là một loại đối tượng", "A player is a kind of target"),
        ("guilds", "moderation_targets", "1:1", "Guild là một loại đối tượng", "A guild is a kind of target"),
        ("matches", "moderation_targets", "1:1", "Trận đấu là một loại đối tượng", "A match is a kind of target"),
    ],
    anti=[("type_id_pair", "Không dùng target_type + target_id không khóa ngoại", "No target_type + target_id without a foreign key", "error")],
    bonus=[("moderator_table", "Có bảng người kiểm duyệt", "A moderators table", 5)],
    tables=[
        ("moderation_targets", "target_id INT pk", "target_type STRING", "display_name STRING", "deleted_at TIMESTAMP"),
        ("players", "target_id INT pk > moderation_targets.target_id", "player_handle STRING", "level INT"),
        ("guilds", "target_id INT pk > moderation_targets.target_id", "guild_name STRING"),
        ("matches", "target_id INT pk > moderation_targets.target_id", "played_at TIMESTAMP", "mode STRING"),
        ("moderators", "moderator_id INT pk", "full_name STRING"),
        ("moderation_cases", "case_id INT pk", "moderator_id INT > moderators.moderator_id", "reason STRING", "status STRING", "opened_at TIMESTAMP", "closed_at TIMESTAMP"),
        ("case_targets", "case_id INT pk > moderation_cases.case_id", "target_id INT pk > moderation_targets.target_id"),
    ],
)

M(
    slug="rel-royalty-splits",
    level="Hard",
    topic="Relationships",
    domain="streaming",
    tags=["weighted-bridge", "versioning", "streaming"],
    title=("Chia tiền bản quyền theo hợp đồng thay đổi", "Royalty Splits under Changing Contracts"),
    summary=(
        "Bridge có trọng số và phiên bản: mỗi lượt nghe được chia cho các chủ quyền theo tỷ lệ của hợp đồng đang hiệu lực lúc nghe.",
        "A versioned weighted bridge: each play is split among rights holders by the shares of the contract in force when it was played.",
    ),
    points=["Bridge có trọng số", "Phiên bản tỷ lệ có ngày hiệu lực", "Fact nguyên tử không bị nhân đôi"],
    intro=(
        "Một nền tảng nghe nhạc trả tiền bản quyền cho mỗi bản ghi. Một bản ghi có nhiều chủ quyền (ca sĩ, nhạc sĩ, "
        "hãng đĩa) với tỷ lệ chia theo hợp đồng. Hợp đồng được ký lại: từ tháng 7 hãng đĩa nhận 50% thay vì 60%.\n\n"
        "Lượt nghe tháng 6 phải chia theo tỷ lệ cũ, lượt nghe tháng 7 theo tỷ lệ mới, và báo cáo tổng lượt nghe không "
        "được nhân lên theo số chủ quyền.",
        "A music platform pays royalties per recording. A recording has several rights holders (artist, "
        "songwriter, label) with shares set by contract. Contracts get renegotiated: from July the label gets 50% "
        "instead of 60%.\n\nJune plays must be split with the old shares, July plays with the new ones, and total "
        "play counts must not be multiplied by the number of holders.",
    ),
    requirements=[
        ("**Fact lượt nghe** nguyên tử: một dòng mỗi lượt nghe một bản ghi", "An atomic **play fact**: one row per play of a recording"),
        ("Bảng **phiên bản phân chia**: (bản ghi, hợp đồng, valid_from, valid_to)", "An **allocation version** table: (recording, contract, valid_from, valid_to)"),
        ("Bảng **tỷ lệ**: (phiên bản, chủ quyền, share) với tổng share = 1", "A **share** table: (version, holder, share) with shares adding up to 1"),
    ],
    questions=[
        ("bq1", "Doanh thu bản quyền của một chủ quyền theo tháng", "A holder's royalties by month", ["allocation_shares.share", "fact_plays.revenue", "fact_plays.played_at"]),
        ("bq2", "Tổng lượt nghe của một bản ghi (không nhân đôi)", "Total plays of a recording (not multiplied)", ["fact_plays.recording_id"]),
        ("bq3", "Tỷ lệ chia đang hiệu lực vào một ngày", "The shares in force on a date", ["allocation_versions.valid_from", "allocation_versions.valid_to"]),
        ("bq4", "Hợp đồng nào quy định một phiên bản chia", "Which contract set an allocation version", ["allocation_versions.contract_id"]),
    ],
    constraints=[
        ("Các phiên bản của một bản ghi không chồng thời gian", "A recording's versions do not overlap in time"),
        ("Tổng share của một phiên bản là 1", "A version's shares add up to 1"),
        ("Không sửa phiên bản cũ khi ký lại; thêm phiên bản mới", "Renegotiation adds a version; old ones are not edited"),
    ],
    hints=[
        ("Đừng gắn chủ quyền vào fact: một lượt nghe vẫn là một dòng.", "Do not attach holders to the fact: a play stays one row."),
        ("Doanh thu của chủ quyền = SUM(play.revenue × share) với phiên bản có valid_from <= played_at < valid_to.", "A holder's revenue = SUM(play.revenue × share) using the version with valid_from <= played_at < valid_to."),
        ("Tách phiên bản (thời gian, hợp đồng) khỏi các dòng tỷ lệ (ai, bao nhiêu).", "Separate the version (time, contract) from the share rows (who, how much)."),
    ],
    alternatives=[
        ("Fact theo chủ quyền", "A fact per holder", "Mỗi lượt nghe nhân thành một dòng cho mỗi chủ quyền, revenue đã chia", "Each play becomes one row per holder, revenue already split", "Tính tiền nhanh, nhưng đếm lượt nghe phải khử trùng và đổi tỷ lệ phải tính lại fact", "Fast payouts, but counting plays needs deduplication and a share change means recomputing the fact", True),
        ("Tỷ lệ không phiên bản", "Unversioned shares", "Một bảng tỷ lệ hiện tại, ghi đè khi ký lại", "One current share table, overwritten on renegotiation", "Lượt nghe cũ bị chia theo tỷ lệ mới: sai về tiền", "Old plays get split with new shares: wrong money", False),
    ],
    editorial=(
        "`fact_plays` giữ grain nguyên tử. Tiền được chia qua một **bridge có trọng số và phiên bản**:\n\n- "
        "`allocation_versions(version_id, recording_id, contract_id, valid_from, valid_to)`\n- "
        "`allocation_shares(version_id, holder_id, share)` với tổng share = 1\n\n### Tính tiền\n\nJoin lượt nghe với "
        "phiên bản có hiệu lực tại `played_at`, rồi với các dòng share; `SUM(revenue × share)` theo chủ quyền. Vì tổng "
        "share = 1, tổng tiền mọi chủ quyền bằng đúng tổng doanh thu.\n\n### Đếm lượt nghe\n\nĐếm trên `fact_plays` "
        "một mình. Đi qua bridge mà không nhân trọng số sẽ nhân số lượt nghe lên theo số chủ quyền.",
        "`fact_plays` keeps the atomic grain. Money is split through a **versioned weighted bridge**:\n\n- "
        "`allocation_versions(version_id, recording_id, contract_id, valid_from, valid_to)`\n- "
        "`allocation_shares(version_id, holder_id, share)` with shares adding up to 1\n\n### Payouts\n\nJoin each "
        "play to the version in force at `played_at`, then to its share rows; `SUM(revenue × share)` per holder. "
        "Because shares add up to 1, all holders' money equals total revenue.\n\n### Counting plays\n\nCount on "
        "`fact_plays` alone. Going through the bridge without the weights multiplies plays by the number of holders.",
    ),
    entities=[
        ("fact_plays", "Một lượt nghe một bản ghi", "One play of a recording", ["plays", "play_events", "streams", "fact_streams"], ["played_at", "revenue"], 1),
        ("allocation_versions", "Phiên bản phân chia theo thời gian và hợp đồng", "Allocation versions by time and contract", ["allocation_version", "split_versions", "royalty_versions"], ["valid_from", "valid_to"], 2),
        ("allocation_shares", "Tỷ lệ của từng chủ quyền trong một phiên bản", "Each holder's share in a version", ["shares", "royalty_shares", "split_shares"], ["share"], 2),
        ("rights_holders", "Chủ quyền", "Rights holders", ["holders", "rights_holder", "payees"], ["holder_name"], 0),
        ("recordings", "Bản ghi", "Recordings", ["recording", "tracks", "songs"], ["title"], 0),
        ("contracts", "Hợp đồng", "Contracts", ["contract", "agreements"], ["signed_on"], 0),
    ],
    relationships=[
        ("fact_plays", "recordings", "N:1", "Mỗi lượt nghe một bản ghi", "Each play is of one recording"),
        ("allocation_versions", "recordings", "N:1", "Một bản ghi có nhiều phiên bản phân chia", "A recording has many allocation versions"),
        ("allocation_versions", "contracts", "N:1", "Mỗi phiên bản do một hợp đồng quy định", "Each version is set by one contract"),
        ("allocation_shares", "allocation_versions", "N:1", "Một phiên bản có nhiều dòng tỷ lệ", "A version has many share rows"),
        ("allocation_shares", "rights_holders", "N:1", "Mỗi dòng tỷ lệ của một chủ quyền", "Each share row is for one holder"),
    ],
    anti=[
        ("holders_on_fact", "Không gắn chủ quyền vào fact lượt nghe", "Do not attach holders to the play fact", "warning"),
        ("overwrite_shares", "Không ghi đè tỷ lệ khi ký lại hợp đồng", "Do not overwrite shares on renegotiation", "error"),
    ],
    bonus=[("share_sum_check", "Kiểm tra tổng share = 1 mỗi phiên bản", "Checks shares add up to 1 per version", 5), ("territory", "Tỷ lệ theo lãnh thổ", "Shares by territory", 5)],
    tables=[
        ("recordings", "recording_id INT pk", "title STRING", "isrc STRING"),
        ("rights_holders", "holder_id INT pk", "holder_name STRING", "holder_type STRING"),
        ("contracts", "contract_id INT pk", "signed_on DATE", "reference STRING"),
        ("allocation_versions", "version_id INT pk", "recording_id INT > recordings.recording_id", "contract_id INT > contracts.contract_id", "valid_from DATE", "valid_to DATE"),
        ("allocation_shares", "version_id INT pk > allocation_versions.version_id", "holder_id INT pk > rights_holders.holder_id", "share DOUBLE"),
        ("fact_plays", "play_id INT pk", "recording_id INT > recordings.recording_id", "played_at TIMESTAMP", "listener_country STRING", "revenue DOUBLE"),
    ],
)

M(
    slug="rel-codeshare-flights",
    level="Medium",
    topic="Relationships",
    domain="airlines",
    tags=["alias", "effective-dating", "airlines"],
    title=("Chuyến bay liên danh không bị đếm trùng", "Codeshares Without Double Counting"),
    summary=(
        "Một chuyến khai thác thực, nhiều số hiệu bán vé: tách dịch vụ khai thác khỏi các số hiệu marketing có ngày hiệu lực.",
        "One operated flight, many sold flight numbers: separate the operating service from dated marketing aliases.",
    ),
    points=["Thực thể chính và các alias", "Đếm chuyến bay và hành khách đúng một lần", "Thỏa thuận có ngày hiệu lực"],
    intro=(
        "Chuyến VN123 HAN → SGN do Vietnam Airlines khai thác, nhưng cũng được bán dưới số hiệu JL5123 và AF9123. "
        "Hành khách mua vé với bất kỳ số hiệu nào, nhưng chỉ có một tàu bay cất cánh.\n\nBáo cáo đang đếm ba chuyến và "
        "chia hành khách vào ba nơi.",
        "Flight VN123 HAN → SGN is operated by Vietnam Airlines but also sold as JL5123 and AF9123. Passengers buy "
        "under any of those numbers, yet only one aircraft takes off.\n\nReports currently count three flights and "
        "spread passengers over three places.",
    ),
    requirements=[
        ("**Dịch vụ khai thác** (hãng khai thác, số hiệu khai thác)", "An **operating service** (operating carrier and number)"),
        ("**Số hiệu marketing** trỏ tới dịch vụ khai thác, có ngày hiệu lực theo **thỏa thuận liên danh**", "**Marketing numbers** pointing at the operating service, dated by a **codeshare agreement**"),
        ("**Chuyến bay thực tế** theo ngày gắn với dịch vụ khai thác; vé ghi số hiệu đã bán", "**Flight occurrences** by date tied to the operating service; tickets record the number sold"),
    ],
    questions=[
        ("bq1", "Số chuyến cất cánh thực tế mỗi ngày", "Actual departures per day", ["flight_occurrences.departure_date", "flight_occurrences.operating_service_id"]),
        ("bq2", "Hành khách của một chuyến, bất kể số hiệu đã mua", "Passengers of a flight whatever number they bought", ["tickets.occurrence_id"]),
        ("bq3", "Doanh thu theo hãng marketing", "Revenue by marketing carrier", ["tickets.marketing_service_id", "marketing_services.carrier_code"]),
        ("bq4", "Thỏa thuận liên danh nào hiệu lực vào một ngày", "Which codeshare agreements were in force on a date", ["codeshare_agreements.valid_from", "codeshare_agreements.valid_to"]),
    ],
    constraints=[("Một chuyến thực tế chỉ là một dòng", "One physical flight is one row"), ("Số hiệu marketing có thể đổi theo thời gian", "Marketing numbers can change over time")],
    hints=[
        ("Đếm chuyến trên flight_occurrences, không trên số hiệu.", "Count flights on flight_occurrences, not on flight numbers."),
        ("Vé trỏ tới chuyến thực tế và lưu số hiệu marketing đã bán.", "A ticket points at the occurrence and records the marketing number sold."),
    ],
    alternatives=[
        ("Mỗi số hiệu là một chuyến", "Every number is a flight", "Ba dòng cho VN123, JL5123, AF9123", "Three rows for VN123, JL5123, AF9123", "Sai số chuyến, sai tải trọng, sai số hành khách mỗi tàu bay", "Wrong flight counts, wrong loads, wrong passengers per aircraft", False),
    ],
    editorial=(
        "Tách **danh tính khai thác** khỏi **tên bán hàng**. `operating_services` là chuyến bay theo lịch do một hãng "
        "khai thác; `marketing_services` là các số hiệu bán vé, mỗi số hiệu trỏ tới một dịch vụ khai thác và thuộc một "
        "`codeshare_agreements` có `valid_from`/`valid_to`.\n\n`flight_occurrences` (một dòng mỗi lần cất cánh) gắn với "
        "dịch vụ khai thác, nên số chuyến luôn đúng. `tickets` trỏ tới occurrence và ghi `marketing_service_id` đã bán, "
        "nên doanh thu theo hãng marketing vẫn tính được mà không nhân đôi hành khách.",
        "Separate the **operating identity** from the **selling names**. `operating_services` is the scheduled "
        "flight run by one carrier; `marketing_services` are the numbers sold, each pointing at an operating service "
        "and belonging to a `codeshare_agreements` row with `valid_from`/`valid_to`.\n\n`flight_occurrences` (one row "
        "per departure) hangs off the operating service, so flight counts are always right. `tickets` point at the "
        "occurrence and record the `marketing_service_id` sold, so revenue by marketing carrier works without "
        "double-counting passengers.",
    ),
    entities=[
        ("operating_services", "Dịch vụ do hãng khai thác vận hành", "The service run by the operating carrier", ["operating_service", "operated_flights", "services"], ["flight_number"], 1),
        ("marketing_services", "Số hiệu marketing trỏ tới dịch vụ khai thác", "Marketing numbers pointing at the operating service", ["marketing_service", "codeshare_numbers", "marketing_flights"], ["carrier_code", "flight_number"], 2),
        ("codeshare_agreements", "Thỏa thuận liên danh có ngày hiệu lực", "Dated codeshare agreements", ["agreements", "codeshares"], ["valid_from", "valid_to"], 0),
        ("flight_occurrences", "Một lần cất cánh thực tế", "One actual departure", ["occurrences", "flight_instances", "departures"], ["departure_date"], 1),
        ("tickets", "Vé, trỏ tới chuyến thực tế và số hiệu đã bán", "Tickets, pointing at the occurrence and the number sold", ["ticket", "bookings", "coupons"], ["fare"], 2),
    ],
    relationships=[
        ("marketing_services", "operating_services", "N:1", "Nhiều số hiệu bán cho một dịch vụ khai thác", "Many sold numbers for one operating service"),
        ("marketing_services", "codeshare_agreements", "N:1", "Mỗi số hiệu thuộc một thỏa thuận", "Each number belongs to one agreement"),
        ("flight_occurrences", "operating_services", "N:1", "Chuyến thực tế của một dịch vụ khai thác", "Occurrences of one operating service"),
        ("tickets", "flight_occurrences", "N:1", "Vé cho một chuyến thực tế", "A ticket is for one occurrence"),
    ],
    anti=[("count_by_number", "Không coi mỗi số hiệu là một chuyến bay", "Do not treat every number as a flight", "error")],
    bonus=[("airlines_table", "Có bảng hãng bay cho hãng khai thác và hãng marketing", "An airlines table for operating and marketing carriers", 5)],
    tables=[
        ("airlines", "carrier_code STRING pk", "airline_name STRING"),
        ("operating_services", "operating_service_id INT pk", "carrier_code STRING > airlines.carrier_code", "flight_number STRING", "origin STRING", "destination STRING"),
        ("codeshare_agreements", "agreement_id INT pk", "partner_code STRING > airlines.carrier_code", "valid_from DATE", "valid_to DATE"),
        ("marketing_services", "marketing_service_id INT pk", "operating_service_id INT > operating_services.operating_service_id", "agreement_id INT > codeshare_agreements.agreement_id", "carrier_code STRING", "flight_number STRING"),
        ("flight_occurrences", "occurrence_id INT pk", "operating_service_id INT > operating_services.operating_service_id", "departure_date DATE", "aircraft_registration STRING"),
        ("tickets", "ticket_id INT pk", "occurrence_id INT > flight_occurrences.occurrence_id", "marketing_service_id INT > marketing_services.marketing_service_id", "fare DOUBLE"),
    ],
)

M(
    slug="rel-listing-agents",
    level="Medium",
    topic="Relationships",
    domain="real-estate",
    tags=["roles", "effective-dating", "real-estate"],
    title=("Môi giới đại diện cho tin đăng bất động sản", "Agents Representing Property Listings"),
    summary=(
        "Môi giới tham gia và rời một tin đăng với các vai trò khác nhau; bất động sản, tin đăng và lần đăng lại là ba danh tính riêng.",
        "Agents join and leave a listing in different roles; the property, the listing and a relisting are separate identities.",
    ),
    points=["Bất động sản khác tin đăng", "Vai trò có ngày hiệu lực", "Đăng lại là một tin mới"],
    intro=(
        "Một căn nhà được rao bán. Môi giới chính đăng tin, sau đó một đồng môi giới tham gia; giữa chừng môi giới "
        "chính chuyển công ty và được thay. Nhà không bán được, gỡ tin, ba tháng sau đăng lại với giá mới.\n\n"
        "Công ty cần tính hoa hồng cho đúng người theo thời gian họ phụ trách, và báo cáo số ngày rao bán của từng lần đăng.",
        "A house goes up for sale. The listing agent posts it, a co-agent joins later; midway the listing agent "
        "changes agency and is replaced. The house does not sell, is taken down, and relisted three months later "
        "at a new price.\n\nThe company must credit commission to the right people for the time they were on it, and "
        "report days on market per listing.",
    ),
    requirements=[
        ("**Bất động sản** ổn định, **tin đăng** là mỗi lần rao", "A stable **property**; a **listing** is each time it is put on the market"),
        ("Bảng **đại diện**: (tin đăng, môi giới, vai trò, từ ngày, đến ngày)", "A **representation** table: (listing, agent, role, from, to)"),
        ("Môi giới thuộc công ty môi giới; quan hệ đó cũng có thể đổi", "Agents belong to agencies; that can change too"),
    ],
    questions=[
        ("bq1", "Ai là môi giới chính của một tin đăng vào một ngày", "Who was a listing's main agent on a date", ["listing_representations.role", "listing_representations.valid_from", "listing_representations.valid_to"]),
        ("bq2", "Số ngày rao bán của từng lần đăng", "Days on market per listing", ["listings.listed_on", "listings.closed_on"]),
        ("bq3", "Một bất động sản đã được đăng bao nhiêu lần", "How many times a property was listed", ["listings.property_id"]),
        ("bq4", "Tin đăng mỗi công ty môi giới tham gia theo quý", "Listings each agency worked on per quarter", ["agency_memberships.agency_id", "agency_memberships.valid_from"]),
    ],
    constraints=[("Đăng lại tạo tin đăng mới, không mở lại tin cũ", "A relisting creates a new listing, not a reopened one"), ("Thay môi giới không xóa dòng cũ", "Replacing an agent does not delete the old row")],
    hints=[
        ("Ba danh tính: căn nhà (property), lần rao (listing), người làm (agent).", "Three identities: the house (property), the time on market (listing), the people (agent)."),
        ("Công ty của môi giới cũng có lịch sử: bảng agency_memberships có ngày hiệu lực.", "An agent's agency has history too: an agency_memberships table with validity dates."),
    ],
    alternatives=[("agent_id trên tin đăng", "agent_id on the listing", "Một cột môi giới trên tin đăng", "One agent column on the listing", "Không có đồng môi giới, không có lịch sử thay người", "No co-agents, no replacement history", False)],
    editorial=(
        "Tách `properties` (căn nhà) khỏi `listings` (mỗi lần rao, có `listed_on`, `closed_on`, `list_price`). "
        "`listing_representations(listing_id, agent_id, role, valid_from, valid_to)` là bảng kết hợp có vai trò và thời "
        "gian.\n\n`agency_memberships(agent_id, agency_id, valid_from, valid_to)` giữ lịch sử công ty của môi giới, nên hoa "
        "hồng của một khoảng thời gian được gán đúng công ty khi đó. Đăng lại là một `listings` mới cùng `property_id`.",
        "Separate `properties` (the house) from `listings` (each time on the market, with `listed_on`, `closed_on`, "
        "`list_price`). `listing_representations(listing_id, agent_id, role, valid_from, valid_to)` is an "
        "association with a role and a time span.\n\n`agency_memberships(agent_id, agency_id, valid_from, valid_to)` "
        "keeps an agent's agency history, so commission for a period goes to the agency of that time. A relisting is "
        "a new `listings` row with the same `property_id`.",
    ),
    entities=[
        ("listing_representations", "Môi giới × tin đăng × vai trò × thời gian", "Agent × listing × role × time", ["representations", "listing_agents", "listing_roles"], ["role", "valid_from", "valid_to"], 2),
        ("listings", "Một lần rao bán", "One time on the market", ["listing", "property_listings"], ["listed_on", "list_price"], 1),
        ("properties", "Bất động sản", "Properties", ["property", "homes", "real_estate"], ["address"], 0),
        ("agents", "Môi giới", "Agents", ["agent", "brokers", "realtors"], ["full_name"], 0),
        ("agency_memberships", "Môi giới thuộc công ty nào, từ khi nào", "Which agency an agent was with, and when", ["agent_agencies", "agent_agency_history", "memberships"], ["valid_from", "valid_to"], 2),
        ("agencies", "Công ty môi giới", "Agencies", ["agency", "brokerages"], ["agency_name"], 0),
    ],
    relationships=[
        ("listing_representations", "listings", "N:1", "Một tin đăng có nhiều đại diện", "A listing has many representations"),
        ("listing_representations", "agents", "N:1", "Một môi giới đại diện nhiều tin", "An agent represents many listings"),
        ("listings", "properties", "N:1", "Một bất động sản có nhiều lần đăng", "A property has many listings"),
        ("agency_memberships", "agencies", "N:1", "Một công ty có nhiều môi giới theo thời gian", "An agency has many agents over time"),
    ],
    anti=[("reopen_listing", "Đăng lại không được mở lại tin đăng cũ", "A relisting must not reopen the old listing", "warning")],
    bonus=[("commission_split", "Đại diện có tỷ lệ hoa hồng", "Representations carry a commission split", 5)],
    tables=[
        ("properties", "property_id INT pk", "address STRING", "property_type STRING"),
        ("listings", "listing_id INT pk", "property_id INT > properties.property_id", "listed_on DATE", "closed_on DATE", "list_price INT", "outcome STRING"),
        ("agents", "agent_id INT pk", "full_name STRING", "license_no STRING"),
        ("agencies", "agency_id INT pk", "agency_name STRING"),
        ("agency_memberships", "membership_id INT pk", "agent_id INT > agents.agent_id", "agency_id INT > agencies.agency_id", "valid_from DATE", "valid_to DATE"),
        ("listing_representations", "representation_id INT pk", "listing_id INT > listings.listing_id", "agent_id INT > agents.agent_id", "role STRING", "valid_from DATE", "valid_to DATE", "commission_pct DOUBLE"),
    ],
)

M(
    slug="denorm-subscription-months",
    level="Medium",
    topic="Denormalization",
    domain="saas",
    tags=["obt", "serving-table", "saas-billing"],
    title=("Bảng rộng theo tháng thuê bao cho dashboard", "A Subscription-Month Table for Dashboards"),
    summary=(
        "Một bảng rộng (OBT) mỗi dòng một thuê bao trong một tháng, dựng lại được từ các bảng gốc, với MRR được định nghĩa rõ.",
        "A wide table (OBT) with one row per subscription per month, rebuildable from the core tables, with clearly defined MRR.",
    ),
    points=["Bảng phục vụ (serving) dựng lại được", "Grain thuê bao × tháng", "Định nghĩa MRR, mới, mở rộng, rời bỏ"],
    intro=(
        "Một công ty SaaS có các bảng gốc chuẩn hóa: tài khoản, thuê bao, gói, sự kiện thanh toán. Dashboard doanh thu "
        "chạy chậm vì mỗi biểu đồ join năm bảng và tự tính MRR theo một cách khác nhau.\n\nĐội dữ liệu muốn một bảng "
        "rộng cho BI: mỗi dòng một thuê bao trong một tháng, đủ cột để vẽ MRR, khách mới, nâng cấp, hạ cấp và rời bỏ "
        "mà không join thêm.",
        "A SaaS company has normalized core tables: accounts, subscriptions, plans, billing events. The revenue "
        "dashboard is slow because every chart joins five tables and computes MRR its own way.\n\nThe data team "
        "wants one wide table for BI: one row per subscription per month, with enough columns to chart MRR, new "
        "customers, upgrades, downgrades and churn without further joins.",
    ),
    requirements=[
        ("Bảng gốc chuẩn hóa vẫn là nguồn sự thật", "The normalized core stays the source of truth"),
        ("**Bảng phục vụ** `subscription_months`: grain thuê bao × tháng, có tên tài khoản, gói, MRR đầu kỳ và cuối kỳ", "A **serving table** `subscription_months`: grain subscription × month, with account name, plan, opening and closing MRR"),
        ("Cột phân loại thay đổi MRR: new, expansion, contraction, churn", "An MRR movement column: new, expansion, contraction, churn"),
        ("Bảng phục vụ dựng lại được hoàn toàn từ bảng gốc", "The serving table can be rebuilt entirely from the core"),
    ],
    questions=[
        ("bq1", "MRR toàn công ty theo tháng", "Company MRR by month", ["subscription_months.closing_mrr", "subscription_months.month_start"]),
        ("bq2", "MRR mất do rời bỏ theo tháng", "MRR lost to churn by month", ["subscription_months.movement", "subscription_months.opening_mrr"]),
        ("bq3", "MRR theo gói và khu vực", "MRR by plan and region", ["subscription_months.plan_name", "subscription_months.region"]),
        ("bq4", "Sự kiện thanh toán gốc của một thay đổi", "The billing events behind a change", ["billing_events.subscription_id", "billing_events.event_type"]),
    ],
    constraints=[
        ("Một dòng mỗi thuê bao mỗi tháng nó hoạt động, cộng tháng rời bỏ", "One row per subscription per month it is active, plus its churn month"),
        ("Tên gói trên bảng phục vụ là gói của tháng đó, không phải gói hiện tại", "The plan name on the serving table is that month's plan, not today's"),
        ("Không ai ghi trực tiếp vào bảng phục vụ", "Nobody writes to the serving table directly"),
    ],
    hints=[
        ("OBT là bản chụp đã join sẵn cho đọc nhanh; nó không thay thế mô hình gốc.", "An OBT is a pre-joined copy for fast reads; it does not replace the core model."),
        ("closing_mrr − opening_mrr cùng với opening_mrr = 0 hoặc closing_mrr = 0 cho biết loại thay đổi.", "closing_mrr − opening_mrr together with opening_mrr = 0 or closing_mrr = 0 gives the movement type."),
        ("Ghi rõ trên bảng thời điểm dựng (built_at) để biết dữ liệu mới tới đâu.", "Record when the table was built (built_at) so readers know how fresh it is."),
    ],
    alternatives=[
        ("Dashboard đọc thẳng bảng gốc", "Dashboards read the core", "Mỗi biểu đồ tự join và tự tính MRR", "Each chart joins and computes MRR itself", "Không có bản sao, nhưng chậm và mỗi nơi một định nghĩa MRR", "No copy, but slow, and each chart defines MRR its own way", False),
        ("View thay vì bảng", "A view instead of a table", "Cùng logic nhưng là view (hoặc materialized view)", "The same logic as a view (or materialized view)", "Luôn mới nhất; view thường thì chậm như cũ, materialized view gần như bảng phục vụ", "Always fresh; a plain view is as slow as before, a materialized view is close to the serving table", True),
    ],
    editorial=(
        "Giữ mô hình gốc chuẩn hóa (`accounts`, `plans`, `subscriptions`, `billing_events`) làm nguồn sự thật, và dựng "
        "`subscription_months` là một **bảng phục vụ** phi chuẩn hóa: mỗi dòng một thuê bao trong một tháng, có sẵn tên "
        "tài khoản, khu vực, tên gói của tháng đó, `opening_mrr`, `closing_mrr` và `movement`.\n\n### Định nghĩa một lần"
        "\n\nMRR và các loại thay đổi được tính ở một chỗ, khi dựng bảng. Mọi biểu đồ đọc cùng con số. Bảng không có khóa "
        "ngoại bắt buộc tới bảng gốc vì nó được dựng lại toàn bộ (cột `built_at` cho biết lần dựng gần nhất).",
        "Keep the normalized core (`accounts`, `plans`, `subscriptions`, `billing_events`) as the source of truth, "
        "and build `subscription_months` as a denormalized **serving table**: one row per subscription per month, "
        "carrying the account name, region, that month's plan name, `opening_mrr`, `closing_mrr` and `movement`.\n\n"
        "### Defined once\n\nMRR and the movement types are computed in one place, when the table is built. Every "
        "chart reads the same numbers. The table has no enforced foreign keys to the core because it is rebuilt "
        "entirely (`built_at` says when it last was).",
    ),
    entities=[
        ("subscription_months", "Bảng phục vụ: thuê bao × tháng, đã join sẵn", "Serving table: subscription × month, pre-joined", ["subscription_month", "mrr_monthly", "obt_subscriptions", "subscription_monthly"], ["month_start", "opening_mrr", "closing_mrr", "movement", "plan_name"], 0),
        ("subscriptions", "Thuê bao (bảng gốc)", "Subscriptions (core)", ["subscription"], ["started_at"], 2),
        ("billing_events", "Sự kiện thanh toán (bảng gốc)", "Billing events (core)", ["billing_event", "invoices", "charges"], ["event_type", "amount"], 1),
        ("accounts", "Tài khoản khách hàng", "Customer accounts", ["account", "customers"], ["account_name"], 0),
        ("plans", "Gói dịch vụ", "Plans", ["plan", "pricing_plans"], ["plan_name", "monthly_price"], 0),
    ],
    relationships=[
        ("subscriptions", "accounts", "N:1", "Một tài khoản có nhiều thuê bao", "An account has many subscriptions"),
        ("subscriptions", "plans", "N:1", "Thuê bao theo một gói", "A subscription is on one plan"),
        ("billing_events", "subscriptions", "N:1", "Sự kiện thanh toán của một thuê bao", "Billing events belong to one subscription"),
    ],
    anti=[
        ("write_to_obt", "Không ghi trực tiếp vào bảng phục vụ", "Do not write to the serving table directly", "error"),
        ("current_plan_in_history", "Tên gói của tháng cũ không được là gói hiện tại", "Old months must not show today's plan", "warning"),
    ],
    bonus=[("built_at", "Bảng phục vụ có cột built_at", "The serving table has a built_at column", 5)],
    tables=[
        ("accounts", "account_id INT pk", "account_name STRING", "region STRING"),
        ("plans", "plan_id INT pk", "plan_name STRING", "monthly_price DOUBLE"),
        ("subscriptions", "subscription_id INT pk", "account_id INT > accounts.account_id", "plan_id INT > plans.plan_id", "started_at DATE", "ended_at DATE"),
        ("billing_events", "event_id INT pk", "subscription_id INT > subscriptions.subscription_id", "event_type STRING", "amount DOUBLE", "occurred_at TIMESTAMP"),
        ("subscription_months", "subscription_id INT pk", "month_start DATE pk", "account_name STRING", "region STRING", "plan_name STRING", "opening_mrr DOUBLE", "closing_mrr DOUBLE", "movement STRING", "built_at TIMESTAMP"),
    ],
)

M(
    slug="denorm-dispatch-board",
    level="Medium",
    topic="Denormalization",
    domain="logistics",
    tags=["current-state", "aggregate-table", "logistics"],
    title=("Bảng điều phối hiện tại và KPI theo giờ", "A Live Dispatch Board and Hourly KPIs"),
    summary=(
        "Hai bảng đọc nhanh với hai grain khác nhau: trạng thái hiện tại mỗi đơn, và chỉ số mỗi kho theo từng giờ.",
        "Two fast read tables with two different grains: the current state per order, and per-depot metrics per hour.",
    ),
    points=["Không trộn grain trong một bảng", "Bảng trạng thái hiện tại cập nhật tại chỗ", "Bảng tổng hợp theo giờ chỉ thêm"],
    intro=(
        "Nhân viên điều phối của một công ty giao hàng cần một màn hình cho biết mỗi đơn đang ở đâu, xe nào chở, trễ "
        "chưa. Quản lý kho cần biểu đồ số đơn giao, tỷ lệ đúng giờ theo từng giờ của từng kho trong 90 ngày.\n\nCả hai "
        "đang đọc từ bảng sự kiện trạng thái hàng trăm triệu dòng.",
        "A delivery company's dispatchers need a screen showing where each order is, which vehicle has it, and "
        "whether it is late. Depot managers need charts of deliveries and on-time rate per hour per depot over 90 "
        "days.\n\nBoth currently read from a status-event table of hundreds of millions of rows.",
    ),
    requirements=[
        ("**Bảng sự kiện trạng thái** là nguồn (chỉ thêm)", "A **status event** table is the source (append-only)"),
        ("**Bảng điều phối**: một dòng mỗi đơn đang mở, ghi đè khi trạng thái đổi", "A **dispatch board**: one row per open order, overwritten on each status change"),
        ("**Bảng KPI theo giờ**: một dòng mỗi kho mỗi giờ", "An **hourly KPI** table: one row per depot per hour"),
    ],
    questions=[
        ("bq1", "Các đơn đang trễ của một kho ngay lúc này", "A depot's late orders right now", ["dispatch_board.depot_id", "dispatch_board.is_late"]),
        ("bq2", "Tỷ lệ giao đúng giờ theo kho và giờ", "On-time rate by depot and hour", ["depot_hourly_kpis.on_time", "depot_hourly_kpis.delivered", "depot_hourly_kpis.hour_start"]),
        ("bq3", "Lịch sử trạng thái của một đơn", "An order's status history", ["status_events.order_id", "status_events.status"]),
        ("bq4", "Xe đang chở những đơn nào", "Which orders a vehicle carries", ["dispatch_board.vehicle_id"]),
    ],
    constraints=[("Bảng điều phối chỉ chứa đơn đang mở", "The board holds open orders only"), ("Không có bảng nào trộn dòng đơn với dòng tổng hợp", "No table mixes order rows with aggregate rows")],
    hints=[
        ("Hai câu hỏi, hai grain, hai bảng.", "Two questions, two grains, two tables."),
        ("Bảng điều phối là trạng thái mới nhất: ghi đè là đúng; lịch sử đã có ở bảng sự kiện.", "The board is the latest state: overwriting is right; the history lives in the event table."),
    ],
    alternatives=[("Một bảng chung có cột level", "One table with a level column", "Dòng đơn và dòng tổng hợp chung một bảng", "Order rows and aggregate rows in one table", "Mọi truy vấn phải lọc theo level và tổng dễ bị cộng trùng", "Every query must filter by level and totals get double-counted", False)],
    editorial=(
        "Nguồn sự thật là `status_events` (chỉ thêm). Từ đó dựng hai bảng phục vụ với hai grain:\n\n- `dispatch_board`: "
        "một dòng mỗi đơn đang mở, có trạng thái mới nhất, xe, kho, hạn giao, `is_late`. Cập nhật tại chỗ mỗi sự kiện; "
        "đơn xong thì xóa khỏi bảng.\n- `depot_hourly_kpis`: một dòng mỗi (kho, giờ) với `delivered`, `on_time`, "
        "`failed`. Chỉ thêm khi một giờ kết thúc.\n\nTrộn hai grain vào một bảng là lỗi kinh điển: tổng của bảng sẽ cộng "
        "cả dòng chi tiết lẫn dòng tổng hợp.",
        "The source of truth is `status_events` (append-only). Two serving tables with two grains come from it:\n\n"
        "- `dispatch_board`: one row per open order with the latest status, vehicle, depot, due time and `is_late`. "
        "Updated in place on every event; finished orders are removed.\n- `depot_hourly_kpis`: one row per (depot, "
        "hour) with `delivered`, `on_time`, `failed`. Appended when an hour closes.\n\nMixing the two grains in one "
        "table is the classic mistake: its totals add detail and aggregate rows together.",
    ),
    entities=[
        ("dispatch_board", "Trạng thái hiện tại của mỗi đơn đang mở", "Current state of each open order", ["board", "current_orders", "order_board", "live_orders"], ["status", "is_late", "due_at"], 3),
        ("depot_hourly_kpis", "Chỉ số mỗi kho mỗi giờ", "Metrics per depot per hour", ["hourly_kpis", "depot_kpis", "kpi_hourly"], ["hour_start", "delivered", "on_time"], 1),
        ("status_events", "Sự kiện trạng thái, chỉ thêm", "Status events, append-only", ["order_events", "status_history", "events"], ["status", "occurred_at"], 1),
        ("delivery_orders", "Đơn giao hàng", "Delivery orders", ["orders", "deliveries"], ["due_at"], 1),
        ("depots", "Kho", "Depots", ["depot", "hubs", "warehouses"], ["depot_name"], 0),
        ("vehicles", "Xe", "Vehicles", ["vehicle", "trucks"], ["plate"], 0),
    ],
    relationships=[
        ("dispatch_board", "delivery_orders", "1:1", "Mỗi đơn đang mở có một dòng điều phối", "Each open order has one board row"),
        ("depot_hourly_kpis", "depots", "N:1", "KPI theo kho", "KPIs are per depot"),
        ("status_events", "delivery_orders", "N:1", "Một đơn có nhiều sự kiện", "An order has many events"),
    ],
    anti=[("mixed_grain", "Không trộn dòng đơn và dòng tổng hợp", "Do not mix order rows and aggregate rows", "error")],
    bonus=[("eta", "Bảng điều phối có thời gian đến dự kiến", "The board has an estimated arrival time", 5)],
    tables=[
        ("depots", "depot_id INT pk", "depot_name STRING"),
        ("vehicles", "vehicle_id INT pk", "plate STRING", "depot_id INT > depots.depot_id"),
        ("delivery_orders", "order_id INT pk", "depot_id INT > depots.depot_id", "due_at TIMESTAMP", "address STRING"),
        ("status_events", "event_id INT pk", "order_id INT > delivery_orders.order_id", "status STRING", "vehicle_id INT > vehicles.vehicle_id", "occurred_at TIMESTAMP"),
        ("dispatch_board", "order_id INT pk > delivery_orders.order_id", "depot_id INT > depots.depot_id", "vehicle_id INT > vehicles.vehicle_id", "status STRING", "due_at TIMESTAMP", "eta TIMESTAMP", "is_late BOOLEAN", "updated_at TIMESTAMP"),
        ("depot_hourly_kpis", "depot_id INT pk > depots.depot_id", "hour_start TIMESTAMP pk", "delivered INT", "on_time INT", "failed INT"),
    ],
)

M(
    slug="scd-driver-versions",
    level="Medium",
    topic="Temporal",
    domain="ride-sharing",
    tags=["scd-type-2", "surrogate-key", "ride-sharing"],
    title=("Tài xế đổi thành phố và hạng dịch vụ", "Drivers Changing City and Service Tier"),
    summary=(
        "SCD loại 2 cho tài xế: mỗi chuyến gắn với phiên bản tài xế đang hiệu lực lúc chạy, nhưng vẫn xem được theo tài xế hiện tại.",
        "SCD type 2 for drivers: each trip binds to the driver version in force when it ran, while current-driver views still work.",
    ),
    points=["Surrogate key theo phiên bản", "Fact trỏ vào phiên bản đúng thời điểm", "Khóa nghiệp vụ để xem theo hiện tại"],
    intro=(
        "Một ứng dụng gọi xe có tài xế chạy ở một thành phố với một hạng (standard, plus, premium). Tài xế chuyển từ "
        "Đà Nẵng vào TP.HCM, hoặc được nâng lên hạng plus.\n\nBáo cáo doanh thu theo thành phố phải tính chuyến tháng 3 "
        "của tài xế vào Đà Nẵng nếu khi đó họ chạy ở Đà Nẵng, dù hôm nay họ ở TP.HCM. Đội vận hành lại muốn xem toàn bộ "
        "lịch sử chuyến của một tài xế, bất kể phiên bản.",
        "A ride-hailing app has drivers working in one city at one tier (standard, plus, premium). A driver moves "
        "from Da Nang to Ho Chi Minh City, or is promoted to plus.\n\nRevenue by city must count a driver's March "
        "trips in Da Nang if they drove there then, even though they are in HCMC today. Operations also want a "
        "driver's whole trip history, across versions.",
    ),
    requirements=[
        ("**dim_driver** có một dòng mỗi phiên bản: surrogate key, khóa nghiệp vụ driver_id, thành phố, hạng, valid_from, valid_to, is_current", "**dim_driver** with one row per version: surrogate key, business key driver_id, city, tier, valid_from, valid_to, is_current"),
        ("**fact_trips** trỏ tới surrogate key của phiên bản đang hiệu lực lúc chạy", "**fact_trips** points at the surrogate key of the version in force at trip time"),
        ("Thành phố và hạng là dimension riêng", "City and tier are their own dimensions"),
    ],
    questions=[
        ("bq1", "Doanh thu theo thành phố của tài xế tại thời điểm chạy", "Revenue by the driver's city at trip time", ["fact_trips.driver_key", "dim_driver.city_id", "fact_trips.fare"]),
        ("bq2", "Mọi chuyến của một tài xế qua mọi phiên bản", "All trips of a driver across versions", ["dim_driver.driver_id"]),
        ("bq3", "Doanh thu theo hạng hiện tại của tài xế", "Revenue by the driver's current tier", ["dim_driver.is_current", "dim_driver.tier_id"]),
        ("bq4", "Tài xế đổi thành phố bao nhiêu lần", "How often drivers change city", ["dim_driver.valid_from", "dim_driver.valid_to"]),
    ],
    constraints=[("Không ghi đè thành phố trên phiên bản cũ", "Do not overwrite the city on an old version"), ("Mỗi tài xế có đúng một phiên bản hiện tại", "Each driver has exactly one current version")],
    hints=[
        ("Fact trỏ vào driver_key (phiên bản), không vào driver_id.", "The fact points at driver_key (the version), not driver_id."),
        ("'Theo hiện tại': join fact → dim_driver theo driver_key, rồi tự join dim_driver theo driver_id với is_current.", "'As of today': join fact → dim_driver on driver_key, then self-join dim_driver on driver_id with is_current."),
    ],
    alternatives=[("Thành phố trên fact", "City on the fact", "Chép city_id vào mỗi chuyến", "Copy city_id onto each trip", "Đúng theo thời điểm và đơn giản cho một hai thuộc tính, nhưng không mở rộng khi cần nhiều thuộc tính lịch sử", "Correct at trip time and simple for one or two attributes, but does not scale to many historical attributes", True)],
    editorial=(
        "`dim_driver` theo SCD loại 2: `driver_key` (surrogate, một mỗi phiên bản), `driver_id` (khóa nghiệp vụ), "
        "`city_id`, `tier_id`, `valid_from`, `valid_to`, `is_current`. Khi tài xế chuyển thành phố, phiên bản cũ được "
        "đóng và phiên bản mới mở.\n\n`fact_trips.driver_key` được gán lúc nạp: phiên bản có `valid_from <= started_at < "
        "valid_to`. Nhờ vậy doanh thu theo thành phố là theo thời điểm chạy. Để xem theo hiện tại hoặc gom mọi chuyến của "
        "một người, đi qua `driver_id`.",
        "`dim_driver` as SCD type 2: `driver_key` (surrogate, one per version), `driver_id` (business key), "
        "`city_id`, `tier_id`, `valid_from`, `valid_to`, `is_current`. When a driver moves city, the old version is "
        "closed and a new one opened.\n\n`fact_trips.driver_key` is set at load time: the version with `valid_from <= "
        "started_at < valid_to`. Revenue by city is therefore as of trip time. For today's view, or every trip of one "
        "person, go through `driver_id`.",
    ),
    entities=[
        ("dim_driver", "Phiên bản tài xế (SCD loại 2)", "Driver versions (SCD type 2)", ["drivers", "driver_versions", "dim_drivers", "driver"], ["driver_id", "valid_from", "valid_to", "is_current"], 2),
        ("fact_trips", "Chuyến đi, trỏ tới phiên bản tài xế", "Trips, pointing at the driver version", ["trips", "fact_trip", "rides"], ["started_at", "fare"], 1),
        ("dim_city", "Thành phố", "Cities", ["cities", "city"], ["city_name"], 0),
        ("dim_tier", "Hạng dịch vụ", "Service tiers", ["tiers", "service_tiers", "tier"], ["tier_name"], 0),
    ],
    relationships=[
        ("fact_trips", "dim_driver", "N:1", "Mỗi chuyến gắn một phiên bản tài xế", "Each trip binds to one driver version"),
        ("dim_driver", "dim_city", "N:1", "Mỗi phiên bản ở một thành phố", "Each version is in one city"),
        ("dim_driver", "dim_tier", "N:1", "Mỗi phiên bản có một hạng", "Each version has one tier"),
    ],
    anti=[("fact_to_business_key", "Fact không trỏ vào driver_id", "The fact does not point at driver_id", "error")],
    bonus=[("rating_snapshot", "Phiên bản có điểm đánh giá lúc đó", "Versions carry the rating at the time", 5)],
    tables=[
        ("dim_city", "city_id INT pk", "city_name STRING", "time_zone STRING"),
        ("dim_tier", "tier_id INT pk", "tier_name STRING"),
        ("dim_driver", "driver_key INT pk", "driver_id INT", "full_name STRING", "city_id INT > dim_city.city_id", "tier_id INT > dim_tier.tier_id", "valid_from TIMESTAMP", "valid_to TIMESTAMP", "is_current BOOLEAN"),
        ("fact_trips", "trip_id INT pk", "driver_key INT > dim_driver.driver_key", "started_at TIMESTAMP", "distance_km DOUBLE", "fare DOUBLE"),
    ],
)

M(
    slug="scd-customer-segments-type6",
    level="Hard",
    topic="Temporal",
    domain="banking",
    tags=["scd-type-6", "hybrid-scd", "banking"],
    title=("Phân khúc khách hàng theo SCD loại 6", "Customer Segments with SCD Type 6"),
    summary=(
        "Mỗi giao dịch gắn với phân khúc lúc giao dịch, đồng thời mọi phiên bản mang cột phân khúc hiện tại được đồng bộ.",
        "Each transaction binds to its segment at the time, while every version carries a synchronized current-segment column.",
    ),
    points=["Loại 6 = 1 + 2 + 3", "Cột lịch sử và cột hiện tại trên cùng dòng", "Cập nhật đồng bộ khi phân khúc đổi"],
    intro=(
        "Một ngân hàng chia khách thành phân khúc (mass, affluent, private). Báo cáo rủi ro cần giao dịch theo phân khúc "
        "lúc giao dịch; báo cáo kinh doanh cần cùng giao dịch đó theo phân khúc hôm nay, để biết khách 'private' hiện "
        "tại đã giao dịch bao nhiêu trong năm.\n\nHai đội không muốn hai bảng dimension khác nhau.",
        "A bank places customers in segments (mass, affluent, private). Risk reports need transactions by the "
        "segment at transaction time; sales reports need the same transactions by today's segment, to see how much "
        "today's 'private' customers transacted this year.\n\nThe two teams do not want two different dimension "
        "tables.",
    ),
    requirements=[
        ("**dim_customer** loại 2 (một dòng mỗi phiên bản) với `historical_segment_id` của phiên bản", "A type 2 **dim_customer** (one row per version) with the version's `historical_segment_id`"),
        ("Thêm `current_segment_id` trên **mọi** phiên bản, cập nhật kiểu loại 1 khi phân khúc đổi", "A `current_segment_id` on **every** version, updated type-1 style when the segment changes"),
        ("**fact_transactions** trỏ vào phiên bản lúc giao dịch", "**fact_transactions** points at the version at transaction time"),
    ],
    questions=[
        ("bq1", "Giá trị giao dịch theo phân khúc lúc giao dịch", "Transaction value by segment at the time", ["dim_customer.historical_segment_id", "fact_transactions.amount"]),
        ("bq2", "Giá trị giao dịch trong năm theo phân khúc hiện tại", "This year's transaction value by current segment", ["dim_customer.current_segment_id"]),
        ("bq3", "Khách đã đổi phân khúc trong quý", "Customers who changed segment this quarter", ["dim_customer.valid_from", "dim_customer.customer_id"]),
    ],
    constraints=[("Khi phân khúc đổi: đóng phiên bản cũ, mở phiên bản mới, và cập nhật current_segment_id của mọi phiên bản của khách", "On a segment change: close the old version, open a new one, and update current_segment_id on all of the customer's versions"), ("Fact không bao giờ phải cập nhật", "The fact never needs updating")],
    hints=[
        ("Loại 6 = loại 2 (dòng mới) + loại 3 (cột hiện tại bên cạnh cột lịch sử) + loại 1 (ghi đè cột hiện tại).", "Type 6 = type 2 (new row) + type 3 (a current column beside the historical one) + type 1 (overwrite the current column)."),
        ("Một join duy nhất fact → dim_customer cho cả hai góc nhìn: chọn cột historical hoặc current.", "One join fact → dim_customer serves both views: pick the historical or the current column."),
    ],
    alternatives=[("Self-join về phiên bản hiện tại", "Self-join to the current version", "Loại 2 thuần, góc nhìn hiện tại tự join theo customer_id", "Plain type 2; today's view self-joins on customer_id", "Không cần cập nhật hàng loạt, đổi lại mọi truy vấn hiện tại thêm một join", "No mass update, but every current-view query needs an extra join", True)],
    editorial=(
        "`dim_customer(customer_key, customer_id, historical_segment_id, current_segment_id, valid_from, valid_to, "
        "is_current)`.\n\n- Phân khúc đổi → đóng dòng cũ, thêm dòng mới (loại 2), với `historical_segment_id` = phân khúc "
        "mới.\n- Đồng thời `UPDATE dim_customer SET current_segment_id = mới WHERE customer_id = ...` trên mọi dòng của "
        "khách (loại 1 trên cột loại 3).\n\n`fact_transactions.customer_key` trỏ vào phiên bản lúc giao dịch và không bao "
        "giờ đổi. Rủi ro nhóm theo `historical_segment_id`, kinh doanh theo `current_segment_id`, cùng một join.",
        "`dim_customer(customer_key, customer_id, historical_segment_id, current_segment_id, valid_from, valid_to, "
        "is_current)`.\n\n- Segment changes → close the old row, add a new one (type 2), whose `historical_segment_id` "
        "is the new segment.\n- At the same time `UPDATE dim_customer SET current_segment_id = new WHERE customer_id = "
        "...` on all of the customer's rows (type 1 on a type 3 column).\n\n`fact_transactions.customer_key` points at "
        "the version at transaction time and never changes. Risk groups by `historical_segment_id`, sales by "
        "`current_segment_id`, over the same join.",
    ),
    entities=[
        ("dim_customer", "Phiên bản khách hàng có cột phân khúc lịch sử và hiện tại", "Customer versions with historical and current segment", ["customers", "customer_versions", "dim_customers"], ["customer_id", "historical_segment_id", "current_segment_id", "valid_from", "valid_to"], 2),
        ("fact_transactions", "Giao dịch, trỏ tới phiên bản lúc giao dịch", "Transactions, pointing at the version at the time", ["transactions", "fact_transaction", "payments"], ["amount", "posted_at"], 1),
        ("dim_segment", "Phân khúc", "Segments", ["segments", "segment", "customer_segments"], ["segment_name"], 0),
    ],
    relationships=[("fact_transactions", "dim_customer", "N:1", "Mỗi giao dịch gắn một phiên bản khách", "Each transaction binds to one customer version"), ("dim_customer", "dim_segment", "N:1", "Phiên bản trỏ tới phân khúc", "Versions point at segments")],
    anti=[("update_fact", "Không cập nhật fact khi phân khúc đổi", "Do not update the fact on a segment change", "error"), ("two_dimensions", "Không tạo hai bảng dimension khách hàng", "No two customer dimension tables", "warning")],
    bonus=[("change_reason", "Phiên bản ghi lý do đổi phân khúc", "Versions record why the segment changed", 5)],
    tables=[
        ("dim_segment", "segment_id INT pk", "segment_name STRING"),
        ("dim_customer", "customer_key INT pk", "customer_id INT", "full_name STRING", "historical_segment_id INT > dim_segment.segment_id", "current_segment_id INT > dim_segment.segment_id", "valid_from DATE", "valid_to DATE", "is_current BOOLEAN", "change_reason STRING"),
        ("fact_transactions", "transaction_id INT pk", "customer_key INT > dim_customer.customer_key", "posted_at TIMESTAMP", "amount DOUBLE", "channel STRING"),
    ],
)

M(
    slug="scd-bitemporal-coverage",
    level="Hard",
    topic="Temporal",
    domain="healthcare",
    tags=["bitemporal", "valid-time", "transaction-time"],
    title=("Quyền lợi bảo hiểm theo hai trục thời gian", "Insurance Coverage on Two Time Axes"),
    summary=(
        "Tách thời gian hiệu lực nghiệp vụ khỏi thời gian hệ thống ghi nhận, để trả lời cả 'thực ra có được bảo hiểm không' và 'lúc xử lý hệ thống tin gì'.",
        "Separate business-valid time from system-recorded time, to answer both 'was the member really covered' and 'what did the system believe when it processed the claim'.",
    ),
    points=["Valid time và transaction time", "Sửa hồi tố không mất điều đã biết trước đó", "Truy vấn 'as of' trên hai trục"],
    intro=(
        "Một công ty bảo hiểm sức khỏe nhận hồ sơ quyền lợi từ chủ doanh nghiệp. Ngày 10/03 công ty nhận được thông "
        "tin rằng nhân viên A đã nghỉ việc từ 01/02, nên quyền lợi của A kết thúc từ 01/02.\n\nMột yêu cầu bồi thường "
        "ngày 15/02 của A đã được duyệt hôm 20/02. Kiểm toán muốn biết: theo dữ liệu đúng hiện nay A có được bảo hiểm "
        "ngày 15/02 không, và vào hôm 20/02 hệ thống đã tin điều gì.",
        "A health insurer receives coverage data from employers. On 10 March it learns that employee A left on 1 "
        "February, so A's coverage ended on 1 February.\n\nA claim from 15 February had already been approved on 20 "
        "February. Auditors want to know: according to today's corrected data, was A covered on 15 February, and "
        "what did the system believe on 20 February?",
    ),
    requirements=[
        ("Bảng **khẳng định quyền lợi** có `valid_from`/`valid_to` (nghiệp vụ) và `recorded_from`/`recorded_to` (hệ thống)", "A **coverage assertion** table with `valid_from`/`valid_to` (business) and `recorded_from`/`recorded_to` (system)"),
        ("Sửa đổi không ghi đè: đóng `recorded_to` của dòng cũ, thêm dòng mới", "Corrections do not overwrite: close the old row's `recorded_to`, add a new row"),
        ("Mỗi sửa đổi trỏ tới **nguồn sửa** (file, người gửi)", "Each correction points at its **source correction** (file, sender)"),
        ("**Yêu cầu bồi thường** ghi thời điểm xử lý", "**Claims** record when they were processed"),
    ],
    questions=[
        ("bq1", "Thành viên có được bảo hiểm ở ngày dịch vụ theo dữ liệu hiện tại", "Was the member covered on the service date per current data", ["coverage_assertions.valid_from", "coverage_assertions.valid_to", "coverage_assertions.recorded_to"]),
        ("bq2", "Hệ thống tin gì vào thời điểm xử lý một yêu cầu", "What the system believed when a claim was processed", ["coverage_assertions.recorded_from", "claims.processed_at"]),
        ("bq3", "Yêu cầu nào được duyệt dựa trên thông tin sau đó bị sửa", "Claims approved on information later corrected", ["claims.service_date", "coverage_assertions.source_id"]),
        ("bq4", "Ai gửi sửa đổi và khi nào", "Who sent a correction and when", ["source_corrections.received_at", "source_corrections.sender"]),
    ],
    constraints=[("Không dòng nào bị xóa hay sửa giá trị nghiệp vụ", "No row is deleted or has its business values edited"), ("recorded_to NULL nghĩa là đang được tin", "recorded_to NULL means currently believed")],
    hints=[
        ("Valid time: sự thật đúng trong thế giới thực khi nào. Transaction time: hệ thống biết điều đó khi nào.", "Valid time: when a fact is true in the world. Transaction time: when the system knew it."),
        ("'Hiện tại tin gì': recorded_to IS NULL. 'Hôm 20/02 tin gì': recorded_from <= '20/02' < COALESCE(recorded_to, ∞).", "'What is believed now': recorded_to IS NULL. 'What was believed on 20 Feb': recorded_from <= '20 Feb' < COALESCE(recorded_to, ∞)."),
        ("Một sửa đổi hồi tố tạo dòng mới với valid_to = 01/02 và recorded_from = 10/03.", "A retroactive correction creates a new row with valid_to = 1 Feb and recorded_from = 10 Mar."),
    ],
    alternatives=[("Chỉ valid time (SCD loại 2)", "Valid time only (SCD type 2)", "Ghi đè khoảng hiệu lực khi có sửa", "Overwrite the validity range on a correction", "Trả lời được 'thực ra thế nào' nhưng mất 'đã từng tin gì': kiểm toán không giải thích được quyết định cũ", "Answers 'what was true' but loses 'what was believed': the audit cannot explain past decisions", False)],
    editorial=(
        "`coverage_assertions(assertion_id, member_id, policy_id, valid_from, valid_to, recorded_from, recorded_to, "
        "source_id)` là bảng **bitemporal**.\n\n### Ví dụ\n\n- Dòng 1: valid [01/01, ∞), recorded [05/01, 10/03).\n- "
        "Ngày 10/03: đóng dòng 1 (`recorded_to = 10/03`), thêm dòng 2: valid [01/01, 01/02), recorded [10/03, ∞).\n\n"
        "'Hiện nay A có được bảo hiểm ngày 15/02?' → lọc `recorded_to IS NULL` → dòng 2 → không. 'Hôm 20/02 hệ thống tin "
        "gì?' → lọc recorded chứa 20/02 → dòng 1 → có. Cả hai câu trả lời đều đúng, và yêu cầu bồi thường được duyệt "
        "là hợp lý với điều đã biết lúc đó.",
        "`coverage_assertions(assertion_id, member_id, policy_id, valid_from, valid_to, recorded_from, recorded_to, "
        "source_id)` is a **bitemporal** table.\n\n### Example\n\n- Row 1: valid [1 Jan, ∞), recorded [5 Jan, 10 Mar).\n"
        "- On 10 March: close row 1 (`recorded_to = 10 Mar`) and add row 2: valid [1 Jan, 1 Feb), recorded [10 Mar, ∞).\n\n"
        "'Was A covered on 15 Feb, per today?' → filter `recorded_to IS NULL` → row 2 → no. 'What did the system "
        "believe on 20 Feb?' → filter recorded ranges containing 20 Feb → row 1 → yes. Both answers are right, and "
        "the approved claim was reasonable given what was known then.",
    ),
    entities=[
        ("coverage_assertions", "Khẳng định quyền lợi với hai trục thời gian", "Coverage assertions on two time axes", ["coverage", "coverage_history", "coverages", "coverage_versions"], ["valid_from", "valid_to", "recorded_from", "recorded_to"], 3),
        ("claims", "Yêu cầu bồi thường", "Claims", ["claim"], ["service_date", "processed_at"], 1),
        ("members", "Thành viên được bảo hiểm", "Insured members", ["member", "insureds", "people"], ["full_name"], 0),
        ("policies", "Hợp đồng bảo hiểm", "Policies", ["policy", "plans"], ["policy_number"], 0),
        ("source_corrections", "Nguồn của mỗi lần ghi nhận", "The source of each recording", ["sources", "corrections", "source_files"], ["received_at", "sender"], 0),
    ],
    relationships=[
        ("coverage_assertions", "members", "N:1", "Một thành viên có nhiều khẳng định", "A member has many assertions"),
        ("coverage_assertions", "policies", "N:1", "Khẳng định thuộc một hợp đồng", "An assertion is under one policy"),
        ("coverage_assertions", "source_corrections", "N:1", "Mỗi khẳng định đến từ một nguồn", "Each assertion comes from one source"),
        ("claims", "members", "N:1", "Yêu cầu của một thành viên", "A claim is for one member"),
    ],
    anti=[("overwrite_validity", "Không ghi đè khoảng hiệu lực khi có sửa đổi", "Do not overwrite validity ranges on corrections", "error")],
    bonus=[("claim_assertion", "Yêu cầu bồi thường ghi khẳng định đã dùng khi duyệt", "Claims record the assertion used when approved", 5)],
    tables=[
        ("members", "member_id INT pk", "full_name STRING", "employer STRING"),
        ("policies", "policy_id INT pk", "policy_number STRING", "product STRING"),
        ("source_corrections", "source_id INT pk", "sender STRING", "file_name STRING", "received_at TIMESTAMP"),
        ("coverage_assertions", "assertion_id INT pk", "member_id INT > members.member_id", "policy_id INT > policies.policy_id", "source_id INT > source_corrections.source_id", "valid_from DATE", "valid_to DATE", "recorded_from TIMESTAMP", "recorded_to TIMESTAMP"),
        ("claims", "claim_id INT pk", "member_id INT > members.member_id", "service_date DATE", "processed_at TIMESTAMP", "decision STRING", "assertion_id INT > coverage_assertions.assertion_id"),
    ],
)

M(
    slug="evolve-account-addresses",
    level="Medium",
    topic="Schema Evolution",
    domain="marketplace",
    tags=["expand-contract", "migration", "compatibility-view"],
    title=("Từ một địa chỉ sang nhiều địa chỉ, không làm gãy ai", "From One Address to Many, Breaking Nobody"),
    summary=(
        "Chuyển địa chỉ nhúng trong bảng tài khoản thành bảng địa chỉ có vai trò, theo mô hình expand–contract với view tương thích.",
        "Move an address embedded in the accounts table into a typed addresses table, using expand–contract with a compatibility view.",
    ),
    points=["Expand, migrate, contract", "View tương thích cho client cũ", "Theo dõi trạng thái di chuyển"],
    intro=(
        "Bảng `accounts` của một sàn có các cột `street`, `city`, `postcode`. Giờ người bán cần địa chỉ lấy hàng, địa "
        "chỉ hóa đơn và địa chỉ trả hàng riêng. Hàng chục dịch vụ đang đọc `accounts.city`; không thể đổi tất cả trong "
        "một ngày.",
        "A marketplace's `accounts` table has `street`, `city` and `postcode` columns. Sellers now need separate "
        "pickup, billing and returns addresses. Dozens of services read `accounts.city`; they cannot all change on "
        "the same day.",
    ),
    requirements=[
        ("**Expand**: thêm bảng `addresses` (tài khoản, vai trò, đường, thành phố, mã bưu chính, is_default)", "**Expand**: add an `addresses` table (account, role, street, city, postcode, is_default)"),
        ("**Migrate**: chép địa chỉ cũ thành một dòng vai trò mặc định; ghi kép trong thời gian chuyển", "**Migrate**: copy the old address as one default-role row; dual-write during the transition"),
        ("**Tương thích**: view `accounts_v1` trả đúng các cột cũ từ địa chỉ mặc định", "**Compatibility**: a view `accounts_v1` returns the old columns from the default address"),
        ("**Contract**: chỉ xóa cột cũ khi không còn ai đọc", "**Contract**: drop the old columns only when nobody reads them"),
    ],
    questions=[
        ("bq1", "Địa chỉ lấy hàng của một người bán", "A seller's pickup address", ["addresses.role_id", "addresses.account_id"]),
        ("bq2", "Địa chỉ mặc định cho client cũ", "The default address for old clients", ["addresses.is_default"]),
        ("bq3", "Bao nhiêu tài khoản đã được chuyển", "How many accounts have been migrated", ["address_migration.status", "address_migration.migrated_at"]),
    ],
    constraints=[("Mỗi tài khoản có đúng một địa chỉ mặc định", "Each account has exactly one default address"), ("Không dịch vụ nào bị gãy trong thời gian chuyển", "No service breaks during the transition")],
    hints=[
        ("Expand–contract: thêm cái mới bên cạnh cái cũ, chuyển dần, rồi mới bỏ cái cũ.", "Expand–contract: add the new beside the old, move gradually, then remove the old."),
        ("View tương thích cho phép client cũ tiếp tục chạy mà không biết bảng mới.", "A compatibility view lets old clients run without knowing about the new table."),
    ],
    alternatives=[("Đổi một lần (big bang)", "Big-bang change", "Xóa cột cũ và sửa mọi dịch vụ trong một lần phát hành", "Drop the old columns and fix every service in one release", "Nhanh trên giấy, rủi ro cao: một dịch vụ quên sửa là gãy production", "Quick on paper, risky: one forgotten service breaks production", False)],
    editorial=(
        "Ba giai đoạn:\n\n1. **Expand**: tạo `address_roles` và `addresses`; cột cũ trên `accounts` vẫn giữ.\n2. **Migrate**: "
        "chép mỗi địa chỉ cũ thành một dòng `is_default = true`; ứng dụng ghi cả hai nơi; `address_migration` theo dõi "
        "từng tài khoản.\n3. **Contract**: khi log cho thấy không ai đọc cột cũ, đổi client sang `addresses`, rồi xóa cột.\n\n"
        "`accounts_v1` (view: `accounts` join địa chỉ mặc định) cho client cũ đúng hình dạng cũ suốt thời gian chuyển.",
        "Three phases:\n\n1. **Expand**: create `address_roles` and `addresses`; the old columns on `accounts` stay.\n2. "
        "**Migrate**: copy each old address as an `is_default = true` row; the application writes both places; "
        "`address_migration` tracks each account.\n3. **Contract**: once logs show nobody reads the old columns, move "
        "clients to `addresses`, then drop them.\n\n`accounts_v1` (a view: `accounts` joined to the default address) "
        "gives old clients the old shape throughout.",
    ),
    entities=[
        ("addresses", "Địa chỉ có vai trò, nhiều cho mỗi tài khoản", "Typed addresses, many per account", ["address", "account_addresses"], ["street", "city", "is_default"], 2),
        ("address_roles", "Vai trò địa chỉ: lấy hàng, hóa đơn, trả hàng", "Address roles: pickup, billing, returns", ["roles", "address_types"], ["role_name"], 0),
        ("accounts", "Tài khoản (cột cũ còn trong thời gian chuyển)", "Accounts (old columns kept during the transition)", ["account", "sellers", "users"], ["account_name"], 0),
        ("address_migration", "Trạng thái chuyển của từng tài khoản", "Each account's migration status", ["migration_status", "address_migrations"], ["status", "migrated_at"], 1),
    ],
    relationships=[
        ("addresses", "accounts", "N:1", "Một tài khoản có nhiều địa chỉ", "An account has many addresses"),
        ("addresses", "address_roles", "N:1", "Mỗi địa chỉ có một vai trò", "Each address has one role"),
        ("address_migration", "accounts", "1:1", "Mỗi tài khoản có một dòng trạng thái chuyển", "Each account has one migration row"),
    ],
    anti=[("drop_first", "Không xóa cột cũ trước khi mọi client đã chuyển", "Do not drop the old columns before every client has moved", "error")],
    bonus=[("compat_view", "Mô tả view tương thích accounts_v1", "Describes the accounts_v1 compatibility view", 5)],
    tables=[
        ("accounts", "account_id INT pk", "account_name STRING", "street STRING", "city STRING", "postcode STRING"),
        ("address_roles", "role_id INT pk", "role_name STRING"),
        ("addresses", "address_id INT pk", "account_id INT > accounts.account_id", "role_id INT > address_roles.role_id", "street STRING", "city STRING", "postcode STRING", "is_default BOOLEAN"),
        ("address_migration", "account_id INT pk > accounts.account_id", "status STRING", "migrated_at TIMESTAMP"),
    ],
)

M(
    slug="vault-shipment-assignments",
    level="Hard",
    topic="Data Vault",
    domain="logistics",
    tags=["link", "effectivity-satellite", "logistics"],
    title=("Vault cho lô hàng đổi hãng vận chuyển", "A Vault for Shipments that Change Carrier"),
    summary=(
        "Link ghi danh tính quan hệ lô hàng – hãng – chặng; effectivity satellite ghi khi nào quan hệ đó có hiệu lực.",
        "A link records the shipment–carrier–leg relationship's identity; an effectivity satellite records when it was in force.",
    ),
    points=["Link là danh tính, không phải thời gian", "Effectivity satellite", "Đổi tuyến không xóa lịch sử"],
    intro=(
        "Một công ty logistics giao lô hàng qua nhiều chặng. Một chặng có thể được giao cho hãng A, rồi chuyển cho hãng "
        "B vì thiếu xe, rồi trả lại cho A. Hệ thống nguồn chỉ giữ hãng hiện tại.\n\nKho dữ liệu cần biết từng lô đã được "
        "giao cho hãng nào, ở chặng nào, trong khoảng thời gian nào, và từ nguồn nào.",
        "A logistics company moves shipments over several legs. A leg may be given to carrier A, moved to carrier B "
        "for lack of trucks, then back to A. The source system keeps only the current carrier.\n\nThe warehouse must "
        "know which carrier had which leg of each shipment, over which period, and from which source.",
    ),
    requirements=[
        ("Hub cho **lô hàng**, **hãng vận chuyển**, **chặng**", "Hubs for **shipments**, **carriers**, **route legs**"),
        ("**Link** cho tổ hợp (lô hàng, hãng, chặng): mỗi tổ hợp một dòng, chỉ thêm", "A **link** for the (shipment, carrier, leg) combination: one row per combination, insert-only"),
        ("**Effectivity satellite** trên link: start, end, load_date, record_source", "An **effectivity satellite** on the link: start, end, load_date, record_source"),
        ("Satellite trạng thái lô hàng trên hub lô hàng", "A shipment status satellite on the shipment hub"),
    ],
    questions=[
        ("bq1", "Hãng nào phụ trách một chặng tại một thời điểm", "Which carrier had a leg at a given moment", ["sat_assignment_effectivity.effective_from", "sat_assignment_effectivity.effective_to"]),
        ("bq2", "Bao nhiêu lần một lô hàng bị đổi hãng", "How many times a shipment changed carrier", ["link_shipment_assignment.shipment_hk", "link_shipment_assignment.carrier_hk"]),
        ("bq3", "Dữ liệu phân công đến từ nguồn nào và khi nào", "Which source an assignment came from, and when", ["sat_assignment_effectivity.record_source", "sat_assignment_effectivity.load_date"]),
        ("bq4", "Trạng thái hiện tại của lô hàng", "A shipment's current status", ["sat_shipment_status.status"]),
    ],
    constraints=[("Hub chỉ có hash key, business key, load_date, record_source", "Hubs hold only the hash key, business key, load_date and record_source"), ("Link không có thời gian hiệu lực; satellite có", "Links have no effective dates; satellites do"), ("Không bao giờ cập nhật hay xóa", "Never update or delete")],
    hints=[
        ("Quay lại hãng A không tạo link mới (tổ hợp đã có), nhưng tạo dòng effectivity mới.", "Going back to carrier A creates no new link (the combination exists) but a new effectivity row."),
        ("Effectivity satellite là cách Data Vault ghi 'quan hệ này có hiệu lực khi nào'.", "An effectivity satellite is Data Vault's way of saying when a relationship was in force."),
    ],
    alternatives=[("Thời gian trên link", "Dates on the link", "Thêm effective_from/to vào link", "Put effective_from/to on the link", "Phá quy tắc link chỉ thêm: phải sửa dòng link khi quan hệ kết thúc", "Breaks the insert-only link rule: the link row must be edited when the relationship ends", False)],
    editorial=(
        "Hub: `hub_shipment`, `hub_carrier`, `hub_route_leg`, mỗi cái chỉ có hash key, business key, `load_date`, "
        "`record_source`.\n\n`link_shipment_assignment(assignment_hk, shipment_hk, carrier_hk, leg_hk, load_date, "
        "record_source)` ghi **danh tính** tổ hợp; nó xuất hiện một lần dù tổ hợp hiệu lực nhiều lần.\n\n"
        "`sat_assignment_effectivity(assignment_hk, load_date, effective_from, effective_to, record_source)` ghi **khi nào**. "
        "A → B → A tạo hai link (A, B) và ba dòng effectivity. Không dòng nào bị sửa: kết thúc một phân công là một dòng "
        "satellite mới có `effective_to`.",
        "Hubs: `hub_shipment`, `hub_carrier`, `hub_route_leg`, each with only the hash key, business key, "
        "`load_date` and `record_source`.\n\n`link_shipment_assignment(assignment_hk, shipment_hk, carrier_hk, leg_hk, "
        "load_date, record_source)` records the combination's **identity**; it appears once however many times the "
        "combination is in force.\n\n`sat_assignment_effectivity(assignment_hk, load_date, effective_from, effective_to, "
        "record_source)` records **when**. A → B → A makes two links (A, B) and three effectivity rows. Nothing is "
        "edited: ending an assignment is a new satellite row with `effective_to`.",
    ),
    entities=[
        ("hub_shipment", "Hub lô hàng", "Shipment hub", ["shipments", "shipment_hub"], ["shipment_hk", "shipment_number", "load_date", "record_source"], 0),
        ("hub_carrier", "Hub hãng vận chuyển", "Carrier hub", ["carriers", "carrier_hub"], ["carrier_hk", "carrier_code"], 0),
        ("hub_route_leg", "Hub chặng", "Route leg hub", ["route_legs", "legs", "leg_hub"], ["leg_hk", "leg_code"], 0),
        ("link_shipment_assignment", "Link lô hàng – hãng – chặng", "Shipment–carrier–leg link", ["assignment_link", "shipment_assignments", "link_assignment"], ["assignment_hk", "load_date", "record_source"], 3),
        ("sat_assignment_effectivity", "Effectivity satellite của phân công", "Assignment effectivity satellite", ["assignment_effectivity", "effectivity_sat", "sat_effectivity"], ["effective_from", "effective_to", "load_date", "record_source"], 1),
        ("sat_shipment_status", "Satellite trạng thái lô hàng", "Shipment status satellite", ["shipment_status", "sat_shipment"], ["status", "load_date"], 1),
    ],
    relationships=[
        ("link_shipment_assignment", "hub_shipment", "N:1", "Link trỏ tới hub lô hàng", "The link points at the shipment hub"),
        ("link_shipment_assignment", "hub_carrier", "N:1", "Link trỏ tới hub hãng", "The link points at the carrier hub"),
        ("link_shipment_assignment", "hub_route_leg", "N:1", "Link trỏ tới hub chặng", "The link points at the leg hub"),
        ("sat_assignment_effectivity", "link_shipment_assignment", "N:1", "Nhiều dòng hiệu lực cho một link", "Many effectivity rows per link"),
        ("sat_shipment_status", "hub_shipment", "N:1", "Lịch sử trạng thái của lô hàng", "A shipment's status history"),
    ],
    anti=[("dates_on_link", "Link không có cột thời gian hiệu lực", "Links carry no effective-date columns", "error"), ("update_rows", "Không cập nhật hay xóa dòng trong vault", "No updates or deletes in the vault", "error")],
    bonus=[("hash_diff", "Satellite có hash_diff để phát hiện thay đổi", "Satellites carry a hash_diff for change detection", 5)],
    tables=[
        ("hub_shipment", "shipment_hk STRING pk", "shipment_number STRING", "load_date TIMESTAMP", "record_source STRING"),
        ("hub_carrier", "carrier_hk STRING pk", "carrier_code STRING", "load_date TIMESTAMP", "record_source STRING"),
        ("hub_route_leg", "leg_hk STRING pk", "leg_code STRING", "load_date TIMESTAMP", "record_source STRING"),
        ("link_shipment_assignment", "assignment_hk STRING pk", "shipment_hk STRING > hub_shipment.shipment_hk", "carrier_hk STRING > hub_carrier.carrier_hk", "leg_hk STRING > hub_route_leg.leg_hk", "load_date TIMESTAMP", "record_source STRING"),
        ("sat_assignment_effectivity", "assignment_hk STRING pk > link_shipment_assignment.assignment_hk", "load_date TIMESTAMP pk", "effective_from TIMESTAMP", "effective_to TIMESTAMP", "record_source STRING"),
        ("sat_shipment_status", "shipment_hk STRING pk > hub_shipment.shipment_hk", "load_date TIMESTAMP pk", "status STRING", "hash_diff STRING", "record_source STRING"),
    ],
)

M(
    slug="vault-second-billing-provider",
    level="Hard",
    topic="Data Vault",
    domain="saas",
    tags=["new-source", "same-as-link", "saas-billing"],
    title=("Thêm nhà cung cấp thanh toán thứ hai vào vault", "Adding a Second Billing Provider to the Vault"),
    summary=(
        "Đưa một nguồn thanh toán mới vào Data Vault bằng satellite riêng và link đối chiếu định danh, trong khi mart thuê bao không đổi.",
        "Bring a new billing source into the Data Vault with its own satellite and an identity link, while the subscription mart stays the same.",
    ),
    points=["Satellite theo nguồn", "Same-as link cho định danh nhà cung cấp", "Mart ổn định khi thêm nguồn"],
    intro=(
        "Một công ty SaaS đã có Data Vault với hub tài khoản, hub thuê bao và satellite từ nhà cung cấp thanh toán A. "
        "Công ty bắt đầu dùng thêm nhà cung cấp B cho khách châu Âu. B có mã khách và mã thuê bao riêng, và định nghĩa "
        "trạng thái khác A ('past_due' vs 'overdue').\n\nCác dashboard đang đọc mart `subscription_periods` không được thay đổi.",
        "A SaaS company already has a Data Vault with account and subscription hubs and satellites from billing "
        "provider A. It now also uses provider B for European customers. B has its own customer and subscription ids, "
        "and defines statuses differently from A ('past_due' vs 'overdue').\n\nDashboards reading the "
        "`subscription_periods` mart must not change.",
    ),
    requirements=[
        ("Hub **định danh nhà cung cấp** giữ mã của A và B, kèm mã nhà cung cấp", "A **provider identity** hub holding A's and B's ids, with the provider code"),
        ("**Link** nối định danh nhà cung cấp với hub thuê bao chung", "A **link** joining provider identities to the shared subscription hub"),
        ("**Satellite riêng** cho dữ liệu của B; satellite của A giữ nguyên", "A **separate satellite** for B's data; A's satellite stays unchanged"),
        ("Mart `subscription_periods` được dựng từ quy tắc chung, có cột nguồn", "The `subscription_periods` mart is built by shared rules, with a source column"),
    ],
    questions=[
        ("bq1", "Mọi định danh nhà cung cấp của một thuê bao", "Every provider id of a subscription", ["link_provider_subscription.subscription_hk", "hub_provider_identity.provider_code"]),
        ("bq2", "Trạng thái gốc theo từng nhà cung cấp", "The raw status per provider", ["sat_billing_provider_b.provider_status", "sat_billing_provider_a.provider_status"]),
        ("bq3", "MRR theo nhà cung cấp trong mart", "MRR by provider in the mart", ["subscription_periods.mrr", "subscription_periods.source_provider"]),
        ("bq4", "Khi nào dữ liệu của B bắt đầu được nạp", "When B's data started loading", ["sat_billing_provider_b.load_date"]),
    ],
    constraints=[("Không đổi bảng hay satellite hiện có của A", "Do not change A's existing tables or satellites"), ("Trạng thái được chuẩn hóa ở tầng mart, không ở satellite", "Statuses are standardized in the mart, not in the satellites")],
    hints=[
        ("Satellite theo nguồn: mỗi nguồn một satellite, để thêm nguồn là thêm bảng chứ không sửa bảng.", "Satellites per source: adding a source adds tables instead of changing them."),
        ("Định danh của nhà cung cấp không phải định danh nghiệp vụ: hub riêng, link về hub thuê bao.", "A provider's id is not the business identity: its own hub, linked to the subscription hub."),
        ("Ánh xạ 'past_due'/'overdue' → 'overdue' là quy tắc nghiệp vụ ở business vault hoặc mart.", "Mapping 'past_due'/'overdue' → 'overdue' is a business rule in the business vault or mart."),
    ],
    alternatives=[("Gộp vào satellite của A", "Merge into A's satellite", "Thêm cột provider vào satellite có sẵn", "Add a provider column to the existing satellite", "Ít bảng hơn nhưng phải sửa bảng đang chạy và trộn hai định nghĩa trạng thái", "Fewer tables, but changes a live table and mixes two status definitions", False)],
    editorial=(
        "Thêm nguồn trong Data Vault là **thêm**, không sửa:\n\n- `hub_provider_identity(provider_identity_hk, provider_code, "
        "provider_subscription_id, ...)` giữ mã của cả A và B.\n- `link_provider_subscription` nối mỗi định danh nhà cung "
        "cấp với `hub_subscription` chung (một thuê bao có thể có mã ở cả hai nơi khi chuyển nhà cung cấp).\n- "
        "`sat_billing_provider_b` mới, cạnh `sat_billing_provider_a` không đổi, mỗi cái giữ trạng thái gốc của nguồn.\n\n"
        "Mart `subscription_periods` được dựng bằng quy tắc chung (chuẩn hóa trạng thái, tính MRR) và thêm "
        "`source_provider`; dashboard đọc cùng cột như trước.",
        "Adding a source in a Data Vault is **adding**, not changing:\n\n- `hub_provider_identity(provider_identity_hk, "
        "provider_code, provider_subscription_id, ...)` holds both A's and B's ids.\n- `link_provider_subscription` "
        "joins each provider identity to the shared `hub_subscription` (a subscription can have ids at both while it "
        "moves provider).\n- A new `sat_billing_provider_b` sits beside the unchanged `sat_billing_provider_a`, each "
        "keeping its source's raw status.\n\nThe `subscription_periods` mart is built with shared rules (status "
        "standardization, MRR) and gains `source_provider`; dashboards read the same columns as before.",
    ),
    entities=[
        ("hub_subscription", "Hub thuê bao chung", "Shared subscription hub", ["subscriptions", "subscription_hub"], ["subscription_hk", "subscription_key"], 0),
        ("hub_provider_identity", "Hub định danh của nhà cung cấp", "Provider identity hub", ["provider_identities", "provider_hub"], ["provider_code", "provider_subscription_id"], 0),
        ("link_provider_subscription", "Link định danh nhà cung cấp – thuê bao", "Provider identity – subscription link", ["provider_subscription_link", "link_provider_identity"], ["load_date", "record_source"], 2),
        ("sat_billing_provider_a", "Satellite của nhà cung cấp A (không đổi)", "Provider A satellite (unchanged)", ["sat_provider_a", "billing_a"], ["provider_status", "load_date"], 1),
        ("sat_billing_provider_b", "Satellite mới của nhà cung cấp B", "New provider B satellite", ["sat_provider_b", "billing_b"], ["provider_status", "load_date"], 1),
        ("subscription_periods", "Mart thuê bao theo kỳ, dựng bằng quy tắc chung", "Subscription period mart, built by shared rules", ["subscription_mart", "mart_subscription_periods"], ["mrr", "source_provider", "standard_status"], 1),
    ],
    relationships=[
        ("link_provider_subscription", "hub_subscription", "N:1", "Một thuê bao có thể có nhiều định danh nhà cung cấp", "A subscription may have many provider identities"),
        ("link_provider_subscription", "hub_provider_identity", "N:1", "Link trỏ tới định danh nhà cung cấp", "The link points at the provider identity"),
        ("sat_billing_provider_b", "hub_provider_identity", "N:1", "Dữ liệu B gắn với định danh B", "B's data hangs off B's identities"),
        ("subscription_periods", "hub_subscription", "N:1", "Mart theo thuê bao chung", "The mart is per shared subscription"),
    ],
    anti=[("alter_existing", "Không sửa satellite hay hub đang chạy của A", "Do not alter A's live satellite or hub", "error"), ("standardize_in_sat", "Không chuẩn hóa trạng thái bên trong satellite", "Do not standardize statuses inside satellites", "warning")],
    bonus=[("account_hub", "Có hub tài khoản và link tài khoản – thuê bao", "An account hub and an account–subscription link", 5)],
    tables=[
        ("hub_subscription", "subscription_hk STRING pk", "subscription_key STRING", "load_date TIMESTAMP", "record_source STRING"),
        ("hub_provider_identity", "provider_identity_hk STRING pk", "provider_code STRING", "provider_subscription_id STRING", "load_date TIMESTAMP", "record_source STRING"),
        ("link_provider_subscription", "link_hk STRING pk", "subscription_hk STRING > hub_subscription.subscription_hk", "provider_identity_hk STRING > hub_provider_identity.provider_identity_hk", "load_date TIMESTAMP", "record_source STRING"),
        ("sat_billing_provider_a", "provider_identity_hk STRING pk > hub_provider_identity.provider_identity_hk", "load_date TIMESTAMP pk", "provider_status STRING", "amount DOUBLE", "currency STRING", "hash_diff STRING"),
        ("sat_billing_provider_b", "provider_identity_hk STRING pk > hub_provider_identity.provider_identity_hk", "load_date TIMESTAMP pk", "provider_status STRING", "amount_minor INT", "currency STRING", "hash_diff STRING"),
        ("subscription_periods", "subscription_hk STRING pk > hub_subscription.subscription_hk", "period_start DATE pk", "standard_status STRING", "mrr DOUBLE", "source_provider STRING"),
    ],
)
