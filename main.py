from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field
from datetime import datetime

app = FastAPI()

flights_db = [
    	{"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled"},
    	{"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "scheduled"}
]



class Flight(BaseModel):
    flight_number: str = Field(..., min_length=5, max_length=10)
    destination: str = Field(..., min_length=1)
    available_seats: int = Field(..., ge=1)


@app.get("/flights")
def get_flights(status: str = Query(None)):

    data = []
    if status is None:
        data = flights_db
    else:
        for flight in flights_db:
            if flight["status"].lower() == status.lower():
                data.append(flight)

    return {
        "statusCode": 200,
        "message": "Lấy danh sách chuyến bay thành công!",
        "data": data,
        "error": None,
        "path": "/flights"
    }


@app.post("/flights", status_code=status.HTTP_201_CREATED)
def create_flight(flight: Flight):
    for item in flights_db:
        if item["flight_number"].lower() == flight.flight_number.lower():
            raise HTTPException(
            status_code=400,
            detail={
                    "statusCode": 400,
                    "message": "Lỗi: Số hiệu chuyến bay này đã tồn tại trên hệ thống điều hành!",
                    "data": None,
                    "error": "ERR-AIR-01: Flight number conflict in current active schedule database.",
                    "path": "/flights"
                }
            )
    new_flight = {
        "id": len(flights_db) + 1,
        "flight_number": flight.flight_number,
        "destination": flight.destination,
        "available_seats": flight.available_seats,
        "status": "scheduled",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    flights_db.append(new_flight)
    return {
        "statusCode": 201,
        "message": "Khởi tạo chuyến bay mới thành công!",
        "data": new_flight,
        "error": None,
        "path": "/flights"
    }


@app.delete("/flights/{flight_id}")
def delete_flight(flight_id: int):
    for i in range(len(flights_db)):
        if flights_db[i]["id"] == flight_id:
            flights_db.pop(i)
            return {
                "statusCode": 200,
                "message": "Hủy chuyến bay thành công!",
                "data": None,
                "error": None,
                "path": f"/flights/{flight_id}"
            }
    raise HTTPException(
        status_code=404,
        detail={
            "statusCode": 404,
            "message": "Lỗi: Không tìm thấy mã chuyến bay yêu cầu để hủy",
            "data": None,
            "error": "ERR-AIR-02: Target flight ID is missing from system scope",
            "path": f"/flights/{flight_id}"
        }
    )