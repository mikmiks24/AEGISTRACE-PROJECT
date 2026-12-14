from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class RfidVerifyRequest(BaseModel):
    rfid_uid: str = Field(min_length=1)
    station_id: str | None = None


class EmployeeCreate(BaseModel):
    name: str = Field(min_length=1)
    rfid_uid: str = Field(min_length=1)
    role: str = "staff"
    username: str | None = None
    password: str | None = None
    active: bool = True


class EmployeeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    rfid_uid: str | None = Field(default=None, min_length=1)
    role: str | None = None
    username: str | None = None
    password: str | None = None
    active: bool | None = None


class AssignmentCreate(BaseModel):
    serial_number: str = Field(min_length=1)
    terminal_model: str = Field(min_length=1)
    brand: str = Field(min_length=1)
    assigned_staff: str = Field(min_length=1)
    task_name: str = Field(min_length=1)
    started_at: str | None = None
    ended_at: str | None = None
    flagged_conditions: str | None = None
    status: str = "Ongoing"


class AssignmentUpdate(BaseModel):
    serial_number: str | None = Field(default=None, min_length=1)
    terminal_model: str | None = Field(default=None, min_length=1)
    brand: str | None = Field(default=None, min_length=1)
    assigned_staff: str | None = Field(default=None, min_length=1)
    task_name: str | None = Field(default=None, min_length=1)
    started_at: str | None = None
    ended_at: str | None = None
    flagged_conditions: str | None = None
    status: str | None = None


class InspectionCreate(BaseModel):
    serial_number: str = Field(min_length=1)
    terminal_model: str = Field(min_length=1)
    brand: str = Field(min_length=1)
    inspection_task: str = Field(min_length=1)
    inspected_by: str = Field(min_length=1)
    remarks: Literal["Completed", "Defect", "Missing", "Review"] = "Review"
    inspected_at: str | None = None
    evidence_path: str | None = None


class InspectionUpdate(BaseModel):
    serial_number: str | None = Field(default=None, min_length=1)
    terminal_model: str | None = Field(default=None, min_length=1)
    brand: str | None = Field(default=None, min_length=1)
    inspection_task: str | None = Field(default=None, min_length=1)
    inspected_by: str | None = Field(default=None, min_length=1)
    remarks: Literal["Completed", "Defect", "Missing", "Review"] | None = None
    inspected_at: str | None = None
    evidence_path: str | None = None


class TerminalCreate(BaseModel):
    serial_number: str = Field(min_length=1)
    terminal_model: str = Field(min_length=1)
    brand: str = Field(min_length=1)
    status: str = "In Queue"
    current_station: str | None = None
    last_handled_by: str | None = None


class TerminalUpdate(BaseModel):
    serial_number: str | None = Field(default=None, min_length=1)
    terminal_model: str | None = Field(default=None, min_length=1)
    brand: str | None = Field(default=None, min_length=1)
    status: str | None = None
    current_station: str | None = None
    last_handled_by: str | None = None


class AnalyzeFromCameraRequest(BaseModel):
    capture_url: str | None = None
    serial_number: str | None = None
    station_id: str | None = None
    prompt: str | None = None


class VisualMonitorStartRequest(BaseModel):
    capture_url: str | None = None
    serial_number: str | None = None
    station_id: str | None = None
    prompt: str | None = None
    interval_seconds: int = Field(default=15, ge=5, le=3600)
    max_cycles: int | None = Field(default=None, ge=1)


class VisualAnalysisResponse(BaseModel):
    id: int | None = None
    status: str
    source: str
    model: str
    result_text: str
    parsed_result: dict[str, Any] | None = None
    image_path: str | None = None
    serial_number: str | None = None
    station_id: str | None = None
    annotated_image: str | None = None


class TransactionChecklistItem(BaseModel):
    label: str
    checked: bool
    required: bool
    source: str


class TransactionCreate(BaseModel):
    terminal_id: str
    terminal_model: str = "Unknown"
    terminal_brand: str
    staff_id: str
    staff_name: str
    staff_role: str
    station: str
    task: Literal["receive", "process", "release"]
    remarks: str | None = None
    duration_sec: int = 0
    items_checked: int = 0
    items_total: int = 0
    camera_scan_count: int = 0
    checklist: list[TransactionChecklistItem] = Field(default_factory=list)
    started_at: str | None = None
    ended_at: str | None = None


class TransactionUpdate(BaseModel):
    terminal_id: str | None = Field(default=None, min_length=1)
    terminal_model: str | None = Field(default=None, min_length=1)
    terminal_brand: str | None = Field(default=None, min_length=1)
    staff_id: str | None = None
    staff_name: str | None = Field(default=None, min_length=1)
    staff_role: str | None = None
    station: str | None = None
    task: Literal["receive", "process", "release"] | None = None
    remarks: str | None = None
    duration_sec: int | None = Field(default=None, ge=0)
    items_checked: int | None = Field(default=None, ge=0)
    items_total: int | None = Field(default=None, ge=0)
    camera_scan_count: int | None = Field(default=None, ge=0)
    checklist: list[TransactionChecklistItem] | None = None
    started_at: str | None = None
    ended_at: str | None = None
