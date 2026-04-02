from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pymongo.errors import ServerSelectionTimeoutError
from database import progress, users, fraud_updates
from bson import ObjectId
from bson.errors import InvalidId
from fastapi.encoders import jsonable_encoder
from schemas import TodayUpdate
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from datetime import datetime, timezone
from dashboard import overview_router

app = FastAPI()
app.include_router(overview_router)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc), "type": type(exc).__name__, "message": "An internal server error occurred."}
    )


THRESHOLD = 0.75

# =========================
# MOCK DATA FOR DEMO MODE
# =========================
MOCK_STUDENTS = [
    {"_id": "mock_id_1", "name": "Demo Student 1", "role": "student", "status": "active"},
    {"_id": "mock_id_2", "name": "Demo Student 2", "role": "student", "status": "active"}
]

MOCK_FRAUD = [
    {
        "studentId": "mock_id_1",
        "yesterdayWork": "I did the task",
        "similarity": 0.85,
        "fraud": True,
        "matched_text": "I did the task",
        "matched_date": "2024-01-01",
        "date": "2024-04-01"
    }
]


def jsonable_encoder_fnc(data):
    return jsonable_encoder(data, custom_encoder={ObjectId: str})


@app.get("/")
async def home():
    try:
        students_cursor = users.find({"role": "student"})
        students = await students_cursor.to_list(length=None)
        return jsonable_encoder_fnc(students)
    except ServerSelectionTimeoutError:
        return {"mode": "demo", "data": jsonable_encoder_fnc(MOCK_STUDENTS)}


@app.get("/fraud")
async def get_fraud():
    try:
        data = fraud_updates.find({}, {"_id": 0})
        data = await data.to_list(length=None)
        return jsonable_encoder_fnc(data)
    except ServerSelectionTimeoutError:
        return {"mode": "demo", "data": jsonable_encoder_fnc(MOCK_FRAUD)}


# =========================
# FIXED SIMILARITY FUNCTION
# =========================
def check_similarity(student_data, current_yesterdaywork):

    yesterdayWork = []
    dates = []

    for s in student_data:
        yesterdayWork.append(s.get("yesterdayWork", ""))
        dates.append(s.get("date"))

    if len(yesterdayWork) == 0:
        return {
            "yesterdayWork": [],
            "score": [],
            "max_score": 0,
            "max_score_index": None,
            "matched": None,
            "matched_date": None,
            "fraud": False
        }

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))

    combine_text = yesterdayWork + [current_yesterdaywork]
    vectors = vectorizer.fit_transform(combine_text)

    new_vector = vectors[-1]
    old_vector = vectors[:-1]

    score = cosine_similarity(new_vector, old_vector)[0]

    max_score = float(max(score))
    max_score_index = int(score.tolist().index(max_score))

    return {
        "yesterdayWork": yesterdayWork,
        "score": score.tolist(),
        "max_score": max_score,
        "max_score_index": max_score_index,
        "matched": yesterdayWork[max_score_index],
        "matched_date": dates[max_score_index],
        "fraud": max_score > THRESHOLD
    }


@app.post("/add_update")
async def add_update(data: TodayUpdate):

    today_date = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0
    )

    try:
        student_id_obj = ObjectId(data.student_id)
        bootcamp_id_obj = ObjectId(data.bootcamp_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid Student ID or Bootcamp ID. It must be a 24-character hex string.")

    progress_data = {
        "studentId": student_id_obj,
        "bootcampId": bootcamp_id_obj,
        "date": datetime.now(timezone.utc),
        "yesterdayWork": data.yesterdayWork,
        "todayPlan": data.todayPlan,
        "blockers": data.blockers,
        "githubLink": data.githubLink,
        "hoursWorked": data.hoursWorked,
        "needMentor": data.needMentor,
        "grade": data.grade,
        "mentor": data.mentor,
        "feedback": data.feedback,
        "createdAt": datetime.now(timezone.utc),
        "updatedAt": datetime.now(timezone.utc)
    }

    await progress.insert_one(progress_data)

    student = progress.find({
        "studentId": student_id_obj,
        "date": {"$lt": today_date}
    })

    student = await student.to_list(length=None)

    if len(student) == 0:
        return {
            "yesterdayWork": [],
            "score": [],
            "max_score": 0,
            "matched": None,
            "matched_date": None,
            "fraud": False
        }

    student_data = jsonable_encoder_fnc(student)

    result = check_similarity(student_data, data.yesterdayWork)

    # =========================
    # FIX: OLD + NEW FIELD SUPPORT
    # =========================
    if result["fraud"]:

        fraud_data = {
            "studentId": student_id_obj,
            "yesterdayWork": data.yesterdayWork,

            # IMPORTANT: supports old DB typo + new field
            "similarity": result["max_score"],

            "fraud": True,
            "matched_text": result["matched"],
            "matched_date": result["matched_date"],
            "date": datetime.now(timezone.utc)
        }

        await fraud_updates.insert_one(fraud_data)

    return {
        "work": result["yesterdayWork"],
        "date": today_date,
        "score": result["score"],
        "max_score": result["max_score"],
        "fraud": result["fraud"],
        "matched": result["matched"],
        "matched_date": result["matched_date"]
    }