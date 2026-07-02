from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {
        "id": 2,
        "code": "API101",
        "name": "FastAPI Basic",
        "duration": 24,
        "fee": 2500000,
    },
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000},
]


class CourseCreate(BaseModel):
    code: str
    name: str
    duration: int
    fee: float


class CourseUpdate(BaseModel):
    code: str
    name: str
    duration: int
    fee: float


@app.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(course: CourseCreate):
    if not course.name.strip():
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    if course.duration <= 0:
        raise HTTPException(status_code=400, detail="Duration must be greater than 0")
    if course.fee < 0:
        raise HTTPException(
            status_code=400, detail="Fee must be greater than or equal to 0"
        )

    for c in courses:
        if c["code"] == course.code:
            raise HTTPException(status_code=400, detail="Course code already exists")

    new_course = {
        "id": len(courses) + 1,
        "code": course.code,
        "name": course.name,
        "duration": course.duration,
        "fee": course.fee,
    }
    courses.append(new_course)
    return new_course


@app.get("/courses")
def get_courses(
    keyword: Optional[str] = None,
    min_fee: Optional[float] = None,
    max_fee: Optional[float] = None,
):
    result = courses
    if keyword:
        keyword_lower = keyword.lower()
        result = [
            c
            for c in result
            if keyword_lower in c["name"].lower() or keyword_lower in c["code"].lower()
        ]
    if min_fee is not None:
        result = [c for c in result if c["fee"] >= min_fee]
    if max_fee is not None:
        result = [c for c in result if c["fee"] <= max_fee]
    return result


@app.get("/courses/{course_id}")
def get_course_detail(course_id: int):
    for c in courses:
        if c["id"] == course_id:
            return c
    raise HTTPException(status_code=404, detail="Course not found")


@app.put("/courses/{course_id}")
def update_course(course_id: int, course_data: CourseUpdate):
    if not course_data.name.strip():
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    if course_data.duration <= 0:
        raise HTTPException(status_code=400, detail="Duration must be greater than 0")
    if course_data.fee < 0:
        raise HTTPException(
            status_code=400, detail="Fee must be greater than or equal to 0"
        )

    course_to_update = None
    for c in courses:
        if c["id"] == course_id:
            course_to_update = c
            break

    if not course_to_update:
        raise HTTPException(status_code=404, detail="Course not found")

    for c in courses:
        if c["code"] == course_data.code and c["id"] != course_id:
            raise HTTPException(status_code=400, detail="Course code already exists")

    course_to_update["code"] = course_data.code
    course_to_update["name"] = course_data.name
    course_to_update["duration"] = course_data.duration
    course_to_update["fee"] = course_data.fee
    return course_to_update


@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    for i, c in enumerate(courses):
        if c["id"] == course_id:
            return courses.pop(i)
    raise HTTPException(status_code=404, detail="Course not found")
